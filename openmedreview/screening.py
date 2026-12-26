"""Small, testable helpers for study screening."""

VALID_DECISIONS = {"Include", "Exclude", "Maybe"}


def validate_screening(decision: str, exclusion_reason: str = "") -> None:
    """Raise ValueError when a screening decision is incomplete."""
    if decision not in VALID_DECISIONS:
        raise ValueError("Choose Include, Exclude, or Maybe.")
    if decision == "Exclude" and not exclusion_reason.strip():
        raise ValueError("An exclusion reason is required when a study is excluded.")


def prepare_export(records):
    """Return records after validating each screening decision."""
    cleaned = []
    for record in records:
        decision = record.get("decision", "")
        reason = record.get("exclusion_reason", "")
        validate_screening(decision, reason)
        cleaned.append(dict(record))
    return cleaned
