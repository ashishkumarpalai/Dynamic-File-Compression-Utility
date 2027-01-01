
import json
import os
from datetime import datetime, timezone

def write_manifest(original_file, compressed_file, codec, checksum, level=0,
                   mode="balanced", dictionary_file=None, extra=None):
    manifest = {
        "format": "DFC1",
        "original_file": os.path.basename(original_file),
        "original_size": os.path.getsize(original_file),
        "compressed_file": os.path.basename(compressed_file),
        "compressed_size": os.path.getsize(compressed_file),
        "compression_algorithm": codec,
        "compression_level": level,
        "mode": mode,
        "sha256": checksum,
        "dictionary_file": os.path.basename(dictionary_file) if dictionary_file else None,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    if extra:
        manifest.update(extra)
    path = compressed_file + ".dfc.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=4)
    # Preserve the sidecar name already used by the Streamlit app.
    legacy_path = compressed_file + ".metadata.json"
    with open(legacy_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=4)
    return path

def save_metadata(original_file, compressed_file, codec, checksum):
    return write_manifest(original_file, compressed_file, codec, checksum)


















# import json
# import os
# from datetime import datetime


# def save_metadata(original_file, compressed_file, codec, checksum):
#     metadata = {
#         "original_file": os.path.basename(original_file),
#         "original_size": os.path.getsize(original_file),
#         "compressed_file": os.path.basename(compressed_file),
#         "compressed_size": os.path.getsize(compressed_file),
#         "compression_algorithm": codec,
#         "sha256": checksum,
#         "created_at": datetime.now().isoformat()
#     }

#     metadata_path = compressed_file + ".metadata.json"

#     with open(metadata_path, "w") as file:
#         json.dump(metadata, file, indent=4)

#     print(f"Metadata saved successfully: {metadata_path}")

#     return metadata_path
