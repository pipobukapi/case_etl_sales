from .sale import Sale
from .transformation import Transformation

class Analysis(Transformation):
    @staticmethod
    def calculate_total_sales(sales_data: list[Sale]) -> float:
        raise NotImplementedError

    @staticmethod
    def calculate_average_sales(sales_data: list[Sale]) -> float:
        raise NotImplementedError
