import csv

import pytest

from etl_sales import Extraction, Loading, Sale

# Use an unsorted input to verify header layout and record order.
def test_to_csv_header_and_order(tmp_path):
    path = tmp_path / 'sales.csv'
    sales = [Sale('02', '2023-02-01', 12.5, 'B'),
             Sale('01', '2023-01-01', 100, 'A')]
    assert Loading.to_csv(sales, path) is None
    with path.open(encoding='utf-8', newline='') as file:
        assert list(csv.reader(file)) == [
            ['id', 'date', 'amount', 'product'],
            ['02', '2023-02-01', '12.5', 'B'],
            ['01', '2023-01-01', '100.0', 'A'],
        ]

# Round-trip Unicode, delimiters, quotes, embedded newlines and empty text.
@pytest.mark.parametrize('product', ['Товар', 'A,B', 'A"B', 'A\nB', ''])
def test_round_trip(tmp_path, product):
    path = tmp_path / 'sales.csv'
    sale = Sale('001', '2023-01-01', -12.345, product)
    Loading.to_csv([sale], str(path))
    result = Extraction.from_csv(path)
    assert len(result) == 1
    assert result[0].get_id() == sale.get_id()
    assert result[0].get_date() == sale.get_date()
    assert result[0].get_amount() == sale.get_amount()
    assert result[0].get_product() == sale.get_product()

# An empty dataset must still produce a readable header-only CSV.
def test_empty_sales(tmp_path):
    path = tmp_path / 'empty.csv'
    Loading.to_csv([], path)
    assert path.read_text(encoding='utf-8') == 'id,date,amount,product\n'
    assert Extraction.from_csv(path) == []

def test_overwrites_existing_file(tmp_path):
    path = tmp_path / 'sales.csv'
    Loading.to_csv([Sale('1', '2023-01-01', 10, 'A')], path)
    Loading.to_csv([], path)
    assert Extraction.from_csv(path) == []

def test_missing_parent(tmp_path):
    with pytest.raises(FileNotFoundError):
        Loading.to_csv([], tmp_path / 'missing' / 'sales.csv')

def test_directory_path(tmp_path):
    with pytest.raises(OSError):
        Loading.to_csv([], tmp_path)
