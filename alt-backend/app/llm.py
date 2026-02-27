from __future__ import annotations

import json
import textwrap
from typing import Any, Dict

import httpx

from app.config import settings
from app.models import AnalyzeResponse, TimelineSection

# ---------------------------------------------------------------------------
# Prompt
# ---------------------------------------------------------------------------

_SYSTEM_PROMPT = textwrap.dedent("""
    You are an expert meeting intelligence assistant.
    You will be given a formatted meeting transcript and must analyse it
    thoroughly and return a structured JSON object — nothing else.

    The JSON must match this exact schema:
    {
      "executive_summary": "<2-4 sentence high-level overview of the entire meeting>",
      "timeline_sections": [
        {
          "timestamp_range": "<start – end, e.g. 00:00 – 05:30>",
          "title": "<short descriptive label for this segment>",
          "summary": "<2-3 sentences summarising what happened>",
          "speakers_involved": ["<name>", ...]
        }
      ],
      "highlights": ["<key positive moment or decision>", ...],
      "lowlights":  ["<blocker, concern, or unresolved issue>", ...],
      "keywords":   ["<named entity, technology, topic, or proper noun>", ...]
    }

    Rules:
    - Return ONLY valid JSON. No markdown fences, no extra text.
    - timeline_sections should divide the meeting into 3-8 meaningful segments.
    - highlights and lowlights should each have 3-7 concise bullet strings.
    - keywords should capture all significant entities: people, companies,
      technologies, tools, acronyms, and domain concepts (10-20 items).
    - If the transcript is very short, keep sections proportionally fewer.
""").strip()


def _build_user_message(formatted_transcript: str) -> str:
    return (
        "Here is the meeting transcript:\n\n"
        f"{formatted_transcript}\n\n"
        "Analyse it and return the JSON."
    )


# ---------------------------------------------------------------------------
# OpenRouter client
# ---------------------------------------------------------------------------

async def call_llm(formatted_transcript: str) -> AnalyzeResponse:
    """
    Send the formatted transcript to OpenRouter and parse the structured
    JSON response into an AnalyzeResponse.
    """
    headers = {
        "Authorization": f"Bearer {settings.openrouter_api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://finalmeeting.app",   # shown in OR dashboard
        "X-Title": settings.app_name,
    }

    payload: Dict[str, Any] = {
        "model": settings.openrouter_model,
        "messages": [
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user",   "content": _build_user_message(formatted_transcript)},
        ],
        "temperature": 0.2,          # low temp → deterministic, structured output
        "response_format": {"type": "json_object"},
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{settings.openrouter_base_url}/chat/completions",
            headers=headers,
            json=payload,
        )
        response.raise_for_status()

    raw_content: str = response.json()["choices"][0]["message"]["content"]

    # Parse LLM JSON → Pydantic model
    data: Dict[str, Any] = json.loads(raw_content)

    return AnalyzeResponse(
        executive_summary=data["executive_summary"],
        timeline_sections=[
            TimelineSection(**s) for s in data.get("timeline_sections", [])
        ],
        highlights=data.get("highlights", []),
        lowlights=data.get("lowlights", []),
        keywords=data.get("keywords", []),
    )
