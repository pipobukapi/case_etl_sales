from datetime import date
from math import isfinite

class Sale:
    def __init__(
        self, id: str, date: str, amount: float, product: str
    ) -> None:
        self.set_id(id)
        self.set_date(date)
        self.set_amount(amount)
        self.set_product(product)

    def get_id(self) -> str:
        return self._id

    def get_date(self) -> str:
        return self._date

    def get_amount(self) -> float:
        return self._amount

    def get_product(self) -> str:
        return self._product

    def set_id(self, value: str) -> None:
        if not isinstance(value, str):
            raise TypeError("Sale ID must be a string")
        self._id = value

    def set_date(self, value: str) -> None:
        if not isinstance(value, str):
            raise TypeError("Sale date must be a string")
        if date.fromisoformat(value).isoformat() != value:
            raise ValueError("Sale date must use YYYY-MM-DD format")
        self._date = value

    def set_amount(self, value: float) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("Sale amount must be a number")
        amount = float(value)
        if not isfinite(amount):
            raise ValueError("Sale amount must be finite")
        self._amount = amount

    def set_product(self, value: str) -> None:
        if not isinstance(value, str):
            raise TypeError("Product must be a string")
        self._product = value
