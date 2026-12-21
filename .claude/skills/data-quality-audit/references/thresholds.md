# Data-quality thresholds

Check the rules in order. The first match is the overall result.

1. **FAIL** if either is true:
   - Any amount is negative.
   - Any `order_id` appears more than once.
2. **WARN** if either is true:
   - Blank amounts exceed 2% of rows. Exactly 2% does not trigger this. Count `NULL` as blank, and exclude the header from the row count.
   - Any `order_date` can't be parsed.
3. **PASS** otherwise.
