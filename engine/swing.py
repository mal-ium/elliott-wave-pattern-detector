"""ZigZag-based swing point detection at multiple resolutions."""

from __future__ import annotations

import logging

import pandas as pd

from config import ZIGZAG_DEPTHS
from models.wave import SwingType, WaveDegree, WavePoint

logger = logging.getLogger(__name__)


def detect_swings(
    df: pd.DataFrame,
    depth_pct: float,
    degree: WaveDegree | None = None,
) -> list[WavePoint]:
    """
    Detect swing highs and lows using a percentage-based ZigZag algorithm.

    The algorithm tracks the current trend direction and only confirms a reversal
    when price moves at least `depth_pct`% from the last confirmed extreme.

    Args:
        df: OHLCV DataFrame with columns: high, low, close, timestamp.
        depth_pct: Minimum percentage move to confirm a swing reversal.
        degree: Optional wave degree label for the swing points.

    Returns:
        List of WavePoint alternating between HIGH and LOW.
    """
    if len(df) < 3:
        return []

    highs = df["high"].values
    lows = df["low"].values
    timestamps = df["timestamp"]

    depth = depth_pct / 100.0

    # Initialize with the first bar
    swings: list[WavePoint] = []

    last_high_idx = 0
    last_high_val = highs[0]
    last_low_idx = 0
    last_low_val = lows[0]

    # 1 = looking for a high (trending up), -1 = looking for a low (trending down)
    trend = 0

    for i in range(1, len(df)):
        h = highs[i]
        l = lows[i]

        if trend == 0:
            # Determine initial direction
            if h > last_high_val:
                last_high_val = h
                last_high_idx = i
            if l < last_low_val:
                last_low_val = l
                last_low_idx = i

            up_move = (last_high_val - lows[0]) / lows[0] if lows[0] != 0 else 0
            down_move = (highs[0] - last_low_val) / highs[0] if highs[0] != 0 else 0

            if up_move >= depth and up_move > down_move:
                # First confirmed move is up → the starting low is a swing low
                swings.append(
                    WavePoint(
                        timestamp=timestamps[0],
                        price=lows[0],
                        index=0,
                        swing_type=SwingType.LOW,
                        degree=degree,
                    )
                )
                trend = 1
                last_high_idx = i if h >= last_high_val else last_high_idx
                last_high_val = max(h, last_high_val)
            elif down_move >= depth and down_move > up_move:
                swings.append(
                    WavePoint(
                        timestamp=timestamps[0],
                        price=highs[0],
                        index=0,
                        swing_type=SwingType.HIGH,
                        degree=degree,
                    )
                )
                trend = -1
                last_low_idx = i if l <= last_low_val else last_low_idx
                last_low_val = min(l, last_low_val)
            continue

        if trend == 1:
            # Trending up — looking for higher highs
            if h > last_high_val:
                last_high_val = h
                last_high_idx = i
            # Check for reversal down
            drop = (last_high_val - l) / last_high_val if last_high_val != 0 else 0
            if drop >= depth:
                # Confirm swing high
                swings.append(
                    WavePoint(
                        timestamp=timestamps[last_high_idx],
                        price=last_high_val,
                        index=int(last_high_idx),
                        swing_type=SwingType.HIGH,
                        degree=degree,
                    )
                )
                trend = -1
                last_low_val = l
                last_low_idx = i

        elif trend == -1:
            # Trending down — looking for lower lows
            if l < last_low_val:
                last_low_val = l
                last_low_idx = i
            # Check for reversal up
            rise = (h - last_low_val) / last_low_val if last_low_val != 0 else 0
            if rise >= depth:
                # Confirm swing low
                swings.append(
                    WavePoint(
                        timestamp=timestamps[last_low_idx],
                        price=last_low_val,
                        index=int(last_low_idx),
                        swing_type=SwingType.LOW,
                        degree=degree,
                    )
                )
                trend = 1
                last_high_val = h
                last_high_idx = i

    # Add the final unconfirmed extreme
    if swings:
        last_swing = swings[-1]
        if last_swing.swing_type == SwingType.LOW:
            # End with a high
            swings.append(
                WavePoint(
                    timestamp=timestamps[last_high_idx],
                    price=last_high_val,
                    index=int(last_high_idx),
                    swing_type=SwingType.HIGH,
                    degree=degree,
                )
            )
        else:
            swings.append(
                WavePoint(
                    timestamp=timestamps[last_low_idx],
                    price=last_low_val,
                    index=int(last_low_idx),
                    swing_type=SwingType.LOW,
                    degree=degree,
                )
            )

    logger.info(
        "Detected %d swing points (depth=%.1f%%, degree=%s)",
        len(swings),
        depth_pct,
        degree,
    )
    return swings


def detect_swings_multi_degree(df: pd.DataFrame) -> dict[WaveDegree, list[WavePoint]]:
    """
    Run ZigZag swing detection at every configured degree.

    Returns:
        Dict mapping WaveDegree → list of WavePoints.
    """
    result: dict[WaveDegree, list[WavePoint]] = {}
    for degree_name, depth_pct in ZIGZAG_DEPTHS.items():
        degree = WaveDegree(degree_name)
        result[degree] = detect_swings(df, depth_pct, degree)
    return result
