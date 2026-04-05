"""Flat family detectors — Regular, Expanded, Running Flat (all 3-3-5)."""

from __future__ import annotations

import logging

from models.wave import WaveDegree, WavePoint, WaveSequence
from models.pattern import PatternCandidate, PatternType, RuleResult
from engine.fibonacci import score_flat_fibonacci, check_retracement, check_extension, _score_from_results
from patterns.base import BasePatternDetector

logger = logging.getLogger(__name__)


class _BaseFlatDetector(BasePatternDetector):
    """Shared logic for all flat variants (3-3-5)."""

    required_points = 4  # A-B-C = 4 swing points
    LABELS = ["A", "B", "C"]

    def detect(
        self,
        swings: list[WavePoint],
        degree: WaveDegree | None = None,
    ) -> list[PatternCandidate]:
        candidates: list[PatternCandidate] = []

        for window in self.sliding_windows(swings, self.required_points):
            if window[1].price > window[0].price:
                direction = "UP"
            elif window[1].price < window[0].price:
                direction = "DOWN"
            else:
                continue

            # Basic shape: 3 alternating waves
            if not self._is_valid_flat_shape(window, direction == "UP"):
                continue

            seq = self.build_wave_sequence(window, self.LABELS, degree)
            wa = seq.get_wave("A")
            wb = seq.get_wave("B")

            # All flats: B retraces >= 90% of A
            b_retrace = wb.ratio_of(wa)
            if b_retrace < 0.90:
                continue

            # Subclass-specific shape filter
            if not self._flat_variant_filter(seq, direction == "UP"):
                continue

            candidates.append(
                PatternCandidate(
                    pattern_type=self.pattern_type,
                    wave_sequence=seq,
                    degree=degree,
                    direction=direction,
                )
            )

        return candidates

    def _flat_variant_filter(self, seq: WaveSequence, is_up: bool) -> bool:
        """Override in subclass to filter by flat variant."""
        return True

    def validate_cardinal_rules(
        self,
        candidate: PatternCandidate,
    ) -> list[RuleResult]:
        seq = candidate.wave_sequence
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")
        is_up = candidate.direction == "UP"

        results: list[RuleResult] = []

        # Common rule: Wave B retraces at least 90% of wave A
        b_retrace = wb.ratio_of(wa)
        results.append(RuleResult(
            rule_id=f"{self._rule_prefix}_cr_002",
            rule_title="Wave B retraces at least 90% of wave A",
            passed=b_retrace >= 0.90,
            detail=f"B/A ratio={b_retrace:.3f}",
        ))

        # Variant-specific rules
        results.extend(self._validate_variant_rules(seq, is_up))

        return results

    def _validate_variant_rules(
        self, seq: WaveSequence, is_up: bool
    ) -> list[RuleResult]:
        """Override in subclass."""
        return []

    @property
    def _rule_prefix(self) -> str:
        return "flat"

    def score_guidelines(
        self,
        candidate: PatternCandidate,
    ) -> float:
        return self._score_variant_guidelines(candidate)

    def _score_variant_guidelines(self, candidate: PatternCandidate) -> float:
        return 0.5

    def score_fibonacci(
        self,
        candidate: PatternCandidate,
    ) -> float:
        return score_flat_fibonacci(candidate.wave_sequence)

    @staticmethod
    def _is_valid_flat_shape(pts: list[WavePoint], is_up: bool) -> bool:
        p0, p1, p2, p3 = [p.price for p in pts]
        if is_up:
            return p1 > p0 and p2 < p1 and p3 > p2
        else:
            return p1 < p0 and p2 > p1 and p3 < p2


class RegularFlatDetector(_BaseFlatDetector):
    """
    Regular Flat: B reaches ~100% of A, C ends at or slightly past A.

    Cardinal rules:
        - 3-3-5 subdivision
        - B retraces >= 90% of A
        - B does not exceed start of A
        - C ends near or slightly past end of A
    """

    pattern_type = PatternType.REGULAR_FLAT

    @property
    def _rule_prefix(self) -> str:
        return "rf"

    def _flat_variant_filter(self, seq: WaveSequence, is_up: bool) -> bool:
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        # B does not exceed start of A (does not enter new territory opposite to A)
        if is_up:
            return wb.end.price >= wa.start.price
        else:
            return wb.end.price <= wa.start.price

    def _validate_variant_rules(
        self, seq: WaveSequence, is_up: bool
    ) -> list[RuleResult]:
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")
        results = []

        # B does not exceed start of A
        if is_up:
            passed = wb.end.price >= wa.start.price
        else:
            passed = wb.end.price <= wa.start.price
        results.append(RuleResult(
            rule_id="rf_cr_004",
            rule_title="Wave B does not exceed the start of wave A",
            passed=passed,
            detail=f"A start={wa.start.price:.2f}, B end={wb.end.price:.2f}",
        ))

        # C ends near or slightly past end of A
        c_ratio = wc.ratio_of(wa)
        # Direction-aware: C should reach A end (in A's direction)
        if is_up:
            reaches = wc.end.price >= wa.end.price * 0.95  # within 5% of A end
        else:
            reaches = wc.end.price <= wa.end.price * 1.05
        passed = reaches and 0.80 <= c_ratio <= 1.30
        results.append(RuleResult(
            rule_id="rf_cr_005",
            rule_title="Wave C ends near or slightly past end of wave A",
            passed=passed,
            detail=f"C/A ratio={c_ratio:.3f}",
        ))

        return results

    def _score_variant_guidelines(self, candidate: PatternCandidate) -> float:
        seq = candidate.wave_sequence
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")

        score = 0.0
        checks = 0

        # Guideline: B retraces 90%–100% of A
        checks += 1
        b_ratio = wb.ratio_of(wa)
        if 0.90 <= b_ratio <= 1.05:
            score += 1.0
        elif 0.85 <= b_ratio <= 1.10:
            score += 0.5

        # Guideline: C ends at or slightly past A (100%–105%)
        checks += 1
        c_ratio = wc.ratio_of(wa)
        if 0.95 <= c_ratio <= 1.10:
            score += 1.0
        elif 0.80 <= c_ratio <= 1.30:
            score += 0.5

        return score / checks if checks > 0 else 0.0


