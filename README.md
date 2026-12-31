# Dynamic File Compression Utility

A Python-based project that automatically selects a suitable compression algorithm based on file type and file size.

## Features

- Automatic file type detection
- Dynamic compression strategy selection
- Supports GZIP, BZ2, and LZMA compression
- Supports storing image files without compression
- File decompression
- SHA-256 checksum verification
- Command-line interface (CLI)
- Compression size comparison
- Metadata generation
- Unit testing

## Project Structure

```text
Dynamic-File-Compression-Utility/
├── src/
│   ├── main.py
│   ├── compressor.py
│   ├── analyzer.py
│   ├── strategy.py
│   ├── detector.py
│   ├── metadata.py
│   └── cli.py
├── tests/
│   ├── test_compression.py
│   └── test_strategy.py
├── sample_files/
├── output/
├── .gitignore
└── README.md
```

## Technologies Used

- Python
- GZIP
- BZ2
- LZMA
- SHA-256
- Unittest

## Run the Project

Activate the virtual environment, then run:

```bash
python src/main.py
```

## CLI Usage

Compress a file:

```bash
python src/cli.py compress sample_files/sample.txt output/sample.gz
```

Decompress a file:

```bash
python src/cli.py decompress output/sample.gz output/restored.txt --codec gzip
```

Verify restored file:

```bash
python src/cli.py verify sample_files/sample.txt output/restored.txt
```

## Run Tests

```bash
python -m unittest discover -s tests -v
```

## Project Status

The basic compression, decompression, file detection, strategy selection, and verification features are implemented. Further improvements and deployment are planned.