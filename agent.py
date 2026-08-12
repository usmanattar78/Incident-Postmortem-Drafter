from dataclasses import dataclass
from typing import Dict, List, Any

from tools import read_file, extract_timeline_entries, keyword_count, format_timeline, list_to_bullets


@dataclass
class TimelineResult:
    raw_text: str
    entries: List[Dict[str, str]]
    summary: str


@dataclass
class RootCauseResult:
    probable_cause: str
    confidence: int
    evidence: List[str]
    contributing_factors: List[str]
    recommended_fix: List[str]


class TimelineParser:
    def run(self, input_source: str) -> TimelineResult:
        """
        input_source can be:
        - a file path
        - raw incident text
        """
        try:
            text = read_file(input_source)
        except FileNotFoundError:
            text = input_source

        entries = extract_timeline_entries(text)

        summary_points = []
        for item in entries[:5]:
            if item["time"]:
                summary_points.append(f"{item['time']} → {item['event']}")
            else:
                summary_points.append(item["event"])

        summary = " | ".join(summary_points) if summary_points else "No events found."

        return TimelineResult(
            raw_text=text,
            entries=entries,
            summary=summary,
        )


class RootCauseInvestigator:
    def run(self, timeline: TimelineResult) -> RootCauseResult:
        """
        Simple heuristic root-cause analysis.
        Replace with an LLM call later if needed.
        """
        full_text = " ".join([entry["event"] for entry in timeline.entries]).lower()

        categories = {
            "Database connection timeout / pool exhaustion": {
                "keywords": ["database", "db", "postgres", "mysql", "sql", "connection timeout", "pool", "query timeout"],
                "fix": [
                    "Increase DB pool size carefully",
                    "Add connection retry logic",
                    "Tune query performance",
                    "Add DB timeout alerts",
                ],
            },
            "CPU saturation / overloaded service": {
                "keywords": ["cpu", "high cpu", "load", "overload", "spike", "slow response", "lag"],
                "fix": [
                    "Scale service horizontally",
                    "Profile hot code paths",
                    "Add autoscaling thresholds",
                    "Set CPU alerts",
                ],
            },
            "Memory pressure / process instability": {
                "keywords": ["memory", "oom", "out of memory", "crash", "restart", "leak"],
                "fix": [
                    "Investigate memory leak",
                    "Set memory limits and alerts",
                    "Restart unhealthy workers automatically",
                    "Add load testing",
                ],
            },
            "Deployment or configuration change": {
                "keywords": ["deploy", "deployment", "release", "config", "configuration", "rollback", "feature flag"],
                "fix": [
                    "Add canary deployment",
                    "Improve rollback procedure",
                    "Validate configuration before release",
                    "Use feature flags safely",
                ],
            },
            "Network / dependency latency": {
                "keywords": ["network", "dns", "latency", "timeout", "unreachable", "gateway", "third-party", "dependency"],
                "fix": [
                    "Add dependency timeouts",
                    "Use circuit breakers",
                    "Improve fallback handling",
                    "Monitor downstream latency",
                ],
            },
            "Authentication / authorization failure": {
                "keywords": ["auth", "authentication", "authorization", "token", "login", "permission", "forbidden"],
                "fix": [
                    "Review auth service health",
                    "Add token refresh handling",
                    "Monitor login failures",
                    "Improve permission checks",
                ],
            },
        }

        scored = []
        for cause, data in categories.items():
            score = keyword_count(full_text, data["keywords"])
            if score > 0:
                scored.append((score, cause, data))

        if scored:
            scored.sort(reverse=True, key=lambda x: x[0])
            top_score, top_cause, top_data = scored[0]

            confidence = min(95, 45 + top_score * 12)

            evidence = []
            for entry in timeline.entries:
                event_lower = entry["event"].lower()
                if any(kw.lower() in event_lower for kw in top_data["keywords"]):
                    if entry["time"]:
                        evidence.append(f"{entry['time']}: {entry['event']}")
                    else:
                        evidence.append(entry["event"])

            contributing_factors = []
            for score, cause, data in scored[1:3]:
                contributing_factors.append(cause)

            if not contributing_factors:
                contributing_factors = ["Service load increased during the incident", "Alerting or recovery was delayed"]

            return RootCauseResult(
                probable_cause=top_cause,
                confidence=confidence,
                evidence=evidence[:5],
                contributing_factors=contributing_factors,
                recommended_fix=top_data["fix"],
            )

        return RootCauseResult(
            probable_cause="Root cause not confidently identified from the provided timeline",
            confidence=35,
            evidence=[
                "The timeline does not contain enough technical indicators for a strong conclusion."
            ],
            contributing_factors=[
                "Insufficient diagnostic detail in the incident log",
                "Missing system metrics or error traces",
            ],
            recommended_fix=[
                "Add more detailed incident logging",
                "Include error codes, alerts, and metrics in the timeline",
                "Collect service logs and infrastructure metrics during incidents",
            ],
        )


class PostmortemWriter:
    def run(self, timeline: TimelineResult, analysis: RootCauseResult, project_name: str = "Incident Postmortem Drafter") -> str:
        timeline_md = format_timeline(timeline.entries)

        report = f"""# {project_name}

## Incident Summary
{timeline.summary}

## Timeline
{timeline_md}

## Root Cause Analysis
**Probable Cause:** {analysis.probable_cause}  
**Confidence:** {analysis.confidence}%

### Evidence
{list_to_bullets(analysis.evidence)}

### Contributing Factors
{list_to_bullets(analysis.contributing_factors)}

## Recommended Fixes
{list_to_bullets(analysis.recommended_fix)}

## Postmortem Notes
- Impact should be documented with affected users, services, and duration.
- Add monitoring and alerting improvements where applicable.
- Review incident response steps and ownership.
- Confirm all action items are assigned with deadlines.
"""
        return report