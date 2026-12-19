# csvnames

A small command-line tool that prints people's names from a CSV file.

It finds the name columns for you (`first_name`/`last_name`, `First Name`, `surname`, `given_name`, `full_name`, `name` and similar), so most CSV exports from spreadsheets, CRMs and sign-up forms work without any options.

```console
$ csvnames examples/people.csv --limit 3
Karlis Di Carlo
Gianna Edington
Gaylord Piddlehinton
```

## Install

You need Python 3.9 or newer. csvnames has no dependencies.

```console
pip install git+https://github.com/<your-username>/csvnames.git
```

Or from a clone:

```console
git clone https://github.com/<your-username>/csvnames.git
cd csvnames
pip install .
```

## Usage

```console
csvnames FILE [options]
```

Use `-` as `FILE` to read from standard input.

| Option | What it does |
| --- | --- |
| `--first COLUMN`, `--last COLUMN` | Use these columns for the first and last name |
| `--name COLUMN` | Use one column that holds the full name |
| `--last-first` | Print `Last, First` |
| `--sort` | Sort alphabetically, ignoring case |
| `--unique` | Drop duplicate names |
| `-n N`, `--limit N` | Print at most N names |
| `--count` | Print only how many names there are |
| `-d CHAR`, `--delimiter CHAR` | Field separator, for example `;` or `$'\t'` (default `,`) |
| `--encoding NAME` | File encoding (default UTF-8, with or without a BOM) |

Column names you give are matched loosely, so `--first "first name"` finds a `First_Name` column.

### Examples

```console
# Sorted, de-duplicated list in "Last, First" form
csvnames contacts.csv --sort --unique --last-first

# Semicolon-separated export with custom headers
csvnames export.csv -d ";" --first Vorname --last Nachname

# How many people signed up?
csvnames signups.csv --count

# From another command
cat people.csv | csvnames -
```

### Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Success |
| 1 | The file is missing or can't be decoded |
| 2 | Bad options, or no name column was found |

## Use from Python

```python
from csvnames import read_names

with open("people.csv", newline="", encoding="utf-8") as f:
    for name in read_names(f, last_first=True):
        print(name)
```

## Development

```console
pip install -e ".[dev]"
pytest
ruff check .
```

`examples/people.csv` holds 1,000 rows of randomly generated mock data. None of it describes real people.

## License

[MIT](LICENSE)
