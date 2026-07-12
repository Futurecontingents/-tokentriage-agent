# Final Scientific Paper QA

Date: 2026-07-12

The final paper is built from `paper/main.tex`, generated CSV-backed tables,
and ten reproducible figures. QA covers claim validation, LaTeX warnings,
references/citations, overfull boxes, page count, visual rendering of every
page, local-path scans, and secret/leakage scans.

## Final results

- title: *TokenTriage: Accuracy--Token Trade-offs and Reliability in
  Resource-Constrained Multi-Task LLM Inference*
- author: Mikhail Breikin
- build: Tectonic successful with bibliography and three TeX passes
- length: 14 letter-size pages, professional two-column layout
- figures: 10 PDF/PNG pairs, regenerated from public aggregate CSVs
- claim validation: 22 experiments, 26 evidence records; passed
- references/citations: no missing or undefined references or citations
- layout: no overfull boxes; underfull spacing warnings were visually benign
- visual QA: all 14 pages rendered and inspected; no clipped figures, tables,
  headings, or page content observed
- security/portability: no credential values, private keys, sealed answers,
  model weights, or machine-specific paths in paper sources

The paper is an independent project report and makes no peer-review or venue claim.
