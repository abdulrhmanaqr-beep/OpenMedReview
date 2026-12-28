"""Small, testable helpers for study screening and progress counts."""

DECISION_OPTIONS = ["Not screened", "Include", "Exclude", "Maybe"]
VALID_DECISIONS = set(DECISION_OPTIONS)


def validate_screening(decision: str, exclusion_reason: str = "") -> None:
    """Raise ValueError when a screening decision is invalid or incomplete."""
    if decision not in VALID_DECISIONS:
        raise ValueError("Choose Not screened, Include, Exclude, or Maybe.")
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


def summarize_decisions(records):
    """Count screening statuses for a PRISMA-style title/abstract overview."""
    counts = {decision: 0 for decision in DECISION_OPTIONS}
    for record in records:
        decision = record.get("decision", "Not screened")
        if decision not in counts:
            raise ValueError(f"Unknown screening decision: {decision}")
        counts[decision] += 1

    total = sum(counts.values())
    screened = total - counts["Not screened"]
    return {
        "total": total,
        "screened": screened,
        "not_screened": counts["Not screened"],
        "included": counts["Include"],
        "excluded": counts["Exclude"],
        "maybe": counts["Maybe"],
        "progress_percent": round((screened / total) * 100) if total else 0,
    }
