"""Batch-level checks: required files, duplicate policy, the quality gate and the books."""

from pathlib import Path

from meridian_workbench.domain import Ledger, RejectCategory, SupportCase
from meridian_workbench.errors import (
    MissingSource,
    QualityGateFailed,
    ReconciliationError,
    RuleFailure,
)

REQUIRED_SOURCES = ("cases.csv", "notes.json", "shipments.csv", "inventory.csv")
DUPLICATE_POLICIES = ("first_wins", "reject_batch")


def require_sources(data_dir: Path) -> None:
    """Verify all required input files exist before the batch starts reading them.

    Raises MissingSource with the names of all required files that are absent.
    """
    missing = [name for name in REQUIRED_SOURCES if not (data_dir / name).is_file()]
    if missing:
        raise MissingSource(f"required source(s) missing from {data_dir}: {', '.join(missing)}")


def apply_duplicate_policy(
    rows: list[tuple[int, SupportCase]], ledger: Ledger, policy: str
) -> list[tuple[int, SupportCase]]:
    """Keep one row per case ID according to the selected duplicate policy.

    ``first_wins`` retains the earliest row and records later duplicates in the
    ledger. ``reject_batch`` raises RuleFailure as soon as a duplicate is found.
    The ledger's accepted count is updated to match the returned rows.
    """
    if policy not in DUPLICATE_POLICIES:
        raise ValueError(f"unknown duplicate policy {policy!r}; use one of {DUPLICATE_POLICIES}")
    first_row: dict[str, int] = {}
    kept: list[tuple[int, SupportCase]] = []
    for row_number, case in rows:
        if case.case_id in first_row:
            if policy == "reject_batch":
                raise RuleFailure(
                    f"case_id {case.case_id} appears on rows {first_row[case.case_id]} "
                    f"and {row_number}; duplicate_policy is reject_batch"
                )
            ledger.reject(
                row_number,
                RejectCategory.DUPLICATE,
                f"{case.case_id},{case.order_id}",
                f"case_id {case.case_id} already appears on row {first_row[case.case_id]}; "
                "first_wins keeps that row",
            )
            continue
        first_row[case.case_id] = row_number
        kept.append((row_number, case))
    ledger.accepted = len(kept)
    return kept


def check_quality(ledger: Ledger, max_share: float) -> None:
    """Enforce the source's quarantine-rate limit and reject empty input.

    Raises QualityGateFailed for an empty source or when the quarantined share
    is greater than ``max_share``. A share exactly at the limit is allowed.
    """
    if ledger.input_rows == 0:
        raise QualityGateFailed(
            f"{ledger.source} has no data rows; an empty file is a problem, not a quiet success"
        )
    quarantined = len(ledger.rejected)
    share = quarantined / ledger.input_rows
    if share > max_share:
        raise QualityGateFailed(
            f"{ledger.source}: {quarantined} of {ledger.input_rows} rows ({share:.0%}) were "
            f"quarantined; the limit is {max_share:.0%}"
        )


def reconcile(ledger: Ledger) -> None:
    """Verify every input row was either accepted or quarantined.

    Raises ReconciliationError when the ledger's accepted and rejected counts
    do not add up to its input row count.
    """
    quarantined = len(ledger.rejected)
    if ledger.accepted + quarantined != ledger.input_rows:
        difference = ledger.input_rows - ledger.accepted - quarantined
        raise ReconciliationError(
            f"{ledger.source}: {ledger.input_rows} rows in, {ledger.accepted} accepted and "
            f"{quarantined} quarantined; difference of {difference} (not zero)"
        )
