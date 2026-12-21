"""Print a Markdown table of revenue and order count per ISO week.

Usage: python weekly_revenue.py <orders.csv>
"""

import csv
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation

REQUIRED_COLUMNS = ("order_date", "amount")


def parse_amount(text):
    """Return a Decimal, or None if the text is not a finite number."""
    try:
        amount = Decimal(text)
    except InvalidOperation:
        return None
    return amount if amount.is_finite() else None


def parse_date(text):
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        return None


def summarize(rows):
    """Return ({(iso_year, iso_week): [revenue, orders]}, notes)."""
    weeks = defaultdict(lambda: [Decimal("0"), 0])
    blank, bad_amount, bad_date, negative, repeated = [], [], [], [], []
    seen_ids = set()

    for row_number, row in enumerate(rows, start=1):
        order_id = (row.get("order_id") or "").strip()
        label = order_id or f"data row {row_number}"
        amount_text = (row["amount"] or "").strip()
        date_text = (row["order_date"] or "").strip()

        if not amount_text:
            blank.append(label)
            continue
        amount = parse_amount(amount_text)
        if amount is None:
            bad_amount.append(f"{label} ({amount_text})")
            continue
        order_date = parse_date(date_text)
        if order_date is None:
            bad_date.append(f"{label} ({date_text or 'blank'}, amount {amount:,.2f})")
            continue

        # The ISO year can differ from the calendar year around 1 January.
        iso_year, iso_week, _ = order_date.isocalendar()
        weeks[iso_year, iso_week][0] += amount
        weeks[iso_year, iso_week][1] += 1

        if amount < 0:
            negative.append(f"{label} ({amount:,.2f})")
        if order_id and order_id in seen_ids:
            repeated.append(label)
        seen_ids.add(order_id)

    notes = [
        f"- {title}: {len(items)} - {', '.join(items)}"
        for title, items in (
            ("Ignored, blank amount", blank),
            ("Left out, unreadable amount", bad_amount),
            ("Left out, invalid date", bad_date),
            ("Counted, negative amount", negative),
            ("Counted, repeated order ID", repeated),
        )
        if items
    ]
    return weeks, notes


def render(weeks, notes):
    lines = ["| ISO week | Revenue | Orders |", "|---|---:|---:|"]
    for (year, week), (revenue, orders) in sorted(weeks.items()):
        lines.append(f"| {year}-W{week:02d} | {revenue:,.2f} | {orders:,} |")
    total = sum((revenue for revenue, _ in weeks.values()), Decimal("0"))
    count = sum(orders for _, orders in weeks.values())
    lines.append(f"| **Grand total** | **{total:,.2f}** | **{count:,}** |")
    if notes:
        lines += ["", "Data notes:", *notes]
    return "\n".join(lines)


def main():
    # Windows consoles may default to a code page that can't print every name.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

    if len(sys.argv) != 2:
        sys.exit("Usage: python weekly_revenue.py <orders.csv>")
    path = sys.argv[1]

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
            weeks, notes = summarize(reader)
    except UnicodeDecodeError:
        sys.exit(f"Error: {path} is not UTF-8. Re-save it as CSV UTF-8 and retry.")
    except OSError as error:
        sys.exit(f"Error: can't read {path}: {error.strerror}.")

    print(render(weeks, notes))


if __name__ == "__main__":
    main()
