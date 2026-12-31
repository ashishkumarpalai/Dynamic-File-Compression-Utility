# Dynamic File Compression Utility

A Python-based file compression utility that intelligently selects suitable compression algorithms based on file type, file size, and user-selected compression mode.

## Features

- Automatic file type detection using file signatures and extensions.
- Dynamic compression algorithm selection.
- Three compression modes:
  - Fast
  - Balanced
  - Maximum
- Supports five compression algorithms:
  - GZIP
  - BZ2
  - LZMA
  - Brotli
  - Zstandard (ZSTD)
- Store mode for already-compressed files.
- Custom DFC file format with compression algorithm identification.
- Automatic compression algorithm detection during decompression.
- Streaming compression and decompression.
- SHA-256 file integrity verification.
- File compression statistics and space-saving calculations.
- Command-line interface (CLI).
- Interactive Streamlit web application.
- Automated unit testing.

## Project Structure

```text
Dynamic-File-Compression-Utility/
│
├── src/
│   ├── __init__.py
│   ├── analyzer.py
│   ├── cli.py
│   ├── compressor.py
│   ├── container_format.py
│   ├── detector.py
│   ├── main.py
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
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/ashishkumarpalai/Dynamic-File-Compression-Utility.git
```

### 2. Navigate to the project directory

```bash
cd Dynamic-File-Compression-Utility
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Usage

### 1. Command-Line Interface (CLI)

**Compress a file:**

```bash
python src/cli.py compress sample_files/sample.txt output/sample.dfc
```

**Decompress a file:**

```bash
python src/cli.py decompress output/sample.dfc output/restored.txt
```

The decompression engine automatically detects the compression algorithm from the DFC file header. No manual codec selection is required.

**Verify file integrity:**

```bash
python src/cli.py verify sample_files/sample.txt output/restored.txt
```

### 2. Streamlit Web Application

Run the application locally:

```bash
streamlit run app.py
```

The application provides:

- File upload for compression and decompression.
- Fast, Balanced, and Maximum compression modes.
- Automatic compression algorithm identification during decompression.
- Compression statistics.
- Downloadable compressed and decompressed files.

### Live Application

[Dynamic File Compression Utility – Streamlit](https://dynamic-file-compression-utility.streamlit.app/)

## DFC File Format

The project uses a custom DFC file header to identify the compression algorithm.

The header contains:

- A four-byte magic signature: `DFC1`
- A one-byte compression algorithm identifier.

This allows the decompression engine to identify the algorithm automatically without requiring the user to specify it manually.

## Run Tests

Execute the automated test suite:

```bash
python -m unittest discover -s tests -v
```

## Technologies Used

- Python
- Streamlit
- GZIP
- BZ2
- LZMA
- Brotli
- Zstandard
- SHA-256
- Git and GitHub

## Project Status

The core project features have been implemented, including:

- Dynamic compression strategy.
- File type detection.
- Multiple compression algorithms.
- Custom DFC container header.
- Automatic decompression algorithm detection.
- SHA-256 integrity verification.
- CLI functionality.
- Streamlit web interface.
- Automated unit testing.
- Cloud deployment.

All 12 currently implemented unit tests pass.

## Author

**Ashish Kumar Palai**

GitHub: https://github.com/ashishkumarpalai