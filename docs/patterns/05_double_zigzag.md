# 5. Double Zigzag

**Category**: Corrective  
**Subdivision**: 5-3-5 — X — 5-3-5  
**Labels**: W, X, Y (top-level); W.A, W.B, W.C, X, Y.A, Y.B, Y.C (detail)  
**Swing Points**: 8  
**Prior Weight**: 0.85  

---

## Structure

```
(0)
  \  W(zigzag)
   \___
       |\ X (corrective, 상승)
       | \___
            |\ Y(zigzag)
            | \___
                  (end)

W and Y: each a complete zigzag (5-3-5)
X: corrective wave connecting W and Y
```

- 단일 zigzag으로 조정이 부족할 때 발생
- X wave는 보통 W의 shallow retracement

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: W and Y are each complete zigzags (5-3-5)

W와 Y 각각이 zigzag cardinal rules를 통과해야 한다.

### CR-2: X wave doesn't fully retrace W

```
Upward:   X.end.price > W.start.price
Downward: X.end.price < W.start.price
```

X wave가 W 전체를 되돌리면 안 된다.

### CR-3: Y must move beyond the end of W

```
Upward:   Y.end.price > W.end.price
Downward: Y.end.price < W.end.price
```

---

## Shape Validation (사전 필터)

### Upward Double Zigzag (8 points)

```
p[1] > p[0], p[2] < p[1], p[3] > p[2]     — W: zigzag up
p[4] < p[3]                                 — X: down
p[5] > p[4], p[6] < p[5], p[7] > p[6]     — Y: zigzag up
p[7] > p[3]                                 — Y end beyond W end
```

### Downward: 모든 부등호 반전

---

## Guidelines (점수 반영)

### G-1: X is a shallow retracement of W

```
x_retrace = |X| / |W|

Ideal:   0.236 <= x_retrace <= 0.618 → 1.0점
Partial: x_retrace < 0.786           → 0.5점
```

### G-2: W and Y roughly equal in length

```
ratio = |Y| / |W|

0.618 <= ratio <= 1.618 → 1.0점
otherwise               → 0.3점
```

---

## Fibonacci Scoring

| Check | Ratio |
|-------|-------|
| X retracement of W | `\|X\| / \|W\|` |
| Y extension of W | `\|Y\| / \|W\|` |

---

## Source Reference

- Frost & Prechter, Chapter 1
- `rules/consolidated_rules.json`: `DOUBLE_ZIGZAG`
- Implementation: `patterns/corrective/zigzag.py` → `DoubleZigzagDetector`
