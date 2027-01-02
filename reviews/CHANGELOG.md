# Proposal log

Every proposal the review makes, and what happened to it. Rejected ideas stay here so they are not
re-proposed until they pass by chance.

| Date | ID | Proposal | Stage | Decision | Notes |
|---|---|---|---|---|---|
| 2026-10-04 | – | None. Gate closed (0 of 60 trades, 0 of 12 weeks). | – | – | First review. |
| 2027-01-02 | – | No proposal this week. Gate closed (closest: All signals 159 of 60 trades, 11 of 12 weeks; Weekly Pick 57 of 60, 11 of 12). | – | – | 20-session results are all from a falling basket. |

## Open observations (not proposals)

- 2026-10-04 — `forward_log.js` de-duplicates across the whole log, so a name logged as a
  single-panel signal and promoted to TAKE within 5 sessions is never scored as a TAKE
  (PFE, 30 Sep). This slows the official 20-TAKE test. Fixing it changes the scorer, so it needs
  approval and a decision on whether to restart the log.
- 2027-01-02 — The PFE issue above has grown: 14 of 27 logged TAKEs will never be scored by `forward_log.js`.
- 2027-01-02 — `weekly_review.js` pace line uses TAKEs logged (de-duplicated within TAKE), not TAKEs the official scorer will count, so it reported "~3 sessions" when roughly 55–60 remain. Fixing it changes the script, so it needs approval.
- 2027-01-02 — No weekly review was filed between 2026-10-04 and 2027-01-02.
