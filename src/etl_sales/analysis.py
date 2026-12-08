from math import fsum

from .sale import Sale
from .transformation import Transformation

class Analysis(Transformation):
    @staticmethod
    def calculate_total_sales(sales_data: list[Sale]) -> float:
        return round(fsum(sale.get_amount() for sale in sales_data), 2)

    @staticmethod
    def calculate_average_sales(sales_data: list[Sale]) -> float:
        if not sales_data:
            return 0.0
        total = fsum(sale.get_amount() for sale in sales_data)
        return round(total / len(sales_data), 2)
