from __future__ import annotations

from typing import List

from pydantic import BaseModel, field_validator


# ---------------------------------------------------------------------------
# Inbound
# ---------------------------------------------------------------------------

class TranscriptLine(BaseModel):
    """One parsed line from the raw transcript."""
    timestamp: str
    speaker: str
    content: str


class AnalyzeRequest(BaseModel):
    """
    Raw transcript text.

    Expected format (one entry per line):
        HH:MM:SS | Speaker Name | Spoken content here
    """
    transcript: str

    @field_validator("transcript")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("transcript must not be empty")
        return v.strip()


# ---------------------------------------------------------------------------
# Outbound
# ---------------------------------------------------------------------------

class TimelineSection(BaseModel):
    """A logical segment of the meeting extracted by the LLM."""
    timestamp_range: str          # e.g. "00:00 – 05:30"
    title: str                    # Short label for the section
    summary: str                  # 2-3 sentence recap
    speakers_involved: List[str]  # Speakers active in this segment


class AnalyzeResponse(BaseModel):
    """Full structured output returned to the frontend."""
    executive_summary: str
    timeline_sections: List[TimelineSection]
    highlights: List[str]         # Key positive moments / decisions
    lowlights: List[str]          # Pain points / blockers / concerns
    keywords: List[str]           # Named entities / topics / tech terms
