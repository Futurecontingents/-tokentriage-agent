# Local Safe-Token Release Matrix

All Docker cases used
`futurecontingents/tokentriage-agent:local-safe-token-32c78db-single-amd64`,
`--platform linux/amd64`, `--memory=4g`, and `--cpus=2` unless the case name
states a tighter limit. Credentialed cases used a mode-0600 temporary env file
containing only `FIREWORKS_API_KEY`, `FIREWORKS_BASE_URL`, `ALLOWED_MODELS`, and
`FIREWORKS_MODEL`. Secret values were never printed or recorded.

The main matrix command was:

```bash
/Users/namem/Documents/tokentriage-agent/.venv/bin/python \
  scripts/run_output_safe_docker_matrix.py \
  --image futurecontingents/tokentriage-agent:local-safe-token-32c78db-single-amd64 \
  --credential-env-file "$MINIMAL_ENV" \
  --workdir /tmp/tokentriage-local-safe-release-matrix \
  --output /tmp/tokentriage-local-safe-release-matrix.json
```

Harness result: 19 cases, zero failed expectations.

| Gate | Case | Exit | Wall | Result |
|---|---|---:|---:|---|
| A | credentialed minimal environment | 0 | 1.733s | passed; valid ordered exact-schema output |
| B | no network | 0 | 0.65s | passed; fallback output retained |
| C | missing credentials | 0 | 0.562s | passed; valid rows retained |
| D | invalid credentials | 0 | 1.277s | passed; provider failure isolated |
| E | missing base URL | 0 | 0.559s | passed; valid output retained |
| F | unreachable endpoint | 0 | 0.570s | passed; bounded failure |
| G | forced provider timeout | 0 | 0.581s | passed; checkpoint retained |
| H | forced task exception | 0 | 0.542s | passed; later task checkpointed |
| I | forced parser exception | 0 | 0.569s | passed; fallback retained |
| J | empty input | 0 | 0.557s | passed; exact `[]` |
| K | malformed input | 2 | 0.554s | passed; clear input failure, no corrupted JSON |
| L | missing output parent | 0 | 0.563s | passed; parent created |
| M | read-only output | 3 | 0.562s | passed; distinct output error |
| N | forced termination | 137 | 2.64s | passed; valid two-row checkpoint survived; not OOM-killed |
| O | reduced memory, 48 MiB | 0 | 0.563s | passed; early initialization retained |
| P | supported quantity plus unsupported math and non-math | 0 | 2.64s | passed; routes were local, remote, remote; two calls |
| Q | one-attempt behavior | 0 | corrected-77 | passed; maximum observed remote attempts per task was one |
| R | public schema and typed answers | 0 | all valid cases | passed; ordered unique IDs, exact keys, typed object/array fallbacks |

The harness also passed top-level-object, missing-ID, duplicate-ID, and invalid
row-structure input cases with exit 2.

## Corrected-77 reproduction

The external runtime input was
`hard80_v2_runtime.json`, SHA-256
`6ef6bdb8ac14bdf5cc9b1cfc2865aa1f883636908f20c9cf612c458c9dd44cd0`.
It contained only `task_id`, `prompt`, and public `category`. The external source
suite SHA-256 was
`48a945f6b1c0e23698ae2d7da9ce10ad92bea381f535b760a46c358a919514d4`;
expected answers and validators remained outside the container.

Fresh result:

- strict: 70/77
- Fireworks calls: 73
- prompt/completion/total tokens: 6,413 / 1,452 / 7,865
- local accepts: 4
- local correctness: 4/4
- local semantic false accepts: 0
- public schema: valid
- wall time: 84 seconds
- sampled peak memory: 38.53 MiB
- OOM-killed: false

## Image and publication checks

- clean Git-archive rebuild digest:
  `sha256:9853772f99ab8ab493f87cb943fc576d523251f1b7beb0f2b0a3dbe7d5341672`
- size: 46,607,604 bytes
- entrypoint: `["python", "-m", "tokentriage.main"]`
- remote media type: `application/vnd.oci.image.manifest.v1+json`
- remote platform: `linux/amd64`
- fresh registry pull: same digest and size
- fresh-pull minimal-environment route smoke: passed
- image filesystem/history scan: no `.env`, credentials, benchmarks, expected
  answers, evaluator imports, reports, tests, Git metadata, model weights,
  caches, or research artifacts
