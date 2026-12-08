class Sale:
    def __init__(self, id: str, date: str, amount: float, product: str) -> None:
        raise NotImplementedError

    def get_id(self) -> str:
        raise NotImplementedError

    def get_date(self) -> str:
        raise NotImplementedError

    def get_amount(self) -> float:
        raise NotImplementedError

    def get_product(self) -> str:
        raise NotImplementedError

    def set_id(self, value: str) -> None:
        raise NotImplementedError

    def set_date(self, value: str) -> None:
        raise NotImplementedError

    def set_amount(self, value: float) -> None:
        raise NotImplementedError

    def set_product(self, value: str) -> None:
        raise NotImplementedError
