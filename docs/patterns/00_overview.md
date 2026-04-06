# Elliott Wave 21 Patterns — Overview

이 문서는 본 시스템이 탐지하는 21개 Elliott Wave 패턴의 수학적 규칙과 검증 조건을 정리합니다.

> **출처**: Frost & Prechter "Elliott Wave Principle"에서 추출/검증된 538개 규칙 기반

---

## Pattern Index

### Motive (3)

| # | Pattern | Subdivision | File |
|---|---------|------------|------|
| 1 | [Impulse](./01_impulse.md) | 5-3-5-3-5 | `patterns/motive/impulse.py` |
| 2 | [Ending Diagonal](./02_ending_diagonal.md) | 3-3-3-3-3 | `patterns/motive/ending_diagonal.py` |
| 3 | [Leading Diagonal](./03_leading_diagonal.md) | 3-3-3-3-3 or 5-3-5-3-5 | `patterns/motive/leading_diagonal.py` |

### Corrective — Zigzag Family (3)

| # | Pattern | Subdivision | File |
|---|---------|------------|------|
| 4 | [Zigzag](./04_zigzag.md) | 5-3-5 | `patterns/corrective/zigzag.py` |
| 5 | [Double Zigzag](./05_double_zigzag.md) | 5-3-5 — X — 5-3-5 | `patterns/corrective/zigzag.py` |
| 6 | [Triple Zigzag](./06_triple_zigzag.md) | 5-3-5 — X — 5-3-5 — X — 5-3-5 | `patterns/corrective/zigzag.py` |

### Corrective — Flat Family (3)

| # | Pattern | Subdivision | File |
|---|---------|------------|------|
| 7 | [Regular Flat](./07_regular_flat.md) | 3-3-5 | `patterns/corrective/flat.py` |
| 8 | [Expanded Flat](./08_expanded_flat.md) | 3-3-5 | `patterns/corrective/flat.py` |
| 9 | [Running Flat](./09_running_flat.md) | 3-3-5 | `patterns/corrective/flat.py` |

### Corrective — Triangle Family (4)

| # | Pattern | Subdivision | File |
|---|---------|------------|------|
| 10 | [Contracting Triangle](./10_contracting_triangle.md) | 3-3-3-3-3 | `patterns/corrective/triangle.py` |
| 11 | [Barrier Triangle](./11_barrier_triangle.md) | 3-3-3-3-3 | `patterns/corrective/triangle.py` |
| 12 | [Expanding Triangle](./12_expanding_triangle.md) | 3-3-3-3-3 | `patterns/corrective/triangle.py` |
| 13 | [Running Triangle](./13_running_triangle.md) | 3-3-3-3-3 | `patterns/corrective/triangle.py` |

### Corrective — Combinations (8)

| # | Pattern | Structure | File |
|---|---------|-----------|------|
| 14 | [Zigzag + Flat](./14_combo_zigzag_flat.md) | W(zigzag) — X — Y(flat) | `patterns/corrective/combination.py` |
| 15 | [Zigzag + Triangle](./15_combo_zigzag_triangle.md) | W(zigzag) — X — Y(triangle) | `patterns/corrective/combination.py` |
| 16 | [Flat + Flat](./16_combo_flat_flat.md) | W(flat) — X — Y(flat) | `patterns/corrective/combination.py` |
| 17 | [Flat + Triangle](./17_combo_flat_triangle.md) | W(flat) — X — Y(triangle) | `patterns/corrective/combination.py` |
| 18 | [Zigzag + Flat + Flat](./18_combo_zigzag_flat_flat.md) | W — X — Y — X — Z | `patterns/corrective/combination.py` |
| 19 | [Zigzag + Flat + Triangle](./19_combo_zigzag_flat_triangle.md) | W — X — Y — X — Z | `patterns/corrective/combination.py` |
| 20 | [Flat + Flat + Flat](./20_combo_flat_flat_flat.md) | W — X — Y — X — Z | `patterns/corrective/combination.py` |
| 21 | [Flat + Flat + Triangle](./21_combo_flat_flat_triangle.md) | W — X — Y — X — Z | `patterns/corrective/combination.py` |

---

## Scoring Formula

```
Score = (Rule Compliance x 0.4) + (Guideline Score x 0.3) + (Fibonacci Score x 0.2) + (Proportion Score x 0.1)
```

- **Rule Compliance**: 1.0 if all cardinal rules pass, 0.0 if any violation (instant reject)
- **Guideline Score**: fraction of applicable guidelines satisfied (0.0 ~ 1.0)
- **Fibonacci Score**: deviation from nearest Fibonacci ratio, decays linearly (max deviation = 0.20)
- **Proportion Score**: time/price proportionality between waves

## Fibonacci Ratios Used

```
0.236, 0.382, 0.500, 0.618, 0.786, 1.000, 1.272, 1.618, 2.000, 2.618, 4.236
```

- Tolerance: **+/- 3%** (0.03)
- Score per check: `max(0, 1.0 - deviation / 0.20)`

## Pattern Prior Weights

| Pattern | Prior | Pattern | Prior |
|---------|-------|---------|-------|
| Impulse | 1.00 | Contracting Triangle | 1.00 |
| Ending Diagonal | 0.90 | Barrier Triangle | 0.75 |
| Leading Diagonal | 0.85 | Expanding Triangle | 0.65 |
| Zigzag | 1.00 | Running Triangle | 0.70 |
| Double Zigzag | 0.85 | Combo (double) | 0.75~0.80 |
| Triple Zigzag | 0.65 | Combo (triple) | 0.50~0.55 |
| Regular Flat | 0.95 | | |
| Expanded Flat | 1.00 | | |
| Running Flat | 0.70 | | |

## Rule Types

- **Cardinal Rule (절대 규칙)**: 위반 시 즉시 패턴 기각. 코드에서 `validate_cardinal_rules()`로 검증
- **Guideline (가이드라인)**: 점수에 반영. 위반해도 기각되지 않음. `score_guidelines()`로 검증
- **Fibonacci Check**: 피보나치 비율 근접도. `score_fibonacci()`로 검증
