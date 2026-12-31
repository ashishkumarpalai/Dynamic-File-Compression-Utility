
MAGIC = b"DFC1"

CODEC_IDS = {
    "gzip": 1,
    "bz2": 2,
    "lzma": 3,
    "brotli": 4,
    "zstd": 5,
    "store": 6
}

ID_CODECS = {
    codec_id: codec
    for codec, codec_id in CODEC_IDS.items()
}


def create_header(codec):
    if codec not in CODEC_IDS:
        raise ValueError(f"Unsupported codec: {codec}")

    return MAGIC + bytes([CODEC_IDS[codec]])


def detect_codec(file_path):
    with open(file_path, "rb") as file:
        header = file.read(5)

    if len(header) != 5 or header[:4] != MAGIC:
        raise ValueError("Invalid or unsupported DFC file.")

    codec = ID_CODECS.get(header[4])

    if codec is None:
        raise ValueError("Unknown compression algorithm.")

    return codec
