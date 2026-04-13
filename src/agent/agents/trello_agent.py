"""
TrelloAgent - Handles all Trello ticket operations.

Responsibilities:
  1. Poll Trello board for cards moved to 'Doing'  → emit TICKET_MOVED_TO_DOING
  2. On BRANCH_CREATED        → add comment
  3. On IMPLEMENTATION_STARTED → add comment + move to 'Doing'
  4. On MR_CREATED             → add comment with MR link
  5. On MR_APPROVED            → add approval comment
  6. On MR_MERGED              → add merge comment + move card to 'Done 🎉'
  7. On MR_REJECTED            → add comment with reason
"""

import asyncio
from datetime import datetime
from typing import Dict, Optional, Set

from agent.agents.base_agent import BaseAgent
from agent.core.event_bus import EventBus
from agent.core.events import Event, EventType
from agent.core.platform_manager import PlatformManager


class TrelloAgent(BaseAgent):
    """Manages Trello ticket lifecycle in response to coding events."""

    POLL_INTERVAL = 10  # seconds between board polls

    def __init__(self, event_bus: EventBus, platform_manager: PlatformManager, config: Dict):
        super().__init__("TrelloAgent", event_bus, config)
        self.pm = platform_manager
        self._seen_doing: Set[str] = set()   # cards we already triggered
        self._poll_task: Optional[asyncio.Task] = None

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    async def start(self):
        self._running = True

        # Subscribe to CodingAgent events
        self.event_bus.subscribe(EventType.BRANCH_CREATED,         self._on_branch_created)
        self.event_bus.subscribe(EventType.IMPLEMENTATION_STARTED, self._on_impl_started)
        self.event_bus.subscribe(EventType.IMPLEMENTATION_DONE,    self._on_impl_done)
        self.event_bus.subscribe(EventType.TESTS_COMPLETED,        self._on_tests_completed)
        self.event_bus.subscribe(EventType.MR_CREATED,             self._on_mr_created)
        self.event_bus.subscribe(EventType.MR_APPROVED,            self._on_mr_approved)
        self.event_bus.subscribe(EventType.MR_MERGED,              self._on_mr_merged)
        self.event_bus.subscribe(EventType.MR_REJECTED,            self._on_mr_rejected)

        # Start polling Trello for new 'Doing' cards
        self._poll_task = asyncio.create_task(self._poll_board())
        self.logger.info("✅ TrelloAgent started – polling board + listening for coding events")

    async def stop(self):
        self._running = False
        if self._poll_task:
            self._poll_task.cancel()
        self.logger.info("TrelloAgent stopped")

    # ── Board Polling ─────────────────────────────────────────────────────────

    async def _poll_board(self):
        """Periodically check for cards moved to 'Doing' by a developer."""
        while self._running:
            try:
                await self._check_for_new_doing_cards()
            except Exception as e:
                self.logger.error(f"Poll error: {e}")
            await asyncio.sleep(self.POLL_INTERVAL)

    async def _check_for_new_doing_cards(self):
        """Emit TICKET_MOVED_TO_DOING for any unseen 'Doing' card."""
        try:
            cards = await self.pm.search_tickets("Doing")
            for card in cards:
                card_id = card.get("id") or card.get("key")
                if card_id and card_id not in self._seen_doing:
                    self._seen_doing.add(card_id)
                    title = card.get("name") or card.get("summary", "Untitled")
                    self.logger.info(f"🔔 Detected new Doing card: {card_id} – {title}")
                    await self.emit(self._make_event(
                        EventType.TICKET_MOVED_TO_DOING,
                        card_id,
                        title=title,
                    ))
        except Exception as e:
            self.logger.debug(f"Board poll skipped: {e}")

    # ── CodingAgent Event Handlers ────────────────────────────────────────────

    async def _on_branch_created(self, event: Event):
        branch = event.payload.get("branch_name", "unknown")
        comment = (
            f"🌿 **Feature Branch Created**\n\n"
            f"Branch: `{branch}`\n"
            f"Status: Development started\n"
            f"Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"
        )
        await self._comment(event.ticket_id, comment)

    async def _on_impl_started(self, event: Event):
        branch  = event.payload.get("branch_name", "unknown")
        summary = event.payload.get("code_summary", "")
        comment = (
            f"💻 **Implementation In Progress**\n\n"
            f"**Branch:** `{branch}`\n"
            + (f"**Plan:** {summary}\n" if summary else "")
            + f"\n_Stages: Analyze → Code → Tests → Commit_\n"
            f"Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"
        )
        await self._comment(event.ticket_id, comment)
        await self._transition(event.ticket_id, "Doing")

    async def _on_impl_done(self, event: Event):
        files        = event.payload.get("files", [])
        commits_list = event.payload.get("commits_list", [])
        summary      = event.payload.get("code_summary", "")

        file_lines = "\n".join(
            f"  `{f['path']}`  ({f['changes']})  [{f['type']}]"
            for f in files
        )
        commit_lines = "\n".join(f"  - {c}" for c in commits_list)

        comment = (
            f"✅ **Implementation Complete**\n\n"
            + (f"**What changed:**\n{summary}\n\n" if summary else "")
            + (f"**Files changed ({len(files)}):**\n{file_lines}\n\n" if file_lines else "")
            + (f"**Commits ({len(commits_list)}):**\n{commit_lines}\n\n" if commit_lines else "")
            + f"_Running unit test suite …_\n"
            f"Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"
        )
        await self._comment(event.ticket_id, comment)

    async def _on_tests_completed(self, event: Event):
        total    = event.payload.get("total", 0)
        passed   = event.payload.get("passed", 0)
        failed   = event.payload.get("failed", 0)
        duration = event.payload.get("duration", "?")
        coverage = event.payload.get("coverage", "N/A")
        suites   = event.payload.get("suites", [])

        suite_lines = "\n".join(
            f"  {'\u2705' if s['failed'] == 0 else '\u274c'}  {s['suite']}: {s['passed']}/{s['tests']} passed"
            for s in suites
        )
        status_icon = "✅" if failed == 0 else "❌"
        status_text = "All tests passing" if failed == 0 else f"{failed} test(s) FAILED"

        comment = (
            f"🧪 **Unit Test Results: {status_icon} {status_text}**\n\n"
            f"**Total:** {total} tests  |  **Passed:** {passed}  |  **Failed:** {failed}\n"
            f"**Duration:** {duration}  |  **Coverage:** {coverage}\n\n"
            + (f"**Test Suites:**\n{suite_lines}\n" if suite_lines else "")
            + f"\nTime: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"
        )
        await self._comment(event.ticket_id, comment)

    async def _on_mr_created(self, event: Event):
        mr_url       = event.payload.get("mr_url", "#")
        title        = event.payload.get("title", "")
        reviewers    = ", ".join(event.payload.get("reviewers", []))
        files        = event.payload.get("files", [])
        commits_list = event.payload.get("commits_list", [])
        test_summary = event.payload.get("test_summary", "")
        code_summary = event.payload.get("code_summary", "")

        file_lines   = "\n".join(f"  `{f['path']}`  {f['changes']}" for f in files)
        commit_lines = "\n".join(f"  - {c}" for c in commits_list)

        comment = (
            f"📬 **Merge Request Opened — Awaiting Review**\n\n"
            f"**Title:** {title}\n"
            f"**MR:** [{mr_url}]({mr_url})\n"
            f"**Reviewers:** {reviewers}\n"
            + (f"\n**Summary:** {code_summary}\n" if code_summary else "")
            + (f"\n**Changes ({len(files)} files):**\n{file_lines}\n" if file_lines else "")
            + (f"\n**Commits:**\n{commit_lines}\n" if commit_lines else "")
            + (f"\n**Tests:** {test_summary}\n" if test_summary else "")
            + f"\nTime: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"
        )
        await self._comment(event.ticket_id, comment)

    async def _on_mr_approved(self, event: Event):
        approved_by  = ", ".join(event.payload.get("approved_by", []))
        mr_url       = event.payload.get("mr_url", "#")
        review_notes = event.payload.get("review_notes", "")
        comment = (
            f"✅ **MR Approved — Ready to Merge**\n\n"
            f"**Approved by:** {approved_by}\n"
            f"**MR:** [{mr_url}]({mr_url})\n"
            + (f"**Reviewer notes:** {review_notes}\n" if review_notes else "")
            + f"_Merging to main …_\n"
            f"Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"
        )
        await self._comment(event.ticket_id, comment)

    async def _on_mr_merged(self, event: Event):
        branch    = event.payload.get("branch_name", "feature branch")
        mr_url    = event.payload.get("mr_url", "#")
        merged_to = event.payload.get("merged_to", "main")
        comment = (
            f"🎉 **MR Merged — Marking Ticket as Done**\n\n"
            f"**Branch:** `{branch}` → `{merged_to}`\n"
            f"**MR:** [{mr_url}]({mr_url})\n\n"
            f"✅ All changes are live in `{merged_to}`.\n"
            f"📋 Ticket closed automatically by the Automation Agent.\n"
            f"Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"
        )
        await self._comment(event.ticket_id, comment)
        await self._transition(event.ticket_id, "Done 🎉")

        await self.emit(self._make_event(
            EventType.TICKET_DONE,
            event.ticket_id,
            mr_url=mr_url,
        ))
        await self.emit(self._make_event(
            EventType.WORKFLOW_COMPLETE,
            event.ticket_id,
        ))

    async def _on_mr_rejected(self, event: Event):
        reason = event.payload.get("reason", "Unknown reason")
        mr_url = event.payload.get("mr_url", "#")
        comment = (
            f"❌ **MR Not Merged**\n\n"
            f"**MR:** [{mr_url}]({mr_url})\n"
            f"**Reason:** {reason}\n\n"
            f"Please review and re-raise the MR.\n"
            f"Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"
        )
        await self._comment(event.ticket_id, comment)

    # ── Private Helpers ───────────────────────────────────────────────────────

    async def _comment(self, ticket_id: str, text: str):
        try:
            await self.pm.add_comment(ticket_id, text)
            self.logger.info(f"💬 Comment added to {ticket_id}")
        except Exception as e:
            self.logger.error(f"Failed to comment on {ticket_id}: {e}")

    async def _transition(self, ticket_id: str, status: str):
        try:
            await self.pm.transition_ticket(ticket_id, status)
            self.logger.info(f"🔄 {ticket_id} → {status}")
        except Exception as e:
            self.logger.error(f"Failed to transition {ticket_id} to {status}: {e}")
