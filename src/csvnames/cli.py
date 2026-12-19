"""Command-line interface: ``csvnames people.csv``."""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Sequence

from csvnames import __version__
from csvnames.core import ColumnError, read_names


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="csvnames",
        description=(
            "Print people's names from a CSV file. Name columns such as first_name/last_name, "
            "surname or full_name are found automatically."
        ),
    )
    parser.add_argument("file", help="CSV file to read, or - for standard input")
    columns = parser.add_argument_group("choosing columns")
    columns.add_argument("--first", metavar="COLUMN", help="column holding the first name")
    columns.add_argument("--last", metavar="COLUMN", help="column holding the last name")
    columns.add_argument("--name", metavar="COLUMN", help="single column holding the full name")
    output = parser.add_argument_group("output")
    output.add_argument("--last-first", action="store_true", help='print "Last, First"')
    output.add_argument("--sort", action="store_true", help="sort names alphabetically")
    output.add_argument("--unique", action="store_true", help="drop duplicate names")
    output.add_argument("--count", action="store_true", help="print only how many names there are")
    output.add_argument("-n", "--limit", type=int, metavar="N", help="print at most N names")
    reading = parser.add_argument_group("reading the file")
    reading.add_argument("-d", "--delimiter", default=",", help="field separator (default: ,)")
    reading.add_argument(
        "--encoding",
        default="utf-8-sig",
        help="file encoding (default: utf-8, with or without BOM)",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def _collect(args: argparse.Namespace, stream) -> list[str]:
    names = list(
        read_names(
            stream,
            first=args.first,
            last=args.last,
            full=args.name,
            last_first=args.last_first,
            delimiter=args.delimiter,
        )
    )
    if args.unique:
        names = list(dict.fromkeys(names))
    if args.sort:
        names.sort(key=str.casefold)
    if args.limit is not None:
        names = names[: max(args.limit, 0)]
    return names


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.name and (args.first or args.last):
        parser.error("--name cannot be combined with --first or --last")
    if len(args.delimiter) != 1:
        parser.error("--delimiter must be a single character")

    # Piped or redirected output is UTF-8 (Windows would otherwise use its legacy
    # code page), and a terminal that can't show a character gets "?" instead of a crash.
    if hasattr(sys.stdout, "reconfigure"):
        if sys.stdout.isatty():
            sys.stdout.reconfigure(errors="replace")
        else:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    try:
        if args.file == "-":
            if hasattr(sys.stdin, "reconfigure"):
                sys.stdin.reconfigure(encoding=args.encoding)
            names = _collect(args, sys.stdin)
        else:
            with open(args.file, newline="", encoding=args.encoding) as stream:
                names = _collect(args, stream)
    except FileNotFoundError:
        print(f"csvnames: no such file: {args.file}", file=sys.stderr)
        return 1
    except UnicodeDecodeError:
        print(
            f"csvnames: {args.file} is not valid {args.encoding}; try --encoding latin-1",
            file=sys.stderr,
        )
        return 1
    except ColumnError as error:
        print(f"csvnames: {error}", file=sys.stderr)
        return 2

    try:
        if args.count:
            print(len(names))
        else:
            for name in names:
                print(name)
        sys.stdout.flush()
    except BrokenPipeError:
        # Output was piped into something like `head` that stopped reading:
        # point stdout at devnull so Python's exit-time flush doesn't fail again.
        devnull = os.open(os.devnull, os.O_WRONLY)
        os.dup2(devnull, sys.stdout.fileno())
    return 0


if __name__ == "__main__":
    sys.exit(main())
