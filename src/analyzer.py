
import os

def compare_file_sizes(original_file, compressed_file):
    original_size = os.path.getsize(original_file)
    compressed_size = os.path.getsize(compressed_file)
    saved = original_size - compressed_size
    percentage = (saved / original_size) * 100 if original_size else 0
    ratio = original_size / compressed_size if compressed_size else 0
    print(f"Original size: {original_size} bytes")
    print(f"Compressed size: {compressed_size} bytes")
    print(f"Space saved: {percentage:.2f}%")
    print(f"Compression ratio: {ratio:.3f}:1")
    return {"original_size": original_size, "compressed_size": compressed_size,
            "saved_bytes": saved, "saved_percent": percentage, "ratio": ratio}




# import os


# def compare_file_sizes(original_file, compressed_file):
#     original_size = os.path.getsize(original_file)
#     compressed_size = os.path.getsize(compressed_file)

#     saved = original_size - compressed_size
#     percentage = (saved / original_size) * 100 if original_size > 0 else 0

#     print(f"Original size: {original_size} bytes")
#     print(f"Compressed size: {compressed_size} bytes")
#     print(f"Space saved: {percentage:.2f}%")