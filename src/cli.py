import argparse
from compressor import compress_file, decompress_file, verify_file

parser = argparse.ArgumentParser(
    description="Dynamic File Compression Utility"
)

subparsers = parser.add_subparsers(dest="command", required=True)

compress_parser = subparsers.add_parser("compress")
compress_parser.add_argument("input_file")
compress_parser.add_argument("output_file")

decompress_parser = subparsers.add_parser("decompress")
decompress_parser.add_argument("input_file")
decompress_parser.add_argument("output_file")
decompress_parser.add_argument(
    "--codec",
    choices=["gzip", "bz2", "lzma", "store"],
    required=True
)

verify_parser = subparsers.add_parser("verify")
verify_parser.add_argument("input_file")
verify_parser.add_argument("output_file")

args = parser.parse_args()

if args.command == "compress":
    compress_file(args.input_file, args.output_file)

elif args.command == "decompress":
    decompress_file(args.input_file, args.output_file, args.codec)

elif args.command == "verify":
    verify_file(args.input_file, args.output_file)