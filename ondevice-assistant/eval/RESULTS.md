# Evaluation results

| Metric | before | after |
|---|---|---|
| Model | qwen2.5:1.5b | qwen2.5:1.5b |
| Retrieval | bm25 | hybrid |
| Chunk size (words) | 220 | 220 |
| Accuracy | 18/25 (72%) | 19/25 (76%) |
| Easy correct | 9/10 | 7/10 |
| Hard correct | 4/10 | 7/10 |
| Unanswerable refused | 5/5 | 5/5 |
| Made something up | 0/25 | 0/25 |
| Refused although answer exists | 1 | 0 |
| Right page retrieved | 16/20 | 16/20 |
| Average response time (s) | 1.65 | 1.39 |
| Peak RAM (MB) | 471 | 519 |
| Answers checked by a person | 0/25 | 0/25 |
| Laptop | Darwin arm64, 9 GB RAM | Darwin arm64, 9 GB RAM |
| Run date | 2026-12-29 09:04 | 2026-12-29 09:09 |

Note: a wrong (not refused) answer is counted as made up only when a person marks it `made_up` in `human_verdict`; rows left blank use the automatic first-pass score.
