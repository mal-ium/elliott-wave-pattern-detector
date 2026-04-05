"""Impulse wave (5-3-5-3-5) detector."""

from __future__ import annotations

from models.wave import WaveDegree, WavePoint, WaveSequence
from models.pattern import PatternCandidate, PatternType, RuleResult
from engine.fibonacci import score_impulse_fibonacci
from patterns.base import BasePatternDetector


class ImpulseDetector(BasePatternDetector):
    """
    Detects 5-wave impulse patterns.

    Cardinal rules:
        1. Wave 2 never retraces beyond start of wave 1
        2. Wave 3 extends beyond end of wave 1
        3. Wave 3 is never the shortest of 1, 3, 5
        4. Wave 4 never enters price territory of wave 1
        5. Subdivision: 5-3-5-3-5
    """

    pattern_type = PatternType.IMPULSE
    required_points = 6  # 5 waves = 6 swing points

    LABELS = ["1", "2", "3", "4", "5"]

    def detect(
        self,
        swings: list[WavePoint],
        degree: WaveDegree | None = None,
    ) -> list[PatternCandidate]:
        candidates: list[PatternCandidate] = []

        for window in self.sliding_windows(swings, self.required_points):
            # Determine direction from first two points
            if window[1].price > window[0].price:
                direction = "UP"
                # UP impulse: points alternate low-high-low-high-low-high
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

        # Rule 1: Wave 2 never retraces beyond start of wave 1
        if is_up:
            passed = w2.end.price > w1.start.price
        else:
            passed = w2.end.price < w1.start.price
        results.append(RuleResult(
            rule_id="impulse_cr_001",
            rule_title="Wave 2 never retraces beyond start of wave 1",
            passed=passed,
            detail=f"W1 start={w1.start.price:.2f}, W2 end={w2.end.price:.2f}",
        ))

        # Rule 2: Wave 3 extends beyond end of wave 1
        if is_up:
            passed = w3.end.price > w1.end.price
        else:
            passed = w3.end.price < w1.end.price
        results.append(RuleResult(
            rule_id="impulse_cr_002",
            rule_title="Wave 3 extends beyond end of wave 1",
            passed=passed,
            detail=f"W1 end={w1.end.price:.2f}, W3 end={w3.end.price:.2f}",
        ))

        # Rule 3: Wave 3 is never the shortest
        len1 = w1.price_change_abs
        len3 = w3.price_change_abs
        len5 = w5.price_change_abs
        passed = not (len3 < len1 and len3 < len5)
        results.append(RuleResult(
            rule_id="impulse_cr_003",
            rule_title="Wave 3 is never the shortest among 1, 3, 5",
            passed=passed,
            detail=f"|W1|={len1:.2f}, |W3|={len3:.2f}, |W5|={len5:.2f}",
        ))

        # Rule 4: Wave 4 never enters price territory of wave 1
        if is_up:
            passed = w4.end.price > w1.end.price
        else:
            passed = w4.end.price < w1.end.price
        results.append(RuleResult(
            rule_id="impulse_cr_004",
            rule_title="Wave 4 never enters price territory of wave 1",
            passed=passed,
            detail=f"W1 end={w1.end.price:.2f}, W4 end={w4.end.price:.2f}",
        ))

        return results

    def score_guidelines(
        self,
        candidate: PatternCandidate,
    ) -> float:
        seq = candidate.wave_sequence
        w1 = seq.get_wave("1")
        w2 = seq.get_wave("2")
        w3 = seq.get_wave("3")
        w4 = seq.get_wave("4")
        w5 = seq.get_wave("5")

        score = 0.0
        checks = 0

        # Guideline 1: Wave 3 is the longest wave
        checks += 1
        if w3.price_change_abs >= w1.price_change_abs and w3.price_change_abs >= w5.price_change_abs:
            score += 1.0

        # Guideline 2: Wave 2 retraces 50%–61.8% of wave 1
        checks += 1
        retrace_2 = w2.ratio_of(w1)
        if 0.382 <= retrace_2 <= 0.786:
            score += 1.0
        elif 0.236 <= retrace_2 <= 0.90:
            score += 0.5

        # Guideline 3: Wave 4 retraces 23.6%–38.2% of wave 3
        checks += 1
        retrace_4 = w4.ratio_of(w3)
        if 0.236 <= retrace_4 <= 0.50:
            score += 1.0
        elif 0.15 <= retrace_4 <= 0.618:
            score += 0.5

        # Guideline 4: Alternation — wave 2 and wave 4 differ in depth
        checks += 1
        if abs(retrace_2 - retrace_4) > 0.10:
            score += 1.0
        else:
            score += 0.3

        # Guideline 5: One wave is extended (significantly longer than others)
        checks += 1
        lengths = [w1.price_change_abs, w3.price_change_abs, w5.price_change_abs]
        max_len = max(lengths)
        if max_len > 1.5 * sorted(lengths)[1]:
            score += 1.0
        else:
            score += 0.3

        # Guideline 6: Wave 5 ~ wave 1 in length (unless extended)
        checks += 1
        ratio_5_1 = w5.ratio_of(w1)
        if 0.618 <= ratio_5_1 <= 1.618:
            score += 1.0
        elif 0.382 <= ratio_5_1 <= 2.618:
            score += 0.5

        return score / checks if checks > 0 else 0.0

    def score_fibonacci(
        self,
        candidate: PatternCandidate,
    ) -> float:
        return score_impulse_fibonacci(candidate.wave_sequence)

    # ── Shape validation helpers ──────────────────────────────────────

    @staticmethod
    def _is_valid_shape_up(pts: list[WavePoint]) -> bool:
        """Check basic up-impulse shape: higher high at 3 and 5, wave pattern."""
        # pts: [start_low, w1_high, w2_low, w3_high, w4_low, w5_high]
        p0, p1, p2, p3, p4, p5 = [p.price for p in pts]
        return (
            p1 > p0  # wave 1 up
            and p2 < p1  # wave 2 down
            and p3 > p1  # wave 3 up, higher than wave 1 end
            and p4 < p3  # wave 4 down
            and p5 > p4  # wave 5 up
        )

    @staticmethod
    def _is_valid_shape_down(pts: list[WavePoint]) -> bool:
        """Check basic down-impulse shape."""
        p0, p1, p2, p3, p4, p5 = [p.price for p in pts]
        return (
            p1 < p0  # wave 1 down
            and p2 > p1  # wave 2 up
            and p3 < p1  # wave 3 down, lower than wave 1 end
            and p4 > p3  # wave 4 up
            and p5 < p4  # wave 5 down
        )
