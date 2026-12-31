import sys
import os
import unittest

sys.path.insert(0, os.path.abspath("src"))

from strategy import select_compression


class TestStrategy(unittest.TestCase):

    def test_small_file(self):
        self.assertEqual(select_compression(500, "text"), "gzip")

    def test_medium_file(self):
        self.assertEqual(select_compression(2000, "text"), "bz2")

    def test_large_file(self):
        self.assertEqual(select_compression(2 * 1024 * 1024, "text"), "lzma")

    def test_image_file(self):
        self.assertEqual(select_compression(5000, "image"), "store")


if __name__ == "__main__":
    unittest.main()