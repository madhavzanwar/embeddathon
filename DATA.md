# DATA.md

## Source
- Kisan Call Centre (KCC) transcripts, Ministry of Agriculture & Farmers Welfare, Government of India, published on data.gov.in (also listed on AIKosh, which states "Open Government License, India"). Licence: Government Open Data License – India (GODL-India): reuse allowed **with attribution**.
- Copies used (Hugging Face mirrors, same columns as the data.gov.in files): `AnmolNimmala0/kcc-farmer-query-transcripts` (1,000 parquet parts, 647 MB, 14,248,464 rows, 2017–2021; adds `KCCCallID`, which we drop) and `Omegaindebt/Kisan_Call_Centre_Transcripts` (1,000,000 rows, 2009–2024). Neither mirror states a licence of its own; we credit the original source. **Not verified against data.gov.in / kcc-chakshu (both unreachable from the build sandbox, 15 Dec). Re-verify before submission.**
- Not used: the gated `sthanika-ai/Indic-KCC-Agri-Advisory-Benchmark` (owner must request access; its LLM judge is never used).

## Cleaning (`scripts/clean_data.py`, rule-based, no model; final run 15 Dec)
Sources, read in this order and de-duplicated together: `AnmolNimmala0/kcc-farmer-query-transcripts` (14,248,464 rows, 2017–2021) + `Omegaindebt/Kisan_Call_Centre_Transcripts` (1,000,000 rows, 2009–2024). **Input 15,248,464 rows → corpus 45,000** (15,000 each: Marathi, Hindi, English answers) **+ 450 held out** (150 per language, never in the corpus).

Usable records after all rules (before sampling): Marathi 55,400, Hindi 233,446, English 280,091. Records are a uniform random sample (reservoir) of those, max 12% per crop, written in round-robin language order so any first N records stay balanced.

| Dropped because | Rows |
|---|---|
| before 2015 | 210,178 |
| quality: template/generic question, weather, price/mandi/market rate, too short/long, encoding damage, referral-only, junk ("test call", "call disconnected"), answer only repeats the question | 9,791,793 |
| other scripts (Tamil, Telugu…) or romanised-Hindi answers | 1,179,016 |
| personal data: phone numbers, long digit runs, PM-Kisan-style IDs, emails, links (whole record dropped) | 748,036 |
| one person's own case: application status / rejection / payment, often with their name ("<NAME>, आपका आवेदन …", "KALIA status of <NAME>- …", "आवेदक का नाम ::"). Added 15 Dec after an audit found named people in answers. Also drops a few generic scheme answers that say "your registration" (about 6 of 42 matches in the old corpus): accepted, privacy first | 20,557 |
| duplicate question+answer pair | 1,539,543 |
| duplicate question (same language) | 1,086,442 |
| duplicate question+crop | 31,204 |
| same answer text already used 3 times (keeps variety) | 72,758 |

Corpus years: 2015: 470, 2016: 244, 2017: 3,194, 2018: 2,399, 2019: 16,794, 2020: 9,268, 2021: 11,400, 2022: 679, 2023: 552. Most records are 2019–2021; 2022–2023 are few because only the smaller source covers them.

Each record has: `question` (as typed by the call centre), `answer` (unchanged original), `answer_display` (same text with leading salutations/dashes removed, an echoed question removed, ALL-CAPS English put in sentence case keeping doses and acronyms), `embed_text` ("crop: question" with "Farmer asked about…" removed), `embed_text_q` (question only), crop, query type, state, district, date, answer language.

Checks run on the final corpus (`scripts/audit_corpus.py` + 15 Dec checks): 0 price answers, 0 phone/ID numbers (the only long numbers left are the KCC helpline 18001801551). **Correction, 16 Dec re-check:** about 47 records contain landline numbers written with an area code in brackets, for example "(02189) 233001", sometimes in Devanagari digits, and 2 contain office email addresses written like "name(at)gmail(dot)com". The earlier check did not catch these formats. All of them are government offices (Krishi Vigyan Kendras, agriculture offices), not private people. They were left in, because removing them would change the embedded corpus, 0 one-person case records, 4 display texts still starting with a greeting (written without a space, e.g. "श्रीमानआप"; left on purpose, see below), no Devanagari questions, 6 answers that start with a broken vowel sign in the source itself.

Post-steps after the 15 Dec run (equivalent to re-running the current `clean_data.py`, which already has both fixes): place names trimmed of extra spaces (69 labels, e.g. "Y S R "), and `answer_display` recomputed with the corrected greeting rule. Neither field is used to select or de-duplicate records, so the sample is the same as a re-run. Greeting rule: whole words only; "किसान" counts only with भाई/जी after it ("किसान सम्मान निधि", "किसान क्रेडिट कार्ड" are scheme names), so run-together greetings are left alone.

Call volumes for the officer board: `data/call_counts.json` (`scripts/aggregate_calls.py`), plain counts of all 14,248,464 archive rows by state/district/month, crop and query type. Archive only (the mirror overlaps it). 1,070 corpus records (2.4%) are in districts absent from the archive (mostly Uttar Pradesh); the board says "no call counts" for those, never zero.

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
