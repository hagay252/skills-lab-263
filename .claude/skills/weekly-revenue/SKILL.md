---
name: weekly-revenue
description: Summarizes an orders CSV into a weekly revenue table by ISO week, with total amount and order count per week and a grand-total row. Use when the user asks for weekly revenue, weekly sales, revenue or orders per week, or a week-by-week breakdown of an orders file.
argument-hint: "[path-to-orders.csv]"
allowed-tools:
  - Bash(python "${CLAUDE_SKILL_DIR}/scripts/weekly_revenue.py" *)
  - PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/weekly_revenue.py" *)
---

# Weekly revenue

Requested file: $ARGUMENTS

If no file is given above or in the conversation, use `data/orders_large.csv`.

1. Run the bundled script (Python 3, no packages needed). Don't recalculate the numbers yourself:

   ```
   python "${CLAUDE_SKILL_DIR}/scripts/weekly_revenue.py" "<csv-path>"
   ```

2. Show the user the full table exactly as printed, including every week and the grand-total row.
3. Below it, include the script's data notes, if any. They say which rows were left out and which included rows look suspicious.

If the script exits with an error, relay its message. Don't edit the CSV to make it pass.

## Rules the script applies

- The CSV needs `order_date` (YYYY-MM-DD) and `amount` columns.
- Weeks are ISO weeks (Monday to Sunday), labelled with the ISO year, such as `2026-W01`, and sorted ascending. Weeks with no counted orders are not listed.
- Rows with a blank amount are ignored in both the sum and the order count.
- Rows with an unreadable amount (such as `NULL`) or an invalid date can't be placed in the table, so they are left out and listed in the notes.
- Negative amounts and repeated order IDs are counted as they are and listed in the notes.
