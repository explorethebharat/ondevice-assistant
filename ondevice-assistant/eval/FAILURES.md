# Three worst failures and what I would fix next

All three are confident, wrong answers: the worst kind, because a user would believe them.

| # | Question | Correct | Assistant said | Where it broke |
|---|---|---|---|---|
| 1 | Total credits in Semester III (Q11) | 27.5 | 15 (both runs) | Page 25 was never retrieved |
| 2 | Semester of Machine Learning (Q10) | IV | "third" before, "second" after | Pages 18 and 26 were never retrieved |
| 3 | Length of the winter-break workshop (Q17) | One week | "10 weeks" (after) | Page 20 was retrieved; the model misread or invented the number |

## Fixes, in order
1. **Read tables properly (failures 1 and 2).** Likely cause: plain text extraction and word-count chunks
   separate table rows from their headings. Keep the semester heading with every row of its table.
2. **Check numbers before showing them (failure 3).** If a number or grade in the answer is not in the
   retrieved passages, or the wrong length of time is given, show "not sure" with the passage.
3. **Do not fill the 4 passage slots with the same page twice.** Several runs retrieved one page twice or more.

## What the one change did
Hybrid search raised accuracy by one question (18/25 to 19/25) and removed the only false refusal, but
made-up answers doubled (3 to 6). I would **not** switch it on for users: a wrong answer is worse than
"not in the document". With only 25 questions, a one-question gain is too small to mean much.
