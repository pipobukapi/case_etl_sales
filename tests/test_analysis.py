import pytest

from etl_sales import Analysis, Sale, Transformation

def make_sales(amounts: list[float]) -> list[Sale]:
    # Build sales with fixed metadata so only the amounts affect aggregation.
    return [
        Sale(str(index), "2023-01-01", amount, "Product")
        for index, amount in enumerate(amounts)
    ]

@pytest.mark.parametrize(
    "amounts, expected",
    [([], 0.0), ([12.34], 12.34), ([0.1, 0.2], 0.3),
     ([10.123, 20.456], 30.58), ([100.0, -25.0], 75.0)],
)
def test_calculate_total_sales(amounts, expected):
    result = Analysis.calculate_total_sales(make_sales(amounts))
    assert isinstance(result, float)
    assert result == expected

# Include a case that distinguishes final rounding from double rounding.
@pytest.mark.parametrize(
    "amounts, expected",
    [([], 0.0), ([12.34], 12.34), ([0.1, 0.2], 0.15),
     ([10.123, 20.456], 15.29), ([100.0, -25.0], 37.5),
     ([1.0051, 1.0051], 1.01)],
)
def test_calculate_average_sales(amounts, expected):
    result = Analysis.calculate_average_sales(make_sales(amounts))
    assert isinstance(result, float)
    assert result == expected

def test_analysis_inherits_transformation():
    # Check that inherited filters can be combined with aggregation.
    assert issubclass(Analysis, Transformation)
    sales = make_sales([10.0, 20.0, 30.0])
    filtered = Analysis.filter_by_date(sales, "2023-01-01", "2023-01-01")
    filtered = Analysis.filter_by_amount(filtered, 20.0, 30.0)
    assert Analysis.calculate_total_sales(filtered) == 50.0
    assert Analysis.calculate_average_sales(filtered) == 25.0

def test_analysis_does_not_modify_sales():
    sales = make_sales([20.0, 10.0])
    original = sales.copy()
    Analysis.calculate_total_sales(sales)
    Analysis.calculate_average_sales(sales)
    assert sales == original
    assert [sale.get_amount() for sale in sales] == [20.0, 10.0]
