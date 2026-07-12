# Docker certification

## Runtime result

The fresh research-control image is
`tokentriage-agent:generalization-tournament-bb3a620-local`, image/manifest digest
`sha256:e7229b54bc044a57412a47b26ba763e5fa14e9c97a6ec6b2b86940cce23229b0`,
`linux/amd64`, 57,275,209 bytes. It was not pushed or retagged over any stable image.

Twelve repeated 500-task runs used `--platform linux/amd64 --cpus 2 --memory 4g
--network none`, remote disabled, and a 600-second gate.

| Measurement | Result |
|---|---:|
| exits zero | 12/12 |
| exact public schema | 12/12 |
| repeated output hashes | 1 unique / 12 runs |
| p50 runtime | 3.944 s |
| p95 runtime | 3.955 s |
| peak internal RSS | 48.57 MiB |
| image size | 57.28 MB content size |

The image contains 59 application/knowledge files. It contains no `.env`, tests, reports,
benchmark keys, sealed data, task traces, expected answers, or research parser package.
History/config inspection found no credential values. The explicit Docker copy list keeps
the A6 research module out of the image because it is not promoted.

The exact stable image was separately run 12 times under the same constraints: 12/12
valid, one unique output hash, 3.958-second p95, and 46.06 MiB peak internal RSS.

## Certification scope

The stable/runtime container passes the mechanical Docker gate. No promoted architecture
exists, and remote execution was unavailable, so this is not full end-to-end submission
certification and does not satisfy the final promotion gate by itself.
