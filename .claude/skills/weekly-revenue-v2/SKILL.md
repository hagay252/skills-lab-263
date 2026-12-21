---
name: weekly-revenue-v2
description: Use when the user asks for "weekly revenue", "this week's numbers", a "sales report", or sales or orders by week. Totals revenue and counts orders per ISO week from an orders CSV, and adds a grand-total row. Not for breakdowns by customer, product or region.
argument-hint: "[orders-csv]"
allowed-tools:
  - Bash(python "${CLAUDE_SKILL_DIR}/scripts/weekly_revenue.py" *)
  - PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/weekly_revenue.py" *)
---

Data file: `$ARGUMENTS`

If the data file is blank, use the file the user named, or else `data/orders_large.csv`.

1. Run `python "${CLAUDE_SKILL_DIR}/scripts/weekly_revenue.py" "<data file>"`.
2. If the user asked about one week, state that week's row first.
3. Show the printed table in full, including the grand-total row.
4. List the printed data notes below the table.

If the script fails, report its error and stop. Do not edit the data file or calculate the totals by hand.
