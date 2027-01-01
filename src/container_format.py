
"""Version-1 DFC header. Kept compatible with the original 5-byte format."""
MAGIC = b"DFC1"
HEADER_SIZE = 5
CODEC_IDS = {"gzip": 1, "bz2": 2, "lzma": 3, "brotli": 4, "zstd": 5, "store": 6}
ID_CODECS = {v: k for k, v in CODEC_IDS.items()}

def create_header(codec):
    if codec not in CODEC_IDS:
        raise ValueError(f"Unsupported codec: {codec}")
    return MAGIC + bytes([CODEC_IDS[codec]])

def detect_codec(file_path):
    with open(file_path, "rb") as f:
        header = f.read(HEADER_SIZE)
    if len(header) != HEADER_SIZE or header[:4] != MAGIC:
        raise ValueError("Invalid or unsupported DFC file.")
    codec = ID_CODECS.get(header[4])
    if codec is None:
        raise ValueError("Unknown compression algorithm.")
    return codec
