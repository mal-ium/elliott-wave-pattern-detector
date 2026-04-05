"""Analysis result models — wave counts and final output."""

from __future__ import annotations

from pydantic import BaseModel, Field

from .pattern import PatternMatch
from .wave import WaveDegree


class WaveCount(BaseModel):
    """A complete wave count at a specific degree."""

    degree: WaveDegree
    patterns: list[PatternMatch] = Field(default_factory=list)
    is_preferred: bool = False

    @property
    def top_pattern(self) -> PatternMatch | None:
        if not self.patterns:
            return None
        return max(self.patterns, key=lambda p: p.confidence)

    @property
    def confidence(self) -> float:
        top = self.top_pattern
        return top.confidence if top else 0.0


class AnalysisResult(BaseModel):
    """Final output of the pattern detection pipeline."""

    symbol: str
    timeframe: str
    candle_count: int
    preferred_count: WaveCount | None = None
    alternate_counts: list[WaveCount] = Field(default_factory=list)
    llm_used: bool = False
    llm_reasoning: str = ""

    @property
    def all_counts(self) -> list[WaveCount]:
        counts = []
        if self.preferred_count:
            counts.append(self.preferred_count)
        counts.extend(self.alternate_counts)
        return counts
