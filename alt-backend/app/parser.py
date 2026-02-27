from __future__ import annotations

import re
from typing import List

from app.models import TranscriptLine

# Matches: "00:00:00 | Speaker | Content"
# Timestamp is flexible: HH:MM:SS or MM:SS
_LINE_RE = re.compile(
    r"^\s*(?P<timestamp>[\d]{1,2}:[\d]{2}(?::[\d]{2})?)"  # timestamp
    r"\s*\|\s*"                                             # separator
    r"(?P<speaker>[^|]+?)"                                  # speaker name
    r"\s*\|\s*"                                             # separator
    r"(?P<content>.+?)\s*$",                               # content
    re.MULTILINE,
)


def parse_transcript(raw: str) -> List[TranscriptLine]:
    """
    Parse a raw transcript string into a list of TranscriptLine objects.

    Lines that don't match the expected format are silently skipped so that
    stray blank lines or headers don't break the pipeline.
    """
    lines: List[TranscriptLine] = []
    for match in _LINE_RE.finditer(raw):
        lines.append(
            TranscriptLine(
                timestamp=match.group("timestamp").strip(),
                speaker=match.group("speaker").strip(),
                content=match.group("content").strip(),
            )
        )
    return lines


def build_llm_context(lines: List[TranscriptLine]) -> str:
    """
    Render parsed transcript lines into a clean, numbered block for the LLM.

    Example output:
        [00:00:05] Alice: Hello everyone, let's get started.
        [00:01:12] Bob: Sure, I wanted to discuss the infra issues first.
    """
    return "\n".join(
        f"[{line.timestamp}] {line.speaker}: {line.content}"
        for line in lines
    )
