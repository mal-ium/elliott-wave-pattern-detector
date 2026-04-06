# 9. Running Flat

**Category**: Corrective  
**Subdivision**: 3-3-5  
**Labels**: A, B, C  
**Swing Points**: 4  
**Prior Weight**: 0.70 (드문 패턴)  

---

## Structure

```
        (B)
       /
      /
     /
(0) /
  \/
  (A)
    \
     \ C
      \
      (C)  ← A end에 도달하지 못함

B가 A 시작점을 초과하지만,
C가 A 끝점에 도달하지 못함 → 주추세 방향으로 "running"
```

- **매우 드문 패턴** — 주추세가 극도로 강할 때 발생
- B는 A 시작점을 넘고, C는 A 끝점에 미달

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: Subdivision 3-3-5

### CR-2: Wave B retraces at least 90% of Wave A

```
|B| / |A| >= 0.90
```

### CR-3: Wave B exceeds the start of Wave A

```
Upward flat:   B.end.price < A.start.price
Downward flat: B.end.price > A.start.price
```

Expanded Flat과 동일.

### CR-4: Wave C fails to reach the end of Wave A

```
Upward flat:   C.end.price < A.end.price
Downward flat: C.end.price > A.end.price
```

Expanded Flat과의 핵심 차이: C가 A 끝점에 도달하지 못한다.

### CR-5: Wave A cannot be a triangle

---

## Guidelines (점수 반영)

### G-1: Wave C is 61.8%~100% of Wave A

```
c_ratio = |C| / |A|

Ideal:   0.618 <= c_ratio < 1.0 → 1.0점
Partial: 0.382 <= c_ratio < 1.0 → 0.5점
```

---

## Fibonacci Scoring

| Check | Ratio | Ideal Values |
|-------|-------|-------------|
| B retracement of A | `\|B\| / \|A\|` | 1.000, 1.272 |
| C extension of A | `\|C\| / \|A\|` | 0.618, 1.000 |

---

## Source Reference

- Frost & Prechter, Chapter 1
- `rules/consolidated_rules.json`: `RUNNING_FLAT`
- Implementation: `patterns/corrective/flat.py` → `RunningFlatDetector`
