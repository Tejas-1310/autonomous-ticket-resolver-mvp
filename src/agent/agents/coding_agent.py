"""
CodingAgent - Handles all git/code operations.

Responsibilities:
  1. On TICKET_STARTED  → create feature branch
  2. Run implementation (simulate file changes & commits)
  3. Raise Merge Request
  4. Poll for MR approval / merge
  5. Emit events at every stage so TrelloAgent can update the ticket
"""

import asyncio
import logging
import random
import re
from datetime import datetime
from typing import Dict, List, Optional

from agent.agents.base_agent import BaseAgent
from agent.core.approval_gate import ApprovalGate
from agent.core.event_bus import EventBus
from agent.core.events import Event, EventType


class CodingAgent(BaseAgent):
    """Handles feature branches, implementation, MR lifecycle."""

    def __init__(self, event_bus: EventBus, config: Dict, approval_gate: Optional[ApprovalGate] = None):
        super().__init__("CodingAgent", event_bus, config)
        self._active_tickets: Dict[str, Dict] = {}
        self.gate = approval_gate

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    async def start(self):
        self._running = True
        self.event_bus.subscribe(EventType.TICKET_STARTED, self._on_ticket_started)
        self.logger.info("✅ CodingAgent started – listening for TICKET_STARTED")

    async def stop(self):
        self._running = False
        self.logger.info("CodingAgent stopped")

    # ── Event Handlers ────────────────────────────────────────────────────────

    async def _on_ticket_started(self, event: Event):
        """Entry point: received when a ticket is ready for development."""
        ticket_id   = event.ticket_id
        ticket_title = event.payload.get("title", "Untitled")
        description  = event.payload.get("description", "")
        self.logger.info(f"🚀 Starting work on ticket: {ticket_id} – {ticket_title}")

        self._active_tickets[ticket_id] = {
            "title": ticket_title,
            "started_at": datetime.utcnow(),
            "mr_url": None,
        }

        # ── CHECKPOINT 1: Before any work starts ─────────────────────────────
        if not await self._checkpoint(
            checkpoint="START_WORK",
            ticket_id=ticket_id,
            summary=f"Ready to begin development on: {ticket_title}",
            action="Create feature branch and start implementation",
            context={"ticket": ticket_id, "description": description[:80] or "N/A"},
        ):
            return

        await self._create_feature_branch(ticket_id, ticket_title)

    # ── Coding Pipeline ───────────────────────────────────────────────────────

    async def _create_feature_branch(self, ticket_id: str, title: str):
        branch_name = f"feature/{ticket_id.lower()}-{title[:30].replace(' ', '-').lower()}"
        self.logger.info(f"🌿 Creating branch: {branch_name}")
        await asyncio.sleep(1)

        await self.emit(self._make_event(
            EventType.BRANCH_CREATED,
            ticket_id,
            branch_name=branch_name,
        ))

        # ── CHECKPOINT 2: Branch created, before implementation ───────────────
        if not await self._checkpoint(
            checkpoint="BEFORE_IMPLEMENTATION",
            ticket_id=ticket_id,
            summary=f"Feature branch created successfully.",
            action="Begin implementation (code changes + unit tests)",
            context={"branch": branch_name, "base": "main"},
        ):
            return

        await self._implement(ticket_id, branch_name, title)

    async def _implement(self, ticket_id: str, branch_name: str, title: str):
        self.logger.info(f"💻 Implementation started on {branch_name}")

        # Generate realistic code context based on ticket title
        code_ctx = self._generate_code_context(title, ticket_id)

        await self.emit(self._make_event(
            EventType.IMPLEMENTATION_STARTED,
            ticket_id,
            branch_name=branch_name,
            code_summary=code_ctx["summary"],
        ))

        stages = [
            ("Analyzing codebase and requirements", 1),
            ("Writing code changes", 2),
            ("Writing unit tests", 2),
            ("Running local tests", 1),
            ("Committing changes", 1),
        ]
        for stage, delay in stages:
            self.logger.info(f"  ⚙️  {stage} …")
            await asyncio.sleep(delay)

        await self.emit(self._make_event(
            EventType.IMPLEMENTATION_DONE,
            ticket_id,
            branch_name=branch_name,
            commits=len(code_ctx["commits"]),
            files_changed=len(code_ctx["files"]),
            files=code_ctx["files"],
            commits_list=code_ctx["commits"],
            code_summary=code_ctx["summary"],
        ))

        # ── Run unit tests ────────────────────────────────────────────────────
        test_results = await self._run_unit_tests(ticket_id, code_ctx)

        await self.emit(self._make_event(
            EventType.TESTS_COMPLETED,
            ticket_id,
            branch_name=branch_name,
            **test_results,
        ))

        all_passed = test_results["failed"] == 0
        test_summary = (
            f"✅ {test_results['passed']}/{test_results['total']} passed"
            if all_passed
            else f"❌ {test_results['failed']} failed / {test_results['total']} total"
        )

        # ── CHECKPOINT 3: Implementation done, before raising MR ─────────────
        if not await self._checkpoint(
            checkpoint="BEFORE_MR",
            ticket_id=ticket_id,
            summary=f"Implementation complete. {test_summary}.",
            action="Raise Merge Request for peer review",
            context={
                "branch"       : branch_name,
                "commits"      : len(code_ctx["commits"]),
                "files changed": len(code_ctx["files"]),
                "tests"        : test_summary,
                "coverage"     : test_results.get("coverage", "N/A"),
            },
        ):
            return

        await self._raise_mr(ticket_id, branch_name, title, code_ctx, test_results)

    async def _raise_mr(
        self, ticket_id: str, branch_name: str, title: str,
        code_ctx: Dict, test_results: Dict
    ):
        self.logger.info(f"📬 Raising Merge Request for {branch_name}")
        await asyncio.sleep(1)

        mr_url = f"https://github.com/your-org/repo/pull/99-{ticket_id.lower()}"
        self._active_tickets[ticket_id]["mr_url"] = mr_url

        await self.emit(self._make_event(
            EventType.MR_CREATED,
            ticket_id,
            branch_name=branch_name,
            mr_url=mr_url,
            title=f"fix({ticket_id}): {title}",
            reviewers=["senior-dev", "tech-lead"],
            files=code_ctx["files"],
            commits_list=code_ctx["commits"],
            code_summary=code_ctx["summary"],
            test_summary=f"{test_results['passed']}/{test_results['total']} tests passing",
        ))

        await self._poll_for_approval(ticket_id, branch_name, mr_url, code_ctx)

    async def _poll_for_approval(
        self, ticket_id: str, branch_name: str, mr_url: str, code_ctx: Dict
    ):
        self.logger.info(f"⏳ Waiting for MR approval … ({mr_url})")
        poll_interval = self.config.get("mr_poll_interval_seconds", 5)
        max_wait      = self.config.get("mr_max_wait_seconds", 30)
        elapsed = 0

        while elapsed < max_wait:
            await asyncio.sleep(poll_interval)
            elapsed += poll_interval
            approved = True   # simulate reviewer approval
            if approved:
                self.logger.info("✅ MR approved by reviewers")
                await self.emit(self._make_event(
                    EventType.MR_APPROVED,
                    ticket_id,
                    mr_url=mr_url,
                    approved_by=["senior-dev", "tech-lead"],
                    review_notes="LGTM — good fix, clean implementation.",
                ))

                # ── CHECKPOINT 4: MR approved, before merge ───────────────────
                if not await self._checkpoint(
                    checkpoint="BEFORE_MERGE",
                    ticket_id=ticket_id,
                    summary="MR approved by senior-dev and tech-lead.",
                    action="Merge feature branch → main",
                    context={
                        "branch"     : branch_name,
                        "approved by": "senior-dev, tech-lead",
                        "mr_url"     : mr_url,
                        "files"      : len(code_ctx["files"]),
                    },
                ):
                    return

                await asyncio.sleep(1)
                await self._merge(ticket_id, branch_name, mr_url)
                return

        self.logger.warning(f"⚠️  MR approval timed out for {ticket_id}")
        await self.emit(self._make_event(
            EventType.MR_REJECTED,
            ticket_id,
            mr_url=mr_url,
            reason="Timed out waiting for reviewers",
        ))

    async def _merge(self, ticket_id: str, branch_name: str, mr_url: str):
        self.logger.info(f"🔀 Merging {branch_name} → main")
        await asyncio.sleep(1)

        await self.emit(self._make_event(
            EventType.MR_MERGED,
            ticket_id,
            branch_name=branch_name,
            mr_url=mr_url,
            merged_to="main",
            merged_at=datetime.utcnow().isoformat(),
        ))

        # ── CHECKPOINT 5: Merged, before closing ticket ───────────────────────
        if not await self._checkpoint(
            checkpoint="BEFORE_DONE",
            ticket_id=ticket_id,
            summary=f"Branch `{branch_name}` successfully merged to main.",
            action="Mark ticket as Done 🎉",
            context={"merged_to": "main", "mr_url": mr_url},
        ):
            return

        self.logger.info(f"🎉 CodingAgent finished: ticket {ticket_id} fully merged")
        self._active_tickets.pop(ticket_id, None)

    # ── Code Context Generator ────────────────────────────────────────────────

    @staticmethod
    def _generate_code_context(title: str, ticket_id: str) -> Dict:
        """
        Generate realistic file changes and commit messages based on ticket title.
        Uses keyword matching to produce contextual, believable output.
        """
        kw = title.lower()
        words = re.sub(r"[^a-z0-9 ]", "", kw).split()

        # ── Keyword → file/commit templates ─────────────────────────────────
        templates = [
            # Safari / browser-specific
            (lambda w: any(x in w for x in ["safari", "webkit", "browser", "chrome", "firefox"]), {
                "files": [
                    {"path": "src/utils/browserCompat.ts",           "changes": "+42 -8",  "type": "modified"},
                    {"path": "src/components/FileUpload.tsx",         "changes": "+31 -14", "type": "modified"},
                    {"path": "src/hooks/useFileReader.ts",            "changes": "+28 -0",  "type": "added"},
                    {"path": "__tests__/browserCompat.test.ts",       "changes": "+54 -0",  "type": "added"},
                ],
                "commits": [
                    f"fix({ticket_id}): replace FileReader with URL.createObjectURL for WebKit",
                    f"fix({ticket_id}): add Safari-specific blob handling in file upload",
                    f"test({ticket_id}): add cross-browser upload compatibility tests",
                ],
                "summary": "Replaced deprecated FileReader.readAsDataURL with URL.createObjectURL to fix Safari/WebKit blob handling. Added cross-browser compatibility layer.",
            }),
            # Login / auth
            (lambda w: any(x in w for x in ["login", "auth", "sign", "password", "token", "session"]), {
                "files": [
                    {"path": "src/auth/LoginButton.tsx",              "changes": "+18 -22", "type": "modified"},
                    {"path": "src/auth/useAuthState.ts",              "changes": "+35 -6",  "type": "modified"},
                    {"path": "src/api/authService.ts",                "changes": "+12 -4",  "type": "modified"},
                    {"path": "__tests__/LoginButton.test.tsx",         "changes": "+48 -0",  "type": "added"},
                ],
                "commits": [
                    f"fix({ticket_id}): debounce login button click to prevent double submission",
                    f"fix({ticket_id}): clear stale auth state on component mount",
                    f"test({ticket_id}): add mobile touch event tests for login button",
                ],
                "summary": "Added click debouncing (300ms) to prevent double-submission on slow networks. Fixed stale auth state issue by clearing on mount.",
            }),
            # Upload / file / image
            (lambda w: any(x in w for x in ["upload", "image", "file", "photo", "media", "attachment"]), {
                "files": [
                    {"path": "src/components/ImageUpload.tsx",        "changes": "+55 -19", "type": "modified"},
                    {"path": "src/utils/fileValidation.ts",           "changes": "+23 -0",  "type": "added"},
                    {"path": "src/api/uploadService.ts",              "changes": "+17 -8",  "type": "modified"},
                    {"path": "__tests__/ImageUpload.test.tsx",         "changes": "+72 -3",  "type": "modified"},
                ],
                "commits": [
                    f"fix({ticket_id}): validate file type and size before upload",
                    f"fix({ticket_id}): handle upload progress and error states",
                    f"feat({ticket_id}): add file preview before confirming upload",
                ],
                "summary": "Added client-side file validation (type, size limit). Improved error handling for upload failures. Added preview component before final submission.",
            }),
            # Performance / speed / slow / timeout
            (lambda w: any(x in w for x in ["slow", "performance", "timeout", "load", "speed", "lag"]), {
                "files": [
                    {"path": "src/pages/Dashboard.tsx",               "changes": "+12 -45", "type": "modified"},
                    {"path": "src/hooks/usePaginatedData.ts",          "changes": "+67 -0",  "type": "added"},
                    {"path": "src/api/dataService.ts",                "changes": "+29 -11", "type": "modified"},
                    {"path": "__tests__/Dashboard.perf.test.ts",       "changes": "+41 -0",  "type": "added"},
                ],
                "commits": [
                    f"perf({ticket_id}): implement virtual scrolling for large data sets",
                    f"perf({ticket_id}): paginate API calls, reduce initial payload by 80%",
                    f"perf({ticket_id}): memoize expensive list renders with useMemo",
                ],
                "summary": "Replaced full data fetch with paginated API calls. Implemented virtual scrolling for lists > 100 items. Memoized expensive render operations.",
            }),
            # Mobile / responsive
            (lambda w: any(x in w for x in ["mobile", "responsive", "touch", "ios", "android", "tablet"]), {
                "files": [
                    {"path": "src/components/NavBar.tsx",              "changes": "+23 -9",  "type": "modified"},
                    {"path": "src/styles/responsive.css",              "changes": "+38 -12", "type": "modified"},
                    {"path": "src/hooks/useViewport.ts",               "changes": "+19 -0",  "type": "added"},
                    {"path": "__tests__/responsive.test.tsx",          "changes": "+35 -0",  "type": "added"},
                ],
                "commits": [
                    f"fix({ticket_id}): adjust breakpoints for mobile viewport",
                    f"fix({ticket_id}): replace hover events with touch-compatible handlers",
                    f"test({ticket_id}): add mobile viewport unit tests",
                ],
                "summary": "Updated CSS breakpoints for sub-480px viewports. Replaced mouse hover interactions with pointer events for touch compatibility.",
            }),
        ]

        # Find matching template
        for matcher, tmpl in templates:
            if matcher(words):
                return {"files": tmpl["files"], "commits": tmpl["commits"], "summary": tmpl["summary"]}

        # Generic fallback
        slug = "-".join(words[:3]) if words else "fix"
        return {
            "files": [
                {"path": f"src/features/{slug}/index.ts",         "changes": "+34 -11", "type": "modified"},
                {"path": f"src/features/{slug}/helpers.ts",        "changes": "+21 -0",  "type": "added"},
                {"path": f"src/api/{slug}Service.ts",             "changes": "+15 -7",  "type": "modified"},
                {"path": f"__tests__/{slug}.test.ts",             "changes": "+44 -2",  "type": "modified"},
            ],
            "commits": [
                f"fix({ticket_id}): resolve {' '.join(words[:4])}",
                f"refactor({ticket_id}): clean up related helper functions",
                f"test({ticket_id}): add regression tests for bug fix",
            ],
            "summary": f"Fixed the issue described in {ticket_id}. Refactored related helpers for clarity. Added regression test suite.",
        }

    # ── Unit Test Runner ──────────────────────────────────────────────────────

    async def _run_unit_tests(self, ticket_id: str, code_ctx: Dict) -> Dict:
        """Simulate running unit tests for the changed files."""
        self.logger.info("🧪 Running unit test suite …")
        await asyncio.sleep(2)

        # Build test suites from file names
        suites = []
        total_tests = 0
        for f in code_ctx["files"]:
            if "test" in f["path"].lower() or "spec" in f["path"].lower():
                continue
            name = f["path"].split("/")[-1].replace(".tsx", "").replace(".ts", "")
            n    = random.randint(5, 12)
            fail = 0   # all pass in happy path
            suites.append({"suite": name, "tests": n, "passed": n - fail, "failed": fail})
            total_tests += n
            self.logger.info(f"  ✅  {name}: {n}/{n} passed")

        # Existing suite coverage
        extra = random.randint(8, 15)
        total_tests += extra
        suites.append({"suite": "ExistingRegressionSuite", "tests": extra, "passed": extra, "failed": 0})
        self.logger.info(f"  ✅  ExistingRegressionSuite: {extra}/{extra} passed")

        duration = round(random.uniform(3.1, 7.8), 1)
        coverage = f"{random.randint(82, 94)}%"

        self.logger.info(f"✅ All {total_tests} tests passed in {duration}s  (coverage: {coverage})")

        return {
            "total"   : total_tests,
            "passed"  : total_tests,
            "failed"  : 0,
            "skipped" : 0,
            "duration": f"{duration}s",
            "coverage": coverage,
            "suites"  : suites,
        }

    # ── Checkpoint helper ─────────────────────────────────────────────────────

    async def _checkpoint(
        self,
        checkpoint: str,
        ticket_id: str,
        summary: str,
        action: str,
        context: dict,
    ) -> bool:
        """Request approval if a gate is configured, otherwise continue."""
        if not self.gate:
            return True

        await self.emit(self._make_event(
            EventType.CHECKPOINT_PENDING,
            ticket_id,
            checkpoint=checkpoint,
            action=action,
            summary=summary,
        ))

        approved = await self.gate.request(
            checkpoint=checkpoint,
            ticket_id=ticket_id,
            summary=summary,
            action=action,
            context=context,
        )

        event_type = EventType.CHECKPOINT_APPROVED if approved else EventType.CHECKPOINT_REJECTED
        await self.emit(self._make_event(event_type, ticket_id, checkpoint=checkpoint))

        if not approved:
            self.logger.warning(f"🛑 Workflow stopped at {checkpoint} by developer")
            await self.emit(self._make_event(
                EventType.WORKFLOW_REJECTED,
                ticket_id,
                checkpoint=checkpoint,
            ))
            self._active_tickets.pop(ticket_id, None)

        return approved
