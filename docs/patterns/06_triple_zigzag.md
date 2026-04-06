# 6. Triple Zigzag

**Category**: Corrective  
**Subdivision**: 5-3-5 — X — 5-3-5 — X — 5-3-5  
**Labels**: W, X1, Y, X2, Z  
**Swing Points**: 12  
**Prior Weight**: 0.65  

---

## Structure

```
W(zigzag) — X1 — Y(zigzag) — X2 — Z(zigzag)

세 개의 zigzag이 두 개의 X wave로 연결된 구조.
매우 드물며, double zigzag으로도 충분하지 않은 경우에만 발생.
```

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: W, Y, Z are each complete zigzags (5-3-5)

세 개 모두 zigzag cardinal rules를 통과해야 한다.

### CR-2: X waves don't fully retrace previous zigzag

```
Upward:
  X1.end.price > W.start.price
  X2.end.price > Y.start.price

Downward:
  X1.end.price < W.start.price
  X2.end.price < Y.start.price
```

### CR-3: Each successive zigzag extends beyond previous

```
Upward:
  Y.end.price > W.end.price
  Z.end.price > Y.end.price

Downward:
  Y.end.price < W.end.price
  Z.end.price < Y.end.price
```

---

## Shape Validation (사전 필터)

### Upward (12 points)

```
p[1]>p[0], p[2]<p[1], p[3]>p[2]       — W: zigzag up
p[4]<p[3]                               — X1: down
p[5]>p[4], p[6]<p[5], p[7]>p[6]       — Y: zigzag up
p[8]<p[7]                               — X2: down
p[9]>p[8], p[10]<p[9], p[11]>p[10]    — Z: zigzag up
p[7]>p[3]                               — Y extends beyond W
p[11]>p[7]                              — Z extends beyond Y
```

---

## Guidelines (점수 반영)

### G-1: X waves are shallow

```
x1_retrace = |X1| / |W|
x2_retrace = |X2| / |Y|

Both < 0.618 → 1.0점
Both < 0.786 → 0.5점
```

### G-2: W, Y, Z roughly similar in length

```
lengths = [|W|, |Y|, |Z|]
max / min < 2.0 → 1.0점
max / min < 3.0 → 0.5점
```

---

## Fibonacci Scoring

| Check | Ratio |
|-------|-------|
| X1 retracement of W | `\|X1\| / \|W\|` |
| Y extension of W | `\|Y\| / \|W\|` |
| X2 retracement of Y | `\|X2\| / \|Y\|` |
| Z extension of Y | `\|Z\| / \|Y\|` |

---

## Source Reference

- Frost & Prechter, Chapter 1
- `rules/consolidated_rules.json`: `TRIPLE_ZIGZAG`
- Implementation: `patterns/corrective/zigzag.py` → `TripleZigzagDetector`
