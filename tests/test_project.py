
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.abspath("src"))
from compressor import compress_file, decompress_file, verify_file, verify_manifest
from detector import analyze_file, detect_file
from strategy import choose_strategy

class TestProject(unittest.TestCase):
    def roundtrip(self, codec_mode="fast", payload=b"Hello dynamic compression!\n" * 1000):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "sample.txt")
            packed = os.path.join(d, "sample.dfc")
            restored = os.path.join(d, "restored.txt")
            Path(src).write_bytes(payload)
            codec = compress_file(src, packed, codec_mode)
            self.assertTrue(codec)
            self.assertEqual(decompress_file(packed, restored), codec)
            self.assertTrue(verify_file(src, restored))
            self.assertTrue(verify_manifest(packed + ".dfc.json"))
            self.assertEqual(Path(src).read_bytes(), Path(restored).read_bytes())

    def test_fast_roundtrip(self):
        self.roundtrip("fast")

    def test_balanced_roundtrip(self):
        self.roundtrip("balanced")

    def test_empty_file(self):
        self.roundtrip("fast", b"")

    def test_binary_roundtrip(self):
        self.roundtrip("fast", bytes(range(256)) * 50)

    def test_detector_sampling(self):
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            f.write(b"a,b,c\r\n1,2,3\r\n")
            name = f.name
        try:
            result = analyze_file(name)
            self.assertEqual(result["file_type"], "text")
            self.assertEqual(result["line_endings"]["crlf"], 2)
            self.assertGreater(result["separators"]["comma"], 0)
        finally:
            os.remove(name)

    def test_invalid_mode(self):
        with tempfile.NamedTemporaryFile() as f:
            with self.assertRaises(ValueError):
                choose_strategy(f.name, "turbo")

if __name__ == "__main__":
    unittest.main()
