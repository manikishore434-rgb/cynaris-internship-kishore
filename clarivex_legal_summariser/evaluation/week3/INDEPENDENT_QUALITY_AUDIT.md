# Independent Automated Source-Evidence Quality Audit — Week 3

> **Scope Notice:** These checks are **automated and deterministic** (source PDF vs raw LLM output). They are **not** human/lawyer quality ratings and do **not** measure semantic prose fluency.

## 1. Per-Contract Automated Verification Matrix
| Contract | Split | Source PDF | Citation Cov. | Valid `[Page X]` | Unsupported `%` | Unsupported `INR` | Strict FP / FN |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `contract_01` | `public_validation` | YES | 0.1667 | `8/9` | 0 | 0 | 1 / 0 |
| `contract_02` | `representative_validation` | YES | 0.6667 | `16/23` | 0 | 0 | 0 / 0 |
| `contract_03` | `development` | YES | 0.8333 | `38/38` | 0 | 0 | 1 / 0 |
| `contract_04` | `held_out` | YES | 0.6667 | `18/18` | 0 | 0 | 1 / 0 |

## 2. Flagged Unsupported Token Details
- **0 unsupported percentage or `INR` currency tokens detected** across all 4 contracts against extracted source PDF text.

## 3. Documented False-Positive, Error & Omission Examples
- **False Positive (`contract_01`, `Penalty Clauses`):** Common Paper Mutual NDA has **no** financial penalty, liquidated damages, or late-fee clauses, yet `llama3.2:3b` misclassified **Section 4** (*Disclosures Required by Law*) and **Section 6** (*Return or Destruction*) as Penalty Clauses.
- **Format / Instruction False Positives (`contract_03` Penalty & `contract_04` Renewal):** The model semantically recognized both categories were absent, but wrapped `Not Found in the Contract.` inside explanatory prose (caught by the strict exact-string check).
- **Citation & Truncation Errors (`contract_02`):** `Termination Clauses` emitted clause numbers inside `[Page 7.1]`–`[Page 7.4]` and non-existent `[Page 7.7]`; `num_predict=384` truncated 4 section tails before Page 6 risks.
- **Semantic Page Off-by-One & Missed Key Fact (`contract_04`, `held_out`):** `Penalty Clauses` cited `[Page 4]` instead of `[Page 3]`; Risk section missed exact substring `'mutually convenient court'`.
- **Factual Contradiction & Missed Key Fact (`contract_03`, `development`):** Risk #8 misattributed Vendor SLA to `Client 2.2`; Risk #10 contradicted the 45-day non-renewal notice; missed exact substring `'unilaterally'`.

## 4. Operational Completeness != Semantic Accuracy
Having `28/28` output files and `48/48` HTTP `200` calls proves **pipeline reliability only**. The real errors above prove human/lawyer review (`HUMAN_EVALUATION_TEMPLATE.csv`) and independent human-written reference summaries (`HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv`) remain essential before legal reliance.
