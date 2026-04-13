"""
Events - All event type definitions for the multi-agent system.

Event flow:
  CLI / Trello "Doing" → TICKET_STARTED
  CodingAgent          → BRANCH_CREATED, IMPLEMENTATION_STARTED,
                         IMPLEMENTATION_DONE, MR_CREATED, MR_MERGED
  TrelloAgent          → TICKET_MOVED_TO_DOING
  Orchestrator         → routes all events between agents
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any


class EventType(Enum):
    # ── Trigger events ──────────────────────────────────────────────────────
    TICKET_STARTED          = "ticket_started"          # orchestrator → both
    TICKET_MOVED_TO_DOING   = "ticket_moved_to_doing"   # trello_agent → orch

    # ── Coding agent events ──────────────────────────────────────────────────
    BRANCH_CREATED          = "branch_created"
    IMPLEMENTATION_STARTED  = "implementation_started"
    IMPLEMENTATION_DONE     = "implementation_done"
    MR_CREATED              = "mr_created"
    MR_APPROVED             = "mr_approved"
    MR_MERGED               = "mr_merged"
    MR_REJECTED             = "mr_rejected"

    # ── Test events ──────────────────────────────────────────────────────────
    TESTS_COMPLETED         = "tests_completed"   # after implementation, before MR

    # ── Trello agent events ──────────────────────────────────────────────────
    TICKET_COMMENTED        = "ticket_commented"
    TICKET_STATUS_UPDATED   = "ticket_status_updated"
    TICKET_DONE             = "ticket_done"

    # ── Checkpoint / approval events ─────────────────────────────────────────
    CHECKPOINT_PENDING      = "checkpoint_pending"    # agent paused, needs approval
    CHECKPOINT_APPROVED     = "checkpoint_approved"   # developer approved
    CHECKPOINT_REJECTED     = "checkpoint_rejected"   # developer rejected → stop

    # ── System events ────────────────────────────────────────────────────────
    AGENT_ERROR             = "agent_error"
    WORKFLOW_COMPLETE       = "workflow_complete"
    WORKFLOW_REJECTED       = "workflow_rejected"     # stopped by developer


@dataclass
class Event:
    """Base event passed between agents via the EventBus."""
    type: EventType
    ticket_id: str
    source: str                              # which agent emitted this
    timestamp: datetime = field(default_factory=datetime.utcnow)
    payload: Dict[str, Any] = field(default_factory=dict)
    correlation_id: Optional[str] = None    # ties related events together

    def __repr__(self) -> str:
        return (
            f"Event(type={self.type.value}, ticket={self.ticket_id}, "
            f"source={self.source}, ts={self.timestamp.strftime('%H:%M:%S')})"
        )
