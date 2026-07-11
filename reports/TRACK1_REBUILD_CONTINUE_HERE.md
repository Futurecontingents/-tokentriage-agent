# Continue here

Branch: `codex/track1-actual-models-rebuild`.

The architecture is frozen, implemented, and certified. Do not retune against
the opened fresh seal. Continue only with local release assembly:

1. commit the release-safe production/test/dataset/report/doc set;
2. build the named linux/amd64 image from `git archive`;
3. update `TRACK1_LOCAL_RELEASE_HANDOFF.md` with immutable commit/image facts;
4. stop before push, publication, website update, or submission.

Do not rerun or tune on `benchmarks/track1_rebuild/sealed/key.restricted.json`.
