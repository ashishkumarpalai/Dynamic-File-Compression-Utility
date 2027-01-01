import os
import sys
import tempfile
import unittest
sys.path.insert(0, os.path.abspath("src"))
from src.dedup import index_chunks

class TestDedup(unittest.TestCase):
    def test_chunk_index_covers_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = os.path.join(tmp, "large.bin")
            index = os.path.join(tmp, "index.json")
            with open(source, "wb") as f:
                f.write((b"abcdef0123456789" * 50000))
            rows = index_chunks(source, index, min_size=1024, avg_size=4096,
                                max_size=8192, window_size=16)
            self.assertTrue(rows)
            self.assertEqual(sum(row["length"] for row in rows), os.path.getsize(source))
            self.assertEqual(rows[0]["offset"], 0)

if __name__ == "__main__":
    unittest.main()
