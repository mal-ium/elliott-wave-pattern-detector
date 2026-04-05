"""LLM arbitrator — uses Gemini to resolve ambiguous pattern candidates."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass

from config import GOOGLE_API_KEY, LLM_MODEL
from models.analysis import WaveCount
from models.pattern import PatternMatch

logger = logging.getLogger(__name__)


@dataclass
class ArbitrationDecision:
    """Result of LLM arbitration."""

    preferred_index: int | None  # 0 = keep current preferred, 1..N = alternate
    reasoning: str
    confidence: float  # LLM's self-reported confidence (0-1)


SYSTEM_PROMPT = """You are an expert Elliott Wave analyst. You are given several
candidate wave counts for a chart and must pick the most likely one.

You will receive a short description of each candidate — the pattern type,
its degree, its confidence score, and the key wave proportions.

Respond ONLY with a compact JSON object of the form:
{
  "preferred_index": 0,
  "reasoning": "short explanation (1-3 sentences)",
  "confidence": 0.0
}

Where `preferred_index` is 0 for the current preferred count, or 1..N for an
alternate. Do not add any prose outside the JSON.
"""


class LLMArbitrator:
    """Calls Gemini to resolve ambiguous pattern candidates."""

    def __init__(self, api_key: str | None = None, model: str = LLM_MODEL) -> None:
        self.api_key = api_key or GOOGLE_API_KEY
        self.model_name = model
        self._client = None  # lazy init

    def _ensure_client(self):
        if self._client is not None:
            return self._client
        if not self.api_key:
            raise RuntimeError("GOOGLE_API_KEY is not set — cannot call LLM")
        from google import genai

        self._client = genai.Client(api_key=self.api_key)
        return self._client

    def arbitrate(
        self,
        preferred: WaveCount,
        alternates: list[WaveCount],
        symbol: str,
        timeframe: str,
    ) -> ArbitrationDecision:
        """Ask the LLM to pick the most plausible wave count."""
        prompt = self._build_prompt(preferred, alternates, symbol, timeframe)
        logger.info(
            "LLM arbitration: %s %s — %d candidates",
            symbol,
            timeframe,
            1 + len(alternates),
        )

        try:
            client = self._ensure_client()
            response = client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            text = (response.text or "").strip()
            return self._parse_response(text)
        except Exception as e:
            logger.warning("LLM call failed: %s", e)
            return ArbitrationDecision(
                preferred_index=0,
                reasoning=f"LLM unavailable: {e}",
                confidence=0.0,
            )

    def _build_prompt(
        self,
        preferred: WaveCount,
        alternates: list[WaveCount],
        symbol: str,
        timeframe: str,
    ) -> str:
        lines = [
            SYSTEM_PROMPT,
            "",
            f"Symbol: {symbol}",
            f"Timeframe: {timeframe}",
            "",
            "Candidates:",
        ]

        def describe(idx: int, wc: WaveCount) -> str:
            top = wc.top_pattern
            if not top:
                return f"[{idx}] (empty)"
            ptype = top.candidate.pattern_type.value
            degree = wc.degree.value
            labels = top.candidate.wave_sequence.labels
            waves_desc = []
            for w in top.candidate.wave_sequence.waves:
                waves_desc.append(
                    f"{w.label}:{w.start.price:.2f}->{w.end.price:.2f}"
                )
            return (
                f"[{idx}] degree={degree} pattern={ptype} "
                f"conf={top.confidence:.3f} "
                f"waves=[{', '.join(waves_desc)}]"
            )

        lines.append(describe(0, preferred) + "  (current preferred)")
        for i, alt in enumerate(alternates, start=1):
            lines.append(describe(i, alt))

        lines.append("")
        lines.append("Pick the most plausible one. Return JSON only.")
        return "\n".join(lines)

    @staticmethod
    def _parse_response(text: str) -> ArbitrationDecision:
        # Strip code fences if present
        if text.startswith("```"):
            text = text.strip("`")
            if text.startswith("json"):
                text = text[4:]
            text = text.strip()

        try:
            data = json.loads(text)
            return ArbitrationDecision(
                preferred_index=data.get("preferred_index"),
                reasoning=str(data.get("reasoning", "")),
                confidence=float(data.get("confidence", 0.0)),
            )
        except (json.JSONDecodeError, ValueError, TypeError) as e:
            logger.warning("Failed to parse LLM response: %s\n%s", e, text)
            return ArbitrationDecision(
                preferred_index=0,
                reasoning=f"Unparseable response: {text[:200]}",
                confidence=0.0,
            )
