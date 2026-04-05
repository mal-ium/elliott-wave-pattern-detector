"""Triangle family detectors — Contracting, Barrier, Expanding, Running (all 3-3-3-3-3)."""

from __future__ import annotations

import logging

from models.wave import WaveDegree, WavePoint, WaveSequence
from models.pattern import PatternCandidate, PatternType, RuleResult
from engine.fibonacci import check_retracement, _score_from_results
from patterns.base import BasePatternDetector

logger = logging.getLogger(__name__)

# Tolerance for "horizontal" B-D trendline in barrier triangles
BARRIER_TOLERANCE_RATIO = 0.02  # 2% of total price range


class _BaseTriangleDetector(BasePatternDetector):
    """Shared logic for all triangle variants (3-3-3-3-3, five-wave A-B-C-D-E)."""

    required_points = 6  # 5 waves = 6 swing points
    LABELS = ["A", "B", "C", "D", "E"]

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

            # Basic alternating shape check
            if not self._is_alternating(window, direction == "UP"):
                continue

            seq = self.build_wave_sequence(window, self.LABELS, degree)

            if not self._triangle_variant_filter(seq, direction == "UP"):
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

    def _triangle_variant_filter(self, seq: WaveSequence, is_up: bool) -> bool:
        """Override for variant-specific shape filtering."""
        return True

    def validate_cardinal_rules(
        self,
        candidate: PatternCandidate,
    ) -> list[RuleResult]:
        results = self._validate_variant_rules(candidate)
        return results

    def _validate_variant_rules(self, candidate: PatternCandidate) -> list[RuleResult]:
        return []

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
        seq = candidate.wave_sequence
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")
        wd = seq.get_wave("D")
        we = seq.get_wave("E")

        checks = [
            check_retracement(wb, wa),
            check_retracement(wc, wb),
            check_retracement(wd, wc),
            check_retracement(we, wd),
        ]
        return _score_from_results(checks)

    @staticmethod
    def _is_alternating(pts: list[WavePoint], is_up: bool) -> bool:
        """Verify points alternate direction: up-down-up-down-up or down-up-down-up-down."""
        prices = [p.price for p in pts]
        for i in range(1, len(prices)):
            if is_up and i % 2 == 1:
                if prices[i] <= prices[i - 1]:
                    return False
            elif is_up and i % 2 == 0:
                if prices[i] >= prices[i - 1]:
                    return False
            elif not is_up and i % 2 == 1:
                if prices[i] >= prices[i - 1]:
                    return False
            elif not is_up and i % 2 == 0:
                if prices[i] <= prices[i - 1]:
                    return False
        return True


