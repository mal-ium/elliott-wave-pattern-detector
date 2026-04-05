"""Confidence scoring utilities for pattern matches."""

from __future__ import annotations

from typing import Iterable

from models.pattern import PatternMatch, PatternType, PatternCategory, PATTERN_CATEGORIES


# Bonus multipliers applied post-scoring to express prior likelihood
# (common patterns score higher, rare variants are penalized slightly)
PATTERN_PRIORS: dict[PatternType, float] = {
    # Motive
    PatternType.IMPULSE: 1.00,
    PatternType.ENDING_DIAGONAL: 0.90,
    PatternType.LEADING_DIAGONAL: 0.85,
    # Zigzag
    PatternType.ZIGZAG: 1.00,
    PatternType.DOUBLE_ZIGZAG: 0.85,
    PatternType.TRIPLE_ZIGZAG: 0.65,
    # Flat
    PatternType.REGULAR_FLAT: 0.95,
    PatternType.EXPANDED_FLAT: 1.00,  # most common flat
    PatternType.RUNNING_FLAT: 0.70,
    # Triangle
    PatternType.CONTRACTING_TRIANGLE: 1.00,
    PatternType.BARRIER_TRIANGLE: 0.75,
    PatternType.EXPANDING_TRIANGLE: 0.65,
    PatternType.RUNNING_TRIANGLE: 0.70,
    # Combinations
    PatternType.COMBO_ZIGZAG_FLAT: 0.80,
    PatternType.COMBO_ZIGZAG_TRIANGLE: 0.80,
    PatternType.COMBO_FLAT_FLAT: 0.75,
    PatternType.COMBO_FLAT_TRIANGLE: 0.75,
    PatternType.COMBO_ZIGZAG_FLAT_FLAT: 0.55,
    PatternType.COMBO_ZIGZAG_FLAT_TRIANGLE: 0.55,
    PatternType.COMBO_FLAT_FLAT_FLAT: 0.50,
    PatternType.COMBO_FLAT_FLAT_TRIANGLE: 0.50,
}


def apply_prior(match: PatternMatch) -> float:
    """Return confidence adjusted by the pattern prior."""
    prior = PATTERN_PRIORS.get(match.candidate.pattern_type, 0.8)
    return round(match.confidence * prior, 4)


def rank_matches(matches: Iterable[PatternMatch]) -> list[PatternMatch]:
    """Rank pattern matches by prior-adjusted confidence (descending)."""
    return sorted(matches, key=apply_prior, reverse=True)


def filter_overlapping(
    matches: list[PatternMatch],
    keep_best: bool = True,
) -> list[PatternMatch]:
    """
    Remove overlapping pattern matches that cover the same swing window.

    Two matches overlap if their wave_sequence start/end indices overlap by >50%.
    If keep_best, the higher-confidence match wins.
    """
    if not matches:
        return []

    ranked = rank_matches(matches) if keep_best else list(matches)
    kept: list[PatternMatch] = []

    for m in ranked:
        m_start = m.candidate.wave_sequence.points[0].index
        m_end = m.candidate.wave_sequence.points[-1].index
        m_span = m_end - m_start
        if m_span <= 0:
            continue

        overlap = False
        for k in kept:
            k_start = k.candidate.wave_sequence.points[0].index
            k_end = k.candidate.wave_sequence.points[-1].index
            ov = max(0, min(m_end, k_end) - max(m_start, k_start))
            if ov / m_span > 0.5:
                overlap = True
                break
        if not overlap:
            kept.append(m)

    return kept


def group_by_category(
    matches: Iterable[PatternMatch],
) -> dict[PatternCategory, list[PatternMatch]]:
    """Group matches into MOTIVE / CORRECTIVE buckets."""
    buckets: dict[PatternCategory, list[PatternMatch]] = {
        PatternCategory.MOTIVE: [],
        PatternCategory.CORRECTIVE: [],
    }
    for m in matches:
        cat = PATTERN_CATEGORIES[m.candidate.pattern_type]
        buckets[cat].append(m)
    return buckets
