# Ultimate Local and Python Cascades

| Architecture | Accuracy evidence | Calls | Tokens | Decision |
|---|---:|---:|---:|---|
| A0 control | 72/96 sealed | 96 | 19010 | control |
| A1 Python exact -> control | 72/96 proxy | 96 | 19010 | no sealed Python accepts |
| A2 local selective -> control | 72/96 proxy | 96 | 19010 | local coverage 0 |
| A3 Python -> local -> control | 72/96 proxy | 96 | 19010 | same as A0 |
| A4 Python/local -> MiniMax/Kimi | 86/96 sealed | 96 | 19220 | selected |
| A5 zero-token | 0/96 sealed | 0 | 0 | fails gate |
| A6 ultra-low cascade | 0/96 safe coverage | 0 | 0 | no reliable candidate |
| A7 <=2500 | no qualifying architecture | n/a | n/a | local precision blocks target |
| A8 <=4000 | 86/96 sealed; 3804/19 scaled | 19 | 3804 | Pareto winner |
| A9 max accuracy | 86/96 sealed | 96 | 19220 | same frozen hybrid |

Proxy rows indicate behavior-equivalent cascades when the added tier accepted
nothing; they are not claimed as independent paid runs.
