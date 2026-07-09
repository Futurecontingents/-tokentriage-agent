from __future__ import annotations

from download_gguf_utils import download_expected_gguf


EXPECTED_FILENAME = "Qwen2.5-1.5B-Instruct-Q4_K_M.gguf"
REPO_ID = "bartowski/Qwen2.5-1.5B-Instruct-GGUF"


if __name__ == "__main__":
    raise SystemExit(download_expected_gguf(REPO_ID, EXPECTED_FILENAME))
