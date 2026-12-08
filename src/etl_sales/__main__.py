import argparse
import csv
import sys
from pathlib import Path

from .analysis import Analysis
from .extraction import Extraction
from .loading import Loading
from .transformation import Transformation

def main(argv: list[str] | None = None) -> int:
    # Use the original assignment bounds as CLI defaults.
    parser = argparse.ArgumentParser(description="Process sales data from CSV")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--start-date", default="2023-01-01")
    parser.add_argument("--end-date", default="2023-06-30")
    parser.add_argument("--min-amount", type=float, default=100.0)
    parser.add_argument("--max-amount", type=float, default=1000.0)
    args = parser.parse_args(argv)

    try:
        # Reject identical paths and existing aliases, including hard links.
        if args.input.resolve() == args.output.resolve() or (
            args.output.exists() and args.input.samefile(args.output)
        ):
            raise ValueError("Input and output must be different files")
        # Apply the date filter first, then narrow the result by amount.
        sales = Extraction.from_csv(args.input)
        by_date = Transformation.filter_by_date(
            sales, args.start_date, args.end_date
        )
        filtered = Transformation.filter_by_amount(
            by_date, args.min_amount, args.max_amount
        )
        # Calculate statistics for both the original and filtered datasets.
        total = Analysis.calculate_total_sales(sales)
        average = Analysis.calculate_average_sales(sales)
        filtered_total = Analysis.calculate_total_sales(filtered)
        filtered_average = Analysis.calculate_average_sales(filtered)
        Loading.to_csv(filtered, args.output)
    # Report expected processing errors without exposing a traceback.
    except (OSError, ValueError, TypeError, csv.Error, OverflowError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    # Report the completed pipeline only after the output has been written.
    print(f"Input records: {len(sales)}")
    print(f"Records after date filter: {len(by_date)}")
    print(f"Output records: {len(filtered)}")
    print(f"Total sales: {total:.2f}")
    print(f"Average sales: {average:.2f}")
    print(f"Filtered total sales: {filtered_total:.2f}")
    print(f"Filtered average sales: {filtered_average:.2f}")
    print(f"Output file: {args.output}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
