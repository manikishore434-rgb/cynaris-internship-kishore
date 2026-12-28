# Week 4 Evaluation Report — Six-Category Clause Extraction

- **Held-out contract (selected prior to tuning):** `p52_contract_5.md`
- **Development contracts (4):** `p52_contract_1.md` – `p52_contract_4.md`
- **Ollama live status:** `MEASURED_WITH_JSON_ERRORS` (Live local llama3.2:3b (localhost HTTP 127.0.0.1:11434, 0 cloud calls; renewal returned invalid_json on 5/5 contracts))
- **Note:** All five documents are **synthetic**; statistical generalisation is limited.

## 1. Overall & Held-Out Comparison Table
| Model | Split | Match Mode | TP | FP | FN | Precision | Recall | F1 | Contracts | Status |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `baseline_hybrid_rules` | `development` | `exact_normalized` | 24 | 0 | 0 | 1.0 | 1.0 | 1.0 | 4 | `MEASURED` |
| `baseline_hybrid_rules` | `development` | `token_overlap_85` | 24 | 0 | 0 | 1.0 | 1.0 | 1.0 | 4 | `MEASURED` |
| `baseline_hybrid_rules` | `held_out` | `exact_normalized` | 6 | 0 | 0 | 1.0 | 1.0 | 1.0 | 1 | `MEASURED` |
| `baseline_hybrid_rules` | `held_out` | `token_overlap_85` | 6 | 0 | 0 | 1.0 | 1.0 | 1.0 | 1 | `MEASURED` |
| `baseline_hybrid_rules` | `all_5` | `exact_normalized` | 30 | 0 | 0 | 1.0 | 1.0 | 1.0 | 5 | `MEASURED` |
| `baseline_hybrid_rules` | `all_5` | `token_overlap_85` | 30 | 0 | 0 | 1.0 | 1.0 | 1.0 | 5 | `MEASURED` |
| `ollama_llama3.2:3b` | `development` | `exact_normalized` | 8 | 21 | 16 | 0.2759 | 0.3333 | 0.3019 | 4 | `MEASURED` |
| `ollama_llama3.2:3b` | `development` | `token_overlap_85` | 19 | 10 | 5 | 0.6552 | 0.7917 | 0.717 | 4 | `MEASURED` |
| `ollama_llama3.2:3b` | `held_out` | `exact_normalized` | 2 | 7 | 4 | 0.2222 | 0.3333 | 0.2667 | 1 | `MEASURED` |
| `ollama_llama3.2:3b` | `held_out` | `token_overlap_85` | 5 | 4 | 1 | 0.5556 | 0.8333 | 0.6667 | 1 | `MEASURED` |
| `ollama_llama3.2:3b` | `all_5` | `exact_normalized` | 10 | 28 | 20 | 0.2632 | 0.3333 | 0.2941 | 5 | `MEASURED` |
| `ollama_llama3.2:3b` | `all_5` | `token_overlap_85` | 24 | 14 | 6 | 0.6316 | 0.8 | 0.7059 | 5 | `MEASURED` |

## 2. Per-Category Held-Out Results (`exact_normalized`)
| Model | Category | TP | FP | FN | Precision | Recall | F1 | Status |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `baseline_hybrid_rules` | `obligations_provider` | 1 | 0 | 0 | 1.0 | 1.0 | 1.0 | `MEASURED` |
| `baseline_hybrid_rules` | `obligations_client` | 1 | 0 | 0 | 1.0 | 1.0 | 1.0 | `MEASURED` |
| `baseline_hybrid_rules` | `termination` | 1 | 0 | 0 | 1.0 | 1.0 | 1.0 | `MEASURED` |
| `baseline_hybrid_rules` | `penalty` | 1 | 0 | 0 | 1.0 | 1.0 | 1.0 | `MEASURED` |
| `baseline_hybrid_rules` | `renewal` | 1 | 0 | 0 | 1.0 | 1.0 | 1.0 | `MEASURED` |
| `baseline_hybrid_rules` | `risk_flag` | 1 | 0 | 0 | 1.0 | 1.0 | 1.0 | `MEASURED` |
| `ollama_llama3.2:3b` | `obligations_provider` | 0 | 1 | 1 | 0.0 | 0.0 | 0.0 | `MEASURED` |
| `ollama_llama3.2:3b` | `obligations_client` | 0 | 2 | 1 | 0.0 | 0.0 | 0.0 | `MEASURED` |
| `ollama_llama3.2:3b` | `termination` | 1 | 3 | 0 | 0.25 | 1.0 | 0.4 | `MEASURED` |
| `ollama_llama3.2:3b` | `penalty` | 0 | 1 | 1 | 0.0 | 0.0 | 0.0 | `MEASURED` |
| `ollama_llama3.2:3b` | `renewal` | 0 | 0 | 1 | 0.0 | 0.0 | 0.0 | `MEASURED` |
| `ollama_llama3.2:3b` | `risk_flag` | 1 | 0 | 0 | 1.0 | 1.0 | 1.0 | `MEASURED` |
