import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.abspath("src"))
from compressor import compress_file, decompress_file, verify_file
from strategy import select_compression
from detector import detect_file

class TestCompatibility(unittest.TestCase):
    def test_original_size_strategy(self):
        self.assertEqual(select_compression(500, "text"), "gzip")
        self.assertEqual(select_compression(2000, "text"), "bz2")
        self.assertEqual(select_compression(2 * 1024 * 1024, "text"), "lzma")
        self.assertEqual(select_compression(5000, "image"), "store")

    def test_brotli_roundtrip(self):
        self._roundtrip("balanced", "notes.txt", b"Repeated words and text.\\n" * 500)

    def test_store_roundtrip_for_png(self):
        self._roundtrip("balanced", "image.png", b"\\x89PNG\\r\\n\\x1a\\n" + os.urandom(512))

    def _roundtrip(self, mode, name, data):
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, name)
            packed = os.path.join(tmp, "packed.dfc")
            restored = os.path.join(tmp, "restored.bin")
            Path(src).write_bytes(data)
            codec = compress_file(src, packed, mode)
            decompress_file(packed, restored, codec)
            self.assertTrue(verify_file(src, restored))
            self.assertEqual(Path(src).read_bytes(), Path(restored).read_bytes())

if __name__ == "__main__":
    unittest.main()
