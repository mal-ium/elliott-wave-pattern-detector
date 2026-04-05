"""Combination (Double/Triple Three) detectors — 8 types of W-X-Y and W-X-Y-X-Z."""

from __future__ import annotations

import logging

from models.wave import WaveDegree, WavePoint, WaveSequence
from models.pattern import PatternCandidate, PatternType, RuleResult
from engine.fibonacci import check_retracement, _score_from_results
from patterns.base import BasePatternDetector

logger = logging.getLogger(__name__)


class _BaseDoubleComboDetector(BasePatternDetector):
    """
    Base for double combinations (W-X-Y).

    A double combination consists of two corrective patterns (W and Y)
    connected by a corrective X wave. The overall structure is sideways.
    """

    required_points = 4  # W, X, Y → 4 points at top level
    LABELS = ["W", "X", "Y"]

    # Subclasses define which component types W and Y should be
    w_type: str = ""  # "zigzag" | "flat"
    y_type: str = ""  # "flat" | "triangle"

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

            if not self._is_valid_combo_shape(window, direction == "UP"):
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
        ww = seq.get_wave("W")
        wx = seq.get_wave("X")
        wy = seq.get_wave("Y")
        is_up = candidate.direction == "UP"

        results = []

        # Rule: X wave is corrective (doesn't fully retrace W)
        if is_up:
            passed = wx.end.price > ww.start.price
        else:
            passed = wx.end.price < ww.start.price
        results.append(RuleResult(
            rule_id=f"{self._rule_prefix}_cr_002",
            rule_title="X is a corrective wave separating W and Y",
            passed=passed,
            detail=f"W start={ww.start.price:.2f}, X end={wx.end.price:.2f}",
        ))

        # Rule: Overall sideways — Y doesn't extend massively beyond W
        # Combinations are sideways corrections, not sharp
        y_w_ratio = wy.price_change_abs / max(ww.price_change_abs, 1e-10)
        # Relaxed check: Y shouldn't be more than 2.5x W (it's sideways, not trending)
        results.append(RuleResult(
            rule_id=f"{self._rule_prefix}_cr_003",
            rule_title="Combination is sideways (Y not excessively beyond W)",
            passed=y_w_ratio < 2.5,
            detail=f"Y/W ratio={y_w_ratio:.3f}",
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

        # Guideline: Sideways — extends time rather than price
        checks += 1
        if wy.duration_bars > 0 and ww.duration_bars > 0:
            time_ratio = wy.duration_bars / ww.duration_bars
            if 0.5 <= time_ratio <= 2.0:
                score += 1.0
            else:
                score += 0.3
        else:
            score += 0.3

        # Guideline: X is relatively shallow
        checks += 1
        x_retrace = wx.ratio_of(ww)
        if x_retrace < 0.618:
            score += 1.0
        elif x_retrace < 0.786:
            score += 0.5
        else:
            score += 0.2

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
            check_retracement(wy, wx),
        ]
        return _score_from_results(checks)

    @property
    def _rule_prefix(self) -> str:
        return "combo"

    @staticmethod
    def _is_valid_combo_shape(pts: list[WavePoint], is_up: bool) -> bool:
        p0, p1, p2, p3 = [p.price for p in pts]
        if is_up:
            return p1 > p0 and p2 < p1 and p3 > p2
        else:
            return p1 < p0 and p2 > p1 and p3 < p2


class _BaseTripleComboDetector(BasePatternDetector):
    """
    Base for triple combinations (W-X-Y-X-Z).

    Three corrective patterns connected by two X waves.
    """

    required_points = 6  # W, X1, Y, X2, Z → 6 points
    LABELS = ["W", "X1", "Y", "X2", "Z"]

    w_type: str = ""
    y_type: str = ""
    z_type: str = ""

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

            if not self._is_valid_triple_shape(window, direction == "UP"):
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
        ww = seq.get_wave("W")
        wx1 = seq.get_wave("X1")
        wy = seq.get_wave("Y")
        wx2 = seq.get_wave("X2")
        wz = seq.get_wave("Z")
        is_up = candidate.direction == "UP"

        results = []

        # Rule: X waves are corrective (don't fully retrace)
        if is_up:
            x1_ok = wx1.end.price > ww.start.price
            x2_ok = wx2.end.price > wy.start.price
        else:
            x1_ok = wx1.end.price < ww.start.price
            x2_ok = wx2.end.price < wy.start.price
        results.append(RuleResult(
            rule_id=f"{self._rule_prefix}_cr_002",
            rule_title="X waves are corrective",
            passed=x1_ok and x2_ok,
            detail=f"X1 ok={x1_ok}, X2 ok={x2_ok}",
        ))

        # Rule: Overall sideways
        total_range = abs(wz.end.price - ww.start.price)
        w_range = ww.price_change_abs
        sideways = total_range < 3.0 * w_range if w_range > 0 else True
        results.append(RuleResult(
            rule_id=f"{self._rule_prefix}_cr_003",
            rule_title="Triple combination is sideways",
            passed=sideways,
            detail=f"total_range={total_range:.2f}, W range={w_range:.2f}",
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

        # Guideline: X waves are shallow
        checks += 1
        x1_r = wx1.ratio_of(ww)
        x2_r = wx2.ratio_of(wy)
        if x1_r < 0.618 and x2_r < 0.618:
            score += 1.0
        elif x1_r < 0.786 and x2_r < 0.786:
            score += 0.5
        else:
            score += 0.2

        # Guideline: Extended sideways correction (time)
        checks += 1
        total_bars = wz.end.index - ww.start.index
        w_bars = ww.duration_bars
        if w_bars > 0 and total_bars > 3 * w_bars:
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
        wx1 = seq.get_wave("X1")
        wy = seq.get_wave("Y")
        wx2 = seq.get_wave("X2")

        checks = [
            check_retracement(wx1, ww),
            check_retracement(wy, wx1),
            check_retracement(wx2, wy),
        ]
        return _score_from_results(checks)

    @property
    def _rule_prefix(self) -> str:
        return "tcombo"

    @staticmethod
    def _is_valid_triple_shape(pts: list[WavePoint], is_up: bool) -> bool:
        p = [pt.price for pt in pts]
        if is_up:
            return (
                p[1] > p[0]  # W
                and p[2] < p[1]  # X1
                and p[3] > p[2]  # Y
                and p[4] < p[3]  # X2
                and p[5] > p[4]  # Z
            )
        else:
            return (
                p[1] < p[0]
                and p[2] > p[1]
                and p[3] < p[2]
                and p[4] > p[3]
                and p[5] < p[4]
            )


# ═══════════════════════════════════════════════════════════════════════
# Double Combinations (W-X-Y) — 4 types
# ═══════════════════════════════════════════════════════════════════════


class ComboZigzagFlatDetector(_BaseDoubleComboDetector):
    """Zigzag + Flat (W-X-Y): W is a zigzag, Y is a flat."""

    pattern_type = PatternType.COMBO_ZIGZAG_FLAT
    w_type = "zigzag"
    y_type = "flat"

    @property
    def _rule_prefix(self) -> str:
        return "czf"


class ComboZigzagTriangleDetector(_BaseDoubleComboDetector):
    """Zigzag + Triangle (W-X-Y): W is a zigzag, Y is a triangle."""

    pattern_type = PatternType.COMBO_ZIGZAG_TRIANGLE
    w_type = "zigzag"
    y_type = "triangle"

    @property
    def _rule_prefix(self) -> str:
        return "czt"


class ComboFlatFlatDetector(_BaseDoubleComboDetector):
    """Flat + Flat (W-X-Y): both W and Y are flats."""

    pattern_type = PatternType.COMBO_FLAT_FLAT
    w_type = "flat"
    y_type = "flat"

    @property
    def _rule_prefix(self) -> str:
        return "cff"


class ComboFlatTriangleDetector(_BaseDoubleComboDetector):
    """Flat + Triangle (W-X-Y): W is a flat, Y is a triangle."""

    pattern_type = PatternType.COMBO_FLAT_TRIANGLE
    w_type = "flat"
    y_type = "triangle"

    @property
    def _rule_prefix(self) -> str:
        return "cft"


# ═══════════════════════════════════════════════════════════════════════
# Triple Combinations (W-X-Y-X-Z) — 4 types
# ═══════════════════════════════════════════════════════════════════════


class ComboZigzagFlatFlatDetector(_BaseTripleComboDetector):
    """Zigzag + Flat + Flat (W-X-Y-X-Z)."""

    pattern_type = PatternType.COMBO_ZIGZAG_FLAT_FLAT
    w_type = "zigzag"
    y_type = "flat"
    z_type = "flat"

    @property
    def _rule_prefix(self) -> str:
        return "czff"


class ComboZigzagFlatTriangleDetector(_BaseTripleComboDetector):
    """Zigzag + Flat + Triangle (W-X-Y-X-Z)."""

    pattern_type = PatternType.COMBO_ZIGZAG_FLAT_TRIANGLE
    w_type = "zigzag"
    y_type = "flat"
    z_type = "triangle"

    @property
    def _rule_prefix(self) -> str:
        return "czft"


class ComboFlatFlatFlatDetector(_BaseTripleComboDetector):
    """Flat + Flat + Flat (W-X-Y-X-Z)."""

    pattern_type = PatternType.COMBO_FLAT_FLAT_FLAT
    w_type = "flat"
    y_type = "flat"
    z_type = "flat"

    @property
    def _rule_prefix(self) -> str:
        return "cfff"


class ComboFlatFlatTriangleDetector(_BaseTripleComboDetector):
    """Flat + Flat + Triangle (W-X-Y-X-Z)."""

    pattern_type = PatternType.COMBO_FLAT_FLAT_TRIANGLE
    w_type = "flat"
    y_type = "flat"
    z_type = "triangle"

    @property
    def _rule_prefix(self) -> str:
        return "cfft"
