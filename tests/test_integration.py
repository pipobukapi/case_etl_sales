import csv
import os
import subprocess
import sys
from pathlib import Path

import pytest

from etl_sales import Analysis, Extraction, Loading, Transformation

# Keep the original assignment datasets local for reproducible offline tests.
FIXTURES = Path(__file__).parent / 'fixtures'

def values(sales):
    return [
        (sale.get_id(), sale.get_date(), sale.get_amount(), sale.get_product())
        for sale in sales
    ]

@pytest.fixture
def sales():
    return Extraction.from_csv(FIXTURES / 'sales_data.csv')

@pytest.fixture
def by_date(sales):
    return Transformation.filter_by_date(sales, '2023-01-01', '2023-06-30')

@pytest.fixture
def filtered(by_date):
    return Transformation.filter_by_amount(by_date, 100, 1000)

# Reproduce the assignment checks using sampled records and exact counts.
def test_original_extraction(sales):
    assert len(sales) == 1000
    assert values(sales[5:105:25]) == [
        ('6', '2022-08-04', 843.69, 'Product 3'),
        ('31', '2022-11-06', 131.6, 'Product 8'),
        ('56', '2023-06-24', 747.08, 'Product 8'),
        ('81', '2023-05-09', 658.02, 'Product 10'),
    ]

def test_original_date_filter(by_date):
    assert len(by_date) == 504
    assert values(by_date[5:105:36]) == [
        ('10', '2023-02-04', 530.21, 'Product 1'),
        ('97', '2023-03-16', 518.75, 'Product 8'),
        ('163', '2023-06-12', 706.27, 'Product 9'),
    ]

def test_original_amount_filter(filtered):
    assert len(filtered) == 465
    assert values(filtered[5:105:36]) == [
        ('11', '2023-01-04', 974.04, 'Product 10'),
        ('104', '2023-06-19', 680.99, 'Product 9'),
        ('178', '2023-01-28', 417.43, 'Product 7'),
    ]

def test_original_total(sales):
    assert Analysis.calculate_total_sales(sales) == 522581.97

def test_original_average(sales):
    assert Analysis.calculate_average_sales(sales) == 522.58

# Compare parsed CSV values independently of the ETL extraction code.
def csv_values(path):
    with path.open(encoding='utf-8-sig', newline='') as file:
        reader = csv.reader(file)
        header = next(reader)
        rows = [(i, d, float(a), p) for i, d, a, p in reader]
    return header, rows

def test_original_loading(filtered, tmp_path):
    output = tmp_path / 'filtered.csv'
    Loading.to_csv(filtered, output)
    expected = csv_values(FIXTURES / 'filtered_sales_cor.csv')
    assert expected[0] == ['id', 'date', 'amount', 'product']
    # Verify the entire output, including column order and record sequence.
    assert csv_values(output) == expected
    assert values(Extraction.from_csv(output)) == expected[1]

def test_filtered_statistics(filtered):
    assert Analysis.calculate_total_sales(filtered) == 260956.27
    assert Analysis.calculate_average_sales(filtered) == 561.20

def test_full_cli(tmp_path):
    source = FIXTURES / 'sales_data.csv'
    # Capture the source bytes to detect unintended modifications.
    original = source.read_bytes()
    output = tmp_path / 'filtered.csv'
    # Launch the full command-line pipeline in a separate interpreter.
    env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parents[1] / 'src'))
    result = subprocess.run(
        [sys.executable, '-m', 'etl_sales', '--input', str(source),
         '--output', str(output)],
        env=env, capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0, result.stderr
    assert result.stderr == ''
    assert result.stdout.splitlines()[:7] == [
        'Input records: 1000',
        'Records after date filter: 504',
        'Output records: 465',
        'Total sales: 522581.97',
        'Average sales: 522.58',
        'Filtered total sales: 260956.27',
        'Filtered average sales: 561.20',
    ]
    assert csv_values(output) == csv_values(FIXTURES / 'filtered_sales_cor.csv')
    assert source.read_bytes() == original
