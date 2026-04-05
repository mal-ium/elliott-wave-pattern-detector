"""Zigzag family detectors — Single (5-3-5), Double (W-X-Y), Triple (W-X-Y-X-Z)."""

from __future__ import annotations

import logging

from models.wave import WaveDegree, WavePoint, WaveSequence
from models.pattern import PatternCandidate, PatternType, RuleResult
from engine.fibonacci import score_zigzag_fibonacci, check_retracement, check_extension, _score_from_results
from patterns.base import BasePatternDetector

logger = logging.getLogger(__name__)


class ZigzagDetector(BasePatternDetector):
    """
    Detects single Zigzag (A-B-C) with subdivision 5-3-5.

    Cardinal rules:
        1. Subdivides 5-3-5 (A motive, B corrective, C motive)
        2. Wave B cannot retrace beyond the start of wave A
        3. Wave C must move beyond the end of wave A
    """

    pattern_type = PatternType.ZIGZAG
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
                # Downward correction: A down, B up, C down
                # Actually A goes up first? No — zigzag direction:
                # If first move is up → upward zigzag (correction in up direction)
                direction = "UP"
                if not self._is_valid_shape_up(window):
                    continue
            elif window[1].price < window[0].price:
                direction = "DOWN"
                if not self._is_valid_shape_down(window):
                    continue
            else:
                continue

            seq = self.build_wave_sequence(window, self.LABELS, degree)
            candidates.append(
                PatternCandidate(
                    pattern_type=self.pattern_type,
                    wave_sequence=seq,
                    degree=degree,
                    direction=direction,
                )
            )

        return candidates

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

        # Rule 1: Wave B cannot retrace beyond start of wave A
        if is_up:
            passed = wb.end.price > wa.start.price
        else:
            passed = wb.end.price < wa.start.price
        results.append(RuleResult(
            rule_id="zz_cr_002",
            rule_title="Wave B cannot retrace beyond start of wave A",
            passed=passed,
            detail=f"A start={wa.start.price:.2f}, B end={wb.end.price:.2f}",
        ))

        # Rule 2: Wave C must move beyond the end of wave A
        if is_up:
            passed = wc.end.price > wa.end.price
        else:
            passed = wc.end.price < wa.end.price
        results.append(RuleResult(
            rule_id="zz_cr_003",
            rule_title="Wave C must move beyond the end of wave A",
            passed=passed,
            detail=f"A end={wa.end.price:.2f}, C end={wc.end.price:.2f}",
        ))

        return results

    def score_guidelines(
        self,
        candidate: PatternCandidate,
    ) -> float:
        seq = candidate.wave_sequence
        wa = seq.get_wave("A")
        wb = seq.get_wave("B")
        wc = seq.get_wave("C")

        score = 0.0
        checks = 0

        # Guideline 1: Wave B retraces 38.2%–61.8% of wave A
        checks += 1
        retrace_b = wb.ratio_of(wa)
        if 0.382 <= retrace_b <= 0.618:
            score += 1.0
        elif 0.236 <= retrace_b <= 0.786:
            score += 0.5

        # Guideline 2: Wave C ~ wave A in length, or 1.618x
        checks += 1
        ratio_c_a = wc.ratio_of(wa)
        if 0.85 <= ratio_c_a <= 1.15:
            score += 1.0  # C ≈ A
        elif 1.5 <= ratio_c_a <= 1.75:
            score += 1.0  # C ≈ 1.618 × A
        elif 0.618 <= ratio_c_a <= 2.618:
            score += 0.5

        # Guideline 3: Sharp correction (wave A is steep)
        checks += 1
        if wa.duration_bars > 0:
            steepness = wa.price_change_abs / wa.duration_bars
            if steepness > 0:
                score += 0.7  # hard to quantify, give partial credit
        else:
            score += 0.3

        return score / checks if checks > 0 else 0.0

    def score_fibonacci(
        self,
        candidate: PatternCandidate,
    ) -> float:
        return score_zigzag_fibonacci(candidate.wave_sequence)

    # ── Shape validation ──────────────────────────────────────────────

    @staticmethod
    def _is_valid_shape_up(pts: list[WavePoint]) -> bool:
        """Upward zigzag: A up, B down, C up."""
        p0, p1, p2, p3 = [p.price for p in pts]
        return (
            p1 > p0      # A up
            and p2 < p1   # B down
            and p2 > p0   # B doesn't retrace past A start
            and p3 > p1   # C extends beyond A end
        )

    @staticmethod
    def _is_valid_shape_down(pts: list[WavePoint]) -> bool:
        """Downward zigzag: A down, B up, C down."""
        p0, p1, p2, p3 = [p.price for p in pts]
        return (
            p1 < p0      # A down
            and p2 > p1   # B up
            and p2 < p0   # B doesn't retrace past A start
            and p3 < p1   # C extends beyond A end
        )


