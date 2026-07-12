# Historical Research Archive

This directory preserves pre-A2 experiments, retired candidates, negative results,
benchmark audits, and provenance artifacts. Nothing here is enabled in the submitted
Docker image.

## Archive groups

- [`pre_a2/`](pre_a2/) — root-level reports for A0/A6, V3/V4, M9, local models,
  super-router research, early tournament plans, and prior release decisions.
- [`generalization_tournament/`](generalization_tournament/) — local-only whole-request
  research, provenance, and external-coverage measurements.
- [`runtime_architecture_tournament/`](runtime_architecture_tournament/) — raw staged A0–A5
  tournament records that selected A2.

Historical reports may contain conclusions such as `DO_NOT_SUBMIT`,
`TOKENTRIAGE_NOT_READY`, or an older production image. Those conclusions were correct for
their recorded stage and are superseded by the final submitted A2 release documented in
[`reports/README.md`](../README.md).

Datasets, prompts, and metrics from different archive groups are not directly comparable.
No archived model ID is a production authorization constant.
