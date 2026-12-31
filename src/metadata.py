
import json
import os
from datetime import datetime


def save_metadata(original_file, compressed_file, codec, checksum):
    metadata = {
        "original_file": os.path.basename(original_file),
        "original_size": os.path.getsize(original_file),
        "compressed_file": os.path.basename(compressed_file),
        "compressed_size": os.path.getsize(compressed_file),
        "compression_algorithm": codec,
        "sha256": checksum,
        "created_at": datetime.now().isoformat()
    }

    metadata_path = compressed_file + ".metadata.json"

    with open(metadata_path, "w") as file:
        json.dump(metadata, file, indent=4)

    print(f"Metadata saved successfully: {metadata_path}")

    return metadata_path
