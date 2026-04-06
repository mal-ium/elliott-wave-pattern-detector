# 4. Zigzag (Single)

**Category**: Corrective  
**Subdivision**: 5-3-5  
**Labels**: A, B, C  
**Swing Points**: 4  
**Prior Weight**: 1.00  

---

## Structure

```
Downward Zigzag (하락 조정):

(0)
  \
   \ A
    \
     (A)
      /\
     /  \ C
    B    \
   (B)    \
           (C)

A: 5-wave motive (하락)
B: 3-wave corrective (상승)
C: 5-wave motive (하락)
```

- **Sharp correction** — 빠르고 깊은 조정
- Wave 2 또는 Wave A 위치에서 자주 나타남

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: Subdivision 5-3-5

Wave A는 5파동(motive), Wave B는 3파동(corrective), Wave C는 5파동(motive).

### CR-2: Wave B cannot retrace beyond start of Wave A

```
Upward zigzag:   B.end.price > A.start.price
Downward zigzag: B.end.price < A.start.price
```

Wave B의 끝점이 Wave A의 시작점을 넘을 수 없다.

### CR-3: Wave C must move beyond the end of Wave A

```
Upward zigzag:   C.end.price > A.end.price
Downward zigzag: C.end.price < A.end.price
```

Wave C는 반드시 Wave A의 끝점을 넘어야 한다.

---

## Shape Validation (사전 필터)

### Upward Zigzag

```
p1 > p0     — A 상승
p2 < p1     — B 하락
p2 > p0     — B가 A 시작점 아래로 가지 않음
p3 > p1     — C가 A 끝점 위를 넘음
```

### Downward Zigzag

```
p1 < p0     — A 하락
p2 > p1     — B 상승
p2 < p0     — B가 A 시작점 위로 가지 않음
p3 < p1     — C가 A 끝점 아래를 넘음
```

---

## Guidelines (점수 반영)

### G-1: Wave B retraces 38.2%~61.8% of Wave A

```
retrace_B = |B| / |A|

Ideal:   0.382 <= retrace_B <= 0.618 → 1.0점
Partial: 0.236 <= retrace_B <= 0.786 → 0.5점
```

### G-2: Wave C equals Wave A in length, or extends to 1.618x

```
ratio_C_A = |C| / |A|

C ≈ A:     0.85 <= ratio <= 1.15  → 1.0점
C ≈ 1.618A: 1.50 <= ratio <= 1.75  → 1.0점
Partial:   0.618 <= ratio <= 2.618 → 0.5점
```

### G-3: Sharp correction (Wave A is steep)

```
steepness = |A.price_change| / A.duration_bars
steepness > 0 → 0.7점 (정량화 어려워 부분 점수)
```

---

## Fibonacci Scoring

| Check | Ratio | Ideal Values |
|-------|-------|-------------|
| B retracement of A | `\|B\| / \|A\|` | 0.382, 0.500, 0.618 |
| C extension of A | `\|C\| / \|A\|` | 1.000, 1.618 |

---

## Source Reference

- Frost & Prechter, Chapter 1: pp. 35-37
- `rules/consolidated_rules.json`: `ZIGZAG`
- Implementation: `patterns/corrective/zigzag.py` → `ZigzagDetector`
