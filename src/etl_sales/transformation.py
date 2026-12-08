from datetime import date
from math import isfinite

from .sale import Sale

class Transformation:
    @staticmethod
    def filter_by_date(
        sales_data: list[Sale], start_date: str, end_date: str
    ) -> list[Sale]:
        # Validate both bounds before comparing canonical ISO date strings.
        for value in (start_date, end_date):
            if not isinstance(value, str):
                raise TypeError("Date bounds must be strings")
            if date.fromisoformat(value).isoformat() != value:
                raise ValueError("Date bounds must use YYYY-MM-DD format")
        if start_date > end_date:
            raise ValueError("Start date must not exceed end date")
        # Both endpoints are inclusive; the new list preserves input order.
        return [
            sale for sale in sales_data
            if start_date <= sale.get_date() <= end_date
        ]

    @staticmethod
    def filter_by_amount(
        sales_data: list[Sale], min_amount: float, max_amount: float
    ) -> list[Sale]:
        # Reject non-numeric and non-finite bounds before filtering.
        for value in (min_amount, max_amount):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError("Amount bounds must be numbers")
            if not isfinite(value):
                raise ValueError("Amount bounds must be finite")
        if min_amount > max_amount:
            raise ValueError("Minimum amount must not exceed maximum amount")
        # Keep matching Sale objects without modifying the input list.
        return [
            sale for sale in sales_data
            if min_amount <= sale.get_amount() <= max_amount
        ]
