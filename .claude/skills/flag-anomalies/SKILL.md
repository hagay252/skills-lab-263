---
name: flag-anomalies
description: Use when the user asks for "any anomalies", "flag outliers", or "anything unusual in the orders". Flags anomalous orders and anomalous weeks in orders_large.csv - outlier order amounts and sharp week-over-week revenue drops.
---

Use code for every calculation, not mental arithmetic.

1. Read `data/orders_large.csv`. Ignore rows with a blank or `NULL` amount. Keep negative amounts.
2. Compute each customer's average order value. Flag every order above 2x or below 0.5x that average.
3. Total revenue per ISO week (Monday to Sunday), leaving out rows with an invalid `order_date`. Flag every week whose total fell more than 30% from the week before it. A week with no orders counts as 0.
4. Show the two tables below. Group flagged orders by customer to keep the table short, but list every one. If nothing is flagged, say so in place of the table.
5. Below them, give the number of orders and weeks flagged. Name any flagged week that is not over yet or contains an ignored blank amount, since its drop may not be real.

Do not edit the data file.

```markdown
## Flagged orders

| Customer | High threshold (2x) | Orders above it | Low threshold (0.5x) | Orders below it |
|---|---:|---|---:|---|
| <customer> | 0,000.00 | <order_id> (<amount>), ... | 0,000.00 | <order_id> (<amount>), ... |

## Flagged weeks

| ISO week | Revenue | Threshold (70% of previous week) | Change |
|---|---:|---:|---:|
| 0000-W00 | 0,000.00 | 0,000.00 | -00.0% |
```
