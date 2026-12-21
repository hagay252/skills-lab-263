"""Audit an orders CSV and print a PASS/WARN/FAIL verdict as Markdown.

Usage: python dq_audit.py <orders-csv>

The exit code is 0 when the audit ran, whatever the verdict, and 1 when it couldn't.
"""

import csv
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation

REQUIRED_COLUMNS = ("order_id", "order_date", "amount")
DATE_FORMAT = "%Y-%m-%d"
BLANK_LIMIT = Decimal("0.02")  # WARN above this share of rows, not at it.
MAX_LISTED = 20  # Rows listed per check. Counts always cover every row.


def read_rows(path):
    """Return [(line number, row)], with every required value stripped."""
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
            rows = []
            for row in reader:
                for name in REQUIRED_COLUMNS:
                    row[name] = (row[name] or "").strip()
                rows.append((reader.line_num, row))
    except UnicodeDecodeError:
        sys.exit(f"Error: {path} is not UTF-8. Re-save it as CSV UTF-8 and retry.")
    except csv.Error as error:
        sys.exit(f"Error: can't parse {path} as CSV: {error}.")
    except OSError as error:
        sys.exit(f"Error: can't read {path}: {error.strerror}.")
    if not rows:
        sys.exit(f"Error: {path} has no data rows.")
    return rows


def is_date(text):
    try:
        datetime.strptime(text, DATE_FORMAT)
        return True
    except ValueError:
        return False


def audit(rows):
    """Return (checks, notes).

    Each check is (name, status, count, rule, [description of each problem]).
    """
    blank, negative, not_numeric, bad_dates = [], [], [], []
    by_id = defaultdict(list)

    for line, row in rows:
        where = f"line {line}: {row['order_id'] or '(no order_id)'}"
        amount = row["amount"]
        if amount.upper() in ("", "NULL"):
            blank.append(f"{where}, amount `{amount or 'empty'}`")
        else:
            try:
                if Decimal(amount) < 0:
                    negative.append(f"{where}, amount `{amount}`")
            except InvalidOperation:
                not_numeric.append(f"{where}, amount `{amount}`")
        if not is_date(row["order_date"]):
            bad_dates.append(f"{where}, order_date `{row['order_date'] or 'empty'}`")
        by_id[row["order_id"]].append((line, row))

    no_id = by_id.pop("", [])
    duplicates = []
    for order_id, uses in by_id.items():
        if len(uses) > 1:
            lines = ", ".join(str(line) for line, _ in uses)
            same = all(row == uses[0][1] for _, row in uses)
            kind = "identical rows" if same else "rows differ"
            duplicates.append(f"{order_id} on lines {lines} ({kind})")

    share = Decimal(len(blank)) / len(rows)
    checks = [
        (
            "Blank amounts",
            "WARN" if share > BLANK_LIMIT else "PASS",
            f"{len(blank)} ({share:.2%} of rows)",
            f"WARN above {BLANK_LIMIT:.0%} of rows",
            blank,
        ),
        (
            "Negative amounts",
            "FAIL" if negative else "PASS",
            len(negative),
            "FAIL if any",
            negative,
        ),
        (
            "Duplicate order_ids",
            "FAIL" if duplicates else "PASS",
            len(duplicates),
            "FAIL if any",
            duplicates,
        ),
        (
            "Unparseable dates",
            "WARN" if bad_dates else "PASS",
            len(bad_dates),
            "WARN if any is not a real YYYY-MM-DD date",
            bad_dates,
        ),
    ]
    notes = []
    if not_numeric:
        notes.append(("amount(s) are text, not numbers, so were not checked for sign", not_numeric))
    if no_id:
        lines = [f"line {line}" for line, _ in no_id]
        notes.append(("row(s) have no order_id, so were not checked for duplicates", lines))
    return checks, notes


def print_list(problems):
    for problem in problems[:MAX_LISTED]:
        print(f"- {problem}")
    if len(problems) > MAX_LISTED:
        print(f"- ...and {len(problems) - MAX_LISTED} more")


def main():
    # Windows consoles may default to a code page that can't print every value.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        sys.exit("Usage: python dq_audit.py <orders-csv>")

    path = sys.argv[1]
    rows = read_rows(path)
    checks, notes = audit(rows)
    statuses = [status for _, status, *_ in checks]
    verdict = next((s for s in ("FAIL", "WARN") if s in statuses), "PASS")

    print(f"# Data quality: {verdict}\n")
    print(f"File: `{path}` ({len(rows)} rows)\n")
    print("| Check | Status | Found | Rule |")
    print("|---|---|---:|---|")
    for name, status, count, rule, _ in checks:
        print(f"| {name} | {status} | {count} | {rule} |")
    for name, _, _, _, problems in checks:
        if problems:
            print(f"\n**{name}**\n")
            print_list(problems)
    for text, problems in notes:
        print(f"\n**Not covered by the verdict:** {len(problems)} {text}\n")
        print_list(problems)


if __name__ == "__main__":
    main()
