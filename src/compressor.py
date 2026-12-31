import gzip
import bz2
import lzma
import os
import hashlib
import shutil
import brotli
import zstandard as zstd

from strategy import select_compression
from analyzer import compare_file_sizes
from detector import detect_file
from metadata import save_metadata



def compress_file(input_file, output_file):
    file_type = detect_file(input_file)
    file_size = os.path.getsize(input_file)
    codec = select_compression(file_size, file_type)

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

    print(f"File processed using {codec.upper()}!")
    return codec


def decompress_file(input_file, output_file, codec):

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