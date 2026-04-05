"""Configuration for Elliott Wave Pattern Detector."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# ── Paths ──────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent
RULES_DIR = BASE_DIR / "rules"

# ── API Keys ───────────────────────────────────────────────────────────
GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")

# ── Data Fetching ──────────────────────────────────────────────────────
DEFAULT_EXCHANGE = "binance"
DEFAULT_SYMBOL = "BTC/USDT"
DEFAULT_TIMEFRAME = "4h"
DEFAULT_CANDLE_LIMIT = 5000
FETCH_BATCH_SIZE = 1000  # CCXT per-request limit

# ── Swing Detection ───────────────────────────────────────────────────
# ZigZag depth percentages per degree (smaller = more sensitive)
ZIGZAG_DEPTHS: dict[str, float] = {
    "SUBMINUETTE": 0.5,
    "MINUETTE": 1.0,
    "MINUTE": 2.0,
    "MINOR": 3.5,
    "INTERMEDIATE": 5.0,
    "PRIMARY": 8.0,
    "CYCLE": 13.0,
}

# ── Wave Degrees (smallest → largest) ─────────────────────────────────
WAVE_DEGREES: list[str] = [
    "SUBMINUETTE",
    "MINUETTE",
    "MINUTE",
    "MINOR",
    "INTERMEDIATE",
    "PRIMARY",
    "CYCLE",
]

# ── Scoring Weights ───────────────────────────────────────────────────
SCORE_WEIGHTS = {
    "rule_compliance": 0.4,
    "guideline": 0.3,
    "fibonacci": 0.2,
    "proportion": 0.1,
}

# ── Fibonacci Ratios ──────────────────────────────────────────────────
FIBONACCI_RATIOS: list[float] = [
    0.236, 0.382, 0.500, 0.618, 0.786,
    1.000, 1.272, 1.618, 2.000, 2.618, 4.236,
]
FIBONACCI_TOLERANCE = 0.03  # ±3% tolerance for ratio matching

# ── LLM ───────────────────────────────────────────────────────────────
LLM_MODEL = "gemini-2.5-flash"
LLM_CONFIDENCE_THRESHOLD = 0.6  # below this → ask LLM for arbitration
