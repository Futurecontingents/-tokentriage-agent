# Final Submission Checklist

Submission is complete. The checked items record the verified release state.

## Repository

- [x] Public GitHub repository uses the MIT license.
- [x] README describes the submitted A2 architecture and Docker image.
- [x] Runtime source contains no static model allowlist or hardcoded exact model ID.
- [x] `.env`, credentials, model weights, generated output, and caches are excluded.
- [x] Measured, estimated, and historical evidence are separated.
- [x] Obsolete research reports are marked historical and archived.

## Docker

- [x] Public image: `futurecontingents/tokentriage-agent:final`.
- [x] Digest: `sha256:7aa408f8e39d4559ca69ca71b83e75d04f3b4f01ab24ce38e2191004bd8909fc`.
- [x] linux/amd64 manifest is present.
- [x] Anonymous pull from a clean Docker daemon succeeds.
- [x] Image reads `/input/tasks.json` and writes `/output/results.json`.
- [x] Output schema is exactly `task_id` plus string `answer`.
- [x] Final task coverage is complete with no empty answers.
- [x] Final evaluator-style run exits 0 within 2 vCPU / 4 GB.
- [x] Credentials and `ALLOWED_MODELS` are injected only at runtime.

## Evidence

- [x] Official retired task verification is recorded.
- [x] Provider tokens are reported only where usage metadata was collected.
- [x] Expected accuracy/token figures are labeled as estimates.
- [x] Historical competition observations are labeled as historical.
