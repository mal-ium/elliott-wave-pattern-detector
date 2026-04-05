"""Multi-degree analyzer — run all detectors across swing sets of every degree."""

from __future__ import annotations

import logging

from models.pattern import PatternMatch
from models.wave import WaveDegree, WavePoint
from patterns import (
    # Motive
    ImpulseDetector,
    EndingDiagonalDetector,
    LeadingDiagonalDetector,
    # Zigzag family
    ZigzagDetector,
    DoubleZigzagDetector,
    TripleZigzagDetector,
    # Flat family
    RegularFlatDetector,
    ExpandedFlatDetector,
    RunningFlatDetector,
    # Triangle family
    ContractingTriangleDetector,
    BarrierTriangleDetector,
    ExpandingTriangleDetector,
    RunningTriangleDetector,
    # Combinations
    ComboZigzagFlatDetector,
    ComboZigzagTriangleDetector,
    ComboFlatFlatDetector,
    ComboFlatTriangleDetector,
    ComboZigzagFlatFlatDetector,
    ComboZigzagFlatTriangleDetector,
    ComboFlatFlatFlatDetector,
    ComboFlatFlatTriangleDetector,
)
from patterns.base import BasePatternDetector

logger = logging.getLogger(__name__)


def build_all_detectors() -> list[BasePatternDetector]:
    """Instantiate the full roster of 21 pattern detectors."""
    return [
        # Motive (3)
        ImpulseDetector(),
        EndingDiagonalDetector(),
        LeadingDiagonalDetector(),
        # Zigzag (3)
        ZigzagDetector(),
        DoubleZigzagDetector(),
        TripleZigzagDetector(),
        # Flat (3)
        RegularFlatDetector(),
        ExpandedFlatDetector(),
        RunningFlatDetector(),
        # Triangle (4)
        ContractingTriangleDetector(),
        BarrierTriangleDetector(),
        ExpandingTriangleDetector(),
        RunningTriangleDetector(),
        # Combinations (8)
        ComboZigzagFlatDetector(),
        ComboZigzagTriangleDetector(),
        ComboFlatFlatDetector(),
        ComboFlatTriangleDetector(),
        ComboZigzagFlatFlatDetector(),
        ComboZigzagFlatTriangleDetector(),
        ComboFlatFlatFlatDetector(),
        ComboFlatFlatTriangleDetector(),
    ]


class MultiDegreeAnalyzer:
    """Runs every detector against swings from every degree."""

    def __init__(self, detectors: list[BasePatternDetector] | None = None) -> None:
        self.detectors = detectors or build_all_detectors()

    def analyze(
        self,
        swings_by_degree: dict[WaveDegree, list[WavePoint]],
    ) -> dict[WaveDegree, list[PatternMatch]]:
        """
        Detect patterns at every degree independently.

        Returns:
            Dict mapping degree → all valid pattern matches (unfiltered).
        """
        results: dict[WaveDegree, list[PatternMatch]] = {}

        for degree, swings in swings_by_degree.items():
            if len(swings) < 4:
                results[degree] = []
                continue

            degree_matches: list[PatternMatch] = []
            for detector in self.detectors:
                try:
                    matches = detector.detect_and_evaluate(swings, degree=degree)
                except Exception as e:
                    logger.warning(
                        "Detector %s failed at degree %s: %s",
                        detector.__class__.__name__,
                        degree.value,
                        e,
                    )
                    continue
                degree_matches.extend(matches)

            logger.info(
                "Degree %s: %d swing points → %d raw matches",
                degree.value,
                len(swings),
                len(degree_matches),
            )
            results[degree] = degree_matches

        return results
