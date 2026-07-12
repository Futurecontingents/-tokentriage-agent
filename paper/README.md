# TokenTriage Research Paper

This directory contains the scientific-style project paper and its reproducible
experimental record. It describes the frozen A6.1 release; later paper commits
do not change production behavior or move the release tag.

## Build

From the repository root:

```bash
make -C paper all
```

The Makefile regenerates all figures and tables, validates headline claims, and
compiles `paper/main.pdf`. It prefers `latexmk`, falls back to `tectonic`, and
then to a conventional `pdflatex`/`bibtex` sequence.

Useful targets:

```bash
make -C paper data
make -C paper figures
make -C paper tables
make -C paper validate
make -C paper pdf
make -C paper clean
```

## Evidence policy

Every numerical paper claim is traceable to `data/experiment_registry.csv`,
`data/evidence_registry.csv`, or another named CSV. Evidence classes distinguish
official/public observations, local sealed runs, diagnostics, synthetic stress,
container smoke, unit tests, estimates, and unresolved historical records.

The paper does not reproduce sealed prompts or expected answers. The 92.97%
A6.1 result is a local sealed result, not an official competition score.

## Project citation

This is a project citation, not a peer-reviewed publication:

```bibtex
@misc{breikin2026tokentriage,
  title={TokenTriage: Accuracy- and Token-Aware Multi-Model Routing for Resource-Constrained Structured Task Solving},
  author={Breikin, Mikhail},
  year={2026},
  howpublished={GitHub repository}
}
```
