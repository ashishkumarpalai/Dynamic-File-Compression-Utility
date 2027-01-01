
"""Train optional Zstandard dictionaries from a corpus of text-like files."""
from pathlib import Path
import random

def train_dict(glob_pattern="sample_files/*.log", dict_size=112 * 1024, output=None):
    try:
        import zstandard as zstd
    except ImportError as exc:
        raise RuntimeError("Dictionary training requires the 'zstandard' package.") from exc
    paths = [p for p in Path(".").glob(glob_pattern) if p.is_file()]
    if not paths:
        raise ValueError(f"No training files matched: {glob_pattern}")
    samples = []
    rng = random.Random(42)
    for path in paths:
        data = path.read_bytes()
        if not data:
            continue
        if len(data) <= 8192:
            samples.append(data)
        else:
            count = min(50, max(1, len(data) // 4096))
            for _ in range(count):
                start = rng.randrange(0, max(1, len(data) - 4096 + 1))
                samples.append(data[start:start + 4096])
    if len(samples) < 2:
        raise ValueError("At least two non-empty training samples are required.")
    dictionary = zstd.train_dictionary(dict_size, samples)
    output = output or f"zstd_{dict_size}_{len(paths)}.dict"
    Path(output).write_bytes(dictionary.as_bytes())
    return output
