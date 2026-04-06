# 19. Combination: Zigzag + Flat + Triangle (W-X-Y-X-Z)

**Category**: Corrective (Triple Combination)  
**Structure**: W(zigzag) — X1 — Y(flat) — X2 — Z(triangle)  
**Labels**: W, X1, Y, X2, Z  
**Swing Points**: 6 (top-level)  
**Prior Weight**: 0.55  

---

## Structure

```
W(zigzag) — X1(corrective) — Y(flat) — X2(corrective) — Z(triangle)

Triangle이 마지막 component → 조정 거의 완료
```

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: W is a zigzag, Y is a flat, Z is a triangle

각각 해당 패턴 rules 통과.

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

## Source Reference

- `rules/consolidated_rules.json`: `COMBO_ZIGZAG_FLAT_TRIANGLE`
- Implementation: `patterns/corrective/combination.py` → `ComboZigzagFlatTriangleDetector`
