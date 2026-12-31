import argparse
import os

from compressor import compress_file, decompress_file, verify_file


def main():
    parser = argparse.ArgumentParser(
        description="Dynamic File Compression Utility"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # Compress command
    compress_parser = subparsers.add_parser("compress")
    compress_parser.add_argument("input_file")
    compress_parser.add_argument("output_file")

    # Decompress command
    decompress_parser = subparsers.add_parser("decompress")
    decompress_parser.add_argument("input_file")
    decompress_parser.add_argument("output_file")
    decompress_parser.add_argument(
        "--codec",
        choices=["gzip", "bz2", "lzma", "brotli", "zstd", "store"],
        required=True
    )

    # Verify command
    verify_parser = subparsers.add_parser("verify")
    verify_parser.add_argument("input_file")
    verify_parser.add_argument("output_file")

    args = parser.parse_args()

    try:
        if args.command == "compress":
            if not os.path.isfile(args.input_file):
                parser.error("Input file does not exist")

            compress_file(args.input_file, args.output_file)

        elif args.command == "decompress":
            if not os.path.isfile(args.input_file):
                parser.error("Compressed file does not exist")

            decompress_file(
                args.input_file,
                args.output_file,
                args.codec
            )

        elif args.command == "verify":
            if not os.path.isfile(args.input_file):
                parser.error("Original file does not exist")

            if not os.path.isfile(args.output_file):
                parser.error("Restored file does not exist")

            verify_file(args.input_file, args.output_file)

    except (OSError, ValueError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()