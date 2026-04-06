# 1. Impulse Wave

**Category**: Motive  
**Subdivision**: 5-3-5-3-5  
**Labels**: 1, 2, 3, 4, 5  
**Swing Points**: 6 (5 waves = 6 turning points)  
**Prior Weight**: 1.00  

---

## Structure

```
        (3)
       / \
      /   \     (5)
     /     \   / \
   (1)     \ /   \
   / \     (4)    \
  /   \            \
(0)   (2)           end
```

- Waves 1, 3, 5: **motive** (5-wave subdivision each)
- Waves 2, 4: **corrective** (3-wave subdivision each)

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: Wave 2 never retraces beyond start of Wave 1

```
Uptrend:   W2.end.price > W1.start.price
Downtrend: W2.end.price < W1.start.price
```

Wave 2는 Wave 1의 시작점을 넘어서 되돌릴 수 없다.

### CR-2: Wave 3 extends beyond end of Wave 1

```
Uptrend:   W3.end.price > W1.end.price
Downtrend: W3.end.price < W1.end.price
```

Wave 3는 반드시 Wave 1의 끝점을 넘어야 한다.

### CR-3: Wave 3 is never the shortest among Waves 1, 3, 5

```
NOT (|W3| < |W1| AND |W3| < |W5|)

where |Wn| = abs(Wn.end.price - Wn.start.price)
```

Wave 3는 1, 3, 5 중에서 가장 짧을 수 없다. Wave 3가 Wave 1보다 짧고 동시에 Wave 5보다도 짧으면 기각.

### CR-4: Wave 4 never enters the price territory of Wave 1

```
Uptrend:   W4.end.price > W1.end.price
Downtrend: W4.end.price < W1.end.price
```

Wave 4의 끝점이 Wave 1의 끝점 영역에 진입하면 안 된다 (no overlap).

### CR-5: Subdivision 5-3-5-3-5

Waves 1, 3, 5는 5파동(motive) 구조, Waves 2, 4는 3파동(corrective) 구조여야 한다.

---

## Shape Validation (사전 필터)

후보 생성 시 기본 형태를 먼저 검증:

### Uptrend

```
p1 > p0     — Wave 1 상승
p2 < p1     — Wave 2 하락
p3 > p1     — Wave 3 상승, Wave 1 고점 초과
p4 < p3     — Wave 4 하락
p5 > p4     — Wave 5 상승
```

### Downtrend

```
p1 < p0     — Wave 1 하락
p2 > p1     — Wave 2 상승
p3 < p1     — Wave 3 하락, Wave 1 저점 하회
p4 > p3     — Wave 4 상승
p5 < p4     — Wave 5 하락
```

---

## Guidelines (점수 반영, 기각 아님)

### G-1: Wave 3 is the longest wave

```
|W3| >= |W1| AND |W3| >= |W5|
```

- 충족 시: **1.0점**
- 미충족 시: 0점

### G-2: Wave 2 retraces 50%~61.8% of Wave 1

```
retrace_2 = |W2| / |W1|

Ideal:   0.382 <= retrace_2 <= 0.786  → 1.0점
Partial: 0.236 <= retrace_2 <= 0.90   → 0.5점
```

### G-3: Wave 4 retraces 23.6%~38.2% of Wave 3

```
retrace_4 = |W4| / |W3|

Ideal:   0.236 <= retrace_4 <= 0.50   → 1.0점
Partial: 0.15  <= retrace_4 <= 0.618  → 0.5점
```

### G-4: Alternation — Wave 2 and Wave 4 differ in depth

```
|retrace_2 - retrace_4| > 0.10 → 1.0점
otherwise                      → 0.3점
```

Wave 2와 Wave 4의 되돌림 비율이 최소 10% 이상 차이나야 교대(alternation) 원칙 충족.

### G-5: One wave is extended (significantly longer)

```
lengths = [|W1|, |W3|, |W5|]
max_len > 1.5 x second_longest → 1.0점
otherwise                      → 0.3점
```

1, 3, 5파 중 하나가 다른 파동보다 확연히 길어야 한다 (보통 Wave 3).

### G-6: Wave 5 approximately equals Wave 1 in length

```
ratio_5_1 = |W5| / |W1|

Ideal:   0.618 <= ratio <= 1.618  → 1.0점
Partial: 0.382 <= ratio <= 2.618  → 0.5점
```

---

## Fibonacci Scoring

| Check | Ratio | Ideal Values |
|-------|-------|-------------|
| W2 retracement of W1 | `\|W2\| / \|W1\|` | 0.382, 0.500, 0.618 |
| W3 extension of W1 | `\|W3\| / \|W1\|` | 1.618, 2.618 |
| W4 retracement of W3 | `\|W4\| / \|W3\|` | 0.236, 0.382 |
| W5 extension of W1 | `\|W5\| / \|W1\|` | 0.618, 1.000, 1.618 |

Score per check: `max(0, 1.0 - deviation / 0.20)` where deviation = distance to nearest Fibonacci ratio.

---

## Source Reference

- Frost & Prechter, Chapter 1: pp. 21-31
- `rules/consolidated_rules.json`: `IMPULSE`
- Implementation: `patterns/motive/impulse.py`
