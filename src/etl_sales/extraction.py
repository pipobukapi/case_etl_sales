import csv
from pathlib import Path

from .sale import Sale

class Extraction:
    @staticmethod
    def from_csv(file_path: str | Path) -> list[Sale]:
        sales = []
        required_fields = {"id", "date", "amount", "product"}
        with open(file_path, encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file, strict=True)
            if (
                reader.fieldnames is None
                or len(reader.fieldnames) != len(required_fields)
                or set(reader.fieldnames) != required_fields
            ):
                raise ValueError(
                    "CSV must contain id, date, amount and product columns"
                )

            for row in reader:
                try:
                    if None in row or any(
                        value is None for value in row.values()
                    ):
                        raise ValueError("Incorrect number of fields")
                    sales.append(
                        Sale(
                            row["id"], row["date"],
                            float(row["amount"]), row["product"]
                        )
                    )
                except (TypeError, ValueError) as error:
                    raise ValueError(
                        f"Invalid sale at CSV line {reader.line_num}: {error}"
                    ) from error
        return sales
