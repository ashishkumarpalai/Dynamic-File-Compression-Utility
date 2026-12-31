import sys
import os
import unittest
import tempfile

sys.path.insert(0, os.path.abspath("src"))

from compressor import compress_file, decompress_file, verify_file


class TestCompression(unittest.TestCase):

    def test_compression_and_decompression(self):
        with tempfile.TemporaryDirectory() as temp:
            original = os.path.join(temp, "sample.txt")
            compressed = os.path.join(temp, "sample.gz")
            restored = os.path.join(temp, "restored.txt")

            with open(original, "w") as file:
                file.write("Testing Dynamic File Compression Utility!")

            codec = compress_file(original, compressed)
            decompress_file(compressed, restored, codec)

            with open(original, "rb") as f1, open(restored, "rb") as f2:
                self.assertEqual(f1.read(), f2.read())


if __name__ == "__main__":
    unittest.main()