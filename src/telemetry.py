
"""Append-only CSV telemetry; no file contents or secrets are recorded."""
import csv
import os
from datetime import datetime, timezone

FIELDS = ["timestamp", "source_name", "codec", "mode", "original_bytes",
          "compressed_bytes", "seconds", "ratio", "saved_percent"]

def record_event(path, source, codec, mode, original_bytes, compressed_bytes, seconds):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    exists = os.path.exists(path)
    ratio = (original_bytes / compressed_bytes) if compressed_bytes else 0.0
    saved = ((original_bytes - compressed_bytes) / original_bytes * 100) if original_bytes else 0.0
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if not exists:
            writer.writeheader()
        writer.writerow({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source_name": os.path.basename(source), "codec": codec, "mode": mode,
            "original_bytes": original_bytes, "compressed_bytes": compressed_bytes,
            "seconds": round(seconds, 6), "ratio": round(ratio, 4),
            "saved_percent": round(saved, 2),
        })
