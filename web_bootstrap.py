import hashlib, json, os, threading, urllib.request
from pathlib import Path

_LOCK = threading.Lock()

def ensure_data(root, progress):
    root = Path(root)
    manifest = json.loads((root / "data_manifest.json").read_text())
    with _LOCK:
        for item in manifest["files"]:
            path = root / item["path"]
            if path.is_file() and path.stat().st_size == item["size"]:
                continue
            progress("Downloading " + path.name + " (first launch only)…")
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(path.suffix + ".download")
            digest = hashlib.sha256()
            try:
                url = manifest["base_url"] + "/" + item["asset"]
                with urllib.request.urlopen(url, timeout=120) as response, tmp.open("wb") as out:
                    while True:
                        block = response.read(1024 * 1024)
                        if not block: break
                        out.write(block); digest.update(block)
                if tmp.stat().st_size != item["size"] or digest.hexdigest() != item["sha256"]:
                    raise RuntimeError("Database download failed integrity check: " + path.name)
                os.replace(tmp, path)
            finally:
                tmp.unlink(missing_ok=True)
