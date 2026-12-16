# Which text represents a record?

Sample: 2000 records (seed 7), 84 draft + 16 out-of-scope questions. Rule fixed in advance: lead >= 3 hits.

| Field | hits@3 (of 84) | median top-1 answered | median top-1 out-of-scope | gap |
|---|---|---|---|---|
| `embed_text` | 56 | 0.8556 | 0.5807 | 0.2749 |
| `embed_text_q` | 53 | 0.8704 | 0.603 | 0.2673 |
| `embed_text_qa` | 65 | 0.8239 | 0.5441 | 0.2798 |

**Decision: `embed_text_qa`** (`embed_text_qa` leads `embed_text` by 9 hits (>= 3)).

Per language/script (hits / questions):

- en/english: `embed_text` 16/16, `embed_text_q` 16/16, `embed_text_qa` 15/16
- hi/devanagari: `embed_text` 15/17, `embed_text_q` 15/17, `embed_text_qa` 16/17
- hi/romanised: `embed_text` 9/17, `embed_text_q` 9/17, `embed_text_qa` 11/17
- mr/devanagari: `embed_text` 10/17, `embed_text_q` 9/17, `embed_text_qa` 16/17
- mr/romanised: `embed_text` 6/17, `embed_text_q` 4/17, `embed_text_qa` 7/17
