"""Ending Diagonal (3-3-3-3-3) detector — appears only in wave 5 or wave C."""

from __future__ import annotations

from models.wave import WaveDegree, WavePoint, WaveSequence
from models.pattern import PatternCandidate, PatternType, RuleResult
from engine.fibonacci import check_retracement, _score_from_results
from patterns.base import BasePatternDetector


class EndingDiagonalDetector(BasePatternDetector):
    """
    Detects ending diagonal patterns (wedge shape).

    Cardinal rules:
        1. Subdivides 3-3-3-3-3
        2. Wave 4 overlaps wave 1 price territory
        3. Wave 3 is never the shortest of 1, 3, 5
        4. No reactionary wave fully retraces the preceding actionary wave
        5. Appears in wave 5 or wave C position only (checked externally)
    """

    pattern_type = PatternType.ENDING_DIAGONAL
    required_points = 6

    LABELS = ["1", "2", "3", "4", "5"]

    def detect(
        self,
        swings: list[WavePoint],
        degree: WaveDegree | None = None,
    ) -> list[PatternCandidate]:
        candidates: list[PatternCandidate] = []

        for window in self.sliding_windows(swings, self.required_points):
            if window[1].price > window[0].price:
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
        w1 = seq.get_wave("1")
        w2 = seq.get_wave("2")
        w3 = seq.get_wave("3")
        w4 = seq.get_wave("4")
        w5 = seq.get_wave("5")
        is_up = candidate.direction == "UP"

        results: list[RuleResult] = []

        # Rule 1: Wave 4 overlaps wave 1 price territory
        if is_up:
            passed = w4.end.price < w1.end.price  # w4 low goes into w1 range
        else:
            passed = w4.end.price > w1.end.price
        results.append(RuleResult(
            rule_id="ed_cr_002",
            rule_title="Wave 4 must overlap wave 1 price territory",
            passed=passed,
            detail=f"W1 end={w1.end.price:.2f}, W4 end={w4.end.price:.2f}",
        ))

        # Rule 2: Wave 3 is never the shortest
        len1 = w1.price_change_abs
        len3 = w3.price_change_abs
        len5 = w5.price_change_abs
        passed = not (len3 < len1 and len3 < len5)
        results.append(RuleResult(
            rule_id="ed_cr_003",
            rule_title="Wave 3 is never the shortest among 1, 3, 5",
            passed=passed,
            detail=f"|W1|={len1:.2f}, |W3|={len3:.2f}, |W5|={len5:.2f}",
        ))

        # Rule 3: No reactionary wave fully retraces preceding actionary wave
        # Wave 2 must not retrace past wave 1 start
        if is_up:
            w2_ok = w2.end.price > w1.start.price
            w4_ok = w4.end.price > w3.start.price
        else:
            w2_ok = w2.end.price < w1.start.price
            w4_ok = w4.end.price < w3.start.price
        passed = w2_ok and w4_ok
        results.append(RuleResult(
            rule_id="ed_cr_004",
            rule_title="No reactionary wave fully retraces preceding actionary wave",
            passed=passed,
            detail=f"W2 ok={w2_ok}, W4 ok={w4_ok}",
        ))

        # Rule 4: Contracting shape — each actionary wave shorter than predecessor
        # Most common form: 1 > 3 > 5 and 2 > 4
        contracting = (len1 > len3 > len5) and (w2.price_change_abs > w4.price_change_abs)
        # Expanding form also valid but rare: 1 < 3 < 5
        expanding = (len1 < len3 < len5) and (w2.price_change_abs < w4.price_change_abs)
        passed = contracting or expanding
        results.append(RuleResult(
            rule_id="ed_cr_006",
            rule_title="Diagonal must be contracting or expanding",
            passed=passed,
            detail=f"contracting={contracting}, expanding={expanding}",
        ))

        return results

    def score_guidelines(
        self,
        candidate: PatternCandidate,
    ) -> float:
        seq = candidate.wave_sequence
        w1 = seq.get_wave("1")
        w3 = seq.get_wave("3")
        w5 = seq.get_wave("5")
        w2 = seq.get_wave("2")
        w4 = seq.get_wave("4")

        score = 0.0
        checks = 0

        # Guideline 1: Contracting form is more common
        checks += 1
        if w1.price_change_abs > w3.price_change_abs > w5.price_change_abs:
            score += 1.0
        else:
            score += 0.3

        # Guideline 2: Wedge shape — converging trendlines
        checks += 1
        if w2.price_change_abs > w4.price_change_abs:
            score += 1.0
        else:
            score += 0.3

        # Guideline 3: Wave 5 often ends near or beyond 1-3 trendline
        # Approximate: w5 end should be in the vicinity of the w1-w3 trend
        checks += 1
        # Simple proxy: w5 shorter than w3
        if w5.price_change_abs < w3.price_change_abs:
            score += 1.0
        else:
            score += 0.5

        return score / checks if checks > 0 else 0.0

    def score_fibonacci(
        self,
        candidate: PatternCandidate,
    ) -> float:
        seq = candidate.wave_sequence
        w1 = seq.get_wave("1")
        w2 = seq.get_wave("2")
        w3 = seq.get_wave("3")
        w4 = seq.get_wave("4")
        w5 = seq.get_wave("5")

        checks = [
            check_retracement(w2, w1),
            check_retracement(w3, w2),
            check_retracement(w4, w3),
            check_retracement(w5, w4),
        ]
        return _score_from_results(checks)

    # ── Shape validation ──────────────────────────────────────────────

    @staticmethod
    def _is_valid_shape_up(pts: list[WavePoint]) -> bool:
        p0, p1, p2, p3, p4, p5 = [p.price for p in pts]
        return (
            p1 > p0      # wave 1 up
            and p2 < p1   # wave 2 down
            and p3 > p2   # wave 3 up
            and p4 < p3   # wave 4 down
            and p4 < p1   # wave 4 overlaps wave 1 (key diagonal trait)
            and p5 > p4   # wave 5 up
        )

    @staticmethod
    def _is_valid_shape_down(pts: list[WavePoint]) -> bool:
        p0, p1, p2, p3, p4, p5 = [p.price for p in pts]
        return (
            p1 < p0
            and p2 > p1
            and p3 < p2
            and p4 > p3
            and p4 > p1   # overlap
            and p5 < p4
        )
