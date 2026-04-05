"""Pattern candidate and match models."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field

from .wave import WaveDegree, WaveSequence


class PatternType(str, Enum):
    # Motive
    IMPULSE = "IMPULSE"
    ENDING_DIAGONAL = "ENDING_DIAGONAL"
    LEADING_DIAGONAL = "LEADING_DIAGONAL"
    # Zigzag family
    ZIGZAG = "ZIGZAG"
    DOUBLE_ZIGZAG = "DOUBLE_ZIGZAG"
    TRIPLE_ZIGZAG = "TRIPLE_ZIGZAG"
    # Flat family
    REGULAR_FLAT = "REGULAR_FLAT"
    EXPANDED_FLAT = "EXPANDED_FLAT"
    RUNNING_FLAT = "RUNNING_FLAT"
    # Triangle family
    CONTRACTING_TRIANGLE = "CONTRACTING_TRIANGLE"
    BARRIER_TRIANGLE = "BARRIER_TRIANGLE"
    EXPANDING_TRIANGLE = "EXPANDING_TRIANGLE"
    RUNNING_TRIANGLE = "RUNNING_TRIANGLE"
    # Combinations (W-X-Y)
    COMBO_ZIGZAG_FLAT = "COMBO_ZIGZAG_FLAT"
    COMBO_ZIGZAG_TRIANGLE = "COMBO_ZIGZAG_TRIANGLE"
    COMBO_FLAT_FLAT = "COMBO_FLAT_FLAT"
    COMBO_FLAT_TRIANGLE = "COMBO_FLAT_TRIANGLE"
    # Combinations (W-X-Y-X-Z)
    COMBO_ZIGZAG_FLAT_FLAT = "COMBO_ZIGZAG_FLAT_FLAT"
    COMBO_ZIGZAG_FLAT_TRIANGLE = "COMBO_ZIGZAG_FLAT_TRIANGLE"
    COMBO_FLAT_FLAT_FLAT = "COMBO_FLAT_FLAT_FLAT"
    COMBO_FLAT_FLAT_TRIANGLE = "COMBO_FLAT_FLAT_TRIANGLE"


class PatternCategory(str, Enum):
    MOTIVE = "MOTIVE"
    CORRECTIVE = "CORRECTIVE"


PATTERN_CATEGORIES: dict[PatternType, PatternCategory] = {
    PatternType.IMPULSE: PatternCategory.MOTIVE,
    PatternType.ENDING_DIAGONAL: PatternCategory.MOTIVE,
    PatternType.LEADING_DIAGONAL: PatternCategory.MOTIVE,
    PatternType.ZIGZAG: PatternCategory.CORRECTIVE,
    PatternType.DOUBLE_ZIGZAG: PatternCategory.CORRECTIVE,
    PatternType.TRIPLE_ZIGZAG: PatternCategory.CORRECTIVE,
    PatternType.REGULAR_FLAT: PatternCategory.CORRECTIVE,
    PatternType.EXPANDED_FLAT: PatternCategory.CORRECTIVE,
    PatternType.RUNNING_FLAT: PatternCategory.CORRECTIVE,
    PatternType.CONTRACTING_TRIANGLE: PatternCategory.CORRECTIVE,
    PatternType.BARRIER_TRIANGLE: PatternCategory.CORRECTIVE,
    PatternType.EXPANDING_TRIANGLE: PatternCategory.CORRECTIVE,
    PatternType.RUNNING_TRIANGLE: PatternCategory.CORRECTIVE,
    PatternType.COMBO_ZIGZAG_FLAT: PatternCategory.CORRECTIVE,
    PatternType.COMBO_ZIGZAG_TRIANGLE: PatternCategory.CORRECTIVE,
    PatternType.COMBO_FLAT_FLAT: PatternCategory.CORRECTIVE,
    PatternType.COMBO_FLAT_TRIANGLE: PatternCategory.CORRECTIVE,
    PatternType.COMBO_ZIGZAG_FLAT_FLAT: PatternCategory.CORRECTIVE,
    PatternType.COMBO_ZIGZAG_FLAT_TRIANGLE: PatternCategory.CORRECTIVE,
    PatternType.COMBO_FLAT_FLAT_FLAT: PatternCategory.CORRECTIVE,
    PatternType.COMBO_FLAT_FLAT_TRIANGLE: PatternCategory.CORRECTIVE,
}


class RuleResult(BaseModel):
    """Result of a single rule check."""

    rule_id: str
    rule_title: str
    passed: bool
    detail: str = ""


class PatternCandidate(BaseModel):
    """A potential pattern found before full validation."""

    pattern_type: PatternType
    wave_sequence: WaveSequence
    degree: WaveDegree | None = None
    direction: str = Field(default="UP", description="UP or DOWN")

    @property
    def category(self) -> PatternCategory:
        return PATTERN_CATEGORIES[self.pattern_type]


class PatternMatch(BaseModel):
    """A validated pattern with confidence score."""

    candidate: PatternCandidate
    confidence: float = Field(ge=0.0, le=1.0)
    rule_results: list[RuleResult] = Field(default_factory=list)
    guideline_score: float = Field(default=0.0, ge=0.0, le=1.0)
    fibonacci_score: float = Field(default=0.0, ge=0.0, le=1.0)
    proportion_score: float = Field(default=0.0, ge=0.0, le=1.0)

    @property
    def rules_passed(self) -> bool:
        return all(r.passed for r in self.rule_results)

    @property
    def failed_rules(self) -> list[RuleResult]:
        return [r for r in self.rule_results if not r.passed]
