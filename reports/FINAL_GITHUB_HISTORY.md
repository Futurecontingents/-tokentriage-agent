# Final GitHub History

Date: 2026-07-12

## Stable line

- Previous public `main`: `0347adbf668c7ef843c21bd510c4a28c44116284`.
- Stable binary source: `53c4f850b91378719264cc04c40ee6361cf8a3ea`.
- Existing annotated stable tag: `track1-gate-optimized-53c4f85`.
- Recovery branch: `codex/v5-uncommitted-recovery`, preserving commit
  `3a6f87892319a70f234d4a0464abf9b1a7fb170b` locally and remotely.

## PR #1

PR #1, “Publish final TokenTriage A6.1,” proposed merging
`codex/post-895-pareto-optimization` into `main`. It was not merged because A6.1
did not pass the competition gate. Its branch and tags are retained as research
history. It was closed unmerged on 2026-07-12 after comment `4951194135`; the
final maintainer comment states that useful evidence was selectively integrated
with corrected labels.

The PR's failing test job was independently diagnosed. The GitHub runner used
pytest 9 and invoked the `pytest` console script without installing the project,
so 36 modules failed collection with `ModuleNotFoundError` for `tokentriage` or
`scripts`. Main fixes this infrastructure issue with `python -m pytest`, which
keeps the repository root on `sys.path`; it does not merge A6.1 code.

Final PR state: closed, `merged=false`; head branch
`codex/post-895-pareto-optimization` preserved at
`a8453a49c80451f5229068c6e01aec737519e331`.
