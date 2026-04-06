# 3. Leading Diagonal

**Category**: Motive  
**Subdivision**: 3-3-3-3-3 or 5-3-5-3-5  
**Labels**: 1, 2, 3, 4, 5  
**Swing Points**: 6  
**Position**: Wave 1 or Wave A only  
**Prior Weight**: 0.85  

---

## Structure

```
Ending Diagonal과 동일한 wedge 형태이나,
트렌드의 시작(Wave 1 또는 Wave A)에 나타남.

     (3)
    / \
   /   \   (5)
  /    (4) / \
(1)  /    /   end
  \/    /
  (2)  /
      (0)

Wave 4 overlaps Wave 1 price territory
Wave 3 must extend beyond Wave 1
```

- Ending Diagonal과 달리 **시작 위치**에서 나타남
- 5-3-5-3-5 subdivision이 3-3-3-3-3보다 더 흔함
- 강력한 후속 움직임을 시사

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: Wave 4 must overlap Wave 1 price territory

```
Uptrend:   W4.end.price < W1.end.price
Downtrend: W4.end.price > W1.end.price
```

### CR-2: Wave 3 is never the shortest among Waves 1, 3, 5

```
NOT (|W3| < |W1| AND |W3| < |W5|)
```

### CR-3: No reactionary wave fully retraces the preceding actionary wave

```
Uptrend:
  W2.end.price > W1.start.price
  W4.end.price > W3.start.price

Downtrend:
  W2.end.price < W1.start.price
  W4.end.price < W3.start.price
```

### CR-4: Diagonal must be contracting or expanding

```
Contracting: |W1| > |W3| > |W5| AND |W2| > |W4|
Expanding:   |W1| < |W3| < |W5| AND |W2| < |W4|
```

### CR-5: Wave 3 must extend beyond Wave 1

```
Uptrend:   W3.end.price > W1.end.price
Downtrend: W3.end.price < W1.end.price
```

Ending Diagonal에는 없는 추가 규칙. Leading Diagonal은 시작 위치이므로 Wave 3가 Wave 1을 반드시 넘어야 한다.

### CR-6: Appears only in Wave 1 or Wave A position

외부에서 검증 (orchestrator level).

---

## Shape Validation (사전 필터)

### Uptrend

```
p1 > p0     — Wave 1 상승
p2 < p1     — Wave 2 하락
p3 > p2     — Wave 3 상승
p3 > p1     — Wave 3가 Wave 1 고점 초과 (핵심)
p4 < p3     — Wave 4 하락
p4 < p1     — Wave 4가 Wave 1 영역에 겹침
p5 > p4     — Wave 5 상승
```

### Downtrend

```
p1 < p0, p2 > p1, p3 < p2, p3 < p1, p4 > p3, p4 > p1, p5 < p4
```

---

## Guidelines (점수 반영)

### G-1: Contracting form is more common

```
|W1| > |W3| > |W5| → 1.0점
otherwise           → 0.3점
```

### G-2: 5-3-5-3-5 subdivision more common than 3-3-3-3-3

현재 subdivision 레벨에서 검증 불가 → 중립 점수 **0.5점**.

### G-3: Indicates a powerful move to follow

```
total_move = |W5.end.price - W1.start.price|
avg_wave = (|W1| + |W3| + |W5|) / 3

total_move > avg_wave x 0.5 → 1.0점
otherwise                   → 0.3점
```

---

## Fibonacci Scoring

| Check | Ratio |
|-------|-------|
| W2 retracement of W1 | `\|W2\| / \|W1\|` |
| W3 retracement of W2 | `\|W3\| / \|W2\|` |
| W4 retracement of W3 | `\|W4\| / \|W3\|` |
| W5 retracement of W4 | `\|W5\| / \|W4\|` |

---

## Ending Diagonal과의 차이점

| 항목 | Leading Diagonal | Ending Diagonal |
|------|-----------------|-----------------|
| Position | Wave 1 or A | Wave 5 or C |
| Subdivision | 3-3-3-3-3 or 5-3-5-3-5 | 3-3-3-3-3 only |
| W3 > W1 | Required | Not required |
| 의미 | 강력한 추세 시작 | 추세 소진 |

---

## Source Reference

- Frost & Prechter, Chapter 1
- `rules/consolidated_rules.json`: `LEADING_DIAGONAL`
- Implementation: `patterns/motive/leading_diagonal.py`
