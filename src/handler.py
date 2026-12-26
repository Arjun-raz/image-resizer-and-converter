from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import unquote_plus
from PIL import Image, ImageOps

DEFAULT_SIZES = {
    "sm": (256, 256),
    "md": (800, 800),
}

SUPPORTED_EXTS = {".jpg", ".jpeg", ".png", ".webp"}


def parse_sizes(raw: str | None) -> dict[str, tuple[int, int]]:
    if not raw:
        return DEFAULT_SIZES
    sizes: dict[str, tuple[int, int]] = {}
    for item in raw.split(","):
        if "=" not in item or "x" not in item.split("=", 1)[1].lower():
            continue
        label, dims = item.split("=", 1)
        w_str, h_str = dims.lower().split("x", 1)
        sizes[label.strip()] = (int(w_str), int(h_str))
    return sizes or DEFAULT_SIZES


def resize_image_file(
    src_path: Path,
    out_dir: Path,
    sizes: dict[str, tuple[int, int]] | None = None,
) -> list[Path]:
    active_sizes = sizes or DEFAULT_SIZES
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    with Image.open(src_path) as img:
        normalized = ImageOps.exif_transpose(img)
        stem = src_path.stem

        for label, dims in active_sizes.items():
            thumb = normalized.copy()
            thumb.thumbnail(dims, Image.Resampling.LANCZOS)
            out_path = out_dir / f"{stem}_{label}.jpg"
            rgb_thumb = thumb.convert("RGB")
            rgb_thumb.save(out_path, format="JPEG", quality=85, optimize=True)
            written.append(out_path)

    return written


def build_local_s3_event(bucket: str, key: str) -> dict:
    return {
        "Records": [
            {
                "eventSource": "local:s3",
                "eventName": "ObjectCreated:Put",
                "s3": {
                    "bucket": {"name": bucket},
                    "object": {"key": key},
                },
            }
        ]
    }


def handler(event: dict, context=None) -> dict:
    uploads_root = Path(os.environ.get("LOCAL_UPLOADS_DIR", "data/uploads"))
    thumbs_root = Path(os.environ.get("LOCAL_THUMBS_DIR", "data/thumbnails"))
    sizes = parse_sizes(os.environ.get("THUMB_SIZES"))

    results = []
    for record in event.get("Records", []):
        s3_info = record.get("s3", {})
        raw_key = s3_info.get("object", {}).get("key", "")
        key = unquote_plus(raw_key)

        if not key or key.endswith("/"):
            continue

        src_path = uploads_root / key
        if not src_path.exists():
            results.append({"key": key, "status": "missing"})
            continue

        ext = src_path.suffix.lower()
        if ext not in SUPPORTED_EXTS:
            results.append({"key": key, "status": "skipped_unsupported"})
            continue

        rel_parent = Path(key).parent
        out_dir = thumbs_root / rel_parent
        outputs = resize_image_file(src_path, out_dir, sizes=sizes)
        results.append({
            "key": key,
            "status": "processed",
            "outputs": [str(p) for p in outputs],
        })

    return {"processed_count": len(results), "results": results}