class DoubleZigzagDetector(BasePatternDetector):
    """
    Detects Double Zigzag (W-X-Y) where W and Y are zigzags connected by X.

    Cardinal rules:
        1. W and Y are each complete zigzags
        2. X is a corrective pattern connecting W and Y
        3. Y must move beyond the end of W
    """

    pattern_type = PatternType.DOUBLE_ZIGZAG
    required_points = 8  # W(4pts) + X(shared) + Y(shared) → 3+1+3+1 = 8

    # W spans pts[0..3], X spans pts[3..4], Y spans pts[4..7]
    LABELS = ["W.A", "W.B", "W.C", "X", "Y.A", "Y.B", "Y.C"]

    def detect(
        self,
        swings: list[WavePoint],
        degree: WaveDegree | None = None,
    ) -> list[PatternCandidate]:
        candidates: list[PatternCandidate] = []

        for window in self.sliding_windows(swings, self.required_points):
            if window[1].price > window[0].price:
                direction = "UP"
                if not self._is_valid_shape(window, up=True):
                    continue
            elif window[1].price < window[0].price:
                direction = "DOWN"
                if not self._is_valid_shape(window, up=False):
                    continue
            else:
                continue

            # Build as W-X-Y with 3 top-level segments
            w_pts = window[0:4]
            x_start = window[3]
            x_end = window[4]
            y_pts = window[4:8]

            w_seq = BasePatternDetector.build_wave_sequence(w_pts, ["A", "B", "C"], degree)
            y_seq = BasePatternDetector.build_wave_sequence(y_pts, ["A", "B", "C"], degree)

            # Top-level sequence: W, X, Y (each as a single segment for scoring)
            top_labels = ["W", "X", "Y"]
            top_points = [window[0], window[3], window[4], window[7]]
            top_seq = BasePatternDetector.build_wave_sequence(top_points, top_labels, degree)

            candidates.append(
                PatternCandidate(
                    pattern_type=self.pattern_type,
                    wave_sequence=top_seq,
                    degree=degree,
                    direction=direction,
                )
            )

        return candidates

    def validate_cardinal_rules(
        self,
        candidate: PatternCandidate,
    ) -> list[RuleResult]:
        seq = candidate.wave_sequence
        ww = seq.get_wave("W")
        wx = seq.get_wave("X")
        wy = seq.get_wave("Y")
        is_up = candidate.direction == "UP"

        results: list[RuleResult] = []

        # Rule 1: X wave is a corrective retracement (doesn't retrace all of W)
        if is_up:
            passed = wx.end.price > ww.start.price
        else:
            passed = wx.end.price < ww.start.price
        results.append(RuleResult(
            rule_id="dzz_cr_002",
            rule_title="X wave doesn't retrace all of W",
            passed=passed,
            detail=f"W start={ww.start.price:.2f}, X end={wx.end.price:.2f}",
        ))

        # Rule 2: Y must move beyond the end of W
        if is_up:
            passed = wy.end.price > ww.end.price
        else:
            passed = wy.end.price < ww.end.price
        results.append(RuleResult(
            rule_id="dzz_cr_003",
            rule_title="Y must move beyond the end of W",
            passed=passed,
            detail=f"W end={ww.end.price:.2f}, Y end={wy.end.price:.2f}",
        ))

        return results

    def score_guidelines(
        self,
        candidate: PatternCandidate,
    ) -> float:
        seq = candidate.wave_sequence
        ww = seq.get_wave("W")
        wx = seq.get_wave("X")
        wy = seq.get_wave("Y")

        score = 0.0
        checks = 0

        # Guideline 1: X is a shallow retracement of W
        checks += 1
        x_retrace = wx.ratio_of(ww)
        if 0.236 <= x_retrace <= 0.618:
            score += 1.0
        elif x_retrace < 0.786:
            score += 0.5

        # Guideline 2: W and Y roughly equal in length
        checks += 1
        ratio = wy.ratio_of(ww)
        if 0.618 <= ratio <= 1.618:
            score += 1.0
        else:
            score += 0.3

        return score / checks if checks > 0 else 0.0

    def score_fibonacci(
        self,
        candidate: PatternCandidate,
    ) -> float:
        seq = candidate.wave_sequence
        ww = seq.get_wave("W")
        wx = seq.get_wave("X")
        wy = seq.get_wave("Y")

        checks = [
            check_retracement(wx, ww),
            check_extension(wy, ww),
        ]
        return _score_from_results(checks)

    @staticmethod
    def _is_valid_shape(pts: list[WavePoint], up: bool) -> bool:
        """Validate shape of double zigzag: two zigzag shapes connected by X."""
        p = [pt.price for pt in pts]
        if up:
            # W: up-down-up, X: down, Y: up-down-up
            return (
                p[1] > p[0] and p[2] < p[1] and p[3] > p[2]  # W zigzag up
                and p[4] < p[3]  # X down
                and p[5] > p[4] and p[6] < p[5] and p[7] > p[6]  # Y zigzag up
                and p[7] > p[3]  # Y end beyond W end
            )
        else:
            return (
                p[1] < p[0] and p[2] > p[1] and p[3] < p[2]
                and p[4] > p[3]
                and p[5] < p[4] and p[6] > p[5] and p[7] < p[6]
                and p[7] < p[3]
            )


