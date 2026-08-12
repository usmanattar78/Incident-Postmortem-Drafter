import os
import re
from pathlib import Path
from typing import List, Dict, Any


def read_file(file_path: str) -> str:
    """Read a text file safely."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with path.open("r", encoding="utf-8") as f:
        return f.read().strip()


def write_file(file_path: str, content: str) -> None:
    """Write text content to a file, creating folders if needed."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as f:
        f.write(content)


def clean_text(text: str) -> str:
    """Normalize whitespace."""
    return re.sub(r"\s+", " ", text).strip()


def extract_timeline_entries(text: str) -> List[Dict[str, str]]:
    """
    Parse a timeline text into structured entries.
    Supports formats like:
      09:00 Service started
      09:15 - CPU usage increased
      09:18: Database timeout
    """
    entries: List[Dict[str, str]] = []

    lines = text.splitlines()
    time_pattern = re.compile(
        r"^(?P<time>\d{1,2}:\d{2}(?::\d{2})?\s*(?:AM|PM|am|pm)?)\s*[-:–—]?\s*(?P<event>.+)$"
    )

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue

        line = line.lstrip("•*- ").strip()

        match = time_pattern.match(line)
        if match:
            entries.append(
                {
                    "time": match.group("time").strip(),
                    "event": match.group("event").strip(),
                }
            )
        else:
            entries.append(
                {
                    "time": "",
                    "event": line,
                }
            )

    return entries


def keyword_count(text: str, keywords: List[str]) -> int:
    """Count how many keywords appear in text."""
    lowered = text.lower()
    return sum(1 for kw in keywords if kw.lower() in lowered)


def list_to_bullets(items: List[str]) -> str:
    if not items:
        return "- None"
    return "\n".join(f"- {item}" for item in items)


def format_timeline(entries: List[Dict[str, str]]) -> str:
    """Format timeline entries into markdown."""
    if not entries:
        return "No timeline entries found."

    lines = []
    for item in entries:
        if item["time"]:
            lines.append(f"- **{item['time']}** — {item['event']}")
        else:
            lines.append(f"- {item['event']}")
    return "\n".join(lines)