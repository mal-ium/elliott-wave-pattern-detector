"""Elliott Wave Pattern Detector — entry point."""

from __future__ import annotations

import logging
from pathlib import Path

from config import (
    BASE_DIR,
    DEFAULT_CANDLE_LIMIT,
    DEFAULT_SYMBOL,
    DEFAULT_TIMEFRAME,
    GOOGLE_API_KEY,
)
from data.fetcher import fetch_ohlcv
from orchestrator import Orchestrator
from viz import build_chart, save_chart

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    symbol = DEFAULT_SYMBOL
    timeframe = DEFAULT_TIMEFRAME
    limit = DEFAULT_CANDLE_LIMIT

    logger.info("=== Elliott Wave Pattern Detector ===")
    logger.info("Symbol: %s | Timeframe: %s | Candles: %d", symbol, timeframe, limit)

    # 1. Fetch OHLCV data
    logger.info("Step 1: Fetching OHLCV data...")
    df = fetch_ohlcv(symbol=symbol, timeframe=timeframe, limit=limit)
    logger.info(
        "Got %d candles from %s to %s",
        len(df),
        df["timestamp"].iloc[0],
        df["timestamp"].iloc[-1],
    )

    # 2. Run full pipeline via orchestrator
    logger.info("Step 2: Running detection pipeline...")
    orchestrator = Orchestrator(use_llm=bool(GOOGLE_API_KEY))
    result = orchestrator.run(df, symbol=symbol, timeframe=timeframe)

    # 3. Report findings
    logger.info("=== Analysis Result ===")
    if result.preferred_count and result.preferred_count.top_pattern:
        top = result.preferred_count.top_pattern
        logger.info(
            "Preferred: %s at degree %s — confidence %.3f",
            top.candidate.pattern_type.value,
            result.preferred_count.degree.value,
            top.confidence,
        )
        logger.info(
            "  guideline=%.2f  fibonacci=%.2f  proportion=%.2f",
            top.guideline_score,
            top.fibonacci_score,
            top.proportion_score,
        )
    else:
        logger.info("No preferred pattern found.")

    for i, alt in enumerate(result.alternate_counts, start=1):
        top = alt.top_pattern
        if top:
            logger.info(
                "Alternate %d: %s at %s — %.3f",
                i,
                top.candidate.pattern_type.value,
                alt.degree.value,
                top.confidence,
            )

    if result.llm_used:
        logger.info("LLM reasoning: %s", result.llm_reasoning)

    # 4. Visualize
    logger.info("Step 3: Building chart...")
    fig = build_chart(df, result)
    out_path = BASE_DIR / "output" / f"{symbol.replace('/', '_')}_{timeframe}.html"
    save_chart(fig, out_path)
    logger.info("=== Done. Chart: %s ===", out_path)


if __name__ == "__main__":
    main()
