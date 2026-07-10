# V3 Accuracy-Single Build

Date: 2026-07-10

## Architecture

The V3 primary route is: normalize, canonicalize category, infer answer
contract, use a formal deterministic whitelist only when its whole input is
consumed, otherwise call one ranked allowlisted Fireworks model, parse/validate
conservatively, and retry once only for transient/truncated/invalid-format
responses. Diagnostics are separate from public output.

The local model and Gemma judge are disabled in this image. Adaptive resampling
and adjudication are present only as disabled flags.

## Build target

`futurecontingents/tokentriage-agent:v3-accuracy-single`

No Docker push or leaderboard submission was performed. `docker buildx build
--platform linux/amd64 ... --load .` completed successfully, producing local
image manifest `sha256:62c422bd61eba50a3c2271ef05bfd1810098f8607a1106c002c95a747f299444`.

The no-secret smoke mounted `examples/` as `/input` and a temporary output
directory as `/output`. It wrote six public rows, each exactly `task_id` and
`answer`, and wrote six separate diagnostics records. Fireworks was disabled;
therefore unsafe tasks correctly produced schema-valid empty values rather than
local guesses.

## Remote-enabled smoke

An authorized remote smoke used the existing image with
`FIREWORKS_MODEL_RANKING=accounts/fireworks/models/kimi-k2p6`. It wrote six
ordered, unique public rows and six separate diagnostics records. There were
eight real remote attempts: formatting and factual QA were accepted on their
first attempt; sentiment, NER, and summarization each exhausted two attempts
after `length` termination. No HTTP/provider failure occurred, no route used a
local model or Gemma, and no attempt exceeded the configured limit of two.

The smoke proves runtime integration, not quality: public exact-match accuracy
on the six synthetic tasks was 2/6, with only the math deterministic answer and
factual QA matching exactly. Do not submit from this quality signal alone.

## Kimi budget follow-up

The completed Kimi control matrix selected A3: caps of `256` simple, `1024`
default/reasoning, `1536` code, and `512` structured/summarization; baseline
prompt; contract-native response mode; and default reasoning behavior. It
improved the frozen hard-12 result to 8/12 strict, 9/12 contract-valid, and
3/12 truncated. No local model, Gemma, judge, ensemble, or adaptive sampling
was enabled.

The final selected-profile image was built locally as
`futurecontingents/tokentriage-agent:v3-accuracy-single-final` with
`docker buildx build --platform linux/amd64 --load .`; no tag was overwritten
or pushed. Its remote-enabled smoke wrote six ordered public rows with exactly
`task_id` and `answer`, plus six separate diagnostics records. Five tasks made
one Fireworks call each, all to `accounts/fireworks/models/kimi-k2p6`, and all
stopped normally; the safe arithmetic task was accepted deterministically. No
local model, Gemma, rejected fallback, or retry was used.

The full A0–A5 matrix and final smoke are complete. The next action may be one
controlled leaderboard measurement, not a claim of hidden-eval readiness. See
`V3_KIMI_TRUNCATION_EXPERIMENT.md` for the result table.
