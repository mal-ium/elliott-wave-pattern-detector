# 16. Combination: Flat + Flat (W-X-Y)

**Category**: Corrective (Double Combination)  
**Structure**: W(flat) — X — Y(flat)  
**Labels**: W, X, Y  
**Swing Points**: 4 (top-level)  
**Prior Weight**: 0.75  

---

## Structure

```
W(flat, 3-3-5) — X(corrective) — Y(flat, 3-3-5)

두 개의 flat이 연결된 확장된 횡보 조정
```

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: W and Y are each flats

W와 Y 모두 flat rules 통과.

### CR-2: X is a corrective wave separating W and Y

```
Upward:   X.end.price > W.start.price
Downward: X.end.price < W.start.price
```

### CR-3: Maximum one zigzag (here: zero)

Zigzag component가 없어야 한다 (자동 충족).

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

- `rules/consolidated_rules.json`: `COMBO_FLAT_FLAT`
- Implementation: `patterns/corrective/combination.py` → `ComboFlatFlatDetector`
