
"""Streaming DFC compressor/decompressor with checksums and manifests."""
import bz2
import gzip
import hashlib
import json
import lzma
import os
import shutil
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

import brotli
try:
    import zstandard as zstd
except ImportError:
    zstd = None

from strategy import Plan, choose_strategy, select_compression, select_compression_mode
from detector import detect_file
from metadata import write_manifest
from container_format import create_header, detect_codec, HEADER_SIZE
from telemetry import record_event

CHUNK_SIZE = 1024 * 1024

def calculate_checksum(file_path):
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(CHUNK_SIZE), b""):
            h.update(chunk)
    return h.hexdigest()

def _zstd_compress_file(src, dst, level, chunk_size, dictionary_path=None, parallel=False, threads=0, ndjson=False):
    if zstd is None:
        raise RuntimeError("Zstandard support requires: pip install zstandard")
    zd = zstd.ZstdCompressionDict(open(dictionary_path, "rb").read()) if dictionary_path else None
    if ndjson and not dictionary_path:
        compressor = zstd.ZstdCompressor(level=level)
        with open(src, "rb") as fi, open(dst, "wb") as fo:
            pending = bytearray()
            for line in fi:
                pending.extend(line)
                if len(pending) >= chunk_size:
                    fo.write(compressor.compress(bytes(pending)))
                    pending.clear()
            if pending:
                fo.write(compressor.compress(bytes(pending)))
        return
    if parallel and not dictionary_path:
        workers = max(2, threads or (os.cpu_count() or 2))
        def compress_chunk(data):
            return zstd.ZstdCompressor(level=level).compress(data)
        with open(src, "rb") as fi, open(dst, "wb") as fo:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                while True:
                    batch = []
                    for _ in range(workers * 2):
                        block = fi.read(chunk_size)
                        if not block:
                            break
                        batch.append(block)
                    if not batch:
                        break
                    # Each output is an independent standard Zstandard frame.
                    for compressed in pool.map(compress_chunk, batch):
                        fo.write(compressed)
        return
    cctx = zstd.ZstdCompressor(level=level, dict_data=zd, threads=0)
    with open(src, "rb") as fi, open(dst, "wb") as fo:
        with cctx.stream_writer(fo, closefd=False) as zw:
            shutil.copyfileobj(fi, zw, chunk_size)

def _compress_payload(src, dst, codec, level, chunk_size, dictionary_path=None,
                      parallel=False, threads=0, ndjson=False):
    if codec == "store":
        with open(src, "rb") as fi, open(dst, "wb") as fo:
            shutil.copyfileobj(fi, fo, chunk_size)
    elif codec == "gzip":
        with open(src, "rb") as fi, gzip.open(dst, "wb", compresslevel=max(1, min(9, level))) as fo:
            shutil.copyfileobj(fi, fo, chunk_size)
    elif codec == "bz2":
        with open(src, "rb") as fi, bz2.open(dst, "wb", compresslevel=max(1, min(9, level))) as fo:
            shutil.copyfileobj(fi, fo, chunk_size)
    elif codec == "lzma":
        with open(src, "rb") as fi, lzma.open(dst, "wb", preset=max(0, min(9, level))) as fo:
            shutil.copyfileobj(fi, fo, chunk_size)
    elif codec == "brotli":
        encoder = brotli.Compressor(quality=max(0, min(11, level)))
        with open(src, "rb") as fi, open(dst, "wb") as fo:
            for block in iter(lambda: fi.read(chunk_size), b""):
                fo.write(encoder.process(block))
            fo.write(encoder.finish())
    elif codec == "zstd":
        _zstd_compress_file(src, dst, level, chunk_size, dictionary_path, parallel, threads,
                            ndjson=ndjson)
    else:
        raise ValueError(f"Unsupported codec: {codec}")

