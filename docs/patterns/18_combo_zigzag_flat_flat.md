# 18. Combination: Zigzag + Flat + Flat (W-X-Y-X-Z)

**Category**: Corrective (Triple Combination)  
**Structure**: W(zigzag) — X1 — Y(flat) — X2 — Z(flat)  
**Labels**: W, X1, Y, X2, Z  
**Swing Points**: 6 (top-level)  
**Prior Weight**: 0.55  

---

## Structure

```
W(zigzag) — X1(corrective) — Y(flat) — X2(corrective) — Z(flat)

Triple three — 매우 확장된 조정
```

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: W is a zigzag, Y and Z are flats

각 component가 해당 패턴 rules를 통과.

### CR-2: Both X waves are corrective (don't fully retrace)

```
Upward:
  X1.end.price > W.start.price
  X2.end.price > Y.start.price

Downward:
  X1.end.price < W.start.price
  X2.end.price < Y.start.price
```

### CR-3: Maximum one zigzag (W only), no triangle

### CR-4: Triple combination is sideways

```
total_range = |Z.end.price - W.start.price|
w_range = |W|

total_range < 3.0 x w_range
```

---

## Guidelines (점수 반영)

### G-1: X waves are shallow

```
x1_retrace = |X1| / |W|
x2_retrace = |X2| / |Y|

Both < 0.618 → 1.0점
Both < 0.786 → 0.5점
otherwise    → 0.2점
```

### G-2: Extended sideways correction (time)

```
total_bars = Z.end.index - W.start.index
w_bars = W.duration_bars

total_bars > 3 x w_bars → 1.0점
otherwise               → 0.3점
```

---

## Fibonacci Scoring

| Check | Ratio |
|-------|-------|
| X1 retracement of W | `\|X1\| / \|W\|` |
| Y retracement of X1 | `\|Y\| / \|X1\|` |
| X2 retracement of Y | `\|X2\| / \|Y\|` |

---

## Source Reference

- `rules/consolidated_rules.json`: `COMBO_ZIGZAG_FLAT_FLAT`
- Implementation: `patterns/corrective/combination.py` → `ComboZigzagFlatFlatDetector`
