"""Find the name columns in a CSV file and turn its rows into names."""

from __future__ import annotations

import csv
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from typing import TextIO

FIRST_NAME_HEADERS = ("first_name", "firstname", "first", "given_name", "givenname", "forename")
LAST_NAME_HEADERS = ("last_name", "lastname", "last", "surname", "family_name", "familyname")
FULL_NAME_HEADERS = ("name", "full_name", "fullname", "display_name")


class ColumnError(ValueError):
    """The CSV has no usable name columns, or a named column is missing."""


@dataclass(frozen=True)
class NameColumns:
    """Which columns hold the name: first and last, or a single full-name column."""

    first: str | None = None
    last: str | None = None
    full: str | None = None


def _normalise(header: str) -> str:
    return header.strip().lower().replace(" ", "_").replace("-", "_")


def _find(headers: Sequence[str], candidates: Iterable[str]) -> str | None:
    by_key = {_normalise(h): h for h in headers}
    for candidate in candidates:
        if candidate in by_key:
            return by_key[candidate]
    return None


def _require(headers: Sequence[str], column: str) -> str:
    if column in headers:
        return column
    match = _find(headers, [_normalise(column)])
    if match is None:
        raise ColumnError(f"column {column!r} not found; the CSV has: {', '.join(headers)}")
    return match


def detect_columns(
    headers: Sequence[str],
    first: str | None = None,
    last: str | None = None,
    full: str | None = None,
) -> NameColumns:
    """Work out the name columns, using any the caller named and detecting the rest."""
    if full:
        return NameColumns(full=_require(headers, full))
    if first or last:
        return NameColumns(
            first=_require(headers, first) if first else None,
            last=_require(headers, last) if last else None,
        )

    found_first = _find(headers, FIRST_NAME_HEADERS)
    found_last = _find(headers, LAST_NAME_HEADERS)
    if found_first or found_last:
        return NameColumns(first=found_first, last=found_last)

    found_full = _find(headers, FULL_NAME_HEADERS)
    if found_full:
        return NameColumns(full=found_full)

    raise ColumnError(
        "could not find a name column; use --first/--last or --name to choose one. "
        f"The CSV has: {', '.join(headers) or '(no header row)'}"
    )


def format_name(first: str, last: str, last_first: bool = False) -> str:
    first, last = first.strip(), last.strip()
    if last_first and first and last:
        return f"{last}, {first}"
    return " ".join(part for part in (first, last) if part)


def read_names(
    stream: TextIO,
    *,
    first: str | None = None,
    last: str | None = None,
    full: str | None = None,
    last_first: bool = False,
    delimiter: str = ",",
) -> Iterator[str]:
    """Yield one name per row, skipping rows whose name is blank."""
    reader = csv.DictReader(stream, delimiter=delimiter)
    columns = detect_columns(reader.fieldnames or [], first=first, last=last, full=full)
    for row in reader:
        if columns.full:
            name = (row.get(columns.full) or "").strip()
        else:
            name = format_name(
                row.get(columns.first) or "" if columns.first else "",
                row.get(columns.last) or "" if columns.last else "",
                last_first=last_first,
            )
        if name:
            yield name
