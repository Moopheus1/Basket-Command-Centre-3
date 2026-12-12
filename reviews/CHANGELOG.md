# Proposal log

Every proposal the review makes, and what happened to it. Rejected ideas stay here so they are not
re-proposed until they pass by chance.

| Date | ID | Proposal | Stage | Decision | Notes |
|---|---|---|---|---|---|
| 2026-10-04 | – | None. Gate closed (0 of 60 trades, 0 of 12 weeks). | – | – | First review. |
| 2026-12-12 | – | None. Gate closed (best group: 8 of 12 weeks; All signals 121 of 60 trades). | – | – | No proposal this week. |

## Open observations (not proposals)

- 2026-10-04 — `forward_log.js` de-duplicates across the whole log, so a name logged as a
  single-panel signal and promoted to TAKE within 5 sessions is never scored as a TAKE
  (PFE, 30 Sep). This slows the official 20-TAKE test. Fixing it changes the scorer, so it needs
  approval and a decision on whether to restart the log.
- 2026-12-12 — The PFE-type skip now affects 11 of 20 TAKEs. Separately, `weekly_review.js` estimates the official
  test's pace from all logged TAKEs, including the ones the scorer skips, so its "~20 sessions" is too
  optimistic (about 4 months on scorable TAKEs). Fixing either needs approval.
