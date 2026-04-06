# 8. Expanded Flat

**Category**: Corrective  
**Subdivision**: 3-3-5  
**Labels**: A, B, C  
**Swing Points**: 4  
**Prior Weight**: 1.00 (가장 흔한 flat 유형)  

---

## Structure

```
        (B)
       / 
      /   
     /    
(0) /     
  \/      
  (A)     
   \      
    \ C   
     \    
      \   
       (C)

B가 A 시작점을 초과 (new price territory)
C가 A 끝점을 크게 초과
```

- **가장 흔한 flat 유형**
- B가 A 시작점을 넘고, C가 A 끝점을 크게 넘음

---

## Cardinal Rules (위반 시 즉시 기각)

### CR-1: Subdivision 3-3-5

### CR-2: Wave B retraces at least 90% of Wave A

```
|B| / |A| >= 0.90
```

### CR-3: Wave B exceeds the start of Wave A

```
Upward flat:   B.end.price < A.start.price   (B goes beyond A start downward)
Downward flat: B.end.price > A.start.price
```

Regular Flat과의 핵심 차이: B가 A의 시작점을 넘어서 새로운 가격 영역에 진입.

### CR-4: Wave C exceeds the end of Wave A substantially

```
c_ratio = |C| / |A| > 1.0
```

### CR-5: Wave A cannot be a triangle

---

## Guidelines (점수 반영)

### G-1: Wave B reaches 100%~138.2% of Wave A

```
b_ratio = |B| / |A|

Ideal:   1.0 <= b_ratio <= 1.382  → 1.0점
Partial: 0.90 <= b_ratio <= 1.618 → 0.5점
```

### G-2: Wave C reaches 1.618x Wave A

```
c_ratio = |C| / |A|

Ideal:   1.382 <= c_ratio <= 1.90  → 1.0점
Partial: 1.0 <= c_ratio <= 2.618   → 0.5점
```

---

## Fibonacci Scoring

| Check | Ratio | Ideal Values |
|-------|-------|-------------|
| B retracement of A | `\|B\| / \|A\|` | 1.000, 1.272, 1.382 |
| C extension of A | `\|C\| / \|A\|` | 1.618, 2.618 |

---

## 다른 Flat 유형과 비교

| 항목 | Regular | Expanded | Running |
|------|---------|----------|---------|
| B vs A start | B 도달 안 함 | **B 초과** | B 초과 |
| C vs A end | C ≈ A end | **C >> A end** | C < A end |
| 빈도 | 보통 | **가장 흔함** | 드묾 |

---

## Source Reference

- Frost & Prechter, Chapter 1
- `rules/consolidated_rules.json`: `EXPANDED_FLAT`
- Implementation: `patterns/corrective/flat.py` → `ExpandedFlatDetector`
