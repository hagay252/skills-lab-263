---
name: data-quality-audit
description: Use when the user says "check the data", "is this file clean", or asks about "data quality". Audits a CSV for data-quality problems (blank, negative, duplicate, unparseable values) and reports PASS/WARN/FAIL.
allowed-tools:
  - Bash(python "${CLAUDE_SKILL_DIR}/scripts/audit_csv.py" *)
  - PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/audit_csv.py" *)
---

1. Count the problems in the most recent CSV in `data/`:
   `python "${CLAUDE_SKILL_DIR}/scripts/audit_csv.py" "${CLAUDE_PROJECT_DIR}"`
2. Read `${CLAUDE_SKILL_DIR}/references/thresholds.md` and apply its rules to the counts to get the verdict.
3. Write the report by running the same command with the verdict added: `--verdict PASS`, `--verdict WARN` or `--verdict FAIL`.
4. Tell the user the verdict, the rules that triggered it, the file audited and the report path.

If the script fails, report its error and stop. Do not edit the data file.
