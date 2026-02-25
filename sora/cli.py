"""Command-line interface for Sora."""

import argparse
import sys

from .media import file_checksum, group_by_extension, human_readable_size, list_media_files


def cmd_list(args: argparse.Namespace) -> int:
    """List all media files under a directory."""
    files = list_media_files(args.directory)
    if not files:
        print("No media files found.")
        return 0
    for path in files:
        print(path)
    print(f"\n{len(files)} file(s) found.")
    return 0


def cmd_summary(args: argparse.Namespace) -> int:
    """Print a grouped summary of media files under a directory."""
    files = list_media_files(args.directory)
    groups = group_by_extension(files)
    for ext, paths in sorted(groups.items()):
        print(f"{ext}: {len(paths)} file(s)")
    return 0


def cmd_checksum(args: argparse.Namespace) -> int:
    """Print the checksum of a single file."""
    # TODO: support computing checksums for all files in a directory
    #       (batch mode) and optionally writing results to a manifest file.
    digest = file_checksum(args.file, algorithm=args.algorithm)
    print(f"{digest}  {args.file}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sora",
        description="Lightweight media file processing utility.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # list
    p_list = sub.add_parser("list", help="List media files in a directory.")
    p_list.add_argument("directory", help="Directory to scan.")
    p_list.set_defaults(func=cmd_list)

    # summary
    p_summary = sub.add_parser("summary", help="Show grouped file-type summary.")
    p_summary.add_argument("directory", help="Directory to scan.")
    p_summary.set_defaults(func=cmd_summary)

    # checksum
    p_checksum = sub.add_parser("checksum", help="Compute a file checksum.")
    p_checksum.add_argument("file", help="Path to the file.")
    p_checksum.add_argument(
        "--algorithm", default="sha256", help="Hash algorithm (default: sha256)."
    )
    p_checksum.set_defaults(func=cmd_checksum)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
