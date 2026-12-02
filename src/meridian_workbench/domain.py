"""The Workbench vocabulary. Facts, evidence and suggestions are different types."""

from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum


class OrderStatus(StrEnum):
    PROCESSING = "PROCESSING"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"

class AttentionReason(StrEnum):
    CLOSED = "CLOSED"
    OVERDUE_NOT_CLOSED = "OVERDUE_NOT_CLOSED"
    ON_TIME = "ON_TIME"

class IssueFamily(StrEnum):
    ADDRESS_CONFIRMATION = "ADDRESS_CONFIRMATION"
    FAILED_DELIVERY_ATTEMPT = "FAILED_DELIVERY_ATTEMPT"
    STOCK_SHORTAGE = "STOCK_SHORTAGE"
    CARRIER_DELAY = "CARRIER_DELAY"
    DAMAGED_IN_TRANSIT = "DAMAGED_IN_TRANSIT"


# ---- Facts and evidence: read from files, never changed ----


@dataclass(frozen=True)
class SupportCase:
    """One row of cases.csv. One case, one order, one promise."""

    case_id: str
    order_id: str
    order_status: OrderStatus
    promised_date: date


@dataclass(frozen=True)
class SourceEvidence:
    """One free-text note, exactly as written, linked to one case."""
    note_id: str
    case_id: str
    text: str

# ---- Loading results ----

@dataclass(frozen=True)
class RejectedRecord:
    source: str
    row_number: int
    raw: str
    reason: str


@dataclass
class CaseBatch:
    """What loading a case file gives back: the good rows and the rejected ones."""
    cases: list[SupportCase] = field(default_factory=list)
    rejected: list[RejectedRecord] = field(default_factory=list)

# ---- Decisions made by Python rules ----

@dataclass(frozen=True)
class AttentionDecision:
    case_id: str
    needs_attention: bool
    reason: AttentionReason
    days_overdue: int