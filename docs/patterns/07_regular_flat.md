# 7. Regular Flat

**Category**: Corrective  
**Subdivision**: 3-3-5  
**Labels**: A, B, C  
**Swing Points**: 4  
**Prior Weight**: 0.95  

---

## Structure

```
      (B)
      /|
     / |
    /  |
(0)/   |
  \    |
   \A  |C
    \  |
    (A)|
      \|
      (C)

A: 3-wave corrective
B: 3-wave corrective (B ≈ A 전체 되돌림)
C: 5-wave motive
```

- **Sideways correction** — 횡보 조정
- Wave 4 또는 Wave B 위치에서 자주 나타남

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: Subdivision 3-3-5

Wave A와 B는 corrective(3파), Wave C는 motive(5파).

### CR-2: Wave B retraces at least 90% of Wave A

```
b_retrace = |B| / |A| >= 0.90
```

모든 flat 유형의 공통 규칙. B가 A의 90% 이상을 되돌려야 한다.

### CR-3: Wave A cannot be a triangle

Wave A가 triangle 패턴이면 안 된다.

### CR-4: Wave B does not exceed the start of Wave A

```
Upward flat:   B.end.price >= A.start.price  (B doesn't go below A start)
Downward flat: B.end.price <= A.start.price
```

Regular Flat에서 B는 A 시작점을 넘지 않는다. (넘으면 Expanded 또는 Running Flat)

### CR-5: Wave C ends near or slightly past end of Wave A

```
c_ratio = |C| / |A|
0.80 <= c_ratio <= 1.30

AND direction-aware check:
  Upward: C.end.price >= A.end.price x 0.95
  Downward: C.end.price <= A.end.price x 1.05
```

C는 A 끝점 근처이거나 약간 넘는 수준에서 끝난다.

---

## Guidelines (점수 반영)

### G-1: Wave B retraces 90%~100% of Wave A

```
b_ratio = |B| / |A|

Ideal:   0.90 <= b_ratio <= 1.05 → 1.0점
Partial: 0.85 <= b_ratio <= 1.10 → 0.5점
```

### G-2: Wave C ends at or slightly past Wave A (100%~105%)

```
c_ratio = |C| / |A|

Ideal:   0.95 <= c_ratio <= 1.10 → 1.0점
Partial: 0.80 <= c_ratio <= 1.30 → 0.5점
```

---

## Fibonacci Scoring

| Check | Ratio | Ideal Values |
|-------|-------|-------------|
| B retracement of A | `\|B\| / \|A\|` | ~1.000 |
| C extension of A | `\|C\| / \|A\|` | 1.000, 1.618 |

---

## Source Reference

- Frost & Prechter, Chapter 1
- `rules/consolidated_rules.json`: `REGULAR_FLAT`
- Implementation: `patterns/corrective/flat.py` → `RegularFlatDetector`
