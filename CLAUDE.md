# Elliott Wave Pattern Detector

## 1. Project Overview
21가지 Elliott Wave 패턴을 차트(OHLCV)에서 자동으로 탐지하는 하이브리드(알고리즘 + LLM) 시스템.

- **대상**: 암호화폐 시장 (CCXT)
- **규칙 기반**: Frost & Prechter "Elliott Wave Principle"에서 추출/검증된 538개 규칙 (`rules/` 디렉토리)
- **탐지 방식**: 스윙 포인트 탐지 → 규칙 기반 패턴 매칭 → LLM으로 애매한 케이스만 판정

## 2. The 21 Patterns

### Motive (3)
1. **Impulse** — 5-3-5-3-5, wave 4 cannot overlap wave 1, wave 3 never shortest
2. **Ending Diagonal** — 3-3-3-3-3, wedge shape, wave 5/C position only
3. **Leading Diagonal** — 3-3-3-3-3 or 5-3-5-3-5, wave 1/A position only

### Corrective - Zigzag Family (3)
4. **Zigzag** — 5-3-5 (A-B-C), sharp correction
5. **Double Zigzag** — Two zigzags connected by X wave
6. **Triple Zigzag** — Three zigzags connected by X waves

### Corrective - Flat Family (3)
7. **Regular Flat** — 3-3-5, wave B reaches ~100% of A, wave C ends slightly past A
8. **Expanded Flat** — 3-3-5, wave B exceeds start of A, wave C exceeds end of A
9. **Running Flat** — 3-3-5, wave B exceeds start of A, wave C fails to reach end of A

### Corrective - Triangle Family (4)
10. **Contracting Triangle** — 3-3-3-3-3 (A-B-C-D-E), converging trendlines
11. **Barrier Triangle** — Same as contracting but B-D trendline is horizontal
12. **Expanding Triangle** — 3-3-3-3-3, diverging trendlines
13. **Running Triangle** — Contracting triangle where B exceeds start of A

### Corrective - Combinations (8)
14. Zigzag + Flat (W-X-Y)
15. Zigzag + Triangle (W-X-Y)
16. Flat + Flat (W-X-Y)
17. Flat + Triangle (W-X-Y)
18. Zigzag + Flat + Flat (W-X-Y-X-Z)
19. Zigzag + Flat + Triangle (W-X-Y-X-Z)
20. Flat + Flat + Flat (W-X-Y-X-Z)
21. Flat + Flat + Triangle (W-X-Y-X-Z)

## 3. Architecture

```
pattern_detector/
├── main.py                    # Entry point
├── config.py                  # Settings, API keys, constants
├── rules/                     # Validated JSON rules (538 items)
│   ├── chapter1_rules.json ~ Appendix_rules.json
│   └── consolidated_rules.json  # 21 patterns grouped
├── models/                    # Pydantic data models
│   ├── wave.py                # WavePoint, WaveSegment
│   ├── pattern.py             # PatternCandidate, PatternMatch
│   └── analysis.py            # WaveCount, AnalysisResult
├── data/
│   └── fetcher.py             # CCXT OHLCV fetcher
├── engine/                    # Core algorithmic engines
│   ├── swing.py               # ZigZag swing point detection
│   ├── rule_engine.py         # JSON rule loading + validation
│   ├── fibonacci.py           # Fibonacci ratio calculator
│   └── channel.py             # Trend channel detection
├── patterns/                  # Pattern detectors (7 files → 21 patterns)
│   ├── base.py                # BasePatternDetector (ABC)
│   ├── motive/
│   │   ├── impulse.py         # ImpulseDetector
│   │   ├── ending_diagonal.py
│   │   └── leading_diagonal.py
│   └── corrective/
│       ├── zigzag.py          # Single/Double/Triple Zigzag
│       ├── flat.py            # Regular/Expanded/Running Flat
│       ├── triangle.py        # Contracting/Barrier/Expanding/Running
│       └── combination.py     # 8 types of double/triple threes
├── orchestrator/
│   ├── multi_degree.py        # Top-down multi-degree analyzer
│   ├── scorer.py              # Confidence scoring (0~1)
│   └── orchestrator.py        # Main coordinator
├── llm/
│   └── arbitrator.py          # Gemini API for ambiguous cases only
└── viz/
    └── chart.py               # Plotly chart with wave labels
```

