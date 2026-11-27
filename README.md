# oci-dr-plan-check

**Category: custom portfolio tool.** This is NOT an out-of-the-box OCI service
wiring; it is a standalone Python CLI I wrote. Its problem: disaster-recovery
plans rot quietly. A standby gets disabled in a cost pass, backups pile up in
the primary region only, restore tests get skipped - and the gap is
discovered during an actual region outage. This tool audits a DR
configuration export and fails the pipeline when readiness gaps exist.

## What it does

- Loads a synthetic DR export: primary/standby regions plus per-system
  standby and backup state.
- Applies five rules:

| Rule | Severity | Fires when |
| --- | --- | --- |
| DRC001 | CRITICAL | a tier1 system has no standby in the DR region |
| DRC002 | HIGH (MEDIUM for tier3) | a system has no backups at all |
| DRC003 | HIGH | no backup copy exists in the standby region |
| DRC004 | MEDIUM | the freshest backup exceeds the tier RPO (tier1: 1d, tier2: 7d, tier3: 30d) |
| DRC005 | MEDIUM | a tier1 system has no restore-tested backup |

- Prints findings sorted CRITICAL first, then a RESULT line.
- Exit codes: `0` clean, `2` findings present, `3` usage/input error.

## What actually ran vs template-only

- Everything in `dr_check/` is custom Python (stdlib only, no OCI SDK
  calls) and ran locally and in GitHub Actions CI (see Actions tab).
- The `examples/` JSON files are SYNTHETIC exports in the shape of
  cross-region backup/standby listings. No live OCI tenancy was queried;
  nothing here talks to OCI. A live version would pull Data Guard /
  cross-region backup-copy state per system.

## Run it

```
python -m dr_check run-all examples/dr_messy.json   # 6 findings, exit 2
python -m dr_check run-all examples/dr_clean.json   # clean, exit 0
```

## Test it

```
python -m unittest discover -s tests -v
```

23 tests cover loading/validation, all five rules, RPO boundaries, tier3
severity, sort order, and CLI exit codes. CI runs the tests on Python
3.10/3.11/3.12 plus both demo commands (messy must exit 2, clean must exit 0).
