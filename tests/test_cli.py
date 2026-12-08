import csv
import os
import subprocess
import sys
from pathlib import Path

import pytest

from etl_sales.__main__ import main

@pytest.fixture
def input_file(tmp_path):
    path = tmp_path / "sales.csv"
    # Include records on the boundaries and outside each default filter.
    path.write_text(
        "id,date,amount,product\n"
        "1,2023-01-01,100.0,A\n"
        "2,2023-06-30,1000.0,B\n"
        "3,2023-07-01,200.0,C\n"
        "4,2023-02-01,50.0,D\n",
        encoding="utf-8",
    )
    return path

def test_default_filters(input_file, tmp_path, capsys):
    output = tmp_path / "out.csv"
    assert main(["--input", str(input_file), "--output", str(output)]) == 0
    with output.open(newline="", encoding="utf-8") as file:
        assert [row["id"] for row in csv.DictReader(file)] == ["1", "2"]
    text = capsys.readouterr().out
    assert "Input records: 4" in text
    assert "Records after date filter: 3" in text
    assert "Output records: 2" in text
    assert "Total sales: 1350.00" in text
    assert "Average sales: 337.50" in text
    assert "Filtered total sales: 1100.00" in text
    assert "Filtered average sales: 550.00" in text

def test_custom_filters(input_file, tmp_path):
    output = tmp_path / "out.csv"
    assert main([
        "--input", str(input_file), "--output", str(output),
        "--start-date", "2023-07-01", "--end-date", "2023-07-01",
        "--min-amount", "200", "--max-amount", "200",
    ]) == 0
    with output.open(newline="", encoding="utf-8") as file:
        assert [row["id"] for row in csv.DictReader(file)] == ["3"]

@pytest.mark.parametrize("options", [
    ["--start-date", "invalid"],
    ["--start-date", "2024-01-01"],
    ["--min-amount", "1001"],
    ["--max-amount", "nan"],
])
def test_invalid_filters(input_file, tmp_path, capsys, options):
    output = tmp_path / "out.csv"
    assert main(["--input", str(input_file), "--output", str(output), *options]) == 1
    # Invalid filters must fail before creating the destination file.
    assert not output.exists()
    assert "Error:" in capsys.readouterr().err

def test_missing_input(tmp_path, capsys):
    output = tmp_path / "out.csv"
    assert main(["--input", str(tmp_path / "missing.csv"), "--output", str(output)]) == 1
    assert not output.exists()
    assert "Error:" in capsys.readouterr().err

def test_same_file(input_file, capsys):
    # Verify that rejecting the same path does not alter the source.
    original = input_file.read_bytes()
    assert main(["--input", str(input_file), "--output", str(input_file)]) == 1
    assert input_file.read_bytes() == original
    assert "different files" in capsys.readouterr().err

def test_module_entry_point(input_file, tmp_path):
    output = tmp_path / "out.csv"
    source = Path(__file__).resolve().parents[1] / "src"
    # Run the module in a separate interpreter using the project source.
    env = dict(os.environ, PYTHONPATH=str(source))
    result = subprocess.run(
        [sys.executable, "-m", "etl_sales", "--input", str(input_file),
         "--output", str(output)],
        env=env, capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "Output records: 2" in result.stdout
    assert output.exists()

def test_missing_arguments():
    with pytest.raises(SystemExit) as error:
        main([])
    assert error.value.code == 2