## 4. Cardinal Rules (Absolute - Must Never Violate)

These rules MUST be hard-coded and checked algorithmically. Any violation = pattern rejected.

### Impulse Wave Rules
- Wave 2 never retraces beyond the start of wave 1
- Wave 3 always travels beyond the end of wave 1
- Wave 3 is never the shortest among waves 1, 3, 5
- Wave 4 never enters the price territory of wave 1
- Wave 3 must be an impulse
- Subdivides 5-3-5-3-5

### Diagonal Rules
- Subdivides 3-3-3-3-3
- Wave 3 never the shortest
- No reactionary wave fully retraces preceding actionary wave
- Ending diagonal: wave 5 or C position only
- Leading diagonal: wave 1 or A position only
- Contracting: each wave shorter than its predecessor (1>3>5, 2>4)
- Expanding: each wave longer than its predecessor (1<3<5, 2<4)

### Zigzag Rules
- Subdivides 5-3-5
- Wave B cannot retrace beyond start of wave A

### Flat Rules
- Subdivides 3-3-5
- Wave B retraces at least 90% of wave A
- Wave A can never be a triangle

### Triangle Rules
- Subdivides 3-3-3-3-3
- At least 4 of 5 subwaves must be zigzags
- Not more than one complex subwave
- Contracting: C < A, D < B, E < C
- Expanding: C > A, D > B, subwaves retrace 100-150% of predecessor

### Combination Rules
- Maximum one triangle (must be final component)
- Maximum one zigzag
- Components separated by X waves (corrective)

## 5. Detection Pipeline

```
OHLCV Data
    ↓
Swing Point Detection (multi-resolution ZigZag)
    ↓
Pattern Candidate Generation (per degree)
    ↓
Rule Validation (hard reject on cardinal rule violation)
    ↓
Guideline Scoring (0~1 confidence)
    ↓
Fibonacci Ratio Check (bonus scoring)
    ↓
Multi-Degree Consistency Check (top-down constraints)
    ↓
Conflict Resolution (LLM for ties)
    ↓
Output: Preferred Count + Alternate Counts + Plotly Chart
```

## 6. Scoring Formula

```
Score = (Rule Compliance × 0.4) + (Guideline Score × 0.3) + (Fibonacci Score × 0.2) + (Proportion Score × 0.1)
```

- Rule Compliance: 1.0 if all rules pass, 0.0 if any violation (instant reject)
- Guideline Score: fraction of applicable guidelines satisfied
- Fibonacci Score: how closely wave ratios match .618, 1.618, .382, etc.
- Proportion Score: time/price proportionality between waves

## 7. Implementation Order

### Phase 1: Foundation
- Project structure, models, config
- `consolidated_rules.json` (21-pattern grouped rules)
- Swing point detection
- Rule engine
- Fibonacci calculator
- Data fetcher

### Phase 2: Motive Patterns
- BasePatternDetector
- ImpulseDetector
- EndingDiagonalDetector
- LeadingDiagonalDetector

### Phase 3: Corrective Patterns
- ZigzagDetector (single/double/triple)
- FlatDetector (regular/expanded/running)
- TriangleDetector (4 types)
- CombinationDetector (8 types)

### Phase 4: Orchestration
- Multi-degree analyzer
- Scorer, Orchestrator
- LLM Arbitrator
- Plotly visualization
- Main entry point

## 8. Tech Stack
- Python 3.11+
- ccxt (crypto exchange data)
- pandas (time series)
- pydantic v2 (data models)
- plotly (visualization)
- google-genai (LLM arbitrator)
- python-dotenv (env config)

## 9. Key Constraints
- LLM 호출 최소화: 알고리즘으로 해결 가능한 건 알고리즘으로
- Zero-tolerance on cardinal rules: 절대 규칙 위반 시 즉시 패턴 기각
- 모든 규칙은 `rules/` JSON에서 로딩: 하드코딩 금지 (cardinal rules 제외)
- Multi-degree consistency: 상위 degree가 하위를 제약
