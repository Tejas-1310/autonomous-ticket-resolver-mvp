#!/usr/bin/env python3
"""
sample_multi_agent_test.py
─────────────────────────────────────────────────────────────────────────────
Dynamic multi-agent integration test.

Pass any Trello card URL and the script will:
  1. Parse the ticket ID from the URL
  2. Fetch the real title + description from Trello API
  3. Run both agents end-to-end against that ticket

Usage:
  python sample_multi_agent_test.py --url https://trello.com/c/kCr5bumC/6-...
  python sample_multi_agent_test.py --ticket kCr5bumC
  python sample_multi_agent_test.py          ← prompts interactively
─────────────────────────────────────────────────────────────────────────────
"""

import argparse
import asyncio
import logging
import re
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple

# ── path bootstrap ────────────────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent.core.approval_gate import ApprovalGate
from agent.core.config_manager import ConfigManager
from agent.core.event_bus import EventBus
from agent.core.events import Event, EventType
from agent.core.platform_manager import PlatformManager
from agent.agents.coding_agent import CodingAgent
from agent.agents.trello_agent import TrelloAgent

# ── logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(name)-15s │ %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("SampleTest")

DIVIDER = "─" * 65


# ═══════════════════════════════════════════════════════════════════════════════
# URL / ticket parsing helpers
# ═══════════════════════════════════════════════════════════════════════════════

def parse_ticket_id_from_url(url: str) -> Optional[str]:
    """
    Extract the ticket ID from a Trello URL.
    Supports:
      https://trello.com/c/kCr5bumC
      https://trello.com/c/kCr5bumC/6-some-title
    """
    match = re.search(r"trello\.com/c/([A-Za-z0-9]+)", url)
    return match.group(1) if match else None


async def fetch_card_details(pm: PlatformManager, ticket_id: str) -> Tuple[str, str]:
    """
    Fetch real card name + description from Trello.
    Returns (title, description).
    """
    card = await pm.get_ticket(ticket_id)
    if not card:
        return ticket_id, ""
    title = card.get("name", ticket_id)
    description = card.get("desc", "") or ""
    return title, description


def resolve_ticket(args) -> str:
    """
    Determine the ticket ID from CLI args or interactive prompt.
    Priority: --url → --ticket → interactive prompt
    """
    if args.url:
        ticket_id = parse_ticket_id_from_url(args.url)
        if not ticket_id:
            print(f"❌  Could not parse ticket ID from URL: {args.url}")
            print("    Expected format: https://trello.com/c/<TICKET_ID>/...")
            sys.exit(1)
        return ticket_id

    if args.ticket:
        return args.ticket

    # Interactive fallback
    print("\n" + DIVIDER)
    print("  No ticket specified. Enter a Trello URL or ticket ID:")
    print(DIVIDER)
    user_input = input("  > ").strip()
    if not user_input:
        print("❌  No input provided. Exiting.")
        sys.exit(1)

    # Could be a URL or a bare ID
    if "trello.com" in user_input:
        ticket_id = parse_ticket_id_from_url(user_input)
        if not ticket_id:
            print(f"❌  Could not parse ticket ID from: {user_input}")
            sys.exit(1)
        return ticket_id

    return user_input


# ═══════════════════════════════════════════════════════════════════════════════
# Shared utilities
# ═══════════════════════════════════════════════════════════════════════════════

def banner(text: str):
    print(f"\n{DIVIDER}\n  {text}\n{DIVIDER}")


async def wait_for_event(bus: EventBus, event_type: EventType, timeout: int = 120):
    """Block until a specific event fires on the bus, or raise TimeoutError."""
    future: asyncio.Future = asyncio.get_event_loop().create_future()

    async def _capture(event: Event):
        if not future.done():
            future.set_result(event)

    bus.subscribe(event_type, _capture)
    return await asyncio.wait_for(future, timeout=timeout)


# ═══════════════════════════════════════════════════════════════════════════════
# Main test runner
# ═══════════════════════════════════════════════════════════════════════════════

