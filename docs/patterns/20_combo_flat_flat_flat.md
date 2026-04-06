# 20. Combination: Flat + Flat + Flat (W-X-Y-X-Z)

**Category**: Corrective (Triple Combination)  
**Structure**: W(flat) — X1 — Y(flat) — X2 — Z(flat)  
**Labels**: W, X1, Y, X2, Z  
**Swing Points**: 6 (top-level)  
**Prior Weight**: 0.50 (매우 드문 패턴)  

---

## Structure

```
W(flat) — X1(corrective) — Y(flat) — X2(corrective) — Z(flat)

세 개의 flat이 연결된 최대 확장 횡보 조정
```

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: W, Y, and Z are all flats

셋 모두 flat rules 통과.

### CR-2: Both X waves are corrective

```
Upward:
  X1.end.price > W.start.price
  X2.end.price > Y.start.price
```

### CR-3: No zigzags, no triangles

Zigzag 0개, triangle 0개 (자동 충족).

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

- `rules/consolidated_rules.json`: `COMBO_FLAT_FLAT_FLAT`
- Implementation: `patterns/corrective/combination.py` → `ComboFlatFlatFlatDetector`
