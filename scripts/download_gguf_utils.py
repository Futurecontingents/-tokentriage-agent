from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

HF_BASE = "https://huggingface.co"


def download_expected_gguf(repo_id: str, filename: str) -> int:
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)
    target = models_dir / filename
    url = f"{HF_BASE}/{repo_id}/resolve/main/{filename}"
    print(f"Downloading {filename} from {repo_id} to {target}")
    try:
        urllib.request.urlretrieve(url, target)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            print(f"Expected file was not found: {filename}", file=sys.stderr)
            list_available_ggufs(repo_id)
            return 2
        print(f"Download failed: HTTP {exc.code}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"Download failed: {exc.reason}", file=sys.stderr)
        return 1
    print(f"Saved {target}")
    return 0


def list_available_ggufs(repo_id: str) -> None:
    api_url = f"https://huggingface.co/api/models/{repo_id}"
    try:
        with urllib.request.urlopen(api_url, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except Exception as exc:  # noqa: BLE001 - helper should print useful info instead of traceback
        print(f"Could not list available files: {type(exc).__name__}", file=sys.stderr)
        return
    siblings = payload.get("siblings", [])
    names = sorted(
        item.get("rfilename", "")
        for item in siblings
        if str(item.get("rfilename", "")).endswith(".gguf")
    )
    print("Available .gguf files:")
    for name in names:
        print(f"  {name}")
