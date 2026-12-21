import argparse
import sys
from pathlib import Path
import uvicorn
from fastapi import FastAPI

app = FastAPI()

@app.get("/generate_report")
def api_generate_report(csv_path: str = "data/sales_data_sample.csv"):
    try:
        r = SalesReport(Path(csv_path))
    except (FileNotFoundError, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {
        "file": Path(csv_path).name,
        "rows": r.row_count(),
        "total_sales": round(r.total_sales(), 2),
        "avg_order_value": round(r.avg_order_value(), 2),
        "top_product_line": r.top_product_line(),
    }

from report import SalesReport, generate_report


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Print a summary report for a sales CSV.")
    parser.add_argument("csv_path", type=Path, help="Path to the sales CSV file")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    try:
        print(SalesReport(args.csv_path))
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
    