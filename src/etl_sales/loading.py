import csv
from pathlib import Path

from .sale import Sale

class Loading:
    @staticmethod
    def to_csv(sales_data: list[Sale], file_path: str | Path) -> None:
        with open(file_path, 'w', encoding='utf-8', newline='') as file:
            writer = csv.writer(file, lineterminator='\n')
            writer.writerow(('id', 'date', 'amount', 'product'))
            for sale in sales_data:
                writer.writerow((
                    sale.get_id(),
                    sale.get_date(),
                    sale.get_amount(),
                    sale.get_product(),
                ))