class ExpandedFlatDetector(_BaseFlatDetector):
    """
    Expanded Flat: B exceeds start of A, C exceeds end of A substantially.

    Cardinal rules:
        - 3-3-5 subdivision
        - B retraces >= 90% of A
        - B exceeds start of A
        - C exceeds end of A substantially
    """

    pattern_type = PatternType.EXPANDED_FLAT

    @property
    def _rule_prefix(self) -> str:
        return "ef"

    def _flat_variant_filter(self, seq: WaveSequence, is_up: bool) -> bool:
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")
        # B exceeds start of A (goes beyond A start in the corrective direction)
        if is_up:
            b_exceeds = wb.end.price < wa.start.price
        else:
            b_exceeds = wb.end.price > wa.start.price
        return b_exceeds

    def _validate_variant_rules(
        self, seq: WaveSequence, is_up: bool
    ) -> list[RuleResult]:
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")
        results = []

        # B exceeds start of A
        if is_up:
            passed = wb.end.price < wa.start.price
        else:
            passed = wb.end.price > wa.start.price
        results.append(RuleResult(
            rule_id="ef_cr_003",
            rule_title="Wave B exceeds the start of wave A",
            passed=passed,
            detail=f"A start={wa.start.price:.2f}, B end={wb.end.price:.2f}",
        ))

        # C exceeds end of A
        c_ratio = wc.ratio_of(wa)
        passed = c_ratio > 1.0
        results.append(RuleResult(
            rule_id="ef_cr_004",
            rule_title="Wave C exceeds the end of wave A substantially",
            passed=passed,
            detail=f"C/A ratio={c_ratio:.3f}",
        ))

        return results

    def _score_variant_guidelines(self, candidate: PatternCandidate) -> float:
        seq = candidate.wave_sequence
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")

        score = 0.0
        checks = 0

        # Guideline: B reaches 100%–138.2% of A
        checks += 1
        b_ratio = wb.ratio_of(wa)
        if 1.0 <= b_ratio <= 1.382:
            score += 1.0
        elif 0.90 <= b_ratio <= 1.618:
            score += 0.5

        # Guideline: C reaches 1.618× A
        checks += 1
        c_ratio = wc.ratio_of(wa)
        if 1.382 <= c_ratio <= 1.90:
            score += 1.0
        elif 1.0 <= c_ratio <= 2.618:
            score += 0.5

        return score / checks if checks > 0 else 0.0


class RunningFlatDetector(_BaseFlatDetector):
    """
    Running Flat: B exceeds start of A, C fails to reach end of A.

    Cardinal rules:
        - 3-3-5 subdivision
        - B retraces >= 90% of A
        - B exceeds start of A
        - C fails to reach end of A
    """

    pattern_type = PatternType.RUNNING_FLAT

    @property
    def _rule_prefix(self) -> str:
        return "runf"

    def _flat_variant_filter(self, seq: WaveSequence, is_up: bool) -> bool:
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")
        # B exceeds start of A (like expanded flat)
        # C fails to reach end of A (in up flat, C up but doesn't reach A's high)
        if is_up:
            b_exceeds = wb.end.price < wa.start.price
            c_fails = wc.end.price < wa.end.price
        else:
            b_exceeds = wb.end.price > wa.start.price
            c_fails = wc.end.price > wa.end.price
        return b_exceeds and c_fails

    def _validate_variant_rules(
        self, seq: WaveSequence, is_up: bool
    ) -> list[RuleResult]:
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")
        results = []

        # B exceeds start of A
        if is_up:
            passed = wb.end.price < wa.start.price
        else:
            passed = wb.end.price > wa.start.price
        results.append(RuleResult(
            rule_id="runf_cr_003",
            rule_title="Wave B exceeds the start of wave A",
            passed=passed,
            detail=f"A start={wa.start.price:.2f}, B end={wb.end.price:.2f}",
        ))

        # C fails to reach end of A (directionally)
        if is_up:
            passed = wc.end.price < wa.end.price
        else:
            passed = wc.end.price > wa.end.price
        results.append(RuleResult(
            rule_id="runf_cr_004",
            rule_title="Wave C fails to reach the end of wave A",
            passed=passed,
            detail=f"A end={wa.end.price:.2f}, C end={wc.end.price:.2f}",
        ))

        return results

    def _score_variant_guidelines(self, candidate: PatternCandidate) -> float:
        seq = candidate.wave_sequence
        wa = seq.get_wave("A")
        wc = seq.get_wave("C")

        score = 0.0
        checks = 0

        # Guideline: C is 61.8%–100% of A
        checks += 1
        c_ratio = wc.ratio_of(wa)
        if 0.618 <= c_ratio < 1.0:
            score += 1.0
        elif 0.382 <= c_ratio < 1.0:
            score += 0.5

        return score / checks if checks > 0 else 0.0
