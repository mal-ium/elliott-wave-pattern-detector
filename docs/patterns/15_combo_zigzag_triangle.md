# 15. Combination: Zigzag + Triangle (W-X-Y)

**Category**: Corrective (Double Combination)  
**Structure**: W(zigzag) — X — Y(triangle)  
**Labels**: W, X, Y  
**Swing Points**: 4 (top-level)  
**Prior Weight**: 0.80  

---

## Structure

```
W(zigzag, 5-3-5) — X(corrective) — Y(triangle, 3-3-3-3-3)

Triangle이 마지막 component → 조정이 거의 끝났음을 시사
```

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: W is a zigzag, Y is a triangle

W는 zigzag rules를, Y는 triangle rules를 통과해야 한다.

### CR-2: X is a corrective wave

```
Upward:   X.end.price > W.start.price
Downward: X.end.price < W.start.price
```

### CR-3: Triangle must be the final component

Y(마지막)가 triangle. (구조적으로 자동 충족)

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
x_retrace = |X| / |W|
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

- `rules/consolidated_rules.json`: `COMBO_ZIGZAG_TRIANGLE`
- Implementation: `patterns/corrective/combination.py` → `ComboZigzagTriangleDetector`
