# DATA.md

## Source
- Kisan Call Centre (KCC) transcripts, Ministry of Agriculture & Farmers Welfare, Government of India, published on data.gov.in (also listed on AIKosh, which states "Open Government License, India"). Licence: Government Open Data License – India (GODL-India): reuse allowed **with attribution**.
- Dev copy: Hugging Face mirror `Omegaindebt/Kisan_Call_Centre_Transcripts` (1,000,000 rows, 122 MB parquet, years 2009–2024, schema identical to the data.gov.in files). The mirror states no licence of its own; we credit the original source. **Not verified against data.gov.in / kcc-chakshu (both unreachable from the build sandbox, 15 Dec). Re-verify before submission.**
- Not used: the gated `sthanika-ai/Indic-KCC-Agri-Advisory-Benchmark` (owner must request access; its LLM judge is never used).

## Cleaning (`scripts/clean_data.py`, rule-based, no model)
Input 1,000,000 → corpus 8,000 (+300 held out for evaluation). Drops: before 2012; template/generic questions ("Farmer asked query on …", "agri info"); weather queries and bulletins; <3 or >40 question words; <4 or >120 answer words; text lost to encoding ("???"); non-Devanagari/Latin answers (Tamil etc., out of scope); any record containing a phone number, long digit run, email or link (often with names); duplicate pairs; duplicate questions per language. HTML entities decoded. Balanced: 3,000 English, 2,500 Hindi, 2,500 Marathi answers; no crop above 12% per bucket.

## Facts found in the data (15 Dec)
- Questions are ~99.9% Latin script (English or typed Hinglish/Marathi in Latin letters), median 33 characters; **Devanagari questions do not exist in the corpus**. A Marathi/Hindi query in Devanagari therefore matches English-typed questions: this is the real cross-script test of Param 2.
- Answers: ~68% Latin, ~21% Devanagari, ~7% other scripts (dropped).
- `QueryType`/`Crop` labels are noisy (e.g. a weather answer labelled "Post Harvest Preservation"). We do not use them as ground truth.

## Language label (heuristic)
Language = language **of the answer**: Latin → English; Devanagari → Marathi if state is Maharashtra or Goa, otherwise Hindi. Wrong for some rows (e.g. Hindi answers in Maharashtra). Not a model.

## Personal data
District and state kept; block, farmer identifiers dropped. Records with numbers/emails/links dropped entirely. Names inside free text may remain in rare cases; spot-check of 8,000 rows found none obvious after the filter, not guaranteed. The KCC helpline number 1800-180-1551 is kept deliberately.

## Safety
Answers are old (2012–2023) and may be unsafe or wrong today (pesticide doses, banned chemicals). The UI shows the date and a "confirm with KVK / call 1800-180-1551" warning.
