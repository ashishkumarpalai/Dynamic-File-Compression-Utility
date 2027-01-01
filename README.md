# Dynamic File Compression Utility

A Python 3.10+ lossless compression project with content detection, adaptive codec selection, streaming I/O, DFC manifests, CLI, and Streamlit UI.

## Features

- File identification using magic signatures, extension fallback, MIME guess, entropy, text ratio, line endings, and delimiter counts.
- Codecs: GZIP, BZ2, LZMA/XZ, Brotli, Zstandard, and store/no-compression.
- Modes: `auto`, `fast`, `balanced`, `max`, and `ndjson`; folder TAR+Zstandard `archive` command.
- Streaming compression/decompression; optional parallel independent Zstandard frames.
- DFC1 container header and JSON sidecar manifest (`.dfc.json`) containing codec, level, sizes, SHA-256, mode, and dictionary metadata.
- Manifest-based round-trip verification.
- Optional Zstandard dictionary training and dictionary-backed compression.
- CLI, Python API, Streamlit application, telemetry CSV, AES-GCM helper, S3/GCS transfer helpers, chunk fingerprint index, and safe TAR extraction.
- Zip-slip/path traversal checks and rejection of archive links during extraction.

## Install

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

## CLI

```bash
# Compress one file (creates file.dfc, file.dfc.dfc.json, and compatibility metadata JSON)
python src/cli.py compress sample_files/sample.txt output/sample.dfc --mode auto

# Fast / balanced / max / NDJSON-aware selection
python src/cli.py compress input.csv output/input.dfc --mode balanced

# Optional independent Zstandard frames (Zstandard codec must be selected)
python src/cli.py compress input.txt output/input.dfc --mode auto --parallel

# Decompress by reading the DFC header
python src/cli.py decompress output/sample.dfc output/restored.txt

# Verify the manifest by decompressing to a temporary file and checking SHA-256
python src/cli.py verify output/sample.dfc.dfc.json

# Or compare original and restored files directly
python src/cli.py verify sample_files/sample.txt output/restored.txt

# Train a dictionary from matching corpus files
python src/cli.py train-dict --glob "sample_files/*.log" --size 112640

# Use a trained dictionary when the selected codec is Zstandard
python src/cli.py compress logs.txt logs.dfc --mode auto --dictionary zstd_112640_3.dict

# Folder TAR+Zstandard archive and safe extraction
python src/cli.py archive sample_files output/sample_files.tar.dfc
python src/cli.py extract-archive output/sample_files.tar.dfc extracted/

# Append performance metrics to CSV
python src/cli.py compress logs.txt logs.dfc --mode balanced --telemetry output/telemetry.csv

# Create a Rabin content-defined chunk index for deduplication analysis
python -c "from src.dedup import index_chunks; index_chunks('logs.txt', 'output/logs.index.json')"
```

## Benchmark

```bash
python src/benchmark.py sample_files/sample.txt
```

The benchmark reports compression ratio, elapsed time, and approximate throughput for each supported mode (the selected codec depends on file content and installed dependencies).

## Streamlit

```bash
streamlit run app.py
```

The UI supports file compression, decompression, downloadable DFC output, and downloadable manifest. Manifest verification is available through the CLI because the manifest must be paired with its matching DFC file.

## Python API

Add `src` to `PYTHONPATH` or run from the project root:

```python
from compressor import compress_file, decompress_file, verify_manifest

codec = compress_file("input.txt", "input.dfc", mode="auto")
decompress_file("input.dfc", "restored.txt")
assert verify_manifest("input.dfc.dfc.json")
```

## DFC format and metadata

The original 5-byte DFC1 header is retained for compatibility: four-byte magic `DFC1` and one-byte codec identifier. A JSON sidecar records the compression level, sizes, checksum, mode, and optional dictionary filename. Keep a dictionary sidecar with the DFC file when dictionary-backed compression is used.

## Optional production integrations

- `security.py`: AES-GCM envelope encryption helpers. Store keys in a secrets manager/environment variable; never commit keys.
- `cloud_storage.py`: S3 and GCS upload/download helpers. Cloud credentials and provider SDKs must be configured by the operator.
- `dedup.py`: rolling Rabin-fingerprint content-defined chunking and SHA-256 chunk index. It identifies duplicate chunks; it does not yet rewrite compressed output into a cross-file shared chunk store.
- `telemetry.py`: append-only CSV performance telemetry.

These optional modules are not enabled by default in the Streamlit flow. Cloud operations require valid credentials, and encryption keys must be managed securely.

## Tests

```bash
python -m unittest discover -s tests -v
```

Zstandard-specific paths require the `zstandard` dependency installed from `requirements.txt`.

## Security notes

- Do not extract untrusted TAR archives without reviewing the source.
- TAR extraction checks resolved paths and rejects symbolic/hard links.
- Decompression of untrusted inputs can consume substantial CPU, memory, or disk. Run with OS/container resource limits for hostile files.
- Verify output before deleting any original file.
- Do not commit cloud credentials, encryption keys, or sensitive telemetry.

## Deployment

The Streamlit Cloud app can be connected to the GitHub repository. Push changes to the configured deployment branch to trigger a rebuild. Confirm the deployed app after each release.












<!-- # Dynamic File Compression Utility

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

GitHub: https://github.com/ashishkumarpalai -->