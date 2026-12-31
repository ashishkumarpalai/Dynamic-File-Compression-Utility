import sys
import os
import unittest
import tempfile

sys.path.insert(0, os.path.abspath("src"))

from detector import detect_file


class TestDetector(unittest.TestCase):

    def test_png_detection(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as file:
            file.write(b"\x89PNG\r\n\x1a\n")
            file_path = file.name

        self.assertEqual(detect_file(file_path), "image")
        os.remove(file_path)

    def test_pdf_detection(self):
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as file:
            file.write(b"%PDF-1.4")
            file_path = file.name

        self.assertEqual(detect_file(file_path), "document")
        os.remove(file_path)

    def test_zip_detection(self):
        with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as file:
            file.write(b"PK\x03\x04")
            file_path = file.name

        self.assertEqual(detect_file(file_path), "archive")
        os.remove(file_path)

    def test_text_detection(self):
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as file:
            file.write(b"Hello world")
            file_path = file.name

        self.assertEqual(detect_file(file_path), "text")
        os.remove(file_path)


if __name__ == "__main__":
    unittest.main()