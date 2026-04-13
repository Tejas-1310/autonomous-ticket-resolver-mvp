"""
ApprovalGate - Human-in-the-loop checkpoint system.

How it works:
  1. Prints a clear terminal banner showing exactly what the agent is about to do
  2. Waits for the developer to type APPROVE or REJECT: <reason> in the terminal
  3. Logs the decision as a comment on the Trello card for audit trail
  4. Returns True (proceed) or False (stop workflow)

Run the script directly in your terminal — when the prompt appears, type:
  APPROVE               → proceed to the next stage
  REJECT: not ready     → stop the workflow with a reason
"""

import asyncio
import logging
from datetime import datetime
from typing import Any, Dict, Optional

from agent.core.platform_manager import PlatformManager


DIVIDER = "═" * 65
THIN    = "─" * 65


class ApprovalGate:
    """Human-in-the-loop gate — terminal prompt + Trello audit log."""

    def __init__(self, platform_manager: PlatformManager, enabled: bool = True):
        self.pm      = platform_manager
        self.enabled = enabled
        self.logger  = logging.getLogger("ApprovalGate")

    # ── Public API ────────────────────────────────────────────────────────────

    async def request(
        self,
        checkpoint: str,
        ticket_id: str,
        summary: str,
        action: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Print a terminal checkpoint and wait for APPROVE / REJECT.
        Returns True (approved) or False (rejected).
        """
        if not self.enabled:
            return True

        context = context or {}

        # 1. Print banner
        self._print_banner(checkpoint, summary, action, context)

        # 2. Wait for terminal input (non-blocking via thread executor)
        approved, reason = await self._prompt()

        # 3. Confirm decision in terminal
        icon = "✅  APPROVED" if approved else "🛑  REJECTED"
        print(f"\n  {icon}" + (f" — {reason}" if reason else "") + "\n")

        # 4. Log decision to Trello card (audit trail)
        await self._log_to_trello(ticket_id, checkpoint, action, approved, reason)

        return approved

    # ── Terminal Prompt ───────────────────────────────────────────────────────

    async def _prompt(self):
        """Read from terminal without blocking the async event loop."""
        loop = asyncio.get_event_loop()
        while True:
            raw = await loop.run_in_executor(None, self._read_line)
            raw = raw.strip()
            upper = raw.upper()

            if upper in ("APPROVE", "Y", "YES", "A"):
                return True, ""

            if upper.startswith("REJECT"):
                reason = raw[6:].strip(": ").strip() or "Rejected by developer"
                return False, reason

            # Unrecognised — re-prompt
            print("  ⚠️  Type  APPROVE  or  REJECT: <reason>  and press Enter")
            print("  > ", end="", flush=True)

    @staticmethod
    def _read_line() -> str:
        return input()

    # ── Terminal Banner ───────────────────────────────────────────────────────

    @staticmethod
    def _print_banner(checkpoint: str, summary: str, action: str, context: Dict):
        print(f"\n{DIVIDER}")
        print(f"  ⏸️  DEVELOPER CHECKPOINT  [{checkpoint}]")
        print(THIN)
        print(f"  📋  {summary}")
        print()
        print(f"  ▶️   About to: {action}")
        if context:
            print()
            for k, v in context.items():
                print(f"      {k:<20}: {v}")
        print(THIN)
        print("  APPROVE            → proceed")
        print("  REJECT: <reason>   → stop workflow")
        print(DIVIDER)
        print("  > ", end="", flush=True)

    # ── Trello Audit Log ──────────────────────────────────────────────────────

    async def _log_to_trello(
        self, ticket_id: str, checkpoint: str, action: str, approved: bool, reason: str
    ):
        icon   = "✅" if approved else "🛑"
        status = "APPROVED" if approved else "REJECTED"
        comment = (
            f"{icon} **Developer Checkpoint {status}**\n\n"
            f"**Stage:** {checkpoint}\n"
            f"**Action:** {action}\n"
            f"**Decision:** {status}"
            + (f"\n**Reason:** {reason}" if reason else "")
            + f"\n**Time:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"
        )
        try:
            await self.pm.add_comment(ticket_id, comment)
        except Exception as e:
            self.logger.debug(f"Trello audit log failed (non-critical): {e}")
