# 12. Expanding Triangle

**Category**: Corrective  
**Subdivision**: 3-3-3-3-3  
**Labels**: A, B, C, D, E  
**Swing Points**: 6  
**Prior Weight**: 0.65 (드문 패턴)  

---

## Structure

```
          (D)
         /|
        / |
   (B) /  |
    |\/   |
    |/\   |
   (A) \  |
        \ | (E)
         \|/
         (C)

A-C trendline과 B-D trendline이 확산 (diverge)
각 연속 파동의 크기가 증가
```

- Contracting Triangle의 반대: 파동이 점점 커짐
- 주로 원자재 시장에서 나타남
- 매우 드문 패턴

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: Subdivision 3-3-3-3-3

### CR-2: At least 4 of 5 subwaves must be zigzags

### CR-3: Diverging trendlines — |C| > |A|, |D| > |B|

```
|C| > |A|    — C가 A보다 큼
|D| > |B|    — D가 B보다 큼
```

### CR-4: Each subwave retraces 100%~150% of predecessor

```
For each consecutive pair (i, i+1):
  ratio = |Wave[i+1]| / |Wave[i]|
  0.90 <= ratio <= 1.60   (slightly relaxed tolerance)
```

모든 연속 파동 쌍이 이 범위를 만족해야 한다.

---

## Shape Validation (사전 필터)

```
1. 6포인트 교대 방향 검증
2. Diverging: |C| > |A| AND |D| > |B|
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

## Source Reference

- Frost & Prechter, Chapter 1
- `rules/consolidated_rules.json`: `EXPANDING_TRIANGLE`
- Implementation: `patterns/corrective/triangle.py` → `ExpandingTriangleDetector`
