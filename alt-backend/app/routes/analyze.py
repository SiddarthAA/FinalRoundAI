from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException, status

from app.llm import call_llm
from app.models import AnalyzeRequest, AnalyzeResponse
from app.parser import build_llm_context, parse_transcript

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["analyze"])


@router.post(
    "/analyze",
    response_model=AnalyzeResponse,
    summary="Analyse a meeting transcript",
    description=(
        "Accepts a raw transcript in `timestamp | speaker | content` format, "
        "parses it, and returns a structured analysis: executive summary, "
        "timeline sections, highlights, lowlights, and keywords."
    ),
)
async def analyze_transcript(body: AnalyzeRequest) -> AnalyzeResponse:
    # 1. Parse raw text → structured lines
    lines = parse_transcript(body.transcript)
    if not lines:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                "No valid transcript lines found. "
                "Each line must follow: HH:MM:SS | Speaker | Content"
            ),
        )

    logger.info("Parsed %d transcript lines", len(lines))

    # 2. Render into LLM-friendly context block
    formatted = build_llm_context(lines)

    # 3. Call OpenRouter LLM
    try:
        result = await call_llm(formatted)
    except Exception as exc:
        logger.exception("LLM call failed")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"LLM inference failed: {exc}",
        ) from exc

    return result
