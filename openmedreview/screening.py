"""Small, testable helpers for independent study screening."""

DECISION_OPTIONS = ["Not screened", "Include", "Exclude", "Maybe"]
VALID_DECISIONS = set(DECISION_OPTIONS)
REVIEWERS = ("reviewer_1", "reviewer_2")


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
    """Count screening statuses for one reviewer."""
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


def summarize_dual_screening(records):
    """Summarize independent reviewer agreement and unresolved records.

    A record is pending until both reviewers have made a decision.
    A completed record is in agreement when both decisions match;
    otherwise it is a disagreement requiring resolution.
    """
    pending = 0
    agreement = 0
    disagreements = 0

    for record in records:
        first = record.get("reviewer_1", {}).get("decision", "Not screened")
        second = record.get("reviewer_2", {}).get("decision", "Not screened")
        if first == "Not screened" or second == "Not screened":
            pending += 1
        elif first == second:
            agreement += 1
        else:
            disagreements += 1

    total = len(records)
    completed = total - pending
    return {
        "total": total,
        "pending": pending,
        "agreement": agreement,
        "disagreements": disagreements,
        "completed": completed,
        "agreement_percent": round((agreement / completed) * 100) if completed else 0,
    }