def compress_file(input_file, output_file, mode="balanced", dictionary_path=None,
                  parallel=False, telemetry_path=None):
    if not os.path.isfile(input_file):
        raise FileNotFoundError(input_file)
    started = time.perf_counter()
    stats_type = detect_file(input_file)
    plan = choose_strategy(input_file, mode)
    # Supplying a dictionary explicitly requests Zstandard regardless of the auto heuristic.
    if dictionary_path:
        plan = Plan("zstd", max(6, plan.level), plan.chunk_size, threads=plan.threads)
    codec = plan.codec
    if dictionary_path and not os.path.isfile(dictionary_path):
        raise FileNotFoundError(dictionary_path)

    os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        payload = os.path.join(tmp, "payload")
        _compress_payload(input_file, payload, codec, plan.level, plan.chunk_size,
                          dictionary_path, parallel, plan.threads, ndjson=(mode == "ndjson"))
        tmp_output = output_file + ".tmp"
        try:
            with open(tmp_output, "wb") as fo:
                fo.write(create_header(codec))
                with open(payload, "rb") as fi:
                    shutil.copyfileobj(fi, fo, CHUNK_SIZE)
            os.replace(tmp_output, output_file)
        finally:
            if os.path.exists(tmp_output):
                os.remove(tmp_output)

    # A dictionary is copied beside the DFC artifact so it can be moved as a pair.
    sidecar_dictionary = None
    if dictionary_path:
        sidecar_dictionary = output_file + ".dict"
        shutil.copy2(dictionary_path, sidecar_dictionary)

    checksum = calculate_checksum(input_file)
    elapsed = time.perf_counter() - started
    write_manifest(
        input_file, output_file, codec, checksum, level=plan.level, mode=mode,
        dictionary_file=sidecar_dictionary,
        extra={"parallel_frames": bool(parallel and codec == "zstd"),
               "file_type": stats_type, "chunk_size": plan.chunk_size,
               "threads": plan.threads},
    )
    if telemetry_path:
        record_event(telemetry_path, input_file, codec, mode,
                     os.path.getsize(input_file), os.path.getsize(output_file), elapsed)
    print(f"File processed using {codec.upper()}!")
    return codec

def _decompress_payload(src, dst, codec, dictionary_path=None):
    if codec == "store":
        with open(src, "rb") as fi, open(dst, "wb") as fo:
            shutil.copyfileobj(fi, fo, CHUNK_SIZE)
    elif codec == "gzip":
        with gzip.open(src, "rb") as fi, open(dst, "wb") as fo:
            shutil.copyfileobj(fi, fo, CHUNK_SIZE)
    elif codec == "bz2":
        with bz2.open(src, "rb") as fi, open(dst, "wb") as fo:
            shutil.copyfileobj(fi, fo, CHUNK_SIZE)
    elif codec == "lzma":
        with lzma.open(src, "rb") as fi, open(dst, "wb") as fo:
            shutil.copyfileobj(fi, fo, CHUNK_SIZE)
    elif codec == "brotli":
        decoder = brotli.Decompressor()
        with open(src, "rb") as fi, open(dst, "wb") as fo:
            for block in iter(lambda: fi.read(CHUNK_SIZE), b""):
                fo.write(decoder.process(block))
            if not decoder.is_finished():
                raise ValueError("Incomplete Brotli compressed stream.")
    elif codec == "zstd":
        if zstd is None:
            raise RuntimeError("Zstandard support requires: pip install zstandard")
        dictionary = None
        if dictionary_path:
            if not os.path.isfile(dictionary_path):
                raise FileNotFoundError(f"Required dictionary not found: {dictionary_path}")
            dictionary = zstd.ZstdCompressionDict(open(dictionary_path, "rb").read())
        dctx = zstd.ZstdDecompressor(dict_data=dictionary)
        with open(src, "rb") as fi, open(dst, "wb") as fo:
            dctx.copy_stream(fi, fo)
    else:
        raise ValueError(f"Unsupported codec: {codec}")

def decompress_file(input_file, output_file, codec=None):
    detected = detect_codec(input_file)
    if codec is not None and codec != detected:
        raise ValueError(f"Codec mismatch: file uses {detected.upper()}.")
    os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
    manifest_path = input_file + ".dfc.json"
    dictionary_path = None
    if detected == "zstd" and os.path.exists(manifest_path):
        try:
            manifest = json.loads(open(manifest_path, encoding="utf-8").read())
            name = manifest.get("dictionary_file")
            if name:
                candidate = os.path.join(os.path.dirname(input_file), os.path.basename(input_file) + ".dict")
                dictionary_path = candidate if os.path.exists(candidate) else os.path.join(os.path.dirname(input_file), name)
        except (OSError, ValueError):
            pass
    with tempfile.TemporaryDirectory() as tmp:
        payload = os.path.join(tmp, "payload")
        with open(input_file, "rb") as fi:
            fi.seek(HEADER_SIZE)
            with open(payload, "wb") as fo:
                shutil.copyfileobj(fi, fo, CHUNK_SIZE)
        _decompress_payload(payload, output_file, detected, dictionary_path)
    return detected

