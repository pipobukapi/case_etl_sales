from math import fsum

from .sale import Sale
from .transformation import Transformation

class Analysis(Transformation):
    @staticmethod
    def calculate_total_sales(sales_data: list[Sale]) -> float:
        # Use accurate floating-point summation and round only the final total.
        return round(fsum(sale.get_amount() for sale in sales_data), 2)

    @staticmethod
    def calculate_average_sales(sales_data: list[Sale]) -> float:
        # Return a defined zero average when there are no sales.
        if not sales_data:
            return 0.0
        # Divide the unrounded total to avoid double rounding.
        total = fsum(sale.get_amount() for sale in sales_data)
        return round(total / len(sales_data), 2)