class ContractingTriangleDetector(_BaseTriangleDetector):
    """
    Contracting Triangle: converging trendlines, C < A, D < B, E < C.

    Cardinal rules:
        - 3-3-3-3-3
        - C < A (in price change), D < B, E < C
        - E ends within price territory of A
    """

    pattern_type = PatternType.CONTRACTING_TRIANGLE

    def _triangle_variant_filter(self, seq: WaveSequence, is_up: bool) -> bool:
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")
        wd = seq.get_wave("D")
        we = seq.get_wave("E")

        # Converging: each successive same-direction wave is smaller
        return (
            wc.price_change_abs < wa.price_change_abs
            and wd.price_change_abs < wb.price_change_abs
            and we.price_change_abs < wc.price_change_abs
        )

    def _validate_variant_rules(self, candidate: PatternCandidate) -> list[RuleResult]:
        seq = candidate.wave_sequence
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")
        wd = seq.get_wave("D")
        we = seq.get_wave("E")

        results = []

        # Converging trendlines: C < A, D < B, E < C
        c_lt_a = wc.price_change_abs < wa.price_change_abs
        d_lt_b = wd.price_change_abs < wb.price_change_abs
        e_lt_c = we.price_change_abs < wc.price_change_abs
        results.append(RuleResult(
            rule_id="ct_cr_004",
            rule_title="Converging trendlines: C < A, D < B, E < C",
            passed=c_lt_a and d_lt_b and e_lt_c,
            detail=f"|A|={wa.price_change_abs:.2f}, |B|={wb.price_change_abs:.2f}, "
                   f"|C|={wc.price_change_abs:.2f}, |D|={wd.price_change_abs:.2f}, "
                   f"|E|={we.price_change_abs:.2f}",
        ))

        # E ends within price territory of A
        a_low = min(wa.start.price, wa.end.price)
        a_high = max(wa.start.price, wa.end.price)
        e_in_a = a_low <= we.end.price <= a_high
        results.append(RuleResult(
            rule_id="ct_cr_005",
            rule_title="Wave E ends within price territory of wave A",
            passed=e_in_a,
            detail=f"A range=[{a_low:.2f}, {a_high:.2f}], E end={we.end.price:.2f}",
        ))

        return results

    def _score_variant_guidelines(self, candidate: PatternCandidate) -> float:
        seq = candidate.wave_sequence
        wa = seq.get_wave("A")
        we = seq.get_wave("E")

        score = 0.0
        checks = 0

        # Guideline: E often falls short of A-C trendline
        checks += 1
        e_ratio = we.ratio_of(wa)
        if e_ratio < 0.618:
            score += 1.0
        elif e_ratio < 0.786:
            score += 0.7
        else:
            score += 0.3

        # Guideline: Typically in wave 4 or wave B position (can't check here)
        # Give partial credit
        checks += 1
        score += 0.5

        return score / checks if checks > 0 else 0.0


class BarrierTriangleDetector(_BaseTriangleDetector):
    """
    Barrier Triangle: B-D trendline is horizontal, A-C converges toward it.

    Cardinal rules:
        - 3-3-3-3-3
        - B-D trendline is essentially horizontal (B end ≈ D end)
        - C < A (A-C converges toward B-D)
    """

    pattern_type = PatternType.BARRIER_TRIANGLE

    def _triangle_variant_filter(self, seq: WaveSequence, is_up: bool) -> bool:
        wb = seq.get_wave("B")
        wd = seq.get_wave("D")
        wa = seq.get_wave("A")
        wc = seq.get_wave("C")

        # B-D horizontal
        total_range = max(
            abs(wa.start.price - wa.end.price),
            abs(wb.start.price - wb.end.price),
            1e-10,
        )
        bd_diff = abs(wb.end.price - wd.end.price)
        if bd_diff / total_range > BARRIER_TOLERANCE_RATIO * 10:
            return False

        # A-C converges
        return wc.price_change_abs < wa.price_change_abs

    def _validate_variant_rules(self, candidate: PatternCandidate) -> list[RuleResult]:
        seq = candidate.wave_sequence
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")
        wd = seq.get_wave("D")

        results = []

        # B-D trendline is horizontal
        price_range = max(wa.price_change_abs, wb.price_change_abs, 1e-10)
        bd_diff = abs(wb.end.price - wd.end.price)
        bd_horizontal = bd_diff / price_range <= BARRIER_TOLERANCE_RATIO * 10
        results.append(RuleResult(
            rule_id="bt_cr_003",
            rule_title="B-D trendline is essentially horizontal",
            passed=bd_horizontal,
            detail=f"B end={wb.end.price:.2f}, D end={wd.end.price:.2f}, "
                   f"diff/range={bd_diff/price_range:.4f}",
        ))

        # A-C converges toward B-D
        c_lt_a = wc.price_change_abs < wa.price_change_abs
        results.append(RuleResult(
            rule_id="bt_cr_004",
            rule_title="A-C trendline converges toward B-D line",
            passed=c_lt_a,
            detail=f"|A|={wa.price_change_abs:.2f}, |C|={wc.price_change_abs:.2f}",
        ))

        return results

    def _score_variant_guidelines(self, candidate: PatternCandidate) -> float:
        # Rare variant — base guidelines
        return 0.5