def verify_file(original_file, restored_file):
    ok = calculate_checksum(original_file) == calculate_checksum(restored_file)
    if ok:
        print("SHA-256 Verification successful!\nFiles are identical.")
    else:
        print("Verification failed! Files are different.")
    return ok

def verify_manifest(manifest_path):
    with open(manifest_path, encoding="utf-8") as f:
        manifest = json.load(f)
    compressed = os.path.join(os.path.dirname(manifest_path), manifest["compressed_file"])
    if not os.path.isfile(compressed):
        raise FileNotFoundError(compressed)
    with tempfile.TemporaryDirectory() as tmp:
        restored = os.path.join(tmp, "verified_output")
        decompress_file(compressed, restored)
        actual = calculate_checksum(restored)
    return actual == manifest["sha256"]

def compress_folder(folder, output_file=None, level=8):
    """Create a TAR stream and compress it as a DFC/Zstandard artifact."""
    import tarfile
    folder = os.path.abspath(folder)
    if not os.path.isdir(folder):
        raise NotADirectoryError(folder)
    output_file = output_file or os.path.basename(folder.rstrip(os.sep)) + ".tar.dfc"
    os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tar_path = os.path.join(tmp, "archive.tar")
        with tarfile.open(tar_path, "w") as tar:
            tar.add(folder, arcname=os.path.basename(folder.rstrip(os.sep)))
        # Use the standard pipeline, then replace its chosen codec with zstd if available.
        if zstd is None:
            raise RuntimeError("Archive mode requires zstandard: pip install zstandard")
        started = time.perf_counter()
        payload = os.path.join(tmp, "archive.zst")
        _zstd_compress_file(tar_path, payload, level, CHUNK_SIZE)
        with open(output_file, "wb") as fo:
            fo.write(create_header("zstd"))
            with open(payload, "rb") as fi:
                shutil.copyfileobj(fi, fo, CHUNK_SIZE)
        write_manifest(tar_path, output_file, "zstd", calculate_checksum(tar_path),
                       level=level, mode="archive", extra={"archive": True})
    return output_file

def extract_archive(compressed_file, destination):
    """Safely extract a DFC-compressed TAR archive (prevents path traversal)."""
    import tarfile
    os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tar_path = os.path.join(tmp, "archive.tar")
        decompress_file(compressed_file, tar_path)
        os.makedirs(destination, exist_ok=True)
        root = os.path.realpath(destination)
        with tarfile.open(tar_path, "r:") as tar:
            for member in tar.getmembers():
                target = os.path.realpath(os.path.join(root, member.name))
                if os.path.commonpath([root, target]) != root:
                    raise ValueError("Unsafe archive path detected.")
                if member.issym() or member.islnk():
                    raise ValueError("Archive links are not allowed.")
            tar.extractall(root)
    return destination






















# import gzip
# import bz2
# import lzma
# import os
# import hashlib
# import shutil
# import tempfile
# import brotli
# import zstandard as zstd
# import tempfile

# from strategy import select_compression, select_compression_mode
# from analyzer import compare_file_sizes
# from detector import detect_file
# from metadata import save_metadata
# from container_format import create_header, detect_codec


# def compress_file(input_file, output_file, mode="balanced"):
#     file_type = detect_file(input_file)
#     file_size = os.path.getsize(input_file)
#     codec = select_compression_mode(file_size, file_type, mode)

#     if codec in ["gzip", "bz2", "lzma"]:
#         compressor = {
#             "gzip": gzip.open,
#             "bz2": bz2.open,
#             "lzma": lzma.open
#         }[codec]

#         with open(input_file, "rb") as source:
#             with compressor(output_file, "wb") as target:
#                 shutil.copyfileobj(source, target, 4096)

#     elif codec == "store":
#         with open(input_file, "rb") as source:
#             with open(output_file, "wb") as target:
#                 shutil.copyfileobj(source, target, 4096)

#     elif codec == "brotli":
#         compressor = brotli.Compressor()

#         with open(input_file, "rb") as source:
#             with open(output_file, "wb") as target:
#                 while True:
#                     chunk = source.read(4096)
#                     if not chunk:
#                         break
#                     target.write(compressor.process(chunk))

#                 target.write(compressor.finish())

#     elif codec == "zstd":
#         compressor = zstd.ZstdCompressor()

