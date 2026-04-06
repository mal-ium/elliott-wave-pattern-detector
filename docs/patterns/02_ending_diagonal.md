# 2. Ending Diagonal

**Category**: Motive  
**Subdivision**: 3-3-3-3-3  
**Labels**: 1, 2, 3, 4, 5  
**Swing Points**: 6  
**Position**: Wave 5 or Wave C only  
**Prior Weight**: 0.90  

---

## Structure

```
Contracting (most common):

     (1)
    / \  (3)
   /   \/  \
  /   (2) \ (5)
 /        \/  \
(0)      (4)   end

Trendlines converge (wedge shape)
Wave 4 overlaps Wave 1 price territory
```

- All five subwaves subdivide into **threes** (3-3-3-3-3)
- Appears only at the **end** of larger patterns (wave 5 or wave C)
- Signals exhaustion of the larger trend

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: Wave 4 must overlap Wave 1 price territory

```
Uptrend:   W4.end.price < W1.end.price   (W4 low enters W1 range)
Downtrend: W4.end.price > W1.end.price
```

Impulse와 정반대: Diagonal에서는 Wave 4가 반드시 Wave 1 영역에 겹쳐야 한다.

### CR-2: Wave 3 is never the shortest among Waves 1, 3, 5

```
NOT (|W3| < |W1| AND |W3| < |W5|)
```

### CR-3: No reactionary wave fully retraces the preceding actionary wave

```
Uptrend:
  W2.end.price > W1.start.price   (W2 doesn't retrace past W1 origin)
  W4.end.price > W3.start.price   (W4 doesn't retrace past W3 origin)

Downtrend:
  W2.end.price < W1.start.price
  W4.end.price < W3.start.price
```

### CR-4: Diagonal must be contracting or expanding

```
Contracting: |W1| > |W3| > |W5| AND |W2| > |W4|
Expanding:   |W1| < |W3| < |W5| AND |W2| < |W4|

At least one form must hold.
```

### CR-5: Appears only in Wave 5 or Wave C position

외부에서 검증 (orchestrator level). 더 큰 패턴의 wave 5 또는 wave C 위치에서만 유효.

---

## Shape Validation (사전 필터)

### Uptrend

```
p1 > p0     — Wave 1 상승
p2 < p1     — Wave 2 하락
p3 > p2     — Wave 3 상승
p4 < p3     — Wave 4 하락
p4 < p1     — Wave 4가 Wave 1 영역에 겹침 (핵심)
p5 > p4     — Wave 5 상승
```

### Downtrend

```
p1 < p0, p2 > p1, p3 < p2, p4 > p3, p4 > p1, p5 < p4
```

---

## Guidelines (점수 반영)

### G-1: Contracting form is more common

```
|W1| > |W3| > |W5| → 1.0점
otherwise           → 0.3점
```

### G-2: Wedge shape — converging trendlines

```
|W2| > |W4| → 1.0점
otherwise   → 0.3점
```

### G-3: Wave 5 shorter than Wave 3

```
|W5| < |W3| → 1.0점
otherwise   → 0.5점
```

Wave 5는 종종 1-3 trendline에 미달하거나 약간 넘는다 (throw-over).

---

## Fibonacci Scoring

| Check | Ratio |
|-------|-------|
| W2 retracement of W1 | `\|W2\| / \|W1\|` |
| W3 retracement of W2 | `\|W3\| / \|W2\|` |
| W4 retracement of W3 | `\|W4\| / \|W3\|` |
| W5 retracement of W4 | `\|W5\| / \|W4\|` |

각각 가장 가까운 Fibonacci 비율과의 편차로 점수 산출.

---

## Source Reference

- Frost & Prechter, Chapter 1
- `rules/consolidated_rules.json`: `ENDING_DIAGONAL`
- Implementation: `patterns/motive/ending_diagonal.py`
