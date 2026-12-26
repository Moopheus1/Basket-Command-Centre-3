# Proposal log

Every proposal the review makes, and what happened to it. Rejected ideas stay here so they are not
re-proposed until they pass by chance.

| Date | ID | Proposal | Stage | Decision | Notes |
|---|---|---|---|---|---|
| 2026-10-04 | – | None. Gate closed (0 of 60 trades, 0 of 12 weeks). | – | – | First review. |
| 2026-12-26 | – | No proposal this week. Gate closed (best: All signals 145 of 60 trades, 10 of 12 weeks). | – | – | No review files between 2026-10-04 and this one. |

## Open observations (not proposals)

- 2026-10-04 — `forward_log.js` de-duplicates across the whole log, so a name logged as a
  single-panel signal and promoted to TAKE within 5 sessions is never scored as a TAKE
  (PFE, 30 Sep). This slows the official 20-TAKE test. Fixing it changes the scorer, so it needs
  approval and a decision on whether to restart the log.
- 2026-12-26 — `weekly_review.js` pace estimate counts all logged TAKEs, including those the
  official scorer skips. With 25 logged (more than 20), it prints "~8 sessions" when the real figure
  is roughly 60. Display-only bug in the review script; fixing it needs approval.
