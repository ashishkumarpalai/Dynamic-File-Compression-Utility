def select_compression(file_size, file_type):
    if file_type == "image":
        return "store"

    if file_size < 1024:
        return "gzip"
    elif file_size < 1024 * 1024:
        return "bz2"
    else:
        return "lzma"