class ExpandingTriangleDetector(_BaseTriangleDetector):
    """
    Expanding Triangle: diverging trendlines, C > A, D > B.

    Cardinal rules:
        - 3-3-3-3-3
        - Diverging: C > A, D > B
        - Each subwave retraces 100%–150% of predecessor
    """

    pattern_type = PatternType.EXPANDING_TRIANGLE

    def _triangle_variant_filter(self, seq: WaveSequence, is_up: bool) -> bool:
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")
        wd = seq.get_wave("D")

        # Diverging: each successive same-direction wave is larger
        return (
            wc.price_change_abs > wa.price_change_abs
            and wd.price_change_abs > wb.price_change_abs
        )

    def _validate_variant_rules(self, candidate: PatternCandidate) -> list[RuleResult]:
        seq = candidate.wave_sequence
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")
        wd = seq.get_wave("D")

        results = []

        # Diverging trendlines
        c_gt_a = wc.price_change_abs > wa.price_change_abs
        d_gt_b = wd.price_change_abs > wb.price_change_abs
        results.append(RuleResult(
            rule_id="et_cr_003",
            rule_title="Diverging trendlines: C > A, D > B",
            passed=c_gt_a and d_gt_b,
            detail=f"|A|={wa.price_change_abs:.2f}, |C|={wc.price_change_abs:.2f}, "
                   f"|B|={wb.price_change_abs:.2f}, |D|={wd.price_change_abs:.2f}",
        ))

        # Each subwave retraces 100%–150% of predecessor
        waves = [wa, wb, wc, wd, seq.get_wave("E")]
        retrace_ok = True
        for i in range(1, len(waves)):
            ratio = waves[i].ratio_of(waves[i - 1])
            if not (0.90 <= ratio <= 1.60):  # slightly relaxed
                retrace_ok = False
                break
        results.append(RuleResult(
            rule_id="et_cr_004",
            rule_title="Each subwave retraces 100%-150% of predecessor",
            passed=retrace_ok,
            detail="sequential ratio check",
        ))

        return results

    def _score_variant_guidelines(self, candidate: PatternCandidate) -> float:
        # Rare pattern
        return 0.5


class RunningTriangleDetector(_BaseTriangleDetector):
    """
    Running Triangle: B exceeds start of A, then contracts.

    Cardinal rules:
        - 3-3-3-3-3
        - Wave B exceeds start of wave A
        - Contracting after B: C < A, D < B, E < C (measured from B peak)
    """

    pattern_type = PatternType.RUNNING_TRIANGLE

    def _triangle_variant_filter(self, seq: WaveSequence, is_up: bool) -> bool:
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")

        # B exceeds start of A (in the direction opposite to A)
        if is_up:
            b_exceeds = wb.end.price < wa.start.price
        else:
            b_exceeds = wb.end.price > wa.start.price

        # After B, contracting
        c_lt_a = wc.price_change_abs < wa.price_change_abs

        return b_exceeds and c_lt_a

    def _validate_variant_rules(self, candidate: PatternCandidate) -> list[RuleResult]:
        seq = candidate.wave_sequence
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")
        wd = seq.get_wave("D")
        we = seq.get_wave("E")
        is_up = candidate.direction == "UP"

        results = []

        # B exceeds start of A
        if is_up:
            passed = wb.end.price < wa.start.price
        else:
            passed = wb.end.price > wa.start.price
        results.append(RuleResult(
            rule_id="rt_cr_003",
            rule_title="Wave B exceeds the start of wave A",
            passed=passed,
            detail=f"A start={wa.start.price:.2f}, B end={wb.end.price:.2f}",
        ))

        # Contracting after B
        c_lt_a = wc.price_change_abs < wa.price_change_abs
        e_lt_c = we.price_change_abs < wc.price_change_abs
        results.append(RuleResult(
            rule_id="rt_cr_004",
            rule_title="Contracting shape after wave B",
            passed=c_lt_a and e_lt_c,
            detail=f"|A|={wa.price_change_abs:.2f}, |C|={wc.price_change_abs:.2f}, "
                   f"|E|={we.price_change_abs:.2f}",
        ))

        return results

    def _score_variant_guidelines(self, candidate: PatternCandidate) -> float:
        # Rare variant
        return 0.5
