import pytest

from etl_sales import Sale

@pytest.fixture
def sale():
    return Sale("6", "2022-08-04", 843.69, "Product 3")

def test_constructor_and_getters(sale):
    assert sale.get_id() == "6"
    assert sale.get_date() == "2022-08-04"
    assert sale.get_amount() == 843.69
    assert sale.get_product() == "Product 3"
    assert isinstance(sale.get_amount(), float)

@pytest.mark.parametrize(
    "attribute,value",
    [("id", "007"), ("date", "2024-02-29"),
     ("amount", 100), ("product", "Товар")],
)
def test_setters(sale, attribute, value):
    # Exercise each getter/setter pair through the same parameterized test.
    getattr(sale, f"set_{attribute}")(value)
    assert getattr(sale, f"get_{attribute}")() == value
    assert isinstance(sale.get_amount(), float)

@pytest.mark.parametrize(
    "attribute,value,error",
    [("id", 6, TypeError), ("date", None, TypeError),
     ("date", "2023-02-29", ValueError),
     ("date", "20220804", ValueError),
     ("amount", "100", TypeError), ("amount", True, TypeError),
     ("amount", float("nan"), ValueError),
     ("amount", float("inf"), ValueError),
     ("product", 3, TypeError)],
)
def test_invalid_setter_preserves_value(sale, attribute, value, error):
    getter = getattr(sale, f"get_{attribute}")
    # A rejected update must leave the previous value intact.
    previous = getter()
    with pytest.raises(error):
        getattr(sale, f"set_{attribute}")(value)
    assert getter() == previous

@pytest.mark.parametrize(
    "values,error",
    [((6, "2022-08-04", 100, "Product"), TypeError),
     (("6", "2022-02-30", 100, "Product"), ValueError),
     (("6", "2022-08-04", "100", "Product"), TypeError),
     (("6", "2022-08-04", 100, None), TypeError)],
)
def test_invalid_constructor(values, error):
    with pytest.raises(error):
        Sale(*values)

def test_instances_are_independent(sale):
    other = Sale("31", "2022-11-06", 131.6, "Product 8")
    sale.set_amount(0)
    assert other.get_amount() == 131.6
