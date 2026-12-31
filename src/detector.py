import os


def detect_file(file_path):
    with open(file_path, "rb") as file:
        header = file.read(8)

    signatures = {
        b"\x89PNG\r\n\x1a\n": "image",
        b"\xff\xd8\xff": "image",
        b"%PDF": "document",
        b"PK\x03\x04": "archive"
    }

    for signature, file_type in signatures.items():
        if header.startswith(signature):
            return file_type

    extension = os.path.splitext(file_path)[1].lower()

    if extension in [".txt", ".csv", ".json"]:
        return "text"

    return "unknown"


if __name__ == "__main__":
    result = detect_file("sample_files/sample.txt")
    print("Detected file type:", result)