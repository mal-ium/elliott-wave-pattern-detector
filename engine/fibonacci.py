"""Fibonacci ratio calculator for Elliott Wave analysis."""

from __future__ import annotations

from dataclasses import dataclass

from config import FIBONACCI_RATIOS, FIBONACCI_TOLERANCE
from models.wave import WaveSegment, WaveSequence


@dataclass
class FibonacciResult:
    """Result of a Fibonacci ratio check between two waves."""

    wave_a_label: str
    wave_b_label: str
    actual_ratio: float
    nearest_fib: float
    deviation: float  # absolute distance to nearest fib ratio
    is_match: bool  # within tolerance


def nearest_fibonacci(ratio: float) -> tuple[float, float]:
    """Find the nearest Fibonacci ratio and the deviation."""
    best_fib = min(FIBONACCI_RATIOS, key=lambda f: abs(ratio - f))
    return best_fib, abs(ratio - best_fib)


def check_retracement(
    wave: WaveSegment,
    previous_wave: WaveSegment,
) -> FibonacciResult:
    """
    Check how closely a wave retraces the previous wave
    relative to standard Fibonacci ratios.
    """
    ratio = wave.ratio_of(previous_wave)
    best_fib, deviation = nearest_fibonacci(ratio)
    return FibonacciResult(
        wave_a_label=previous_wave.label,
        wave_b_label=wave.label,
        actual_ratio=ratio,
        nearest_fib=best_fib,
        deviation=deviation,
        is_match=deviation <= FIBONACCI_TOLERANCE,
    )


def check_extension(
    wave: WaveSegment,
    reference_wave: WaveSegment,
) -> FibonacciResult:
    """
    Check how closely a wave extends beyond the reference wave
    relative to Fibonacci extension ratios (1.0, 1.618, 2.618, …).
    """
    ratio = wave.ratio_of(reference_wave)
    best_fib, deviation = nearest_fibonacci(ratio)
    return FibonacciResult(
        wave_a_label=reference_wave.label,
        wave_b_label=wave.label,
        actual_ratio=ratio,
        nearest_fib=best_fib,
        deviation=deviation,
        is_match=deviation <= FIBONACCI_TOLERANCE,
    )


def score_impulse_fibonacci(seq: WaveSequence) -> float:
    """
    Calculate a Fibonacci score for a 5-wave impulse pattern.

    Checks:
        - Wave 2 retracement of Wave 1 (ideal: .382, .500, .618)
        - Wave 3 extension of Wave 1 (ideal: 1.618, 2.618)
        - Wave 4 retracement of Wave 3 (ideal: .236, .382)
        - Wave 5 extension of Wave 1 (ideal: .618, 1.000, 1.618)
    """
    w1 = seq.get_wave("1")
    w2 = seq.get_wave("2")
    w3 = seq.get_wave("3")
    w4 = seq.get_wave("4")
    w5 = seq.get_wave("5")

    if not all([w1, w2, w3, w4, w5]):
        return 0.0

    checks = [
        check_retracement(w2, w1),
        check_extension(w3, w1),
        check_retracement(w4, w3),
        check_extension(w5, w1),
    ]

    return _score_from_results(checks)


def score_zigzag_fibonacci(seq: WaveSequence) -> float:
    """
    Calculate a Fibonacci score for a Zigzag (A-B-C).

    Checks:
        - Wave B retracement of Wave A (ideal: .382, .500, .618)
        - Wave C extension of Wave A (ideal: 1.000, 1.618)
    """
    wa = seq.get_wave("A")
    wb = seq.get_wave("B")
    wc = seq.get_wave("C")

    if not all([wa, wb, wc]):
        return 0.0

    checks = [
        check_retracement(wb, wa),
        check_extension(wc, wa),
    ]

    return _score_from_results(checks)


def score_flat_fibonacci(seq: WaveSequence) -> float:
    """
    Calculate a Fibonacci score for a Flat (A-B-C).

    Checks:
        - Wave B retracement of Wave A (ideal: ~1.0 for regular, >1.0 for expanded)
        - Wave C extension of Wave A (ideal: 1.000, 1.618)
    """
    wa = seq.get_wave("A")
    wb = seq.get_wave("B")
    wc = seq.get_wave("C")

    if not all([wa, wb, wc]):
        return 0.0

    checks = [
        check_retracement(wb, wa),
        check_extension(wc, wa),
    ]

    return _score_from_results(checks)


def _score_from_results(results: list[FibonacciResult]) -> float:
    """Convert a list of Fibonacci check results into a 0–1 score."""
    if not results:
        return 0.0

    total = 0.0
    for r in results:
        # Score each check: 1.0 if perfect, decays linearly to 0 at deviation=0.2
        max_deviation = 0.20
        score = max(0.0, 1.0 - r.deviation / max_deviation)
        total += score

    return total / len(results)
