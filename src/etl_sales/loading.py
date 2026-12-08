import csv
from pathlib import Path

from .sale import Sale

class Loading:
    @staticmethod
    def to_csv(sales_data: list[Sale], file_path: str | Path) -> None:
        # Overwrite the destination using UTF-8 and explicit LF line endings.
        with open(file_path, 'w', encoding='utf-8', newline='') as file:
            writer = csv.writer(file, lineterminator='\n')
            # Write the canonical header even when there are no records.
            writer.writerow(('id', 'date', 'amount', 'product'))
            # Let csv.writer escape special characters and preserve record order.
            for sale in sales_data:
                writer.writerow((
                    sale.get_id(),
                    sale.get_date(),
                    sale.get_amount(),
                    sale.get_product(),
                ))
