# Contract results

Direct MiniMax P0 and Kimi P3 each scored 66/72. All six strict scientific
notation cases were semantically correct but parsed as numeric `1e-06` instead
of the explicitly requested lexical `1e-6`.

The full-input literal solver accepted 24 cases—integer, decimal, scientific,
and boolean—and was 24/24 correct with zero false accepts. The integrated
deterministic/Kimi architecture reached 72/72 contracts. Same-model and
cross-model repairs each produced only 18/24 exact repairs and were rejected as
slower and less reliable.

MiniMax structured P5 was 39/48 with nine truncations. Kimi structured P5 was
48/48 but slower and used more tokens than Kimi P3, so production uses plain
text plus conservative parsing.
