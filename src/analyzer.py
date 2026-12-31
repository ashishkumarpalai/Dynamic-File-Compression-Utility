import os


def compare_file_sizes(original_file, compressed_file):
    original_size = os.path.getsize(original_file)
    compressed_size = os.path.getsize(compressed_file)

    saved = original_size - compressed_size
    percentage = (saved / original_size) * 100 if original_size > 0 else 0

    print(f"Original size: {original_size} bytes")
    print(f"Compressed size: {compressed_size} bytes")
    print(f"Space saved: {percentage:.2f}%")