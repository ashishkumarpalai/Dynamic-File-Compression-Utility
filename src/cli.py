
import argparse
import json
import os
import sys
import time

from compressor import (
    compress_file, decompress_file, verify_file, verify_manifest,
    compress_folder, extract_archive,
)
from dict_train import train_dict

def build_parser():
    parser = argparse.ArgumentParser(description="Dynamic File Compression Utility")
    sub = parser.add_subparsers(dest="command", required=True)

    c = sub.add_parser("compress", help="Compress a file")
    c.add_argument("input_file")
    c.add_argument("output_file")
    c.add_argument("--mode", choices=["auto", "fast", "balanced", "max", "ndjson"],
                   default="balanced")
    c.add_argument("--dictionary", help="Optional trained Zstandard dictionary")
    c.add_argument("--parallel", action="store_true", help="Write independent Zstandard frames")
    c.add_argument("--telemetry", help="Append performance data to this CSV")

    d = sub.add_parser("decompress", help="Decompress a DFC file")
    d.add_argument("input_file")
    d.add_argument("output_file")

    v = sub.add_parser("verify", help="Verify a manifest or original/restored pair")
    v.add_argument("input_file", help="Manifest JSON or original file")
    v.add_argument("output_file", nargs="?", help="Restored file when verifying a pair")

    t = sub.add_parser("train-dict", help="Train a Zstandard dictionary")
    t.add_argument("--glob", default="sample_files/*.log")
    t.add_argument("--size", type=int, default=112 * 1024)
    t.add_argument("--output", default=None)

    a = sub.add_parser("archive", help="Compress a folder as TAR+Zstandard")
    a.add_argument("folder")
    a.add_argument("output_file", nargs="?")

    x = sub.add_parser("extract-archive", help="Safely extract a DFC TAR archive")
    x.add_argument("input_file")
    x.add_argument("destination")
    return parser

def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "compress":
            start = time.perf_counter()
            codec = compress_file(args.input_file, args.output_file, args.mode,
                                  args.dictionary, args.parallel, args.telemetry)
            print(f"Codec: {codec.upper()} | elapsed: {time.perf_counter()-start:.2f}s")
            print(f"Manifest: {args.output_file}.dfc.json")
        elif args.command == "decompress":
            codec = decompress_file(args.input_file, args.output_file)
            print(f"Decompressed using {codec.upper()}.")
        elif args.command == "verify":
            if args.output_file:
                ok = verify_file(args.input_file, args.output_file)
            else:
                ok = verify_manifest(args.input_file)
            print("VERIFIED" if ok else "VERIFICATION FAILED")
            return 0 if ok else 2
        elif args.command == "train-dict":
            result = train_dict(args.glob, args.size, args.output)
            print(f"Dictionary saved: {result}")
        elif args.command == "archive":
            result = compress_folder(args.folder, args.output_file)
            print(f"Archive saved: {result}")
        elif args.command == "extract-archive":
            extract_archive(args.input_file, args.destination)
            print(f"Archive extracted to: {args.destination}")
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())










# import argparse
# import os

# from compressor import compress_file, decompress_file, verify_file


# def main():
#     parser = argparse.ArgumentParser(
#         description="Dynamic File Compression Utility"
#     )

#     subparsers = parser.add_subparsers(
#         dest="command",
#         required=True
#     )

#     # Compress command
#     compress_parser = subparsers.add_parser("compress")
#     compress_parser.add_argument("input_file")
#     compress_parser.add_argument("output_file")

#     # Decompress command
#     decompress_parser = subparsers.add_parser("decompress")
#     decompress_parser.add_argument("input_file")
#     decompress_parser.add_argument("output_file")


#     # Verify command
#     verify_parser = subparsers.add_parser("verify")
#     verify_parser.add_argument("input_file")
#     verify_parser.add_argument("output_file")

#     args = parser.parse_args()

#     try:
#         if args.command == "compress":
#             if not os.path.isfile(args.input_file):
#                 parser.error("Input file does not exist")

#             compress_file(args.input_file, args.output_file)

#         elif args.command == "decompress":
#             if not os.path.isfile(args.input_file):
#                 parser.error("Compressed file does not exist")

#             decompress_file(
#                 args.input_file,
#                 args.output_file,
#             )

#         elif args.command == "verify":
#             if not os.path.isfile(args.input_file):
#                 parser.error("Original file does not exist")

#             if not os.path.isfile(args.output_file):
#                 parser.error("Restored file does not exist")

#             verify_file(args.input_file, args.output_file)

#     except (OSError, ValueError) as error:
#         print(f"Error: {error}")


# if __name__ == "__main__":
#     main()