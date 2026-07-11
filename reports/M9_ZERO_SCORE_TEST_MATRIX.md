# M9 Zero-Score Test Matrix

| Gate | Result |
|---|---|
| Exact old parser reproduction | reproduced whitespace and JSON-array empty intersections |
| Allowlist format matrix | scalar, quoted, comma, whitespace, newline, JSON, Python list, duplicates, null-like values pass |
| Source Kimi canary | mocked request/response, replacement, public schema, ID preservation pass |
| Typed response serialization | integer, boolean, null, nested list/object, dotted-key object pass |
| ID/order/duplicate handling | ASCII, leading zeros, UUID-like, Unicode, slash, duplicate rows pass |
| Pending finalization | pending count is zero after normal exit; safe failures are retained publicly as typed fallbacks |
| Zero-score harness | nine valid-schema 0/N modes reproduced |
| Focused test run | 98 passed |

Clean linux/amd64 image, constrained resource, forced-kill, credentialed
canary, and freshly pulled registry-image gates are recorded in the release
handoff after execution; none is implied by mocked source tests.
