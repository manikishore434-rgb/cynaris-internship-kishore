# Clarivex Legal Services — Week 4 Final Report

**Milestone:** Week 4 — Extraction of All 6 Clause Types\
**Acceptance Criterion:** `"Extraction of all 6 clause types"`\
**Repository Branch:** `feat/cynaris-clarivex-w3-ollama-kishore` (HEAD `6c982d6`; **no commit/push performed**)\
**Runtime:** Python `3.11.9` · Offline Ollama `0.40.25` (`llama3.2:3b`, `http://127.0.0.1:11434`, `0` cloud APIs)

---

## 1. Implementation Summary
Extended the existing Week 3 Clarivex project with **isolated Week 4 modules** (zero edits to Week 1, Week 2, or Week 3 files) extracting all six required clause types:
1. `obligations_provider`
2. `obligations_client`
3. `termination`
4. `penalty`
5. `renewal`
6. `risk_flag` (includes factual `why_flagged` rationale + lawyer-review notice)

Both a transparent **Python rule/keyword hybrid baseline** (`modules/week4_extraction.py`) and **live local Ollama (`llama3.2:3b`) JSON extraction** (reusing Week 3's localhost-only `OllamaClient`) were run across all five synthetic `p52_contract_*.md` files using a **document-level split** (`p52_contract_1..4.md` development, `p52_contract_5.md` held-out).

## 2. Dataset Inspection & Exclusions
- **Supplied files (`data/week4_raw/`):** `p52_contract_1..5.md`, `p52_clause_answer_key.csv` (`30` rows, `5 × 6`, `0` nulls, `0` duplicates, `is_valid=True`), `p52_data_dictionary.md`.
- **All supplied data is synthetic** (seeded fictional generator). Markdown files carry no PDF pages, so `page_number` is kept `None` (never fabricated).
- **Excluded unrelated datasets:** `aiml_user_churn.csv`, `aiml_support_tickets.csv`, `aiml_tech_tests.json` (zero legal text).

## 3. Baseline vs Live Local Ollama Metrics (`evaluation/week4/extraction_metrics.csv`)

| Model | Split | Match Mode | TP | FP | FN | Precision | Recall | F1 | Contracts | Status |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `baseline_hybrid_rules` | `development` | `exact_normalized` | 24 | 0 | 0 | `1.0000` | `1.0000` | `1.0000` | 4 | `MEASURED` |
| `baseline_hybrid_rules` | `held_out` | `exact_normalized` | 6 | 0 | 0 | `1.0000` | `1.0000` | `1.0000` | 1 | `MEASURED` |
| `baseline_hybrid_rules` | `all_5` | `exact_normalized` | 30 | 0 | 0 | `1.0000` | `1.0000` | `1.0000` | 5 | `MEASURED` |
| `ollama_llama3.2:3b` | `development` | `exact_normalized` | 8 | 21 | 16 | `0.2759` | `0.3333` | `0.3019` | 4 | `MEASURED` |
| `ollama_llama3.2:3b` | `development` | `token_overlap_85` | 19 | 10 | 5 | `0.6552` | `0.7917` | `0.7170` | 4 | `MEASURED` |
| `ollama_llama3.2:3b` | `held_out` | `exact_normalized` | 2 | 7 | 4 | `0.2222` | `0.3333` | `0.2667` | 1 | `MEASURED` |
| `ollama_llama3.2:3b` | `held_out` | `token_overlap_85` | 5 | 4 | 1 | `0.5556` | `0.8333` | `0.6667` | 1 | `MEASURED` |
| `ollama_llama3.2:3b` | `all_5` | `exact_normalized` | 10 | 28 | 20 | `0.2632` | `0.3333` | `0.2941` | 5 | `MEASURED` |
| `ollama_llama3.2:3b` | `all_5` | `token_overlap_85` | 24 | 14 | 6 | `0.6316` | `0.8000` | `0.7059` | 5 | `MEASURED` |

### Key Error Findings (`evaluation/week4/error_analysis.md`)
- **`renewal` JSON failure (`5/5` contracts):** `llama3.2:3b` returned malformed JSON on all five `renewal` calls (caught safely as `status: "invalid_json"`, zero crashes).
- **Grounding guard live:** **`7` ungrounded/hallucinated passages rejected** (`1, 2, 1, 2, 1` per contract).
- **Exact-match vs overlap gap:** Model often prepended role labels (`"Provider Beta1 LLP..."`, `"Client Alpha1 Pvt Ltd..."`), split one sentence into two sub-clauses (creating FPs), or trimmed leading words in `penalty` — while achieving strong verbatim extraction and `why_flagged` rationale on `risk_flag`.
- **Why baseline scored `1.0000`:** All 5 synthetic contracts follow an identical seeded 12-section Markdown template; real 50–100 page Clarivex contracts will be far noisier.

## 4. Acceptance Checklist
- [x] Provider obligations extraction (`obligations_provider`)
- [x] Client obligations extraction (`obligations_client`)
- [x] Termination extraction (`termination`)
- [x] Penalty extraction (`penalty`)
- [x] Renewal extraction (`renewal` — implemented & verified in baseline; Ollama `invalid_json` logged honestly)
- [x] Risk flag extraction (`risk_flag` with `why_flagged` + review notice)
- [x] Dataset preparation & answer-key validation (`30/30` valid rows)
- [x] Hybrid Python baseline implemented
- [x] Held-out document-level evaluation completed (`p52_contract_5.md`)
- [x] Comparative metric table generated (CSV + JSON + Markdown)
- [x] Evidence log completed (`evaluation/week4/evidence_log.md`)
- [x] Dedicated Week 4 README completed (`README_WEEK4.md`)
- [x] Runnable Jupyter notebook created & executed (`notebooks/week4_clause_extraction.ipynb`)
- [x] Week 3 regression tests passed (`16/16`) & Week 4 tests passed (`8/8`)
- [x] Offline localhost-only execution verified (`0` cloud calls)

## 5. Known Limitations & Remaining External Blockers
- **Synthetic dataset (`n = 5`):** Identical 12-section template; does **not** establish production readiness on real 50–100 page legal PDFs.
- **Ollama `3B` JSON formatting:** `renewal` failed JSON parsing on `5/5` calls (mitigate in Week 5 with Ollama `format: "json"` structured mode, retry, or larger local model).
- **External blockers:** Five real Clarivex client contracts (`50–100` pages) and two-lawyer rubric ratings (`>= 4.0/5.0`, Week 5).
