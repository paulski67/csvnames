import io

import pytest

from csvnames.core import ColumnError, NameColumns, detect_columns, format_name, read_names


def names(text, **kwargs):
    return list(read_names(io.StringIO(text), **kwargs))


@pytest.mark.parametrize(
    "headers, expected",
    [
        (["id", "first_name", "last_name"], NameColumns(first="first_name", last="last_name")),
        (["First Name", "Surname"], NameColumns(first="First Name", last="Surname")),
        (["givenName", "family-name"], NameColumns(first="givenName", last="family-name")),
        (["id", "Full Name", "email"], NameColumns(full="Full Name")),
        (["first", "email"], NameColumns(first="first")),
    ],
)
def test_detect_columns(headers, expected):
    assert detect_columns(headers) == expected


def test_detect_columns_prefers_first_last_over_full():
    assert detect_columns(["name", "first_name", "last_name"]) == NameColumns(
        first="first_name", last="last_name"
    )


def test_detect_columns_without_name_column():
    with pytest.raises(ColumnError, match="could not find a name column"):
        detect_columns(["id", "email"])


def test_explicit_column_is_matched_loosely():
    assert detect_columns(["Given", "Family"], first="given", last="FAMILY") == NameColumns(
        first="Given", last="Family"
    )


def test_explicit_missing_column():
    with pytest.raises(ColumnError, match="'nope' not found"):
        detect_columns(["first_name"], first="nope")


@pytest.mark.parametrize(
    "first, last, last_first, expected",
    [
        ("Ada", "Lovelace", False, "Ada Lovelace"),
        ("Ada", "Lovelace", True, "Lovelace, Ada"),
        (" Ada ", "", True, "Ada"),
        ("", "Lovelace", False, "Lovelace"),
        ("", "", False, ""),
    ],
)
def test_format_name(first, last, last_first, expected):
    assert format_name(first, last, last_first=last_first) == expected


def test_read_names_skips_blank_rows():
    text = "first_name,last_name\nAda,Lovelace\n,\nAlan,Turing\n"
    assert names(text) == ["Ada Lovelace", "Alan Turing"]


def test_read_names_full_column_and_delimiter():
    text = "id;name\n1;Grace Hopper\n2;  \n"
    assert names(text, delimiter=";") == ["Grace Hopper"]


def test_read_names_handles_short_rows():
    text = "first_name,last_name\nAda\n"
    assert names(text) == ["Ada"]


def test_read_names_non_ascii():
    text = "first_name,last_name\nZoë,Ångström\n"
    assert names(text, last_first=True) == ["Ångström, Zoë"]
