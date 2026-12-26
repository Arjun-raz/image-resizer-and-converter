from __future__ import annotations

import os
import time
from pathlib import Path
from src.handler import build_local_s3_event, handler


def run_watcher(poll_interval: float = 1.0) -> None:
    uploads_dir = Path(os.environ.get("LOCAL_UPLOADS_DIR", "data/uploads"))
    uploads_dir.mkdir(parents=True, exist_ok=True)
    seen: dict[Path, tuple[int, int]] = {}

    while True:
        for path in uploads_dir.rglob("*"):
            if not path.is_file():
                continue
            stat = path.stat()
            signature = (stat.st_mtime_ns, stat.st_size)
            if seen.get(path) != signature:
                seen[path] = signature
                rel_key = path.relative_to(uploads_dir).as_posix()
                event = build_local_s3_event("local-uploads", rel_key)
                report = handler(event)
                print(report)
        time.sleep(poll_interval)


if __name__ == "__main__":
    run_watcher()
