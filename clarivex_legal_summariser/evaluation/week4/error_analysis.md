# Week 4 Error Analysis

Total logged mismatch events across evaluated runs: **`48`**.

> **Key Ollama Failure Summary:** **5/5 Ollama `renewal` calls returned `invalid_json`** (caught safely without crashing, accounting for 5/6 missed clauses under `token_overlap_85`). In addition, **`7` ungrounded passages** were rejected by the source-grounding guard across the five contracts (`1, 2, 1, 2, 1`).

| Model | Split | Contract | Category | Type | Detail |
| --- | --- | --- | --- | --- | --- |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_1.md` | `obligations_provider` | `FN` | Missed expected clause: Beta1 LLP shall deliver the software services scope in Schedule A, assign qualified staff and report progress monthly. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_1.md` | `obligations_provider` | `FP` | Unmatched prediction: Provider Beta1 LLP shall deliver the software services scope in Schedule A, assign qualified staff and report progress m |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_2.md` | `obligations_provider` | `FN` | Missed expected clause: Beta2 LLP shall deliver the office lease scope in Schedule A, assign qualified staff and report progress monthly. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_2.md` | `obligations_provider` | `FP` | Unmatched prediction: Provider Beta2 LLP shall deliver the office lease scope in Schedule A, assign qualified staff and report progress monthl |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_3.md` | `obligations_provider` | `FN` | Missed expected clause: Beta3 LLP shall deliver the distribution scope in Schedule A, assign qualified staff and report progress monthly. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_3.md` | `obligations_provider` | `FP` | Unmatched prediction: Provider Beta3 LLP shall deliver the distribution scope in Schedule A, assign qualified staff and report progress monthl |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_4.md` | `obligations_provider` | `FN` | Missed expected clause: Beta4 LLP shall deliver the consulting scope in Schedule A, assign qualified staff and report progress monthly. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_4.md` | `obligations_provider` | `FP` | Unmatched prediction: Provider Beta4 LLP shall deliver the consulting scope in Schedule A, assign qualified staff and report progress monthly. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_5.md` | `obligations_provider` | `FN` | Missed expected clause: Beta5 LLP shall deliver the equipment supply scope in Schedule A, assign qualified staff and report progress monthly. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_5.md` | `obligations_provider` | `FP` | Unmatched prediction: Provider Beta5 LLP shall deliver the equipment supply scope in Schedule A, assign qualified staff and report progress mo |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_1.md` | `obligations_client` | `FN` | Missed expected clause: Alpha1 Pvt Ltd shall give timely access and pay undisputed invoices within 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_1.md` | `obligations_client` | `FP` | Unmatched prediction: Client Alpha1 Pvt Ltd shall give timely access and pay undisputed invoices within 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_1.md` | `obligations_client` | `FP` | Unmatched prediction: Client Alpha1 Pvt Ltd shall pay undisputed invoices within 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_2.md` | `obligations_client` | `FN` | Missed expected clause: Alpha2 Pvt Ltd shall give timely access and pay undisputed invoices within 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_2.md` | `obligations_client` | `FP` | Unmatched prediction: Client Alpha2 Pvt Ltd shall give timely access and pay undisputed invoices within 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_2.md` | `obligations_client` | `FP` | Unmatched prediction: Client Alpha2 Pvt Ltd shall pay undisputed invoices within 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_3.md` | `obligations_client` | `FN` | Missed expected clause: Alpha3 Pvt Ltd shall give timely access and pay undisputed invoices within 45 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_3.md` | `obligations_client` | `FP` | Unmatched prediction: Client Alpha3 Pvt Ltd shall give timely access and pay undisputed invoices within 45 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_3.md` | `obligations_client` | `FP` | Unmatched prediction: Client Alpha3 Pvt Ltd shall pay undisputed invoices within 45 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_4.md` | `obligations_client` | `FN` | Missed expected clause: Alpha4 Pvt Ltd shall give timely access and pay undisputed invoices within 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_4.md` | `obligations_client` | `FP` | Unmatched prediction: Client Alpha4 Pvt Ltd shall give timely access and pay undisputed invoices within 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_4.md` | `obligations_client` | `FP` | Unmatched prediction: Client Alpha4 Pvt Ltd shall pay undisputed invoices within 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_5.md` | `obligations_client` | `FN` | Missed expected clause: Alpha5 Pvt Ltd shall give timely access and pay undisputed invoices within 45 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_5.md` | `obligations_client` | `FP` | Unmatched prediction: Client Alpha5 Pvt Ltd shall give timely access and pay undisputed invoices within 45 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_5.md` | `obligations_client` | `FP` | Unmatched prediction: Client Alpha5 Pvt Ltd shall pay undisputed invoices within 45 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_1.md` | `termination` | `FP` | Unmatched prediction: or immediately for material breach not cured in 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_2.md` | `termination` | `FP` | Unmatched prediction: or immediately for material breach not cured in 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_3.md` | `termination` | `FP` | Unmatched prediction: or immediately for material breach not cured in 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_3.md` | `termination` | `FP` | Unmatched prediction: material breach not cured in 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_4.md` | `termination` | `FP` | Unmatched prediction: or immediately for material breach not cured in 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_5.md` | `termination` | `FP` | Unmatched prediction: or immediately for material breach not cured in 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_5.md` | `termination` | `FP` | Unmatched prediction: 60 days written notice, or immediately for material breach not cured in 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_5.md` | `termination` | `FP` | Unmatched prediction: material breach not cured in 15 days. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_1.md` | `penalty` | `FN` | Missed expected clause: Delay attracts liquidated damages of 0.5% of the monthly fee per week, capped at 10% of annual value. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_1.md` | `penalty` | `FP` | Unmatched prediction: 0.5% of the monthly fee per week, capped at 10% of annual value. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_2.md` | `penalty` | `FN` | Missed expected clause: Delay attracts liquidated damages of 1% of the monthly fee per week, capped at 10% of annual value. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_2.md` | `penalty` | `FP` | Unmatched prediction: liquidated damages of 1% of the monthly fee per week, capped at 10% of annual value. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_3.md` | `penalty` | `FN` | Missed expected clause: Delay attracts liquidated damages of 1% of the monthly fee per week, capped at 10% of annual value. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_3.md` | `penalty` | `FP` | Unmatched prediction: liquidated damages of 1% of the monthly fee per week, capped at 10% of annual value. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_4.md` | `penalty` | `FN` | Missed expected clause: Delay attracts liquidated damages of 0.5% of the monthly fee per week, capped at 10% of annual value. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_4.md` | `penalty` | `FP` | Unmatched prediction: Penalty Delay attracts liquidated damages of 0.5% of the monthly fee per week, capped at 10% of annual value. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_5.md` | `penalty` | `FN` | Missed expected clause: Delay attracts liquidated damages of 2% of the monthly fee per week, capped at 10% of annual value. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_5.md` | `penalty` | `FP` | Unmatched prediction: Penalty Delay attracts liquidated damages of 2% of the monthly fee per week, capped at 10% of annual value. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_1.md` | `renewal` | `FN` | Missed expected clause: The term is 12 months and renews automatically for 12 months unless either party objects 30 days before expiry. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_2.md` | `renewal` | `FN` | Missed expected clause: The term is 36 months and renews automatically for 12 months unless either party objects 90 days before expiry. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_3.md` | `renewal` | `FN` | Missed expected clause: The term is 36 months and renews automatically for 12 months unless either party objects 60 days before expiry. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_4.md` | `renewal` | `FN` | Missed expected clause: The term is 12 months and renews automatically for 12 months unless either party objects 90 days before expiry. |
| `ollama_llama3.2:3b` | `all_5` | `p52_contract_5.md` | `renewal` | `FN` | Missed expected clause: The term is 36 months and renews automatically for 12 months unless either party objects 60 days before expiry. |
