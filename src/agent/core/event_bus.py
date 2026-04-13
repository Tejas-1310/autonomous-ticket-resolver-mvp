"""
EventBus - Async in-memory event queue connecting the Orchestrator,
           CodingAgent, and TrelloAgent.

Usage:
    bus = EventBus()
    bus.subscribe(EventType.MR_CREATED, handler_coroutine)
    await bus.publish(Event(type=EventType.MR_CREATED, ...))
"""

import asyncio
import logging
from collections import defaultdict
from typing import Callable, Coroutine, Dict, List

from agent.core.events import Event, EventType


class EventBus:
    """Lightweight async pub/sub event bus with no external dependencies."""

    def __init__(self):
        self._handlers: Dict[EventType, List[Callable]] = defaultdict(list)
        self._queue: asyncio.Queue = asyncio.Queue()
        self._running = False
        self.logger = logging.getLogger(__name__)

    # ── Subscription ─────────────────────────────────────────────────────────

    def subscribe(self, event_type: EventType, handler: Callable[..., Coroutine]):
        """Register an async handler for an event type."""
        self._handlers[event_type].append(handler)
        self.logger.debug(f"Subscribed {handler.__name__} → {event_type.value}")

    # ── Publishing ───────────────────────────────────────────────────────────

    async def publish(self, event: Event):
        """Put an event on the queue for async dispatch."""
        self.logger.info(f"📤 Published: {event}")
        await self._queue.put(event)

    # ── Dispatch loop ────────────────────────────────────────────────────────

    async def start(self):
        """Start consuming events from the queue."""
        self._running = True
        self.logger.info("EventBus started")
        while self._running:
            try:
                event: Event = await asyncio.wait_for(self._queue.get(), timeout=1.0)
                await self._dispatch(event)
                self._queue.task_done()
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                self.logger.error(f"EventBus dispatch error: {e}")

    async def stop(self):
        """Gracefully stop the event bus after draining the queue."""
        self.logger.info("EventBus stopping …")
        await self._queue.join()
        self._running = False

    async def _dispatch(self, event: Event):
        """Fan-out an event to all registered handlers."""
        handlers = self._handlers.get(event.type, [])
        if not handlers:
            self.logger.debug(f"No handlers for {event.type.value}")
            return
        results = await asyncio.gather(
            *[h(event) for h in handlers], return_exceptions=True
        )
        for h, result in zip(handlers, results):
            if isinstance(result, Exception):
                self.logger.error(f"Handler {h.__name__} raised: {result}")
