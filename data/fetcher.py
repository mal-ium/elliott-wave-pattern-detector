"""CCXT-based OHLCV data fetcher with pagination support."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

import ccxt
import pandas as pd

from config import (
    DEFAULT_CANDLE_LIMIT,
    DEFAULT_EXCHANGE,
    DEFAULT_SYMBOL,
    DEFAULT_TIMEFRAME,
    FETCH_BATCH_SIZE,
)

logger = logging.getLogger(__name__)


def _timeframe_to_ms(timeframe: str) -> int:
    """Convert a CCXT timeframe string to milliseconds."""
    units = {"m": 60_000, "h": 3_600_000, "d": 86_400_000, "w": 604_800_000}
    num = int(timeframe[:-1])
    unit = timeframe[-1]
    return num * units[unit]


def fetch_ohlcv(
    symbol: str = DEFAULT_SYMBOL,
    timeframe: str = DEFAULT_TIMEFRAME,
    limit: int = DEFAULT_CANDLE_LIMIT,
    exchange_id: str = DEFAULT_EXCHANGE,
    since: int | None = None,
) -> pd.DataFrame:
    """
    Fetch OHLCV candles via CCXT with automatic pagination.

    Args:
        symbol: Trading pair (e.g. "BTC/USDT").
        timeframe: Candle timeframe (e.g. "4h").
        limit: Total number of candles to fetch.
        exchange_id: CCXT exchange id (e.g. "binance").
        since: Start timestamp in ms. If None, fetches the most recent `limit` candles.

    Returns:
        DataFrame with columns: timestamp, open, high, low, close, volume
        indexed by integer position.
    """
    exchange_class = getattr(ccxt, exchange_id)
    exchange: ccxt.Exchange = exchange_class({"enableRateLimit": True})

    tf_ms = _timeframe_to_ms(timeframe)

    # If no start time given, calculate it from now to get `limit` candles.
    if since is None:
        now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
        since = now_ms - (limit * tf_ms)

    all_candles: list[list] = []
    cursor = since

    while len(all_candles) < limit:
        batch_size = min(FETCH_BATCH_SIZE, limit - len(all_candles))
        logger.info(
            "Fetching %d candles from %s (%s %s) since %s",
            batch_size,
            exchange_id,
            symbol,
            timeframe,
            datetime.fromtimestamp(cursor / 1000, tz=timezone.utc).isoformat(),
        )
        batch = exchange.fetch_ohlcv(
            symbol, timeframe, since=cursor, limit=batch_size
        )
        if not batch:
            logger.warning("No more candles available — got %d total", len(all_candles))
            break

        all_candles.extend(batch)
        # Move cursor past the last candle
        cursor = batch[-1][0] + tf_ms

    # Trim to exact limit
    all_candles = all_candles[:limit]

    df = pd.DataFrame(
        all_candles, columns=["timestamp", "open", "high", "low", "close", "volume"]
    )
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    df = df.drop_duplicates(subset=["timestamp"]).reset_index(drop=True)

    logger.info("Fetched %d candles for %s %s", len(df), symbol, timeframe)
    return df
