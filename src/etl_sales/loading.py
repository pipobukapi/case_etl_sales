from pathlib import Path

from .sale import Sale

class Loading:
    @staticmethod
    def to_csv(sales_data: list[Sale], file_path: str | Path) -> None:
        raise NotImplementedError
