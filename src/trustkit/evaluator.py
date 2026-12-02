"""Deterministic, explainable scoring for AI-agent control assessments."""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from typing import Any

SEVERITY_PENALTY = {"critical": 30, "high": 18, "medium": 10, "low": 5}
UNKNOWN_FACTOR = 0.35
VALID_STATUSES = {"pass", "fail", "unknown"}


class AssessmentError(ValueError):
    """Raised when an assessment cannot be evaluated safely."""


def _validate(data: dict[str, Any]) -> list[dict[str, Any]]:
    if not isinstance(data, dict):
        raise AssessmentError("Assessment must be a JSON object.")
    if not str(data.get("agent", "")).strip():
        raise AssessmentError("The 'agent' field is required.")
    controls = data.get("controls")
    if not isinstance(controls, list) or not controls:
        raise AssessmentError("'controls' must be a non-empty list.")

    seen: set[str] = set()
    normalized: list[dict[str, Any]] = []
    for index, control in enumerate(controls, start=1):
        if not isinstance(control, dict):
            raise AssessmentError(f"Control {index} must be an object.")
        control_id = str(control.get("id", "")).strip()
        if not control_id:
            raise AssessmentError(f"Control {index} is missing an id.")
        if control_id in seen:
            raise AssessmentError(f"Duplicate control id: {control_id}")
        seen.add(control_id)

        status = str(control.get("status", "")).lower()
        severity = str(control.get("severity", "")).lower()
        if status not in VALID_STATUSES:
            raise AssessmentError(f"{control_id}: status must be pass, fail, or unknown.")
        if severity not in SEVERITY_PENALTY:
            raise AssessmentError(f"{control_id}: unsupported severity '{severity}'.")
        normalized.append({
            "id": control_id,
            "category": str(control.get("category", "Uncategorized")).strip(),
            "question": str(control.get("question", control_id)).strip(),
            "status": status,
            "severity": severity,
            "evidence": str(control.get("evidence", "")).strip(),
            "remediation": str(control.get("remediation", "Review and address this control.")).strip(),
        })
    return normalized


def assess(data: dict[str, Any]) -> dict[str, Any]:
    """Evaluate an assessment and return a deterministic, JSON-serializable report."""
    controls = _validate(data)
    penalty = 0.0
    findings: list[dict[str, Any]] = []
    counts = Counter(control["status"] for control in controls)

    for control in controls:
        if control["status"] == "fail":
            penalty += SEVERITY_PENALTY[control["severity"]]
            findings.append(control)
        elif control["status"] == "unknown":
            penalty += SEVERITY_PENALTY[control["severity"]] * UNKNOWN_FACTOR
            findings.append(control)

    score = max(0, round(100 - penalty))
    critical_failure = any(c["status"] == "fail" and c["severity"] == "critical" for c in controls)
    if score >= 85 and not critical_failure:
        rating = "Low"
    elif score >= 65 and not critical_failure:
        rating = "Moderate"
    elif score >= 40:
        rating = "High"
    else:
        rating = "Critical"

    severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    status_order = {"fail": 0, "unknown": 1, "pass": 2}
    findings.sort(key=lambda c: (status_order[c["status"]], severity_order[c["severity"]], c["id"]))

    return {
        "schema_version": "0.1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "agent": data["agent"],
        "organization": data.get("organization", "Not provided"),
        "assessment_date": data.get("assessment_date", "Not provided"),
        "score": score,
        "risk_rating": rating,
        "summary": {
            "total_controls": len(controls),
            "passed": counts["pass"],
            "failed": counts["fail"],
            "unknown": counts["unknown"],
        },
        "findings": findings,
        "disclaimer": "Screening aid only; not a certification, penetration test, or legal determination.",
    }


def render_markdown(report: dict[str, Any]) -> str:
    """Render a report as portable Markdown."""
    s = report["summary"]
    lines = [
        f"# Agent Trust Report: {report['agent']}", "",
        f"- **Organization:** {report['organization']}",
        f"- **Assessment date:** {report['assessment_date']}",
        f"- **Trust score:** {report['score']}/100",
        f"- **Risk rating:** {report['risk_rating']}",
        f"- **Controls:** {s['passed']} passed, {s['failed']} failed, {s['unknown']} unknown",
        "", "## Findings", "",
    ]
    if not report["findings"]:
        lines.append("No failed or unknown controls were reported.")
    for finding in report["findings"]:
        lines.extend([
            f"### {finding['id']} — {finding['question']}", "",
            f"- **Category:** {finding['category']}",
            f"- **Status:** {finding['status'].title()}",
            f"- **Severity:** {finding['severity'].title()}",
            f"- **Evidence:** {finding['evidence'] or 'No evidence supplied'}",
            f"- **Recommended action:** {finding['remediation']}", "",
        ])
    lines.extend(["---", "", f"_{report['disclaimer']}_", ""])
    return "\n".join(lines)

