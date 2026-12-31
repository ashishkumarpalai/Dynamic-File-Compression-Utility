import os
import tempfile
import sys


sys.path.insert(0, os.path.abspath("src"))

import compressor

from compressor import compress_file, decompress_file, verify_file


def test_codec(codec):
    with tempfile.TemporaryDirectory() as temp:
        original = os.path.join(temp, "sample.txt")
        compressed = os.path.join(temp, "sample.compressed")
        restored = os.path.join(temp, "restored.txt")

        with open(original, "wb") as file:
            file.write(b"Dynamic File Compression Utility! " * 1000)

        # Force the selected codec for this test.
        original_selector = compressor.select_compression
        compressor.select_compression = lambda size, file_type: codec

        try:
            selected = compress_file(original, compressed)
            decompress_file(compressed, restored, selected)

            if not verify_file(original, restored):
                raise AssertionError(f"{codec} verification failed")

            print(f"{codec.upper()} test passed!")
        finally:
            compressor.select_compression = original_selector


test_codec("brotli")
test_codec("zstd")