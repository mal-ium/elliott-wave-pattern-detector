# 21. Combination: Flat + Flat + Triangle (W-X-Y-X-Z)

**Category**: Corrective (Triple Combination)  
**Structure**: W(flat) — X1 — Y(flat) — X2 — Z(triangle)  
**Labels**: W, X1, Y, X2, Z  
**Swing Points**: 6 (top-level)  
**Prior Weight**: 0.50 (매우 드문 패턴)  

---

## Structure

```
W(flat) — X1(corrective) — Y(flat) — X2(corrective) — Z(triangle)

가장 흔한 triple three 마무리 형태
Triangle이 마지막 → 조정 거의 완료
```

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: W and Y are flats, Z is a triangle

W, Y는 flat rules, Z는 triangle rules 통과.

### CR-2: Both X waves are corrective

```
Upward:
  X1.end.price > W.start.price
  X2.end.price > Y.start.price
```

### CR-3: Triangle must be the final component

Z(마지막)가 triangle (구조적으로 자동 충족).

### CR-4: Triple combination is sideways

```
total_range < 3.0 x |W|
```

---

## Guidelines (점수 반영)

### G-1: X waves are shallow

```
Both x_retrace < 0.618 → 1.0점
```

### G-2: Extended sideways correction (time)

```
total_bars > 3 x W.duration → 1.0점
```

---

## Fibonacci Scoring

| Check | Ratio |
|-------|-------|
| X1 retracement of W | `\|X1\| / \|W\|` |
| Y retracement of X1 | `\|Y\| / \|X1\|` |
| X2 retracement of Y | `\|X2\| / \|Y\|` |

---

## 8개 Combination 유형 요약

### Double Combinations (W-X-Y)

| # | W | Y | Prior |
|---|---|---|-------|
| 14 | Zigzag | Flat | 0.80 |
| 15 | Zigzag | Triangle | 0.80 |
| 16 | Flat | Flat | 0.75 |
| 17 | Flat | Triangle | 0.75 |

### Triple Combinations (W-X-Y-X-Z)

| # | W | Y | Z | Prior |
|---|---|---|---|-------|
| 18 | Zigzag | Flat | Flat | 0.55 |
| 19 | Zigzag | Flat | Triangle | 0.55 |
| 20 | Flat | Flat | Flat | 0.50 |
| 21 | Flat | Flat | Triangle | 0.50 |

### Combination 공통 규칙

- Maximum **1 triangle** (반드시 마지막 component)
- Maximum **1 zigzag**
- X wave는 corrective (이전 component를 완전히 되돌리지 않음)
- 전체적으로 **sideways** 조정 (가격보다 시간 확장)

---

## Source Reference

- `rules/consolidated_rules.json`: `COMBO_FLAT_FLAT_TRIANGLE`
- Implementation: `patterns/corrective/combination.py` → `ComboFlatFlatTriangleDetector`