async def run_sample(ticket_id: str, approvals: bool = False):
    mode = "🔐 APPROVAL MODE (human-in-the-loop)" if approvals else "⚡ AUTO MODE (no checkpoints)"
    banner(f"🤖  MULTI-AGENT SYSTEM — {mode}")
    print("""
  ┌─────────────────┐   events   ┌──────────────────────┐
  │  CodingAgent    │ ─────────► │  TrelloAgent         │
  │                 │            │                      │
  │  • Feature      │            │  • Fetches live      │
  │    branch       │            │    card details      │
  │  • Implement    │            │  • Adds comments     │
  │  • Raise MR     │            │  • Moves ticket:     │
  │  • Wait merge   │            │    To-do→Doing→Done  │
  └─────────────────┘            └──────────────────────┘
    """)

    # ── STEP 1: Config + Trello connection ────────────────────────────────────
    banner("STEP 1 — Config & Trello connection")
    config = ConfigManager().load_config()
    pm = PlatformManager(config)

    if not await pm.test_connection():
        print("❌  Trello connection failed. Check .env credentials.")
        return False
    print("✅  Trello connected")

    # ── STEP 2: Fetch live card details from Trello ───────────────────────────
    banner(f"STEP 2 — Fetching card details for: {ticket_id}")
    title, description = await fetch_card_details(pm, ticket_id)

    print(f"  🎫  Ticket ID   : {ticket_id}")
    print(f"  📝  Title       : {title}")
    if description:
        preview = description[:120].replace("\n", " ")
        print(f"  📄  Description : {preview}{'…' if len(description) > 120 else ''}")
    print()

    # Move to Doing + add start comment
    await pm.transition_ticket(ticket_id, "Doing")
    await pm.add_comment(
        ticket_id,
        f"🤖 **Multi-Agent System — Test Started**\n\n"
        f"**Ticket:** {title}\n"
        f"**Agents:** CodingAgent + TrelloAgent\n"
        f"**Started:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}\n\n"
        f"_Automated workflow: Branch → Implement → MR → Review → Merge → Done_"
    )
    print(f"✅  Ticket moved to 'Doing' and start comment added")

    # ── STEP 3: Boot EventBus + agents ───────────────────────────────────────
    banner("STEP 3 — Starting EventBus, CodingAgent, TrelloAgent")
    bus = EventBus()

    gate = ApprovalGate(pm, enabled=approvals) if approvals else None
    if approvals:
        print("  🔐 Approval mode ON — pauses at 5 checkpoints in this terminal")
        print("     START_WORK → BEFORE_IMPLEMENTATION → BEFORE_MR → BEFORE_MERGE → BEFORE_DONE")
        print("     When prompted, type  APPROVE  or  REJECT: <reason>  and press Enter\n")
    else:
        print("  ⚡ Auto mode — no checkpoints, run with --approvals to enable\n")

    coding_agent = CodingAgent(bus, {
        "mr_poll_interval_seconds": 3,
        "mr_max_wait_seconds": 20,
    }, approval_gate=gate)
    trello_agent = TrelloAgent(bus, pm, config)

    # Track every event for the final summary
    fired_events = []
    for et in EventType:
        async def _track(event: Event, _et=et):
            fired_events.append((_et, datetime.utcnow()))
            print(f"  📡  [{_et.value}]  ticket={event.ticket_id}")
        bus.subscribe(et, _track)

    await coding_agent.start()
    await trello_agent.start()
    print("✅  Both agents running\n")

    # ── STEP 4: Kick off ticket via TICKET_STARTED ────────────────────────────
    banner(f"STEP 4 — Publishing TICKET_STARTED → '{title}'")
    bus_task = asyncio.create_task(bus.start())

    await bus.publish(Event(
        type=EventType.TICKET_STARTED,
        ticket_id=ticket_id,
        source="SampleTest",
        payload={"title": title, "description": description},
    ))

    # ── STEP 5: Wait for completion or rejection ─────────────────────────────
    timeout = 600 if approvals else 120   # more time when waiting for human input
    banner("STEP 5 — Agents working … (check Trello in real time)")
    if approvals:
        print("  ⌨️  You will be prompted in this terminal at each checkpoint.\n")
    done_future   = asyncio.ensure_future(wait_for_event(bus, EventType.WORKFLOW_COMPLETE, timeout))
    reject_future = asyncio.ensure_future(wait_for_event(bus, EventType.WORKFLOW_REJECTED, timeout))
    done_task, pending = await asyncio.wait(
        [done_future, reject_future], return_when=asyncio.FIRST_COMPLETED
    )
    for t in pending:
        t.cancel()
    result_event = list(done_task)[0].result() if not list(done_task)[0].exception() else None
    if result_event and result_event.type == EventType.WORKFLOW_COMPLETE:
        print(f"\n✅  WORKFLOW_COMPLETE — ticket {result_event.ticket_id} is Done 🎉")
    elif result_event and result_event.type == EventType.WORKFLOW_REJECTED:
        cp = result_event.payload.get('checkpoint', 'unknown')
        print(f"\n🛑  WORKFLOW_REJECTED at checkpoint [{cp}] — ticket remains open")
    else:
        print("\n⚠️   Timed out — check Trello for partial updates")

    # ── Shutdown ──────────────────────────────────────────────────────────────
    bus_task.cancel()
    await coding_agent.stop()
    await trello_agent.stop()

    # ── STEP 6: Summary ───────────────────────────────────────────────────────
    banner("TEST SUMMARY")
    print(f"\n  Ticket      : {ticket_id}")
    print(f"  Title       : {title}")
    print(f"  Events fired: {len(fired_events)}\n")
    for et, ts in fired_events:
        print(f"    {ts.strftime('%H:%M:%S')}  →  {et.value}")
    print(f"\n  🔗  https://trello.com/c/{ticket_id}")
    print(f"\n{DIVIDER}\n")

    return True


# ═══════════════════════════════════════════════════════════════════════════════
# CLI entry point
# ═══════════════════════════════════════════════════════════════════════════════

def parse_args():
    parser = argparse.ArgumentParser(
        description="Dynamic Multi-Agent Integration Test",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python sample_multi_agent_test.py --url https://trello.com/c/kCr5bumC/6-title
  python sample_multi_agent_test.py --ticket kCr5bumC
  python sample_multi_agent_test.py            (interactive prompt)
        """
    )
    parser.add_argument(
        "--url", type=str,
        help="Full Trello card URL (e.g. https://trello.com/c/ABC123/title)"
    )
    parser.add_argument(
        "--ticket", type=str,
        help="Trello card ID directly (e.g. kCr5bumC)"
    )
    parser.add_argument(
        "--approvals", action="store_true", default=False,
        help="Enable human-in-the-loop checkpoints (pauses at each stage for APPROVE/REJECT)"
    )
    return parser.parse_args()


if __name__ == "__main__":
    print("\n" + "=" * 65)
    print("  JIRA / TRELLO MULTI-AGENT SYSTEM — DYNAMIC TEST")
    print("=" * 65)

    args = parse_args()
    ticket_id = resolve_ticket(args)

    result = asyncio.run(run_sample(ticket_id, approvals=args.approvals))
    sys.exit(0 if result else 1)
