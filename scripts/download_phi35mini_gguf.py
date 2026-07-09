from __future__ import annotations

from download_gguf_utils import download_expected_gguf


EXPECTED_FILENAME = "Phi-3.5-mini-instruct-Q4_K_M.gguf"
REPO_ID = "bartowski/Phi-3.5-mini-instruct-GGUF"


if __name__ == "__main__":
    raise SystemExit(download_expected_gguf(REPO_ID, EXPECTED_FILENAME))
