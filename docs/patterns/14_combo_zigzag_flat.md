# 14. Combination: Zigzag + Flat (W-X-Y)

**Category**: Corrective (Double Combination)  
**Structure**: W(zigzag) — X — Y(flat)  
**Labels**: W, X, Y  
**Swing Points**: 4 (top-level)  
**Prior Weight**: 0.80  

---

## Structure

```
W(zigzag, 5-3-5) — X(corrective) — Y(flat, 3-3-5)

횡보 조정: 가격보다 시간을 확장하는 형태
```

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: W is a zigzag, Y is a flat

W는 zigzag rules를, Y는 flat rules를 각각 통과해야 한다.

### CR-2: X is a corrective wave separating W and Y

```
Upward:   X.end.price > W.start.price   (X doesn't fully retrace W)
Downward: X.end.price < W.start.price
```

### CR-3: Combination is sideways (Y not excessively beyond W)

```
y_w_ratio = |Y| / |W| < 2.5
```

Combination은 횡보 조정이므로 Y가 W의 2.5배를 넘으면 안 된다.

### CR-4: Maximum one zigzag in the combination

W만 zigzag (규칙에 의해 자동 충족).

---

## Guidelines (점수 반영)

### G-1: Sideways — extends time rather than price

```
time_ratio = Y.duration_bars / W.duration_bars

0.5 <= time_ratio <= 2.0 → 1.0점
otherwise                → 0.3점
```

### G-2: X is relatively shallow

```
x_retrace = |X| / |W|

x_retrace < 0.618 → 1.0점
x_retrace < 0.786 → 0.5점
otherwise         → 0.2점
```

---

## Fibonacci Scoring

| Check | Ratio |
|-------|-------|
| X retracement of W | `\|X\| / \|W\|` |
| Y retracement of X | `\|Y\| / \|X\|` |

---

## Source Reference

- `rules/consolidated_rules.json`: `COMBO_ZIGZAG_FLAT`
- Implementation: `patterns/corrective/combination.py` → `ComboZigzagFlatDetector`
