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
                
    def test_empty_file(self):
        with tempfile.TemporaryDirectory() as temp:
            original = os.path.join(temp, "empty.txt")
            compressed = os.path.join(temp, "empty.gz")
            restored = os.path.join(temp, "restored.txt")

            open(original, "wb").close()

            codec = compress_file(original, compressed)
            decompress_file(compressed, restored, codec)

            with open(restored, "rb") as file:
                self.assertEqual(file.read(), b"")    

if __name__ == "__main__":
    unittest.main()