# Ultimate Code Generation Results

The independent lab contains 64 development, 48 validation, and 32 fresh-code
seal tasks across eight families. CG0 Python synthesis accepted 0/64 development
and 0/48 validation. CG1/CG2 local coder paths were rejected on RSS/quality
preflight. One Kimi P0 call passed 48/48 compile
and hidden execution validators using 4707 tokens.

| Variant | Result | Calls/repair |
|---|---|---|
| CG0 Python trivial synthesis | 0 accepted | 0 |
| CG1 local coder direct | rejected preflight | 0 remote |
| CG2 local coder -> compile/tests | rejected preflight | 0 remote |
| CG3 Kimi direct compact | 48/48 | 48 primary |
| CG4 Kimi -> compile | 48/48 | same primary outputs |
| CG5 Kimi -> supplied/hidden tests | 48/48 | same primary outputs |
| CG6 Kimi -> generated tests -> repair | not triggered | 0 repair |
| CG7 MiniMax analyst -> Kimi | dominated; no objective failure trigger | 0 extra |
| CG8 MiniMax adversarial tests -> repair | dominated; no objective failure trigger | 0 extra |
| CG9 two Kimi candidates -> selector | rejected blind duplication | 0 extra |

Second calls remain allowed only after machine-checkable failure.
