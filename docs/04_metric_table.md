# Metric Table

Success metrics derived strictly from the client brief and acceptance criteria. Any additional metric beyond those five criteria is marked **"proposed, confirm with client"**.

| Metric | Target | How Measured | Week |
| --- | --- | --- | --- |
| Lawyer accuracy rating | >= 4 / 5 average | Two Clarivex lawyers independently score summaries and clause extracts on the 5 sample contracts; compute arithmetic mean. | Week 5 (initial), Week 6 (re-check) |
| Clause types covered | 6 / 6 required types | Checklist audit confirming every output includes executive summary, key obligations per party, termination clauses, penalty clauses, renewal terms, and flagged risk clauses. | Week 4 (baseline), Week 5 (full) |
| Sample contracts tested | 5 / 5 contracts | End-to-end local test log verifying all 5 client-provided sample contracts (50-100 pages each) run cleanly without errors. | Week 5 |
| Offline compliance (cloud calls) | 0 cloud API calls | Code inspection (no external API clients/keys) and offline run test with network disabled. | Week 4, Week 5, Week 7-8 |
| CLI or simple UI usability | Working CLI or simple UI | Demo walkthrough showing a non-developer loading a contract PDF and viewing all 6 structured outputs locally. | Week 5 (working build), Week 7-8 (handoff) |
| First-pass review time reduction *(proposed, confirm with client)* | Below 3-4 hrs baseline (target to confirm) | Timed comparison of associate review with vs. without tool output on sample contracts. | Week 6-7 *(proposed, confirm with client)* |

## Assumptions
- Because the brief mentions associates spend 3-4 hours per contract without giving a numeric target reduction, review time is listed only as *proposed, confirm with client*.
- Rating rubric details (e.g., completeness vs. factual accuracy weights) are not yet supplied and must be confirmed with Clarivex before Week 5.
