"""Downloads a URL into an on-disk cache, revalidating with the ETag so reruns cost a 304."""

import hashlib
import json
import urllib.error
import urllib.request
from pathlib import Path

USER_AGENT = "FiltroBR-checks (+https://github.com/Esl1h/FiltroBR)"


def fetch(url: str, cache_dir: Path) -> str:
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(url.encode()).hexdigest()[:16]
    body_path = cache_dir / f"{key}.txt"
    meta_path = cache_dir / f"{key}.json"

    headers = {"User-Agent": USER_AGENT}
    if body_path.exists() and meta_path.exists():
        etag = json.loads(meta_path.read_text()).get("etag")
        if etag:
            headers["If-None-Match"] = etag

    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as resp:
            body = resp.read()
            etag = resp.headers.get("ETag")
    except urllib.error.HTTPError as err:
        if err.code == 304:
            err.close()
            return body_path.read_text(encoding="utf-8", errors="replace")
        raise
    except (TimeoutError, urllib.error.URLError, OSError):
        # Big lists over flaky links: one retry, then fail.
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as resp:
            body = resp.read()
            etag = resp.headers.get("ETag")

    body_path.write_bytes(body)
    meta_path.write_text(json.dumps({"url": url, "etag": etag}))
    return body.decode("utf-8", errors="replace")
