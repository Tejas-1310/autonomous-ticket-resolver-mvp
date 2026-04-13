"""
BaseAgent - Abstract base class every agent must extend.

All agents share:
  - A reference to the EventBus for publishing events
  - A `name` for logging/identification
  - start() / stop() lifecycle hooks
"""

import logging
from abc import ABC, abstractmethod
from typing import Dict

from agent.core.event_bus import EventBus
from agent.core.events import Event, EventType


class BaseAgent(ABC):
    """Abstract base for CodingAgent and TrelloAgent."""

    def __init__(self, name: str, event_bus: EventBus, config: Dict):
        self.name = name
        self.event_bus = event_bus
        self.config = config
        self.logger = logging.getLogger(name)
        self._running = False

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    @abstractmethod
    async def start(self):
        """Register subscriptions and begin any background loops."""

    @abstractmethod
    async def stop(self):
        """Clean up resources."""

    # ── Helpers ──────────────────────────────────────────────────────────────

    async def emit(self, event: Event):
        """Convenience wrapper so agents don't call bus directly."""
        await self.event_bus.publish(event)

    def _make_event(self, event_type: EventType, ticket_id: str, **payload) -> Event:
        return Event(
            type=event_type,
            ticket_id=ticket_id,
            source=self.name,
            payload=payload,
        )
