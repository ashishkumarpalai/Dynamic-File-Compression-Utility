
def select_compression(file_size, file_type):
    if file_type in ["image", "archive", "media"]:
        return "store"

    if file_size < 1024:
        return "gzip"
    elif file_size < 1024 * 1024:
        return "bz2"
    elif file_size < 10 * 1024 * 1024:
        return "lzma"
    elif file_size < 100 * 1024 * 1024:
        return "brotli"
    else:
        return "zstd"


def select_compression_mode(file_size, file_type, mode="balanced"):
    """
    Select a compression algorithm based on the requested mode.
    """

    mode = mode.lower()

    if mode not in ["fast", "balanced", "max"]:
        raise ValueError(
            "Invalid mode. Choose fast, balanced, or max."
        )

    if file_type in ["image", "archive", "media"]:
        return "store"

    if mode == "fast":
        return "gzip"

    elif mode == "balanced":
        return select_compression(file_size, file_type)

    elif mode == "max":
        return "zstd"
