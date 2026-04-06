# 17. Combination: Flat + Triangle (W-X-Y)

**Category**: Corrective (Double Combination)  
**Structure**: W(flat) — X — Y(triangle)  
**Labels**: W, X, Y  
**Swing Points**: 4 (top-level)  
**Prior Weight**: 0.75  

---

## Structure

```
W(flat, 3-3-5) — X(corrective) — Y(triangle, 3-3-3-3-3)

Triangle이 마지막 → 조정 거의 완료 시사
```

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: W is a flat, Y is a triangle

W는 flat rules, Y는 triangle rules 통과.

### CR-2: X is a corrective wave

```
Upward:   X.end.price > W.start.price
Downward: X.end.price < W.start.price
```

### CR-3: Triangle must be the final component

Y(마지막)가 triangle (구조적으로 자동 충족).

### CR-4: Combination is sideways

```
|Y| / |W| < 2.5
```

---

## Guidelines (점수 반영)

### G-1: Sideways — time extension

```
time_ratio = Y.duration / W.duration
0.5 <= time_ratio <= 2.0 → 1.0점
```

### G-2: X is relatively shallow

```
x_retrace < 0.618 → 1.0점
```

---

## Fibonacci Scoring

| Check | Ratio |
|-------|-------|
| X retracement of W | `\|X\| / \|W\|` |
| Y retracement of X | `\|Y\| / \|X\|` |

---

## Source Reference

- `rules/consolidated_rules.json`: `COMBO_FLAT_TRIANGLE`
- Implementation: `patterns/corrective/combination.py` → `ComboFlatTriangleDetector`
