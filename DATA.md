# DATA.md

## Source
- Kisan Call Centre (KCC) transcripts, Ministry of Agriculture & Farmers Welfare, Government of India, published on data.gov.in (also listed on AIKosh, which states "Open Government License, India"). Licence: Government Open Data License – India (GODL-India): reuse allowed **with attribution**.
- Dev copy: Hugging Face mirror `Omegaindebt/Kisan_Call_Centre_Transcripts` (1,000,000 rows, 122 MB parquet, years 2009–2024, schema identical to the data.gov.in files). The mirror states no licence of its own; we credit the original source. **Not verified against data.gov.in / kcc-chakshu (both unreachable from the build sandbox, 15 Dec). Re-verify before submission.**
- Not used: the gated `sthanika-ai/Indic-KCC-Agri-Advisory-Benchmark` (owner must request access; its LLM judge is never used).

## Cleaning (`scripts/clean_data.py`, rule-based, no model; final run 15 Dec)
Input 1,000,000 → **corpus 7,963** (en 2,974 / hi 2,489 / mr 2,500) + **300 held out** for evaluation (`data/heldout.jsonl`, never in the corpus).
Dropped: before 2012 (43,455); template/generic, weather, price/mandi/MSP, too short/long, encoding-damaged ("???") rows (476,285); other scripts or **romanised Hindi** answers (69,834); any record with a phone number, long digit run, PM-Kisan-style registration ID, email or link (49,777); duplicate pairs (110,650), duplicate questions (107,717), duplicate embed texts (37). HTML entities decoded. Call-centre boilerplate ("Farmer asked about …") is stripped from the text that gets embedded; the original question is still shown to users. No crop above 12% of a language bucket.
Each record has `embed_text` ("crop: question") and `embed_text_q` (question only). Crop labels are sometimes wrong (e.g. "Wheat: variety of chick pea"), so Phase 2 must compare both on a small sample before embedding everything.

## Facts found in the data (15 Dec)
- Questions are ~99.9% Latin script (English or typed Hinglish/Marathi in Latin letters), median 33 characters; **Devanagari questions do not exist in the corpus**. A Marathi/Hindi query in Devanagari therefore matches English-typed questions: this is the real cross-script test of Param 2.
- Answers: ~68% Latin, ~21% Devanagari, ~7% other scripts (dropped).
- `QueryType`/`Crop` labels are noisy (e.g. a weather answer labelled "Post Harvest Preservation"). We do not use them as ground truth.

## Language label (heuristic)
Language = language **of the answer**, from script plus fixed word lists (not a model): Latin script → English unless it contains romanised-Hindi words (then dropped); Devanagari → Marathi or Hindi by counting Marathi vs Hindi marker words (आहे/करा… vs है/करें…), ties by state. Spot-checked 30 rows per language by eye; still imperfect.

## Personal data
District and state kept; block, farmer identifiers dropped. Records with numbers/emails/links dropped entirely. Names inside free text may remain in rare cases; a scan for digit runs, IDs and "Shri/Mr" patterns after the filter found none, not guaranteed. The KCC helpline number 1800-180-1551 is kept deliberately.

## Safety
Answers are old (2012–2023) and may be unsafe or wrong today (pesticide doses, banned chemicals). The UI shows the date and a "confirm with KVK / call 1800-180-1551" warning.

## Alternative sources (15 Dec re-check, Hugging Face + web search)
| Source | What it is | Verdict |
|---|---|---|
| `AnmolNimmala0/kcc-farmer-query-transcripts` | **17,510,104 KCC rows** (its own cleaning summary), 1,000 parquet parts, 675 MB, same columns + KCCCallID. No README or licence on the mirror; underlying data GODL-India. | **Best candidate.** Our cleaner on a 21-part sample (209,719 rows, years 2017–2021): 5,181 usable Marathi, 4,833 Hindi, 12,957 English. That sample alone has more Marathi than our whole 1M mirror (3,855). Full-archive yield is unknown: the sample is not uniform and cross-part duplicates are not removed. |
| `DigiGreen/farmerchat-queries-large` | 1.45M Q&A from the FarmerChat app (238k India), CC-BY-4.0, English only | Questions are typed by real farmers, but **answers are AI-generated**. Do not use as corpus. Possible test-question source (English). |
| `sthanika-ai/Indic-KCC-Agri-Advisory-Benchmark` | 500 KCC questions × 11 languages, gated, GODL | Evaluation only (translations; LLM judge not used). |
| `tojpaj/kisan-advisory-multilingual-indic`, `vinod-anbalagan/indian-agri-advice-multilingual` | KCC-derived, rewritten/expanded by AI tools | Reject: AI-rewritten answers; doses can change. |
| `skylord/kcc-sample-110k` | KCC sample + `KccAns_eng` (translated answers) | Reject the translated field; otherwise a smaller duplicate of KCC. |
| `bharatgenai/BhashaBench-Krishi` | Gated benchmark, en/hi | Exam-style evaluation, not a corpus. |
| AgriGov (arXiv 2606.08272) | en/hi/mr text for 50 farmer schemes | Different task (schemes). |
