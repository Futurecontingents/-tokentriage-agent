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

| Clean linux/amd64 archive image | built from commit `3bcd290`; ID `sha256:593a770cb775466a145b70c92b7949bc3b1bae6677ee7ae95cf2e42011ead5ac`; 46,617,015 bytes |
| Clean image no-network smoke | 6 ordered public rows under 4 GB / 2 CPU pass |
| Clean image mocked-Kimi canary | JSON-array and space-separated allowlists each complete one Kimi HTTP request and replace the row |

No Fireworks credential/base URL/allowlist is available in this execution
environment, so a live credentialed provider canary, registry push/pull, and
forced-kill registry-copy validation remain unperformed release gates. None is
implied by mocked source or local-container tests.
