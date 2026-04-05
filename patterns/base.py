"""Abstract base class for all pattern detectors."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod

from models.wave import WaveDegree, WavePoint, WaveSegment, WaveSequence
from models.pattern import (
    PatternCandidate,
    PatternMatch,
    PatternType,
    RuleResult,
)
from config import SCORE_WEIGHTS

logger = logging.getLogger(__name__)


class BasePatternDetector(ABC):
    """Base class that every pattern detector inherits from."""

    pattern_type: PatternType
    required_points: int  # minimum swing points needed (e.g. 6 for 5-wave)

    @abstractmethod
    def detect(
        self,
        swings: list[WavePoint],
        degree: WaveDegree | None = None,
    ) -> list[PatternCandidate]:
        """
        Scan swing points and return all potential pattern candidates.

        This is a broad search — candidates are NOT yet validated.
        """
        ...

    @abstractmethod
    def validate_cardinal_rules(
        self,
        candidate: PatternCandidate,
    ) -> list[RuleResult]:
        """
        Check candidate against cardinal (absolute) rules.

        Any failure → pattern is rejected.
        """
        ...

    @abstractmethod
    def score_guidelines(
        self,
        candidate: PatternCandidate,
    ) -> float:
        """
        Score how well candidate satisfies guidelines (0.0–1.0).
        """
        ...

    @abstractmethod
    def score_fibonacci(
        self,
        candidate: PatternCandidate,
    ) -> float:
        """
        Score Fibonacci ratio alignment (0.0–1.0).
        """
        ...

    def score_proportion(
        self,
        candidate: PatternCandidate,
    ) -> float:
        """
        Score time/price proportionality between waves (0.0–1.0).

        Default implementation checks that adjacent waves have reasonable
        time ratios. Override for pattern-specific logic.
        """
        waves = candidate.wave_sequence.waves
        if len(waves) < 2:
            return 0.5

        ratios = []
        for i in range(1, len(waves)):
            d_prev = waves[i - 1].duration_bars
            d_curr = waves[i].duration_bars
            if d_prev == 0:
                continue
            r = d_curr / d_prev
            # Penalize extreme time imbalances (one wave 10x longer than another)
            score = max(0.0, 1.0 - abs(r - 1.0) / 10.0)
            ratios.append(score)

        return sum(ratios) / len(ratios) if ratios else 0.5

    def evaluate(
        self,
        candidate: PatternCandidate,
    ) -> PatternMatch | None:
        """
        Full evaluation pipeline: cardinal rules → guidelines → fibonacci → proportion.

        Returns None if cardinal rules are violated.
        """
        # Step 1: Cardinal rules — hard reject on any failure
        rule_results = self.validate_cardinal_rules(candidate)
        if not all(r.passed for r in rule_results):
            failed = [r for r in rule_results if not r.passed]
            logger.debug(
                "%s rejected: %d cardinal rule(s) failed — %s",
                self.pattern_type.value,
                len(failed),
                ", ".join(r.rule_id for r in failed),
            )
            return None

        # Step 2: Scoring
        guideline_score = self.score_guidelines(candidate)
        fibonacci_score = self.score_fibonacci(candidate)
        proportion_score = self.score_proportion(candidate)

        # Weighted confidence
        w = SCORE_WEIGHTS
        confidence = (
            w["rule_compliance"] * 1.0  # all rules passed
            + w["guideline"] * guideline_score
            + w["fibonacci"] * fibonacci_score
            + w["proportion"] * proportion_score
        )

        return PatternMatch(
            candidate=candidate,
            confidence=round(confidence, 4),
            rule_results=rule_results,
            guideline_score=round(guideline_score, 4),
            fibonacci_score=round(fibonacci_score, 4),
            proportion_score=round(proportion_score, 4),
        )

    def detect_and_evaluate(
        self,
        swings: list[WavePoint],
        degree: WaveDegree | None = None,
    ) -> list[PatternMatch]:
        """Convenience: detect candidates then evaluate each one."""
        candidates = self.detect(swings, degree)
        matches = []
        for c in candidates:
            m = self.evaluate(c)
            if m is not None:
                matches.append(m)

        matches.sort(key=lambda m: m.confidence, reverse=True)
        logger.info(
            "%s: %d candidates → %d valid matches (degree=%s)",
            self.pattern_type.value,
            len(candidates),
            len(matches),
            degree,
        )
        return matches

    # ── Helpers ────────────────────────────────────────────────────────

    @staticmethod
    def build_wave_sequence(
        points: list[WavePoint],
        labels: list[str],
        degree: WaveDegree | None = None,
    ) -> WaveSequence:
        """Build a WaveSequence from consecutive swing points and labels."""
        if len(points) != len(labels) + 1:
            raise ValueError(
                f"Need {len(labels)+1} points for {len(labels)} wave labels, got {len(points)}"
            )
        waves = []
        for i, label in enumerate(labels):
            waves.append(
                WaveSegment(
                    label=label,
                    start=points[i],
                    end=points[i + 1],
                    degree=degree,
                )
            )
        return WaveSequence(waves=waves, degree=degree)

    @staticmethod
    def sliding_windows(
        swings: list[WavePoint],
        window_size: int,
    ) -> list[list[WavePoint]]:
        """Generate overlapping windows of swing points."""
        if len(swings) < window_size:
            return []
        return [
            swings[i : i + window_size]
            for i in range(len(swings) - window_size + 1)
        ]
