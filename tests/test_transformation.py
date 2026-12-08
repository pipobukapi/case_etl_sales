import pytest

from etl_sales import Sale, Transformation

@pytest.fixture
def sales():
    # Use deliberately unsorted records with values on and outside both bounds.
    return [
        Sale("3", "2023-06-30", 1000, "A"),
        Sale("1", "2022-12-31", 500, "B"),
        Sale("2", "2023-01-01", 100, "C"),
        Sale("4", "2023-03-15", 99, "D"),
        Sale("5", "2023-07-01", 1001, "E"),
    ]

def test_filter_by_date(sales):
    assert Transformation.filter_by_date(sales, "2023-01-01", "2023-06-30") == [
        sales[0], sales[2], sales[3]
    ]

def test_filter_by_amount(sales):
    assert Transformation.filter_by_amount(sales, 100, 1000) == sales[:3]

def test_sequential_filters(sales):
    # Verify that chained filters preserve both the source and intermediate lists.
    original = sales.copy()
    dated = Transformation.filter_by_date(sales, "2023-01-01", "2023-06-30")
    result = Transformation.filter_by_amount(dated, 100, 1000)
    assert result == [sales[0], sales[2]]
    assert sales == original
    assert dated == [sales[0], sales[2], sales[3]]
    assert result is not dated

def test_equal_date_bounds(sales):
    assert Transformation.filter_by_date(sales, "2023-01-01", "2023-01-01") == [sales[2]]

def test_equal_amount_bounds(sales):
    assert Transformation.filter_by_amount(sales, 100, 100) == [sales[2]]

def test_empty_input():
    assert Transformation.filter_by_date([], "2023-01-01", "2023-06-30") == []
    assert Transformation.filter_by_amount([], 100, 1000) == []

def test_no_matches(sales):
    assert Transformation.filter_by_date(sales, "2024-01-01", "2024-12-31") == []
    assert Transformation.filter_by_amount(sales, 2000, 3000) == []

@pytest.mark.parametrize("start,end,error", [
    ("2023-07-01", "2023-01-01", ValueError),
    ("2023-02-30", "2023-06-30", ValueError),
    ("20230101", "2023-06-30", ValueError),
    ("2023-01-01", "invalid", ValueError),
    (None, "2023-06-30", TypeError),
    ("2023-01-01", 20230630, TypeError),
])
def test_invalid_date_bounds(sales, start, end, error):
    with pytest.raises(error):
        Transformation.filter_by_date(sales, start, end)

@pytest.mark.parametrize("minimum,maximum,error", [
    (1000, 100, ValueError),
    (float("nan"), 1000, ValueError),
    (100, float("inf"), ValueError),
    (float("-inf"), 1000, ValueError),
    ("100", 1000, TypeError),
    (100, True, TypeError),
])
def test_invalid_amount_bounds(sales, minimum, maximum, error):
    with pytest.raises(error):
        Transformation.filter_by_amount(sales, minimum, maximum)
