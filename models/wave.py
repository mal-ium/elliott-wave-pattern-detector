"""Wave data models — the building blocks of Elliott Wave analysis."""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class WaveDegree(str, Enum):
    SUBMINUETTE = "SUBMINUETTE"
    MINUETTE = "MINUETTE"
    MINUTE = "MINUTE"
    MINOR = "MINOR"
    INTERMEDIATE = "INTERMEDIATE"
    PRIMARY = "PRIMARY"
    CYCLE = "CYCLE"


class SwingType(str, Enum):
    HIGH = "HIGH"
    LOW = "LOW"


class WavePoint(BaseModel):
    """A single swing high or low point on the chart."""

    timestamp: datetime
    price: float
    index: int = Field(description="Bar index in the OHLCV DataFrame")
    swing_type: SwingType
    degree: WaveDegree | None = None

    @property
    def is_high(self) -> bool:
        return self.swing_type == SwingType.HIGH

    @property
    def is_low(self) -> bool:
        return self.swing_type == SwingType.LOW


class WaveSegment(BaseModel):
    """A segment between two consecutive swing points (one wave)."""

    label: str = Field(description="Wave label: 1,2,3,4,5 or A,B,C,D,E or W,X,Y,Z")
    start: WavePoint
    end: WavePoint
    degree: WaveDegree | None = None

    @property
    def price_change(self) -> float:
        return self.end.price - self.start.price

    @property
    def price_change_abs(self) -> float:
        return abs(self.price_change)

    @property
    def is_upward(self) -> bool:
        return self.end.price > self.start.price

    @property
    def is_downward(self) -> bool:
        return self.end.price < self.start.price

    @property
    def duration_bars(self) -> int:
        return self.end.index - self.start.index

    @property
    def retracement_ratio(self) -> float | None:
        """Ratio of this wave's price change vs the previous wave (set externally)."""
        return None

    def ratio_of(self, other: WaveSegment) -> float:
        """Return this wave's absolute price change as a ratio of another wave's."""
        if other.price_change_abs == 0:
            return float("inf")
        return self.price_change_abs / other.price_change_abs

    def overlaps_price_territory(self, other: WaveSegment) -> bool:
        """Check if this wave's end enters the price territory of another wave."""
        if other.is_upward:
            territory_low = other.start.price
            territory_high = other.end.price
        else:
            territory_low = other.end.price
            territory_high = other.start.price

        if self.is_downward:
            return self.end.price < territory_high
        else:
            return self.end.price > territory_low


class WaveSequence(BaseModel):
    """An ordered sequence of wave segments forming a pattern."""

    waves: list[WaveSegment]
    degree: WaveDegree | None = None

    @property
    def points(self) -> list[WavePoint]:
        if not self.waves:
            return []
        pts = [self.waves[0].start]
        for w in self.waves:
            pts.append(w.end)
        return pts

    @property
    def start_price(self) -> float:
        return self.waves[0].start.price

    @property
    def end_price(self) -> float:
        return self.waves[-1].end.price

    @property
    def labels(self) -> list[str]:
        return [w.label for w in self.waves]

    def get_wave(self, label: str) -> WaveSegment | None:
        for w in self.waves:
            if w.label == label:
                return w
        return None