#         with open(input_file, "rb") as source:
#             with open(output_file, "wb") as target:
#                 with compressor.stream_writer(target, closefd=False) as compressed:
#                     shutil.copyfileobj(source, compressed, 4096)

#     else:
#         raise ValueError("Unsupported compression algorithm")

#     # Add DFC header containing the compression algorithm
#     temporary_output = output_file + ".tmp"

#     with open(output_file, "rb") as source:
#         with open(temporary_output, "wb") as target:
#             target.write(create_header(codec))
#             shutil.copyfileobj(source, target, 4096)

#     os.replace(temporary_output, output_file)

#     # Calculate SHA-256 checksum of original file
#     checksum = calculate_checksum(input_file)

#     # Save compression metadata
#     save_metadata(input_file, output_file, codec, checksum)

#     print(f"File processed using {codec.upper()}!")
#     return codec


# def _decompress_payload(input_file, output_file, codec):

#     if codec == "store":
#         with open(input_file, "rb") as source:
#             with open(output_file, "wb") as target:
#                 shutil.copyfileobj(source, target, 4096)

#     elif codec in ["gzip", "bz2", "lzma"]:
#         decompressor = {
#             "gzip": gzip.open,
#             "bz2": bz2.open,
#             "lzma": lzma.open
#         }[codec]

#         with decompressor(input_file, "rb") as source:
#             with open(output_file, "wb") as target:
#                 shutil.copyfileobj(source, target, 4096)

#     elif codec == "brotli":
#         decompressor = brotli.Decompressor()

#         with open(input_file, "rb") as source:
#             with open(output_file, "wb") as target:
#                 while True:
#                     chunk = source.read(4096)
#                     if not chunk:
#                         break
#                     target.write(decompressor.process(chunk))

#                 if not decompressor.is_finished():
#                     raise ValueError("Incomplete Brotli compressed file")

#     elif codec == "zstd":
#         decompressor = zstd.ZstdDecompressor()

#         with open(input_file, "rb") as source:
#             with open(output_file, "wb") as target:
#                 decompressor.copy_stream(source, target)

#     else:
#         raise ValueError("Unsupported compression algorithm")

#     print(f"File decompressed successfully using {codec.upper()}!")


# def decompress_file(input_file, output_file, codec=None):
#     # Automatically identify the codec from the DFC header
#     detected_codec = detect_codec(input_file)

#     if codec is not None and codec != detected_codec:
#         raise ValueError(
#             f"Codec mismatch! File uses {detected_codec.upper()}."
#         )

#     with tempfile.TemporaryDirectory() as temp_dir:
#         payload_path = os.path.join(temp_dir, "payload.bin")

#         # Remove the 5-byte DFC header
#         with open(input_file, "rb") as source:
#             source.read(5)

#             with open(payload_path, "wb") as target:
#                 shutil.copyfileobj(source, target, 4096)

#         _decompress_payload(
#             payload_path,
#             output_file,
#             detected_codec
#         )

#     return detected_codec


# def verify_file(original_file, restored_file):
#     original_hash = calculate_checksum(original_file)
#     restored_hash = calculate_checksum(restored_file)

#     if original_hash == restored_hash:
#         print("SHA-256 Verification successful!")
#         print("Files are identical.")
#         return True
#     else:
#         print("Verification failed! Files are different.")
#         return False


# def calculate_checksum(file_path):
#     sha256 = hashlib.sha256()

#     with open(file_path, "rb") as file:
#         for chunk in iter(lambda: file.read(4096), b""):
#             sha256.update(chunk)

#     return sha256.hexdigest()


# if __name__ == "__main__":
#     input_file = "sample_files/sample.txt"

#     extension = {
#         "gzip": "gz",
#         "bz2": "bz2",
#         "lzma": "xz",
#         "brotli": "br",
#         "zstd": "zst",
#         "store": "bin"
#     }

#     file_type = detect_file(input_file)
#     file_size = os.path.getsize(input_file)
#     codec = select_compression(file_size, file_type)

#     compressed_file = f"output/sample.txt.{extension[codec]}"

#     codec = compress_file(input_file, compressed_file)

#     restored_file = "output/restored.txt"

#     decompress_file(compressed_file, restored_file, codec)

#     verify_file(input_file, restored_file)

#     save_metadata(
#         input_file,
#         compressed_file,
#         codec,
#         calculate_checksum(input_file)
#     )

#     compare_file_sizes(input_file, compressed_file)


