# M9 Fresh Stress Review

The original label-blind synthetic stress evidence is retained distinctly:

| Run | Strict result | Calls | Tokens | Status |
|---|---:|---:|---:|---|
| M6 first pass | 55/64 | 48 | 5,053 | first-pass synthetic stress result |
| M7 post-fix | 61/64 | 46 | 4,756 | not independent; post-fix only |

The later result must not be called sealed evidence. The known invalid-validator
notes in `reports/FRESH_HIDDEN_LIKE_VALIDATION.md` remain documented rather than
silently discarded.

During release preparation, live Kimi-only and full-M9 reruns did not yield a
stable reproduced control score; completed public outputs varied while the
runner returned nonzero after task isolation. This is not suitable evidence for
promotion. More importantly, the available first-pass stress result is below a
release-quality no-regression gate, and a clean current image was unavailable
for an independent constrained rerun. No prompt or routing change was made
after observing this result.
