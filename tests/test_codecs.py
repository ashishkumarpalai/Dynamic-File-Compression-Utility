
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath("src"))

from compressor import compress_file, decompress_file, verify_file


class TestNewCodecs(unittest.TestCase):

    def test_brotli(self):
        self._test_codec("brotli")

    def test_zstd(self):
        self._test_codec("zstd")

    def _test_codec(self, codec):
        with tempfile.TemporaryDirectory() as temp:
            original = os.path.join(temp, "sample.txt")
            compressed = os.path.join(temp, "sample.compressed")
            restored = os.path.join(temp, "restored.txt")

            with open(original, "wb") as file:
                file.write(b"Dynamic File Compression Utility! " * 1000)

            with patch("compressor.select_compression_mode", return_value=codec):
                selected = compress_file(original, compressed)

            decompress_file(compressed, restored, selected)

            self.assertTrue(verify_file(original, restored))


if __name__ == "__main__":
    unittest.main()
