import gzip
import bz2
import lzma
import os
import hashlib
from strategy import select_compression
from analyzer import compare_file_sizes
from detector import detect_file
from metadata import save_metadata

def compress_file(input_file, output_file):
    import os

    file_type = detect_file(input_file)
    codec = select_compression(os.path.getsize(input_file), file_type)

    if codec == "store":
        with open(input_file, "rb") as source:
            with open(output_file, "wb") as target:
                while True:
                    chunk = source.read(4096)
                    if not chunk:
                        break
                    target.write(chunk)

    else:
        if codec == "gzip":
            compressor = gzip.open
        elif codec == "bz2":
            compressor = bz2.open
        else:
            compressor = lzma.open

        with open(input_file, "rb") as source:
            with compressor(output_file, "wb") as target:
                while True:
                    chunk = source.read(4096)
                    if not chunk:
                        break
                    target.write(chunk)

    print(f"File processed using {codec.upper()}!")
    return codec

def decompress_file(input_file, output_file, codec):

    if codec == "store":
        with open(input_file, "rb") as source:
            data = source.read()

        with open(output_file, "wb") as target:
            target.write(data)

        print("File restored successfully (STORE)!")
        return

    if codec == "gzip":
        decompressor = gzip.open
    elif codec == "bz2":
        decompressor = bz2.open
    elif codec == "lzma":
        decompressor = lzma.open
    else:
        raise ValueError("Unsupported compression algorithm")

    with decompressor(input_file, "rb") as source:
        data = source.read()

    with open(output_file, "wb") as restored:
        restored.write(data)

    print(f"File decompressed successfully using {codec.upper()}!")


def verify_file(original_file, restored_file):
    original_hash = calculate_checksum(original_file)
    restored_hash = calculate_checksum(restored_file)

    if original_hash == restored_hash:
        print("SHA-256 Verification successful!")
        print("Files are identical.")
    else:
        print("Verification failed! Files are different.")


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
        "lzma": "xz"
    }

    file_size = os.path.getsize(input_file)
    file_type = os.path.splitext(input_file)[1].lower()

    codec = select_compression(file_size, file_type)
    compressed_file = f"output/sample.txt.{extension[codec]}"

    codec = compress_file(input_file, compressed_file)

    decompress_file(compressed_file, "output/restored.txt", codec)

    verify_file(input_file, "output/restored.txt")
    save_metadata(input_file, compressed_file, codec, calculate_checksum(input_file))
    compare_file_sizes(input_file, compressed_file)
