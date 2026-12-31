
import os
import mimetypes
import math
from collections import Counter


MAGIC_SIGNATURES = {
    b"\x1f\x8b": "gzip",
    b"BZh": "bz2",
    b"\xfd7zXZ\x00": "xz",
    b"\x28\xb5\x2f\xfd": "zstd",
    b"\xff\xd8\xff": "jpeg",
    b"\x89PNG\r\n\x1a\n": "png",
    b"GIF87a": "gif",
    b"GIF89a": "gif",
    b"%PDF": "pdf",
    b"PK\x03\x04": "zip",
    b"RIFF": "riff",
    b"ID3": "mp3",
    b"\x7fELF": "elf"
}


def magic_type(file_path):
    with open(file_path, "rb") as file:
        header = file.read(16)

    for signature, file_type in MAGIC_SIGNATURES.items():
        if header.startswith(signature):
            return file_type

    return None


def guess_mime(file_path):
    mime_type, _ = mimetypes.guess_type(file_path)
    return mime_type or "application/octet-stream"


def sample_stats(file_path, sample_size=256 * 1024):
    with open(file_path, "rb") as file:
        data = file.read(sample_size)

    if not data:
        return {
            "entropy": 0.0,
            "text_ratio": 0.0,
            "newline_count": 0,
            "separators": {
                "comma": 0,
                "tab": 0,
                "semicolon": 0,
                "pipe": 0
            }
        }

    total = len(data)
    frequencies = Counter(data)

    entropy = -sum(
        (count / total) * math.log2(count / total)
        for count in frequencies.values()
    )

    text_bytes = sum(
        32 <= byte <= 126 or byte in (9, 10, 13)
        for byte in data
    )

    text_ratio = text_bytes / total

    return {
        "entropy": round(entropy, 4),
        "text_ratio": round(text_ratio, 4),
        "newline_count": data.count(b"\n"),
        "separators": {
            "comma": data.count(b","),
            "tab": data.count(b"\t"),
            "semicolon": data.count(b";"),
            "pipe": data.count(b"|")
        }
    }


def detect_file(file_path):
    detected = magic_type(file_path)
    extension = os.path.splitext(file_path)[1].lower()

    # Handle Office documents before generic ZIP detection
    if extension in [".doc", ".docx", ".docm",
                     ".xls", ".xlsx", ".xlsm",
                     ".ppt", ".pptx", ".pptm"]:
        return "document"

    if detected in ["jpeg", "png", "gif"]:
        return "image"

    if detected == "pdf":
        return "document"

    if detected in ["zip", "gzip", "bz2", "xz", "zstd"]:
        return "archive"

    if detected in ["riff", "mp3"]:
        return "media"

    if detected == "elf":
        return "executable"

    if extension in [
        ".txt", ".csv", ".json", ".xml",
        ".html", ".py", ".md", ".log", ".ndjson"
    ]:
        return "text"

    if extension in [".jpg", ".jpeg", ".png", ".gif", ".bmp"]:
        return "image"

    if extension == ".pdf":
        return "document"

    if extension in [".zip", ".gz", ".bz2", ".xz",
                     ".tar", ".7z", ".zst"]:
        return "archive"

    if extension in [".mp3", ".mp4", ".wav", ".avi"]:
        return "media"

    return "unknown"

def analyze_file(file_path):
    return {
        "file_type": detect_file(file_path),
        "magic_type": magic_type(file_path) or "unknown",
        "mime_type": guess_mime(file_path),
        **sample_stats(file_path)
    }


if __name__ == "__main__":
    result = analyze_file("sample_files/sample.txt")

    print("File Analysis:")
    for key, value in result.items():
        print(f"{key}: {value}")
