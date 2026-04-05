"""Main orchestrator — full pattern detection pipeline."""

from __future__ import annotations

import logging

import pandas as pd

from config import LLM_CONFIDENCE_THRESHOLD
from engine.swing import detect_swings_multi_degree
from models.analysis import AnalysisResult, WaveCount
from models.pattern import PatternMatch
from models.wave import WaveDegree, WavePoint
from orchestrator.multi_degree import MultiDegreeAnalyzer
from orchestrator.scorer import (
    apply_prior,
    filter_overlapping,
    rank_matches,
)

logger = logging.getLogger(__name__)


class Orchestrator:
    """Coordinates the full detection pipeline from OHLCV to AnalysisResult."""

    def __init__(
        self,
        analyzer: MultiDegreeAnalyzer | None = None,
        use_llm: bool = False,
        max_alternates: int = 3,
    ) -> None:
        self.analyzer = analyzer or MultiDegreeAnalyzer()
        self.use_llm = use_llm
        self.max_alternates = max_alternates

    def run(
        self,
        df: pd.DataFrame,
        symbol: str,
        timeframe: str,
    ) -> AnalysisResult:
        """
        Full pipeline: swing detection → multi-degree pattern matching →
        scoring → preferred count selection → optional LLM arbitration.
        """
        logger.info("Running pipeline on %s %s (%d candles)", symbol, timeframe, len(df))

        # Step 1: detect swings at every degree
        swings_by_degree = detect_swings_multi_degree(df)

        # Step 2: run every detector across every degree
        raw_matches = self.analyzer.analyze(swings_by_degree)

        # Step 3: de-duplicate overlapping matches per degree
        wave_counts: list[WaveCount] = []
        for degree, matches in raw_matches.items():
            if not matches:
                continue
            deduped = filter_overlapping(matches, keep_best=True)
            ranked = rank_matches(deduped)
            if not ranked:
                continue
            wave_counts.append(
                WaveCount(
                    degree=degree,
                    patterns=ranked,
                    is_preferred=False,
                )
            )

        if not wave_counts:
            logger.warning("No valid patterns detected across any degree")
            return AnalysisResult(
                symbol=symbol,
                timeframe=timeframe,
                candle_count=len(df),
                preferred_count=None,
                alternate_counts=[],
            )

        # Step 4: pick preferred count (highest-confidence degree)
        wave_counts.sort(key=lambda wc: wc.confidence, reverse=True)
        preferred = wave_counts[0]
        preferred.is_preferred = True
        alternates = wave_counts[1 : 1 + self.max_alternates]

        logger.info(
            "Preferred degree: %s (confidence=%.3f, top=%s)",
            preferred.degree.value,
            preferred.confidence,
            preferred.top_pattern.candidate.pattern_type.value if preferred.top_pattern else "None",
        )

        # Step 5: LLM arbitration when confidence is low or ambiguous
        llm_used = False
        llm_reasoning = ""
        if self.use_llm and self._needs_arbitration(preferred, alternates):
            try:
                from llm.arbitrator import LLMArbitrator

                arbitrator = LLMArbitrator()
                decision = arbitrator.arbitrate(preferred, alternates, symbol, timeframe)
                llm_used = True
                llm_reasoning = decision.reasoning
                if decision.preferred_index is not None and decision.preferred_index > 0:
                    # Swap to LLM-preferred alternate
                    chosen = alternates[decision.preferred_index - 1]
                    chosen.is_preferred = True
                    preferred.is_preferred = False
                    alternates = [preferred] + [
                        a for a in alternates if a is not chosen
                    ]
                    preferred = chosen
                    logger.info(
                        "LLM switched preferred to degree %s",
                        preferred.degree.value,
                    )
            except Exception as e:
                logger.warning("LLM arbitration failed: %s", e)

        return AnalysisResult(
            symbol=symbol,
            timeframe=timeframe,
            candle_count=len(df),
            preferred_count=preferred,
            alternate_counts=alternates,
            llm_used=llm_used,
            llm_reasoning=llm_reasoning,
        )

    @staticmethod
    def _needs_arbitration(
        preferred: WaveCount,
        alternates: list[WaveCount],
    ) -> bool:
        """LLM is invoked when the top match is weak or two counts are very close."""
        if preferred.confidence < LLM_CONFIDENCE_THRESHOLD:
            return True
        if alternates:
            gap = preferred.confidence - alternates[0].confidence
            if gap < 0.05:  # essentially tied
                return True
        return False
