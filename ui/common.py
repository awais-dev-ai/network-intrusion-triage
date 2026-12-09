"""Shared types and scoring helpers for the UI layer."""

from typing import NamedTuple

PRIORITY_CLASS: dict[str, str] = {
    "HIGH": "high",
    "MEDIUM": "medium",
    "LOW": "low",
}

PRIORITY_LABEL: dict[str, str] = {
    "HIGH": "🔴 HIGH",
    "MEDIUM": "🟠 MEDIUM",
    "LOW": "🟢 LOW",
}


class TriageThresholds(NamedTuple):
    """Active alert and high-priority probability cutoffs."""

    alert: float
    high: float


def triage_priority(prob: float, high_cutoff: float, alert_cutoff: float) -> str:
    """Map a suspicious probability to a HIGH/MEDIUM/LOW triage tier."""
    if prob >= high_cutoff:
        return "HIGH"
    if prob >= alert_cutoff:
        return "MEDIUM"
    return "LOW"
