import csv

import pytest

from etl_sales.extraction import Extraction
from etl_sales.sale import Sale

HEADER = "id,date,amount,product\n"

def test_from_csv_preserves_values_and_order(tmp_path):
    path = tmp_path / "sales.csv"
    path.write_text(
        HEADER + '002,2023-01-22,117.53,"Product, 5"\n'
        '1,2023-04-25,35,Product 6\n', encoding="utf-8"
    )
    # Check that leading zeros, quoted commas and row order survive parsing.
    sales = Extraction.from_csv(str(path))
    assert all(isinstance(sale, Sale) for sale in sales)
    assert [sale.get_id() for sale in sales] == ["002", "1"]
    assert sales[0].get_date() == "2023-01-22"
    assert sales[0].get_amount() == 117.53
    assert sales[0].get_product() == "Product, 5"
    assert type(sales[1].get_amount()) is float
    assert sales[1].get_amount() == 35.0

def test_header_only(tmp_path):
    path = tmp_path / "sales.csv"
    path.write_text(HEADER, encoding="utf-8")
    assert Extraction.from_csv(path) == []

# Column lookup must not depend on file extension, BOM or header order.
def test_bom_and_reordered_columns(tmp_path):
    path = tmp_path / "sales.txt"
    path.write_text("product,amount,date,id\nТовар,10,2023-01-01,01\n", encoding="utf-8-sig")
    sale, = Extraction.from_csv(path)
    assert sale.get_product() == "Товар"
    assert sale.get_id() == "01"

@pytest.mark.parametrize("header", ["", "id,date,amount\n", "id,date,amount,id\n", "id,date,amount,product,extra\n"])
def test_invalid_header(tmp_path, header):
    path = tmp_path / "sales.csv"
    path.write_text(header, encoding="utf-8")
    with pytest.raises(ValueError, match="columns"):
        Extraction.from_csv(path)

@pytest.mark.parametrize("row", [
    "1,2023-02-30,10,Product\n",
    "1,2023-01-01,abc,Product\n",
    "1,2023-01-01,nan,Product\n",
    "1,2023-01-01,inf,Product\n",
    "1,2023-01-01,10\n",
    "1,2023-01-01,10,Product,extra\n",
])
def test_invalid_row(tmp_path, row):
    path = tmp_path / "sales.csv"
    path.write_text(HEADER + row, encoding="utf-8")
    with pytest.raises(ValueError, match="line 2"):
        Extraction.from_csv(path)

# Malformed quoting is handled by the strict CSV parser.
def test_invalid_csv_syntax(tmp_path):
    path = tmp_path / "sales.csv"
    path.write_text(HEADER + '1,2023-01-01,10,"Product\n', encoding="utf-8")
    with pytest.raises(csv.Error):
        Extraction.from_csv(path)

def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        Extraction.from_csv(tmp_path / "missing.csv")
