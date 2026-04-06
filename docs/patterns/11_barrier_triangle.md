# 11. Barrier Triangle

**Category**: Corrective  
**Subdivision**: 3-3-3-3-3  
**Labels**: A, B, C, D, E  
**Swing Points**: 6  
**Prior Weight**: 0.75 (드문 변형)  

---

## Structure

```
(A)
 |\   (C)
 | \  /\   (E)
 |  \/  \  /\
 |  (B)  \/  \→ thrust
 |       (D)
 |______________ B-D trendline (horizontal)

B-D trendline은 수평
A-C trendline은 B-D 방향으로 수렴
```

- Contracting Triangle의 드문 변형
- B-D 라인이 수평으로 지지선/저항선 역할

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: Subdivision 3-3-3-3-3

### CR-2: At least 4 of 5 subwaves must be zigzags

### CR-3: B-D trendline is essentially horizontal

```
price_range = max(|A|, |B|)
bd_diff = |B.end.price - D.end.price|

bd_diff / price_range <= 0.20   (20% tolerance)
```

**구현 상수**: `BARRIER_TOLERANCE_RATIO = 0.02`, 실제 검증은 `0.02 x 10 = 0.20` (20%)

### CR-4: A-C trendline converges toward B-D line

```
|C| < |A|
```

C가 A보다 짧아서 A-C 라인이 B-D 수평선 쪽으로 수렴.

---

## Shape Validation (사전 필터)

```
1. 6포인트 교대 방향 검증 (base triangle filter)
2. B-D 수평 검증: |B.end - D.end| / price_range <= 0.20
3. A-C 수렴 검증: |C| < |A|
```

---

## Guidelines (점수 반영)

드문 패턴이므로 기본 가이드라인 점수 **0.5점** 적용.

---

## Fibonacci Scoring

| Check | Ratio |
|-------|-------|
| B retracement of A | `\|B\| / \|A\|` |
| C retracement of B | `\|C\| / \|B\|` |
| D retracement of C | `\|D\| / \|C\|` |
| E retracement of D | `\|E\| / \|D\|` |

---

## Contracting Triangle과의 차이

| 항목 | Contracting | Barrier |
|------|-------------|---------|
| B-D trendline | 기울어짐 (수렴) | **수평** |
| 핵심 체크 | C<A, D<B, E<C | B≈D (수평) + C<A |
| 빈도 | 흔함 | 드묾 |

---

## Source Reference

- Frost & Prechter, Chapter 1
- `rules/consolidated_rules.json`: `BARRIER_TRIANGLE`
- Implementation: `patterns/corrective/triangle.py` → `BarrierTriangleDetector`
