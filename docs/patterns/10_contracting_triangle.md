# 10. Contracting Triangle

**Category**: Corrective  
**Subdivision**: 3-3-3-3-3  
**Labels**: A, B, C, D, E  
**Swing Points**: 6  
**Prior Weight**: 1.00  

---

## Structure

```
(A)
 |\  (C)
 | \ /\  (E)
 |  X  \/  \
 | / \  (D) \→ thrust
 |/   \/
(B)   (apex)

A-C trendline과 B-D trendline이 수렴 (converge)
각 연속 파동의 크기가 감소
```

- Wave 4 또는 Wave B 위치에서 주로 나타남
- 5개 subwave 모두 corrective (3파동)
- 삼각형 완성 후 thrust (돌파)가 일어남

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: Subdivision 3-3-3-3-3

5개 subwave 모두 corrective pattern.

### CR-2: At least 4 of 5 subwaves must be zigzags

최소 4개가 zigzag 또는 zigzag 변형이어야 함. 복잡한 subwave는 최대 1개 (보통 C 또는 D).

### CR-3: Converging trendlines — |C| < |A|, |D| < |B|, |E| < |C|

```
|C| < |A|    — C가 A보다 짧음
|D| < |B|    — D가 B보다 짧음
|E| < |C|    — E가 C보다 짧음

where |X| = abs(X.end.price - X.start.price)
```

같은 방향의 연속 파동이 점점 작아져야 한다.

### CR-4: Wave E ends within price territory of Wave A

```
A_low  = min(A.start.price, A.end.price)
A_high = max(A.start.price, A.end.price)

A_low <= E.end.price <= A_high
```

Wave E의 끝점이 Wave A의 가격 범위 안에 있어야 한다.

---

## Shape Validation (사전 필터)

6개 포인트가 교대 방향으로 움직이는지 검증:

```
Upward triangle:
  p[1]>p[0], p[2]<p[1], p[3]>p[2], p[4]<p[3], p[5]>p[4]

+ variant filter:
  |C| < |A| AND |D| < |B| AND |E| < |C|
```

---

## Guidelines (점수 반영)

### G-1: Wave E often falls short of A-C trendline

```
e_ratio = |E| / |A|

e_ratio < 0.618 → 1.0점
e_ratio < 0.786 → 0.7점
otherwise       → 0.3점
```

### G-2: Typically in Wave 4 or Wave B position

현재 레벨에서 검증 불가 → 0.5점 (중립).

### G-3: Post-triangle thrust equals widest part of triangle

삼각형 완성 후 돌파 움직임이 삼각형의 가장 넓은 부분(A)과 비슷한 크기.

---

## Fibonacci Scoring

| Check | Ratio |
|-------|-------|
| B retracement of A | `\|B\| / \|A\|` |
| C retracement of B | `\|C\| / \|B\|` |
| D retracement of C | `\|D\| / \|C\|` |
| E retracement of D | `\|E\| / \|D\|` |

---

## Source Reference

- Frost & Prechter, Chapter 1
- `rules/consolidated_rules.json`: `CONTRACTING_TRIANGLE`
- Implementation: `patterns/corrective/triangle.py` → `ContractingTriangleDetector`
