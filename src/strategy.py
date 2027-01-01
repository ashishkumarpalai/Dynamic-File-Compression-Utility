
"""Central codec and level selection policy."""
from dataclasses import dataclass

@dataclass
class Plan:
    codec: str
    level: int
    chunk_size: int
    threads: int = 0
    store: bool = False
    dict_id: str | None = None

def choose_strategy(path, mode="auto", file_size=None, file_type=None, stats=None):
    from detector import detect_file, sample_stats
    import os
    if mode not in {"auto", "fast", "balanced", "max", "archive", "ndjson"}:
        raise ValueError("Mode must be auto, fast, balanced, max, archive, or ndjson.")
    file_size = os.path.getsize(path) if file_size is None else file_size
    file_type = detect_file(path) if file_type is None else file_type
    stats = sample_stats(path) if stats is None else stats
    ext = os.path.splitext(path)[1].lower()

    # Do not spend CPU trying to recompress common compressed formats.
    if file_type in {"image", "media", "archive"} or ext in {
        ".jpg", ".jpeg", ".png", ".gif", ".webp", ".mp4", ".zip", ".gz",
        ".bz2", ".xz", ".zst", ".7z", ".rar", ".pdf"
    }:
        return Plan("store", 0, 1024 * 1024, store=True)

    if mode == "ndjson":
        return Plan("zstd", 8, 1024 * 1024, threads=0)
    if mode == "fast":
        return Plan("gzip", 3, 1024 * 1024)
    if mode == "max":
        # zstd offers a good high-ratio choice without the extreme CPU cost of xz.
        return Plan("lzma", 7, 1024 * 1024)
    if mode == "archive":
        return Plan("zstd", 8, 4 * 1024 * 1024)

    texty = stats["text_ratio"] >= 0.70
    csvish = ext in {".csv", ".tsv", ".ndjson"} or any(
        stats["separators"].values()
    )
    if file_size < 1024:
        return Plan("gzip", 5, 64 * 1024)
    if texty and (csvish or ext in {".log", ".json", ".xml"}):
        return Plan("zstd", 8, 2 * 1024 * 1024)
    if texty:
        return Plan("brotli", 5, 1024 * 1024)
    if stats["entropy"] < 6.5:
        return Plan("lzma", 6, 1024 * 1024)
    return Plan("zstd", 5, 2 * 1024 * 1024)

def select_compression(file_size, file_type):
    """Backward-compatible selector used by the original project/tests."""
    if file_type in ["image", "archive", "media"]:
        return "store"
    if file_size < 1024:
        return "gzip"
    if file_size < 1024 * 1024:
        return "bz2"
    if file_size < 10 * 1024 * 1024:
        return "lzma"
    if file_size < 100 * 1024 * 1024:
        return "brotli"
    return "zstd"

def select_compression_mode(file_size, file_type, mode="balanced"):
    if mode == "auto":
        return "zstd" if file_type == "text" else select_compression(file_size, file_type)
    if mode not in {"fast", "balanced", "max"}:
        raise ValueError("Invalid mode. Choose auto, fast, balanced, or max.")
    if file_type in ["image", "archive", "media"]:
        return "store"
    if mode == "fast":
        return "gzip"
    if mode == "max":
        return "lzma"
    return select_compression(file_size, file_type)













# def select_compression(file_size, file_type):
#     if file_type in ["image", "archive", "media"]:
#         return "store"

#     if file_size < 1024:
#         return "gzip"
#     elif file_size < 1024 * 1024:
#         return "bz2"
#     elif file_size < 10 * 1024 * 1024:
#         return "lzma"
#     elif file_size < 100 * 1024 * 1024:
#         return "brotli"
#     else:
#         return "zstd"


# def select_compression_mode(file_size, file_type, mode="balanced"):
#     """
#     Select a compression algorithm based on the requested mode.
#     """

#     mode = mode.lower()

#     if mode not in ["fast", "balanced", "max"]:
#         raise ValueError(
#             "Invalid mode. Choose fast, balanced, or max."
#         )

#     if file_type in ["image", "archive", "media"]:
#         return "store"

#     if mode == "fast":
#         return "gzip"

#     elif mode == "balanced":
#         return select_compression(file_size, file_type)

#     elif mode == "max":
#         return "zstd"
