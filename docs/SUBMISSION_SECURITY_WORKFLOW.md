# Submission Security Record

The submitted image and public repository follow these release controls:

1. Credentials, `.env`, authorization headers, and private keys are never committed.
2. `ALLOWED_MODELS` is injected at runtime and is not baked into the image.
3. The image contains no exact Fireworks model ID, model weight, benchmark key, report,
   generated output, Git metadata, or developer filesystem dependency.
4. Every remote call passes through `tokentriage/providers/fireworks.py`.
5. Model authorization comes only from runtime `ALLOWED_MODELS`.
6. Public output contains only `task_id` and `answer`.
7. The final Docker tag is immutable by recorded digest even though the human-readable
   `final` tag could be moved later.
8. The submitted image was pulled anonymously from a clean daemon and matched the verified
   digest.

Submitted image:

```text
futurecontingents/tokentriage-agent:final@sha256:7aa408f8e39d4559ca69ca71b83e75d04f3b4f01ab24ce38e2191004bd8909fc
```
