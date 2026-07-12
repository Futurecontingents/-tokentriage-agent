# Scientific Paper Quality Assurance

## Outcome

`SCIENTIFIC_PAPER_COMPLETE`

The final artifact is `paper/main.pdf`, generated from `paper/main.tex` and the
CSV-backed figure/table pipeline. The production A6.1 commit, tag, image, and
runtime are unchanged.

## Build record

| Check | Result |
|---|---|
| Build command | `make -C paper all` |
| Compiler selected | Tectonic fallback (no `latexmk` present) |
| PDF pages | 12 |
| Page size | US Letter, 612 x 792 pt |
| File size | 191,035 bytes |
| PDF SHA-256 | `5812c6322efaa0938faff00d20dadc1a6bcb1b85c2a996211638b6b45091fbae` |
| Figures | 8 source figures, each exported as PDF and PNG (16 files) |
| Tables | 11 generated LaTeX tables |
| Broken citations/references | 0 |
| Final-log overfull boxes | 0 |

The final log retains ordinary underfull-line warnings from narrow two-column
text and bibliography entries. Page rendering confirmed that they do not create
visible gaps, clipping, overlap, or unreadable content.

## Validation record

| Command/check | Result |
|---|---|
| Full pytest | 371 passed in 1.02 s |
| `paper/scripts/validate_claims.py` | passed; 29 experiments, 22 evidence claims |
| Experiment-registry SHA-256 reported by validator | `6a95a2b4a342125b3b08e755571ab2155b9b6e509ed3281742f9892ed0616f3e` |
| Figure regeneration | passed |
| Table regeneration | passed |
| `git diff --check` | passed |
| Absolute/local URL scan | no `/Users/`, `file://`, or `localhost:` in paper, README, or changelog |
| Suspicious-claim scan | only the validator's prohibited-pattern definitions matched; no narrative violation |
| Secret-pattern scan | no assigned API key, bearer token, or credential value found |

The existing README contains a blank-environment example for
`FIREWORKS_API_KEY`; manual review confirmed that it assigns no secret.

## Visual inspection

The compiled PDF was rendered with Poppler at 120 DPI. Every page (1--12) was
reviewed individually and in a 3x4 contact sheet.

Checks completed:

- title, author, abstract, and two-column hierarchy are legible;
- tables fit their intended one- or two-column width;
- all eight figures are sharp and labels are readable;
- architecture arrows distinguish verified local acceptance from remote
  MiniMax/Kimi routing;
- the Pareto plot labels incomparable suites and does not truncate the y-axis
  misleadingly;
- no text or table is clipped;
- no figure overlaps body text;
- no blank page exists;
- references and appendix continue normally on page 12;
- page numbering is continuous;
- no local path, raw secret, sealed prompt, or internal debug note is visible.

Two defects were corrected during inspection: crossed semantics in the first
architecture diagram and excess vertical whitespace in the output-lifecycle
figure. The final render was inspected after both corrections.

## Scientific integrity checks

- A0, A6, and A6.1 values match canonical CSV and frozen JSON artifacts.
- A6.1 per-domain rows sum to 119/128.
- Paired statistics are reproducible and are not described as significant.
- The 92.97% A6.1 result is consistently labeled local sealed evidence.
- The historical 89.5% / 6,033-token observation carries its incomplete
  independent-provenance warning.
- Missing experiment cells use `--` or are described as not evaluated.
- Remaining A6.1 errors are not assigned speculative task-level causes.
- Related work cites primary papers and official documentation only.
