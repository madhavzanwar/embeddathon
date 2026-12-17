# Evaluation judged by an AI assistant (not by people)

Source: `reports/ai_review.csv`: every shown result judged 0 / 1 / 2 by Claude, the AI coding assistant used to build this project, on 17 Dec 2026, at the owner's request, because no person had time to mark the sheet. **These are not human judgements.** Claude is not part of the product and made no Param 2 calls for this. Rule used: 2 = the past answer addresses the asked problem on the asked crop (or one of two problems asked); 1 = related (same pest on a close crop, same crop with a related problem, or vague); 0 = different crop or problem, or no advice. A question counts as found when a shown result is judged **right**. 84 questions fully judged. Small sample: indicative only.

| Language | Written in | N | Words hit@1 | Words hit@3 | Meaning hit@1 | Meaning hit@3 |
|---|---|---|---|---|---|---|
| en | english | 16 | 75% | 81% | 94% | 100% |
| hi | devanagari | 17 | 65% | 71% | 71% | 94% |
| hi | romanised | 17 | 24% | 29% | 24% | 41% |
| mr | devanagari | 17 | 65% | 82% | 53% | 76% |
| mr | romanised | 17 | 12% | 12% | 6% | 12% |

## "Not sure" cut-offs from these judgements

- sure: top-1 cosine >= 0.9140 (11% of questions; wrong among them: 9%; cap 10%)
- weak: top-1 cosine >= 0.5535 (88% of questions; wrong among them: 50%; cap 50%)
- below: "not sure" + KCC helpline. Rows: 84 judged test questions + 16 off-topic.
- Suggestion only; **config.json was not changed**: the app keeps its interim cut-offs (sure 0.9387, weak 0.7089). A weak cut-off of 0.55 would let far more off-topic questions through (EVALUATION.md section 6), and an AI judge is not a reason to change what farmers see.
