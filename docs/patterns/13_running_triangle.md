# 13. Running Triangle

**Category**: Corrective  
**Subdivision**: 3-3-3-3-3  
**Labels**: A, B, C, D, E  
**Swing Points**: 6  
**Prior Weight**: 0.70 (드문 변형)  

---

## Structure

```
        (B)  ← A 시작점을 초과
       / \
      /   \  (D)
(A)  /     \/  \  (E)
  \/       (C)  \/
  (0)            \→ thrust

B가 A 시작점을 넘은 뒤, 이후 파동은 수축
주추세가 매우 강할 때 발생
```

- Contracting Triangle 변형이지만 B가 A 시작점을 넘음
- 주추세 방향으로 "달리는(running)" 형태
- 매우 드문 패턴

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: Subdivision 3-3-3-3-3

### CR-2: At least 4 of 5 subwaves must be zigzags

### CR-3: Wave B exceeds the start of Wave A

```
Upward triangle:   B.end.price < A.start.price   (B goes below A start)
Downward triangle: B.end.price > A.start.price
```

Running Triangle의 핵심 특징.

### CR-4: Contracting shape after Wave B

```
|C| < |A|    — C가 A보다 짧음
|E| < |C|    — E가 C보다 짧음
```

B 이후 수축 형태가 이어져야 한다.

---

## Shape Validation (사전 필터)

```
1. 6포인트 교대 방향 검증
2. B exceeds A start
3. |C| < |A| (수축 시작)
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

## 다른 Triangle 유형과 비교

| 항목 | Contracting | Barrier | Expanding | Running |
|------|-------------|---------|-----------|---------|
| Trendlines | 수렴 | B-D 수평 | 확산 | B초과 + 수축 |
| B vs A start | 초과 안 함 | 초과 안 함 | 초과 안 함 | **B 초과** |
| Size trend | 감소 | 감소 | 증가 | B 후 감소 |
| 빈도 | 흔함 | 드묾 | 드묾 | 드묾 |

---

## Source Reference

- Frost & Prechter, Chapter 1
- `rules/consolidated_rules.json`: `RUNNING_TRIANGLE`
- Implementation: `patterns/corrective/triangle.py` → `RunningTriangleDetector`
