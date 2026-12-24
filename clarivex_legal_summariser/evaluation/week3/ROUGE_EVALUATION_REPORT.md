# ROUGE Evaluation Report — Clarivex Week 3

**Status:** **`NOT EVALUATED` (PENDING HUMAN INPUT)**

ROUGE-1, ROUGE-2, and ROUGE-L were **not** calculated because independent human-written reference summaries are not yet complete.

- **Reference file checked:** `HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv`
- **Split filter:** `all_manifest_splits`
- **Incomplete / invalid rows detected:** `24`
- **Why no scores were generated:** Key-fact labels in `evaluation/ground_truth.json` are not prose reference summaries, and using LLM outputs as references would violate independent evaluation rules.

## How to Run After Human Annotation
1. Complete `evaluation/week3/HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv` following `REFERENCE_ANNOTATION_GUIDELINES.md`.
2. Run:
```powershell
python evaluation/evaluate_rouge.py --references evaluation/week3/HUMAN_REFERENCE_SUMMARIES_TEMPLATE.csv --split held_out
```
