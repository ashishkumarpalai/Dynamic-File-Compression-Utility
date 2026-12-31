import gzip
import bz2
import lzma
import os
import hashlib
import shutil
import tempfile
import brotli
import zstandard as zstd
import tempfile

from strategy import select_compression, select_compression_mode
from analyzer import compare_file_sizes
from detector import detect_file
from metadata import save_metadata
from container_format import create_header, detect_codec


def compress_file(input_file, output_file, mode="balanced"):
    file_type = detect_file(input_file)
    file_size = os.path.getsize(input_file)
    codec = select_compression_mode(file_size, file_type, mode)

    if codec in ["gzip", "bz2", "lzma"]:
        compressor = {
            "gzip": gzip.open,
            "bz2": bz2.open,
            "lzma": lzma.open
        }[codec]

        with open(input_file, "rb") as source:
            with compressor(output_file, "wb") as target:
                shutil.copyfileobj(source, target, 4096)

    elif codec == "store":
        with open(input_file, "rb") as source:
            with open(output_file, "wb") as target:
                shutil.copyfileobj(source, target, 4096)

    elif codec == "brotli":
        compressor = brotli.Compressor()

        with open(input_file, "rb") as source:
            with open(output_file, "wb") as target:
                while True:
                    chunk = source.read(4096)
                    if not chunk:
                        break
                    target.write(compressor.process(chunk))

                target.write(compressor.finish())

    elif codec == "zstd":
        compressor = zstd.ZstdCompressor()

        with open(input_file, "rb") as source:
            with open(output_file, "wb") as target:
                with compressor.stream_writer(target, closefd=False) as compressed:
                    shutil.copyfileobj(source, compressed, 4096)

    else:
        raise ValueError("Unsupported compression algorithm")

    # Add DFC header containing the compression algorithm
    temporary_output = output_file + ".tmp"

    with open(output_file, "rb") as source:
        with open(temporary_output, "wb") as target:
            target.write(create_header(codec))
            shutil.copyfileobj(source, target, 4096)

    os.replace(temporary_output, output_file)

    # Calculate SHA-256 checksum of original file
    checksum = calculate_checksum(input_file)

    # Save compression metadata
    save_metadata(input_file, output_file, codec, checksum)

    print(f"File processed using {codec.upper()}!")
    return codec


def _decompress_payload(input_file, output_file, codec):

    if codec == "store":
        with open(input_file, "rb") as source:
            with open(output_file, "wb") as target:
                shutil.copyfileobj(source, target, 4096)

    elif codec in ["gzip", "bz2", "lzma"]:
        decompressor = {
            "gzip": gzip.open,
            "bz2": bz2.open,
            "lzma": lzma.open
        }[codec]

        with decompressor(input_file, "rb") as source:
            with open(output_file, "wb") as target:
                shutil.copyfileobj(source, target, 4096)

    elif codec == "brotli":
        decompressor = brotli.Decompressor()

        with open(input_file, "rb") as source:
            with open(output_file, "wb") as target:
                while True:
                    chunk = source.read(4096)
                    if not chunk:
                        break
                    target.write(decompressor.process(chunk))

                if not decompressor.is_finished():
                    raise ValueError("Incomplete Brotli compressed file")

    elif codec == "zstd":
        decompressor = zstd.ZstdDecompressor()

        with open(input_file, "rb") as source:
            with open(output_file, "wb") as target:
                decompressor.copy_stream(source, target)

    else:
        raise ValueError("Unsupported compression algorithm")

    print(f"File decompressed successfully using {codec.upper()}!")


def decompress_file(input_file, output_file, codec=None):
    # Automatically identify the codec from the DFC header
    detected_codec = detect_codec(input_file)

    if codec is not None and codec != detected_codec:
        raise ValueError(
            f"Codec mismatch! File uses {detected_codec.upper()}."
        )

    with tempfile.TemporaryDirectory() as temp_dir:
        payload_path = os.path.join(temp_dir, "payload.bin")

        # Remove the 5-byte DFC header
        with open(input_file, "rb") as source:
            source.read(5)

            with open(payload_path, "wb") as target:
                shutil.copyfileobj(source, target, 4096)

        _decompress_payload(
            payload_path,
            output_file,
            detected_codec
        )

    return detected_codec


def verify_file(original_file, restored_file):
    original_hash = calculate_checksum(original_file)
    restored_hash = calculate_checksum(restored_file)

    if original_hash == restored_hash:
        print("SHA-256 Verification successful!")
        print("Files are identical.")
        return True
    else:
        print("Verification failed! Files are different.")
        return False


def calculate_checksum(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


if __name__ == "__main__":
    input_file = "sample_files/sample.txt"

    extension = {
        "gzip": "gz",
        "bz2": "bz2",
        "lzma": "xz",
        "brotli": "br",
        "zstd": "zst",
        "store": "bin"
    }

    file_type = detect_file(input_file)
    file_size = os.path.getsize(input_file)
    codec = select_compression(file_size, file_type)

    compressed_file = f"output/sample.txt.{extension[codec]}"

    codec = compress_file(input_file, compressed_file)

    restored_file = "output/restored.txt"

    decompress_file(compressed_file, restored_file, codec)

    verify_file(input_file, restored_file)

    save_metadata(
        input_file,
        compressed_file,
        codec,
        calculate_checksum(input_file)
    )

    compare_file_sizes(input_file, compressed_file)