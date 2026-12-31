# Dynamic File Compression Utility

A Python-based file compression tool that automatically selects a suitable compression algorithm based on file type and size.

## Features

- Automatic file type detection.
- Dynamic compression algorithm selection.
- Supports five compression algorithms:
  - GZIP
  - BZ2
  - LZMA
  - Brotli
  - Zstandard (ZSTD)
- Streaming compression and decompression.
- SHA-256 file integrity verification.
- Command-line interface (CLI).
- Automated unit testing.

## Project Structure

```text
Dynamic-File-Compression-Utility/
│
├── src/
│   ├── analyzer.py
│   ├── cli.py
│   ├── compressor.py
│   ├── detector.py
│   ├── metadata.py
│   └── strategy.py
│
├── tests/
│   ├── test_codecs.py
│   ├── test_compression.py
│   ├── test_detector.py
│   └── test_strategy.py
│
├── sample_files/
├── output/
├── requirements.txt
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/ashishkumarpalai/Dynamic-File-Compression-Utility.git
```

Navigate to the project directory:

```bash
cd Dynamic-File-Compression-Utility
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Compress a file

```bash
python src/cli.py compress sample_files/sample.txt output/sample.gz
```

### Decompress a file

```bash
python src/cli.py decompress output/sample.gz output/restored.txt --codec gzip
```

### Verify file integrity

```bash
python src/cli.py verify sample_files/sample.txt output/restored.txt
```

## Run Tests

```bash
python -m unittest discover -s tests -v
```

## Technologies Used

- Python
- GZIP
- BZ2
- LZMA
- Brotli
- Zstandard
- SHA-256
- Git and GitHub

## Project Status

Core compression, decompression, file detection, CLI functionality, and automated testing are implemented.

Further improvements and deployment are planned.

## Author

Ashish Kumar Palai

GitHub: https://github.com/ashishkumarpalai
