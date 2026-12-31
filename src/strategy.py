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