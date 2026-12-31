import os


def detect_file(file_path):
    with open(file_path, "rb") as file:
        header = file.read(16)

    signatures = {
        b"\x89PNG\r\n\x1a\n": "image",
        b"\xff\xd8\xff": "image",
        b"GIF87a": "image",
        b"GIF89a": "image",
        b"%PDF": "document",
        b"PK\x03\x04": "archive",
        b"\x1f\x8b": "archive",
        b"RIFF": "media",
        b"ID3": "media",
        b"\x7fELF": "executable"
    }

    for signature, file_type in signatures.items():
        if header.startswith(signature):
            return file_type

    extension = os.path.splitext(file_path)[1].lower()

    if extension in [".txt", ".csv", ".json", ".xml", ".html", ".py", ".md"]:
        return "text"

    if extension in [".jpg", ".jpeg", ".png", ".gif", ".bmp"]:
        return "image"

    if extension in [".pdf", ".doc", ".docx"]:
        return "document"

    if extension in [".zip", ".gz", ".tar", ".7z"]:
        return "archive"

    if extension in [".mp3", ".mp4", ".wav", ".avi"]:
        return "media"

    return "unknown"


if __name__ == "__main__":
    result = detect_file("sample_files/sample.txt")
    print("Detected file type:", result)