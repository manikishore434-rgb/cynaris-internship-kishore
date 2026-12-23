# Evaluation and Source-Reference Verification Report

**Honesty Notice:** All real Ollama evaluation results below come from **actual executed `llama3.2:3b` runs** stored verbatim in `actual_ollama_outputs/`, including the newly completed live run on **Common Paper Mutual NDA v1.0 (`CC BY 4.0`)** (`18/18` HTTP `200` calls, `17/18` `done=stop`, Call `#18` truncated at `num_predict=640`, wall `1,123.42s` ≈ `18.7 min` CPU). Raw outputs are never rewritten; deterministic and manual verification notes are kept in separate `*_verified.md` reports. No professional lawyer review has been completed yet. *(Note: the unaltered upstream Common Paper files carry `Version 1.0` on `Mutual-NDA-coverpage.md` and `Version 1.1` in the footer of `Mutual-NDA.md`.)*

## 1. Automated, Deterministic & Manual Evaluation Breakdown

| Evaluation Type | Source | Outcome |
| --- | --- | --- |
| **Automated (`unittest`)** | `tests/test_pipeline.py` (`8` tests) | Covers invalid/empty/scanned/60p PDFs, cloud-URL blocking, HTTP/timeout/JSON/empty errors, `done_reason=length` truncation warning, `strip_contradictory_not_found()`, partial/total chunk failure, mock end-to-end MD/PDF export. |
| **Real Public Legal Run (`llama3.2:3b`)** | `input/common_paper_mutual_nda.pdf` (`CC BY 4.0`) | `3` pages, `9,069` chars, `0` empty pages, `is_likely_scanned=False`, `2` overlapping chunks (`chunk_chars=6600`, `overlap_chars=400`, `num_predict=640`), `18/18` HTTP `200`, `0` retries, `17/18` `done=stop`, Call `#18` truncated (`done=length`), `1,123.42s` wall time. |
| **Deterministic Post-Processing** | `run_representative_verified.py` vs 6-page MSA PDF | `12` citation corrections logged (`[Page 7.x]` → `Section 7.x [Page 4]`, non-existent `Section 7.7` flagged `[Page unverified]`, Renewal `6.3/7.3` `[Page 5]`→`[Page 4]`, Customer payment `[Page 2]`→`[Page 3]`); contradictory trailing `### Not Found` blocks stripped from Penalty & Renewal. |
| **Real Local LLM (Manual Audit)** | `actual_ollama_outputs/` (`llama3.2:3b`, `Q4_K_M`, CPU) | See Sections 2–4 below — exact strengths, errors, and truncation documented honestly. |
| **Professional Lawyer Review** | Clarivex 2-lawyer scoring (`>= 4.0/5.0`) | **Not yet executed** (planned Week 5; awaiting 5 client sample contracts). |

## 2. Real Local Ollama Quality Findings (`llama3.2:3b`)

| Run | Doc / Split | Runtime | Key Facts Recalled | Missing-Clause Honesty | Real Errors Observed |
| --- | --- | --- | --- | --- | --- |
| **3p, 2-chunk Public MNDA (`CC BY 4.0`)** | `common_paper_mutual_nda.pdf` (`18/18` HTTP `200`, `num_predict=640`, `0` retries) | Wall `1,123.42s` (~`18.7 min` CPU) | All 6 sections generated: purpose, `1 year(s)` default term, unpopulated cover fields, IP retention (Sec 7), irreparable harm (Sec 10), Receiving Party duties, termination on written notice (Sec 5), Renewal `Not specified` fields | **Missed** absent `Penalty Clauses` (misclassified Sec 4 & Sec 6 as penalties); left empty trailing `### Not Found` headings in Penalty & Renewal | Call `#18` truncated at `num_predict=640` (`[Page`); Sections 1–5 omitted inline `[Page X]` tags (`0` mismatches in complete Sec 6 tags); minor Exec Summary duplication (items 1–5 vs 6–13); subjective over-flagging of boilerplate (Sec 8 & 11) |
| **6p, 2-chunk MSA** | `representative_commercial_msa.pdf` (anonymized commercial MSA, `18/18` HTTP `200`, `num_predict=384`) | Active CPU `~1,127s` (~`18.8 min`, 17 non-sleep calls); wall `10,667.15s` incl. `2h39m` laptop sleep | All 6 sections populated: parties, `01 April 2026`, INR fees, SLA `99.5%`, 4 termination terms, 5 penalties/credits/interest, renewal (`24m`/`12m`/`60d`/`8%`/`90d`) | Contradictory `### Not Found` block appended after valid Penalty & Renewal items (stripped in verified report) | 4 section tails truncated by `num_predict=384` (missed Page 6 risks `9.1–9.5`); Termination cited `[Page 7.1]`–`[Page 7.4]` & non-existent `[Page 7.7]`; Renewal cited `[Page 5]` instead of `[Page 4]` |
| **4p, 1-chunk Dev** | `synthetic_dev_msa.pdf` | `398.98s` | `16 / 17` facts | Absent `Penalty Clauses` correctly detected | Risk #8 misattributed Vendor SLA to `Client 2.2`; Risk #10 contradicted 45-day non-renewal notice |
| **4p, 1-chunk Held-Out** | `synthetic_heldout_supply.pdf` | `335.35s` | `16 / 17` facts | Absent `Renewal Terms` correctly detected | `Penalty Clauses` cited `[Page 4]` instead of `[Page 3]` (off-by-one) |