class TripleZigzagDetector(BasePatternDetector):
    """
    Detects Triple Zigzag (W-X-Y-X-Z) where W, Y, Z are zigzags.

    Cardinal rules:
        1. W, Y, Z are each complete zigzags
        2. X waves are corrective
        3. Each successive zigzag extends beyond the previous
    """

    pattern_type = PatternType.TRIPLE_ZIGZAG
    required_points = 12  # W(4) + X(1) + Y(3) + X(1) + Z(3) = 12

    def detect(
        self,
        swings: list[WavePoint],
        degree: WaveDegree | None = None,
    ) -> list[PatternCandidate]:
        candidates: list[PatternCandidate] = []

        for window in self.sliding_windows(swings, self.required_points):
            if window[1].price > window[0].price:
                direction = "UP"
                if not self._is_valid_shape(window, up=True):
                    continue
            elif window[1].price < window[0].price:
                direction = "DOWN"
                if not self._is_valid_shape(window, up=False):
                    continue
            else:
                continue

            # Top-level: W, X1, Y, X2, Z
            top_labels = ["W", "X1", "Y", "X2", "Z"]
            top_points = [window[0], window[3], window[4], window[7], window[8], window[11]]
            top_seq = self.build_wave_sequence(top_points, top_labels, degree)

            candidates.append(
                PatternCandidate(
                    pattern_type=self.pattern_type,
                    wave_sequence=top_seq,
                    degree=degree,
                    direction=direction,
                )
            )

        return candidates

    def validate_cardinal_rules(
        self,
        candidate: PatternCandidate,
    ) -> list[RuleResult]:
        seq = candidate.wave_sequence
        ww = seq.get_wave("W")
        wy = seq.get_wave("Y")
        wz = seq.get_wave("Z")
        wx1 = seq.get_wave("X1")
        wx2 = seq.get_wave("X2")
        is_up = candidate.direction == "UP"

        results: list[RuleResult] = []

        # Rule 1: X waves don't fully retrace previous zigzag
        if is_up:
            x1_ok = wx1.end.price > ww.start.price
            x2_ok = wx2.end.price > wy.start.price
        else:
            x1_ok = wx1.end.price < ww.start.price
            x2_ok = wx2.end.price < wy.start.price
        results.append(RuleResult(
            rule_id="tzz_cr_002",
            rule_title="X waves are corrective (don't fully retrace)",
            passed=x1_ok and x2_ok,
            detail=f"X1 ok={x1_ok}, X2 ok={x2_ok}",
        ))

        # Rule 2: Each successive zigzag extends beyond previous
        if is_up:
            y_beyond = wy.end.price > ww.end.price
            z_beyond = wz.end.price > wy.end.price
        else:
            y_beyond = wy.end.price < ww.end.price
            z_beyond = wz.end.price < wy.end.price
        results.append(RuleResult(
            rule_id="tzz_cr_003",
            rule_title="Each successive zigzag extends beyond previous",
            passed=y_beyond and z_beyond,
            detail=f"Y beyond W={y_beyond}, Z beyond Y={z_beyond}",
        ))

        return results

    def score_guidelines(
        self,
        candidate: PatternCandidate,
    ) -> float:
        seq = candidate.wave_sequence
        ww = seq.get_wave("W")
        wx1 = seq.get_wave("X1")
        wy = seq.get_wave("Y")
        wx2 = seq.get_wave("X2")
        wz = seq.get_wave("Z")

        score = 0.0
        checks = 0

        # Guideline 1: X waves are shallow
        checks += 1
        x1_retrace = wx1.ratio_of(ww)
        x2_retrace = wx2.ratio_of(wy)
        if x1_retrace < 0.618 and x2_retrace < 0.618:
            score += 1.0
        elif x1_retrace < 0.786 and x2_retrace < 0.786:
            score += 0.5

        # Guideline 2: W, Y, Z roughly similar in length
        checks += 1
        lengths = [ww.price_change_abs, wy.price_change_abs, wz.price_change_abs]
        max_l, min_l = max(lengths), min(lengths)
        if min_l > 0 and max_l / min_l < 2.0:
            score += 1.0
        elif min_l > 0 and max_l / min_l < 3.0:
            score += 0.5

        return score / checks if checks > 0 else 0.0

    def score_fibonacci(
        self,
        candidate: PatternCandidate,
    ) -> float:
        seq = candidate.wave_sequence
        ww = seq.get_wave("W")
        wx1 = seq.get_wave("X1")
        wy = seq.get_wave("Y")
        wx2 = seq.get_wave("X2")
        wz = seq.get_wave("Z")

        checks = [
            check_retracement(wx1, ww),
            check_extension(wy, ww),
            check_retracement(wx2, wy),
            check_extension(wz, wy),
        ]
        return _score_from_results(checks)

    @staticmethod
    def _is_valid_shape(pts: list[WavePoint], up: bool) -> bool:
        p = [pt.price for pt in pts]
        if up:
            return (
                # W: zigzag up
                p[1] > p[0] and p[2] < p[1] and p[3] > p[2]
                # X1: down
                and p[4] < p[3]
                # Y: zigzag up
                and p[5] > p[4] and p[6] < p[5] and p[7] > p[6]
                # X2: down
                and p[8] < p[7]
                # Z: zigzag up
                and p[9] > p[8] and p[10] < p[9] and p[11] > p[10]
                # Progressive extension
                and p[7] > p[3] and p[11] > p[7]
            )
        else:
            return (
                p[1] < p[0] and p[2] > p[1] and p[3] < p[2]
                and p[4] > p[3]
                and p[5] < p[4] and p[6] > p[5] and p[7] < p[6]
                and p[8] > p[7]
                and p[9] < p[8] and p[10] > p[9] and p[11] < p[10]
                and p[7] < p[3] and p[11] < p[7]
            )
