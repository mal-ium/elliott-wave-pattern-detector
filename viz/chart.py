"""Plotly visualization — OHLC candles with wave labels and pattern annotations."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

from models.analysis import AnalysisResult, WaveCount
from models.pattern import PatternMatch

logger = logging.getLogger(__name__)


# Color palette per pattern category
MOTIVE_COLOR = "#1f77b4"      # blue
CORRECTIVE_COLOR = "#d62728"  # red
PREFERRED_WIDTH = 3
ALTERNATE_WIDTH = 1


def build_chart(
    df: pd.DataFrame,
    result: AnalysisResult,
    title: str | None = None,
) -> go.Figure:
    """
    Build a Plotly candlestick chart with wave overlays.

    The preferred wave count is drawn prominently; alternates are drawn
    thinner and semi-transparent.
    """
    fig = go.Figure()

    # Candlesticks
    fig.add_trace(
        go.Candlestick(
            x=df["timestamp"],
            open=df["open"],
            high=df["high"],
            low=df["low"],
            close=df["close"],
            name="Price",
            increasing_line_color="#26a69a",
            decreasing_line_color="#ef5350",
        )
    )

    # Preferred wave count
    if result.preferred_count:
        _add_wave_count_overlay(
            fig,
            result.preferred_count,
            line_width=PREFERRED_WIDTH,
            opacity=1.0,
            label_prefix="",
        )

    # Alternate counts (dimmed)
    for i, alt in enumerate(result.alternate_counts, start=1):
        _add_wave_count_overlay(
            fig,
            alt,
            line_width=ALTERNATE_WIDTH,
            opacity=0.4,
            label_prefix=f"alt{i}:",
        )

    chart_title = title or (
        f"{result.symbol} {result.timeframe} — "
        f"{result.preferred_count.top_pattern.candidate.pattern_type.value if result.preferred_count and result.preferred_count.top_pattern else 'no pattern'}"
    )

    fig.update_layout(
        title=chart_title,
        xaxis_title="Time",
        yaxis_title="Price",
        xaxis_rangeslider_visible=False,
        template="plotly_dark",
        hovermode="x unified",
        height=800,
    )
    return fig


def _add_wave_count_overlay(
    fig: go.Figure,
    wave_count: WaveCount,
    line_width: int,
    opacity: float,
    label_prefix: str = "",
) -> None:
    """Draw the top pattern from a WaveCount onto the figure."""
    top = wave_count.top_pattern
    if not top:
        return

    seq = top.candidate.wave_sequence
    pts = seq.points
    if not pts:
        return

    from models.pattern import PATTERN_CATEGORIES, PatternCategory

    category = PATTERN_CATEGORIES[top.candidate.pattern_type]
    color = MOTIVE_COLOR if category == PatternCategory.MOTIVE else CORRECTIVE_COLOR

    xs = [p.timestamp for p in pts]
    ys = [p.price for p in pts]

    fig.add_trace(
        go.Scatter(
            x=xs,
            y=ys,
            mode="lines+markers",
            line=dict(color=color, width=line_width),
            marker=dict(size=8 if line_width == PREFERRED_WIDTH else 5, color=color),
            opacity=opacity,
            name=f"{label_prefix}{top.candidate.pattern_type.value} ({wave_count.degree.value}) conf={top.confidence:.2f}",
            hovertemplate="%{text}<br>price=%{y:.2f}<extra></extra>",
            text=[f"{label_prefix}{seq.waves[0].start.index if i == 0 else seq.waves[i-1].label}" for i in range(len(pts))],
        )
    )

    # Wave labels as annotations (preferred only)
    if line_width == PREFERRED_WIDTH:
        for i, wave in enumerate(seq.waves):
            fig.add_annotation(
                x=wave.end.timestamp,
                y=wave.end.price,
                text=f"<b>{wave.label}</b>",
                showarrow=True,
                arrowhead=2,
                arrowcolor=color,
                arrowsize=1,
                arrowwidth=1,
                ax=0,
                ay=-25 if wave.end.is_high else 25,
                font=dict(color=color, size=12),
                bgcolor="rgba(0,0,0,0.6)",
                bordercolor=color,
                borderwidth=1,
            )


def save_chart(fig: go.Figure, path: str | Path) -> Path:
    """Save the figure as a standalone HTML file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(str(path))
    logger.info("Chart saved: %s", path)
    return path
