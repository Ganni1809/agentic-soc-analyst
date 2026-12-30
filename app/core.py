from collections import defaultdict


def auth_agent(events):
    groups = defaultdict(list)
    for e in events:
        if e["kind"] == "login_failed":
            groups[(e["actor"], e["source"])].append(e["id"])
    return [
        {
            "finding": "Repeated login failures",
            "technique": "T1110 (hypothesis)",
            "evidence": ids,
            "actor": actor,
            "source": source,
        }
        for (actor, source), ids in groups.items()
        if len(ids) >= 3
    ]


def network_agent(events):
    return [
        {
            "finding": "Unusual outbound activity flagged by upstream detector",
            "technique": None,
            "evidence": [e["id"]],
            "actor": e["actor"],
            "source": e["source"],
        }
        for e in events
        if e["kind"] == "outbound_anomaly"
    ]


def triage(events, approved=False):
    if len({e["id"] for e in events}) != len(events):
        raise ValueError("Duplicate event IDs")
    findings = auth_agent(events) + network_agent(events)
    correlated = any(
        a["actor"] == b["actor"] and a["source"] == b["source"]
        for a in findings
        for b in findings
        if a["finding"] != b["finding"]
    )
    severity = "high" if correlated else "medium" if findings else "informational"
    return {
        "severity": severity,
        "findings": findings,
        "trace": [
            "normalize",
            "auth_agent",
            "network_agent",
            "correlate",
            "report",
            "approval_gate",
        ],
        "status": "approved_recommendation"
        if approved and findings
        else "awaiting_review"
        if findings
        else "no_findings",
        "recommendation": "Review the referenced events and verify account activity with the security team."
        if approved and findings
        else None,
        "limitation": "Heuristic triage only; no actions executed.",
    }
