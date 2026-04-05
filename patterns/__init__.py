from .base import BasePatternDetector
from .motive import ImpulseDetector, EndingDiagonalDetector, LeadingDiagonalDetector
from .corrective import (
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

__all__ = [
    "BasePatternDetector",
    # Motive
    "ImpulseDetector",
    "EndingDiagonalDetector",
    "LeadingDiagonalDetector",
    # Zigzag
    "ZigzagDetector",
    "DoubleZigzagDetector",
    "TripleZigzagDetector",
    # Flat
    "RegularFlatDetector",
    "ExpandedFlatDetector",
    "RunningFlatDetector",
    # Triangle
    "ContractingTriangleDetector",
    "BarrierTriangleDetector",
    "ExpandingTriangleDetector",
    "RunningTriangleDetector",
    # Combinations
    "ComboZigzagFlatDetector",
    "ComboZigzagTriangleDetector",
    "ComboFlatFlatDetector",
    "ComboFlatTriangleDetector",
    "ComboZigzagFlatFlatDetector",
    "ComboZigzagFlatTriangleDetector",
    "ComboFlatFlatFlatDetector",
    "ComboFlatFlatTriangleDetector",
]
