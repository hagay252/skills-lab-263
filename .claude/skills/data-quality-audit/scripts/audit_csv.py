"""Count data-quality problems in the most recent CSV in <project>/data.

Usage:
  python audit_csv.py <project-root>                   print the counts
  python audit_csv.py <project-root> --verdict PASS    also write the report

The verdict rules live in references/thresholds.md, not here.
"""

import argparse
import csv
import sys
import time
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

REQUIRED_COLUMNS = ("order_id", "order_date", "amount")


def latest_csv(data_dir):
    files = [p for p in data_dir.glob("*") if p.is_file() and p.suffix.lower() == ".csv"]
    if not files:
        sys.exit(f"Error: no CSV files in {data_dir}.")
    return max(files, key=lambda p: p.stat().st_mtime)


def read_rows(path):
    try:
        # utf-8-sig also accepts the byte-order mark that Excel adds.
        with open(path, encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            columns = reader.fieldnames or []
            missing = [name for name in REQUIRED_COLUMNS if name not in columns]
            if missing:
                sys.exit(
                    f"Error: {path} is missing column(s): {', '.join(missing)}. "
                    f"Found: {', '.join(columns) or 'none'}."
                )
            rows = list(reader)
    except UnicodeDecodeError:
        sys.exit(f"Error: {path} is not UTF-8. Re-save it as CSV UTF-8 and retry.")
    except OSError as error:
        sys.exit(f"Error: can't read {path}: {error.strerror}.")
    if not rows:
        sys.exit(f"Error: {path} has no data rows.")
    return rows


def is_date(text):
    try:
        datetime.strptime(text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def count_problems(rows):
    """Return ({check: count}, number of amounts that are text, not numbers)."""
    blank = negative = not_numeric = 0
    for row in rows:
        text = (row["amount"] or "").strip()
        if text.upper() in ("", "NULL"):
            blank += 1
            continue
        try:
            negative += Decimal(text) < 0
        except InvalidOperation:
            not_numeric += 1
    ids = Counter((row["order_id"] or "").strip() for row in rows)
    counts = {
        "Blank amounts": blank,
        "Negative amounts": negative,
        "Duplicate order_ids": sum(n > 1 for order_id, n in ids.items() if order_id),
        "Unparseable dates": sum(
            not is_date((row["order_date"] or "").strip()) for row in rows
        ),
    }
    return counts, not_numeric


def write_report(reports_dir, body):
    reports_dir.mkdir(exist_ok=True)
    while True:
        path = reports_dir / f"report_{datetime.now():%H_%M_%S}.md"
        try:
            # Names hold no date, so "x" stops one replacing an older report.
            with open(path, "x", encoding="utf-8") as file:
                file.write(body)
            return path
        except FileExistsError:
            time.sleep(1)  # The name changes every second.


def main():
    # Windows consoles may default to a code page that can't print every path.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser()
    parser.add_argument("project_root", type=Path)
    parser.add_argument("--verdict", choices=("PASS", "WARN", "FAIL"))
    args = parser.parse_args()

    source = latest_csv(args.project_root / "data")
    rows = read_rows(source)
    counts, not_numeric = count_problems(rows)

    lines = [f"- {check}: {count}" for check, count in counts.items()]
    if not_numeric:
        lines += ["", f"Note: {not_numeric} amount(s) are text, not numbers. No check covers these."]
    summary = "\n".join(lines)

    print(f"File: data/{source.name}\nRows: {len(rows)}\n{summary}")
    print(f"Blank share: {counts['Blank amounts'] / len(rows):.3%} of rows")

    if args.verdict:
        body = (
            f"# Data quality: {args.verdict}\n\n"
            f"File: `data/{source.name}` ({len(rows)} rows), "
            f"audited {datetime.now():%Y-%m-%d %H:%M}\n\n{summary}\n"
        )
        path = write_report(args.project_root / "reports", body)
        print(f"Report: reports/{path.name}")


if __name__ == "__main__":
    main()
