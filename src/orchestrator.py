#!/usr/bin/env python3
"""
Orchestrator - Single entry point for the multi-agent system.

Architecture:
    ┌─────────────────────────────────────────────────────────┐
    │                      ORCHESTRATOR                       │
    │                                                         │
    │   ┌──────────────┐   EventBus   ┌──────────────────┐   │
    │   │  CodingAgent │◄────────────►│   TrelloAgent    │   │
    │   │              │              │                   │   │
    │   │ Branch       │              │ Poll board        │   │
    │   │ Implement    │              │ Add comments      │   │
    │   │ Raise MR     │              │ Move ticket       │   │
    │   │ Wait merge   │              │ Close ticket      │   │
    │   └──────────────┘              └──────────────────┘   │
    └─────────────────────────────────────────────────────────┘

Usage:
    # Start both agents and watch Trello for any card moved to 'Doing'
    python src/orchestrator.py --daemon

    # Explicitly kick off a ticket (also triggers if card is moved manually)
    python src/orchestrator.py --start-work --ticket <ticket_id>

    # Show system status
    python src/orchestrator.py --status
"""

import asyncio
import argparse
import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

# ── Path bootstrap ───────────────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent))

from agent.core.config_manager import ConfigManager
from agent.core.event_bus import EventBus
from agent.core.events import Event, EventType
from agent.core.platform_manager import PlatformManager
from agent.agents.coding_agent import CodingAgent
from agent.agents.trello_agent import TrelloAgent


def _setup_logging(level: str = "INFO"):
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s │ %(name)-15s │ %(levelname)-8s │ %(message)s",
        datefmt="%H:%M:%S",
    )


class Orchestrator:
    """
    Wires together the EventBus, CodingAgent, and TrelloAgent.

    Trigger sources
    ───────────────
    1. CLI  → `--start-work --ticket <id>` publishes TICKET_STARTED directly.
    2. Auto → TrelloAgent polls Trello every 10 s; when a card enters 'Doing'
              it emits TICKET_MOVED_TO_DOING which the Orchestrator forwards
              to CodingAgent as TICKET_STARTED.
    """

    def __init__(self, config: dict):
        self.config = config
        self.bus = EventBus()
        self.pm = PlatformManager(config)

        coding_cfg = config.get("coding_agent", {
            "mr_poll_interval_seconds": 5,
            "mr_max_wait_seconds": 30,
        })

        self.coding_agent = CodingAgent(self.bus, coding_cfg)
        self.trello_agent = TrelloAgent(self.bus, self.pm, config)

        self._start_time: Optional[datetime] = None

    async def start(self, ticket_id: Optional[str] = None, ticket_title: str = ""):
        """Start all agents and optionally kick off a specific ticket."""
        self._start_time = datetime.utcnow()

        print("\n" + "=" * 65)
        print("  🤖  MULTI-AGENT ORCHESTRATOR  v1.0")
        print("=" * 65)
        print(f"  CodingAgent  ✅  handles: branch → implement → MR → merge")
        print(f"  TrelloAgent  ✅  handles: poll Trello + update tickets")
        print(f"  EventBus     ✅  connects both agents (async queues)")
        print("=" * 65 + "\n")

        # Wire the 'bridge' subscription: Trello detect → Coding starts
        self.bus.subscribe(
            EventType.TICKET_MOVED_TO_DOING, self._on_ticket_moved_to_doing
        )
        self.bus.subscribe(
            EventType.WORKFLOW_COMPLETE, self._on_workflow_complete
        )

        # Start both agents
        await self.coding_agent.start()
        await self.trello_agent.start()

        # Start bus in background
        bus_task = asyncio.create_task(self.bus.start())

        # If a ticket was explicitly specified via CLI, kick it off now
        if ticket_id:
            await self._kick_off_ticket(ticket_id, ticket_title or ticket_id)

        # Wait indefinitely (daemon mode) or until the bus stops
        try:
            await bus_task
        except asyncio.CancelledError:
            pass

    async def stop(self):
        await self.coding_agent.stop()
        await self.trello_agent.stop()
        await self.bus.stop()

    # ── Bridge Handlers ───────────────────────────────────────────────────────

    async def _on_ticket_moved_to_doing(self, event: Event):
        """Bridge: TrelloAgent detected a card in 'Doing' → tell CodingAgent."""
        title = event.payload.get("title", event.ticket_id)
        logging.getLogger("Orchestrator").info(
            f"🔀 Bridging TICKET_MOVED_TO_DOING → TICKET_STARTED ({event.ticket_id})"
        )
        await self._kick_off_ticket(event.ticket_id, title)

    async def _on_workflow_complete(self, event: Event):
        logging.getLogger("Orchestrator").info(
            f"🏁 Workflow complete for ticket {event.ticket_id}"
        )

    async def _kick_off_ticket(self, ticket_id: str, title: str):
        """Publish TICKET_STARTED to trigger the CodingAgent."""
        event = Event(
            type=EventType.TICKET_STARTED,
            ticket_id=ticket_id,
            source="Orchestrator",
            payload={"title": title},
        )
        await self.bus.publish(event)

    # ── Status ────────────────────────────────────────────────────────────────

    def print_status(self):
        uptime = (
            str(datetime.utcnow() - self._start_time)
            if self._start_time else "not started"
        )
        print("\n" + "=" * 50)
        print("  ORCHESTRATOR STATUS")
        print("=" * 50)
        print(f"  Uptime:         {uptime}")
        print(f"  CodingAgent:    {'running' if self.coding_agent._running else 'stopped'}")
        print(f"  TrelloAgent:    {'running' if self.trello_agent._running else 'stopped'}")
        print(f"  Active tickets: {len(self.coding_agent._active_tickets)}")
        print("=" * 50 + "\n")


# ── CLI entry point ───────────────────────────────────────────────────────────

def parse_args():
    parser = argparse.ArgumentParser(
        description="Multi-Agent Orchestrator – JIRA/Trello Automation"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--daemon", action="store_true",
        help="Run continuously, auto-detect tickets moved to 'Doing'",
    )
    mode.add_argument(
        "--start-work", action="store_true",
        help="Explicitly start work on a ticket",
    )
    mode.add_argument(
        "--status", action="store_true",
        help="Print current status and exit",
    )
    parser.add_argument("--ticket", type=str, help="Ticket ID to start work on")
    parser.add_argument("--title",  type=str, default="", help="Ticket title (optional)")
    parser.add_argument("--log-level", type=str, default="INFO",
                        choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    return parser.parse_args()


async def main():
    args = parse_args()
    _setup_logging(args.log_level)

    config_manager = ConfigManager()
    config = config_manager.load_config()

    orchestrator = Orchestrator(config)

    if args.status:
        orchestrator.print_status()
        return

    if args.start_work:
        if not args.ticket:
            print("❌  --start-work requires --ticket <ticket_id>")
            sys.exit(1)
        print(f"🎯  Starting work on ticket: {args.ticket}")
        await orchestrator.start(ticket_id=args.ticket, ticket_title=args.title)

    elif args.daemon:
        print("👀  Daemon mode: watching Trello board for cards moved to 'Doing' …")
        print("     Press Ctrl+C to stop.\n")
        try:
            await orchestrator.start()
        except KeyboardInterrupt:
            print("\n⛔  Shutting down …")
            await orchestrator.stop()

    else:
        print("ℹ️   No mode specified. Use --daemon or --start-work --ticket <id>")
        print("     Run with --help for usage.")


if __name__ == "__main__":
    asyncio.run(main())
