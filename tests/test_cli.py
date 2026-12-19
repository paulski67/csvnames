from pathlib import Path

import pytest

from csvnames.cli import main

SAMPLE = Path(__file__).parent.parent / "examples" / "people.csv"


@pytest.fixture
def csv_file(tmp_path):
    path = tmp_path / "people.csv"
    path.write_text(
        "first_name,last_name\nCharlie,Brown\nalice,Smith\nBob,Jones\nCharlie,Brown\n",
        encoding="utf-8",
    )
    return path


def run(capsys, *argv):
    code = main([str(a) for a in argv])
    out, err = capsys.readouterr()
    return code, out.splitlines(), err


def test_prints_names_in_file_order(capsys, csv_file):
    code, out, _ = run(capsys, csv_file)
    assert code == 0
    assert out == ["Charlie Brown", "alice Smith", "Bob Jones", "Charlie Brown"]


def test_sort_unique_limit(capsys, csv_file):
    _, out, _ = run(capsys, csv_file, "--sort", "--unique", "-n", "2")
    assert out == ["alice Smith", "Bob Jones"]


def test_last_first_and_count(capsys, csv_file):
    _, out, _ = run(capsys, csv_file, "--last-first", "--unique", "--count")
    assert out == ["3"]


def test_utf8_bom_is_ignored(capsys, tmp_path):
    path = tmp_path / "excel.csv"
    path.write_text("first_name,last_name\nZoë,Ng\n", encoding="utf-8-sig")
    _, out, _ = run(capsys, path)
    assert out == ["Zoë Ng"]


def test_piped_output_is_utf8(tmp_path):
    import subprocess
    import sys

    path = tmp_path / "people.csv"
    path.write_text("first_name,last_name\nJürgen,Groß\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "csvnames", str(path)], capture_output=True, check=True
    )
    assert result.stdout.decode("utf-8").strip() == "Jürgen Groß"


def test_reads_stdin(capsys, monkeypatch):
    import io

    monkeypatch.setattr("sys.stdin", io.StringIO("name\nGrace Hopper\n"))
    _, out, _ = run(capsys, "-")
    assert out == ["Grace Hopper"]


def test_missing_file(capsys, tmp_path):
    code, _, err = run(capsys, tmp_path / "missing.csv")
    assert code == 1
    assert "no such file" in err


def test_no_name_column(capsys, tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("id,email\n1,a@example.com\n", encoding="utf-8")
    code, _, err = run(capsys, path)
    assert code == 2
    assert "--first/--last or --name" in err


def test_name_conflicts_with_first(capsys, csv_file):
    with pytest.raises(SystemExit) as exit_info:
        main([str(csv_file), "--name", "x", "--first", "y"])
    assert exit_info.value.code == 2


def test_bundled_example(capsys):
    _, out, _ = run(capsys, SAMPLE, "--count")
    assert out == ["1000"]
