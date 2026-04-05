from .zigzag import ZigzagDetector, DoubleZigzagDetector, TripleZigzagDetector
from .flat import RegularFlatDetector, ExpandedFlatDetector, RunningFlatDetector
from .triangle import (
    ContractingTriangleDetector,
    BarrierTriangleDetector,
    ExpandingTriangleDetector,
    RunningTriangleDetector,
)
from .combination import (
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
    # Zigzag family
    "ZigzagDetector",
    "DoubleZigzagDetector",
    "TripleZigzagDetector",
    # Flat family
    "RegularFlatDetector",
    "ExpandedFlatDetector",
    "RunningFlatDetector",
    # Triangle family
    "ContractingTriangleDetector",
    "BarrierTriangleDetector",
    "ExpandingTriangleDetector",
    "RunningTriangleDetector",
    # Combinations (double)
    "ComboZigzagFlatDetector",
    "ComboZigzagTriangleDetector",
    "ComboFlatFlatDetector",
    "ComboFlatTriangleDetector",
    # Combinations (triple)
    "ComboZigzagFlatFlatDetector",
    "ComboZigzagFlatTriangleDetector",
    "ComboFlatFlatFlatDetector",
    "ComboFlatFlatTriangleDetector",
]
