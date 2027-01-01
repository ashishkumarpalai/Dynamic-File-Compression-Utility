"""Simple repeatable mode benchmark: compression time, ratio, and throughput."""
import argparse
import os
import tempfile
import time
from compressor import compress_file

def benchmark(path, modes=("fast", "balanced", "max", "auto")):
    size = os.path.getsize(path)
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        for mode in modes:
            output = os.path.join(tmp, mode + ".dfc")
            start = time.perf_counter()
            codec = compress_file(path, output, mode)
            elapsed = time.perf_counter() - start
            compressed = os.path.getsize(output)
            results.append({
                "mode": mode, "codec": codec, "original_bytes": size,
                "compressed_bytes": compressed,
                "ratio": size / compressed if compressed else 0,
                "seconds": elapsed,
                "throughput_mib_s": (size / (1024 * 1024) / elapsed) if elapsed else 0,
            })
    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    args = parser.parse_args()
    for row in benchmark(args.file):
        print("{mode:8} {codec:7} ratio={ratio:.3f} time={seconds:.3f}s throughput={throughput_mib_s:.2f} MiB/s".format(**row))
