---
name: dq-audit-v2
description: Use when the user asks to "audit the data", "check the orders file", "find the bad rows", or whether a CSV is clean, valid or safe to report on, even if they don't say "data quality". Audits an orders CSV for blank amounts, negative amounts, duplicate order_ids and unparseable dates, gives a PASS/WARN/FAIL verdict, and lists the offending rows by line number. Not for unusual but valid values such as outliers or revenue drops.
argument-hint: "[orders-csv]"
allowed-tools:
  - Bash(python "${CLAUDE_SKILL_DIR}/scripts/dq_audit.py" *)
  - PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/dq_audit.py" *)
---

Data file: `$ARGUMENTS`

If the data file is blank or isn't a path, use the file the user named, or else `data/orders_large.csv`.

1. Run `python "${CLAUDE_SKILL_DIR}/scripts/dq_audit.py" "<data file>"`.
2. State the overall verdict first, and which checks caused it.
3. Show the printed table and the lists of offending rows. The line numbers let the user find each row in the file.
4. If the output has a "Not covered by the verdict" section, say so next to the verdict. A PASS there doesn't vouch for those rows.

The script applies the thresholds, so report its verdict as printed. A check can find problems and still PASS: blank amounts only WARN above 2% of rows.

If the script fails, report its error and stop. Do not edit the data file. Fixing a row, such as choosing which duplicate to keep, is the user's decision.