## 3. Six-Category Verification Matrix (Common Paper Mutual NDA v1.0, Live Run)

**Verified PDF Section-to-Page Map (`common_paper_mutual_nda.pdf`, 3 pages):** Cover Page → Page 1; Sections 1–7 → Page 2; Sections 8–11 → Page 3.

1. **Executive Summary:** Accurately extracted purpose, `1 year(s)` term, unpopulated cover fields (`Today's date`, `Party 1/2: Not specified`), IP retention, and irreparable harm. Cross-chunk duplication appears between items 1–5 and 6–13; no inline `[Page X]` tags.
2. **Party-wise Obligations:** Accurately captured Receiving Party duties (solely for Purpose, reasonable care, compelled disclosure cooperation, survival). Missing inline `[Page X]` tags (Sections 2–5 are on Page 2).
3. **Termination Clauses:** Accurately extracted termination `"for any or no reason upon written notice"` and survival from Section 5 (`Page 2`). Amendment clause (Section 11 General, Page 3) was grouped under Termination.
4. **Penalty Clauses (LLM Error Caught):** Source contains **no financial penalty, liquidated damages, late fee, or service-credit clauses** (true result: `Not Found in the Contract.`). Model misclassified Section 4 (*Disclosures Required by Law*, Page 2) and Section 6 (*Return or Destruction*, Page 2) as penalties and left an empty `### Not Found` heading.
5. **Renewal Terms:** Accurately captured `1 year(s)` initial term and marked automatic renewal, non-renewal notice, and price escalation as `Not specified`. Empty trailing `### Not Found` heading removed only in `common_paper_mnda_verified.md`.
6. **Flagged Risk Clauses:** Disclaimer and `[AI-Generated Finding - Requires Professional Legal Review]` present; all complete `[Page X]` citations verified against the PDF map (**`0` mismatches**). Call `#18` truncated at `num_predict=640` (`done_reason=length`) at final characters `[Page`. Standard boilerplate (Sections 8 & 11) was subjectively over-flagged — human lawyer review required.

## 4. Six-Category Verification Matrix (6-Page Representative MSA)

1. **Executive Summary:** Parties, Effective Date, fees, and scope accurately extracted; truncated at `Initial Term: 24 months (` due to `num_predict=384`.
2. **Party-wise Obligations:** Customer vs Provider cleanly separated (`10d`, `30d`, `7d`, `45d`, `99.5%`, `5th Business Day`); truncated mid-bullet.
3. **Termination Clauses:** Cause (`30d`), Insolvency (immediate), Convenience (`90d` + `25%`), Post-termination (`15d` CSV/deletion) captured; `[Page 7.x]` normalized to `Section 7.x [Page 4]` in verified report; truncated at end.
4. **Penalty Clauses:** All 5 provisions (`0.5%`/`INR 1,500`, `5%` credits, `1.5%/mo`, `25%` exit fee, `wilful misconduct/confidentiality`) captured accurately; contradictory trailing `Not Found` list removed in verified report.
5. **Renewal Terms:** All core terms (`24m`, `12m`, `60d`, `8%`, `90d`) captured; 4 `[Page 5]`→`[Page 4]` fixes applied; contradictory trailing `Not Found` list removed in verified report.
6. **Flagged Risk Clauses:** Disclaimer and `[AI-Generated Finding - Requires Professional Legal Review]` present; raw run truncated before Page 6 (`9.1–9.5`), so `9.1–9.5` are appended in `representative_commercial_msa_verified.md` strictly labelled **Manual Source-Reference Review (NOT LLM-generated)**.
