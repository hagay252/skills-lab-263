---
name: monthly-report
description: Use when the user asks for a "monthly report", "revenue for January", or "how did March do". Revenue summary for a single month from orders_large.csv - total revenue, order count, average order value, and a region breakdown.
argument-hint: "[YYYY-MM] [table|csv]"
---

Month: `$0`
Format: `$1`

A value above is empty if it is blank or still a placeholder (a dollar sign and a digit).

- If the month is empty, use the month the user named, written as YYYY-MM. If they named none, use the most recent month in the data, counting only valid `order_date` values (`2026-13-04` is not one). Fill it in wherever the month is empty below.
- If the format is empty, use `table`. If it is anything other than `table` or `csv`, name those two options and stop.

1. Filter `data/orders_large.csv` to rows whose `order_date` is a valid date in month `$0`. Ignore rows with a blank or `NULL` amount.
2. Compute total revenue, order count, average order value (revenue / orders) and revenue by region. Use code, not mental arithmetic.
3. Write one file, using the matching layout below, with regions sorted by revenue, highest first:
   - `table`: `reports/monthly-report-$0.md`
   - `csv`: `reports/monthly-report-$0.csv`
4. Show the user the report and its path.
5. Below it, tell the user how many blank amounts were ignored and which counted rows have a negative amount or an `order_id` repeated anywhere in the file.

If no rows match, say which months the data covers and stop without saving. Do not edit the data file.

## Layout: table

```markdown
# Monthly Report - $0

| Month | Total revenue | Order count | Average order value |
|---|---:|---:|---:|
| $0 | 0,000.00 | 0 | 0,000.00 |

## Revenue by region

| Region | Revenue |
|---|---:|
| <region> | 0,000.00 |
```

## Layout: csv

No title and no thousands separators. One `revenue` row per region.

```csv
month,metric,region,value
$0,total_revenue,,0000.00
$0,order_count,,0
$0,average_order_value,,0000.00
$0,revenue,<region>,0000.00
```
