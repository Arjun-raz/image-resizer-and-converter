from pathlib import Path
from PIL import Image
from src.handler import build_local_s3_event, handler


def test_handler_generates_thumbnails(tmp_path: Path, monkeypatch):
    uploads = tmp_path / "uploads"
    thumbs = tmp_path / "thumbnails"
    uploads.mkdir()

    sample = uploads / "sample.png"
    Image.new("RGBA", (1600, 1200), (255, 0, 0, 255)).save(sample)

    monkeypatch.setenv("LOCAL_UPLOADS_DIR", str(uploads))
    monkeypatch.setenv("LOCAL_THUMBS_DIR", str(thumbs))

    event = build_local_s3_event("local-uploads", "sample.png")
    result = handler(event)

    assert result["processed_count"] == 1
    assert (thumbs / "sample_sm.jpg").exists()
    assert (thumbs / "sample_md.jpg").exists()
