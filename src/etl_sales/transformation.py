from .sale import Sale

class Transformation:
    @staticmethod
    def filter_by_date(sales_data: list[Sale], start_date: str, end_date: str) -> list[Sale]:
        raise NotImplementedError

    @staticmethod
    def filter_by_amount(sales_data: list[Sale], min_amount: float, max_amount: float) -> list[Sale]:
        raise NotImplementedError
