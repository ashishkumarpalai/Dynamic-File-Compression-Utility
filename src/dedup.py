"""Rabin-fingerprint content-defined chunking and deduplication index."""
import hashlib
import json
from pathlib import Path

# Degree-64 irreducible-style reduction polynomial used for a rolling GF(2) fingerprint.
_POLY = (1 << 64) | 0x95AC9329AC4BC9B5
_MASK = (1 << 64) - 1

def _append_byte(fp, byte):
    value = (fp << 8) | byte
    while value.bit_length() > 64:
        value ^= _POLY << (value.bit_length() - 65)
    return value & _MASK

def rabin_chunks(path, min_size=64 * 1024, avg_size=256 * 1024,
                 max_size=1024 * 1024, window_size=48):
    """Yield (offset, bytes) chunks using a rolling Rabin fingerprint."""
    if not (0 < min_size <= avg_size <= max_size) or window_size < 1:
        raise ValueError("Invalid content-defined chunking parameters.")
    # A power-of-two mask gives an approximate average chunk size.
    mask = (1 << max(1, round(avg_size).bit_length() - 1)) - 1
    outgoing = [_append_byte(0, b) for b in range(256)]
    for _ in range(window_size - 1):
        outgoing = [_append_byte(v, 0) for v in outgoing]

    ring = bytearray(window_size)
    ring_pos = 0
    filled = 0
    fingerprint = 0
    offset = 0
    chunk_start = 0
    chunk = bytearray()

    with open(path, "rb") as source:
        while True:
            block = source.read(64 * 1024)
            if not block:
                break
            for byte in block:
                chunk.append(byte)
                if filled < window_size:
                    ring[ring_pos] = byte
                    ring_pos = (ring_pos + 1) % window_size
                    filled += 1
                    fingerprint = _append_byte(fingerprint, byte)
                else:
                    old = ring[ring_pos]
                    ring[ring_pos] = byte
                    ring_pos = (ring_pos + 1) % window_size
                    fingerprint ^= outgoing[old]
                    fingerprint = _append_byte(fingerprint, byte)
                offset += 1
                length = len(chunk)
                if length >= max_size or (
                    length >= min_size and filled == window_size and (fingerprint & mask) == 0
                ):
                    yield chunk_start, bytes(chunk)
                    chunk_start = offset
                    chunk.clear()
        if chunk:
            yield chunk_start, bytes(chunk)

def index_chunks(path, index_path="chunks.index.json", **chunk_options):
    records = []
    for offset, data in rabin_chunks(path, **chunk_options):
        records.append({
            "offset": offset, "length": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        })
    Path(index_path).write_text(json.dumps(records, indent=2), encoding="utf-8")
    return records
