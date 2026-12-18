# DATA.md

## Source
- Kisan Call Centre (KCC) transcripts, Department of Agriculture & Farmers Welfare (DA&FW), Ministry of Agriculture & Farmers Welfare, Government of India, published on [data.gov.in](https://www.data.gov.in/) as Resource ID `cef25fe2-9231-4128-8aec-2c948fedd43f` (`https://api.data.gov.in/resource/cef25fe2-9231-4128-8aec-2c948fedd43f`, also listed on AIKosh, which states "Open Government License, India"). Licence: Government Open Data License – India (GODL-India): reuse allowed **with attribution**.
- Copies used (local Hugging Face mirrors of the same data.gov.in columns):
  - `AnmolNimmala0/kcc-farmer-query-transcripts`: 1,000 parquet parts, 647 MB, **`14,248,464` rows** (2017–2021); includes original integer `KCCCallID` (dropped in the initial 45,000-record baseline unless `--keep-call-id` is passed; preserved as `orig_call_id` on all `AnmolNimmala0` rows in the multilingual expansion).
  - `Omegaindebt/Kisan_Call_Centre_Transcripts`: **`1,000,000` rows** (2009–2024); omits `KCCCallID`.
  - Neither mirror states a separate licence of its own; we credit the original GoI GODL-India source. During the 17 Dec audit, `data.gov.in` landing page returned HTTP `200` and `api.data.gov.in` returned HTTP `400` without an API key (`data.gov.in` / `kcc-chakshu` were unreachable from the initial 15 Dec build sandbox; re-verify API access if needed).
- **Excluded third-party pack:** `huggingface.co/datasets/judicialmind/KCC-Pairs` is **excluded** (never downloaded or used) due to its gated **CC BY-NC-SA 4.0** share-alike / non-commercial licence.
- **Evaluation reference only:** `sthanika-ai/Indic-KCC-Agri-Advisory-Benchmark` (500 KCC questions × 11 languages, gated, GODL) is **not** used in the corpus or product; its LLM judge is never used, and its machine-translated examples are never claimed as native human review.

---

## Initial Cleaning Baseline (`scripts/clean_data.py`, rule-based, no model; 15 Dec)
Sources, read in order and de-duplicated together: `AnmolNimmala0/kcc-farmer-query-transcripts` (`14,248,464` rows, 2017–2021) + `Omegaindebt/Kisan_Call_Centre_Transcripts` (`1,000,000` rows, 2009–2024). **Initial baseline: input `15,248,464` rows → `45,000` records** (`15,000` each: Marathi, Hindi, English answers) **+ `450` held out** (`150` per language in `data/heldout.jsonl`, never in the corpus).

Usable records after all rules in that initial `mr`/`hi`/`en` run (before sampling): Marathi `55,400`, Hindi `233,446`, English `280,091`. Records are a uniform random sample (reservoir) of those, max 12% per crop, written in round-robin language order (`kcc000000`–`kcc044999`) so any prefix stays balanced.

| Dropped because (15 Dec baseline run) | Rows |
|---|---:|
| before 2015 | 210,178 |
| quality: template/generic question, weather, price/mandi/market rate, too short/long, encoding damage, referral-only, junk ("test call", "call disconnected"), answer only repeats the question | 9,791,793 |
| other scripts (Tamil, Telugu…) or romanised-Hindi answers (dropped in 45k baseline) | 1,179,016 |
| personal data: phone numbers, long digit runs, PM-Kisan-style IDs, emails, links (whole record dropped) | 748,036 |
| one person's own case: application status / rejection / payment, often with their name ("<NAME>, आपका आवेदन …", "KALIA status of <NAME>- …", "आवेदक का नाम ::"). Added 15 Dec after an audit found named people in answers. Also drops a few generic scheme answers that say "your registration" (about 6 of 42 matches in the old corpus): accepted, privacy first | 20,557 |
| duplicate question+answer pair | 1,539,543 |
| duplicate question (same language) | 1,086,442 |
| duplicate question+crop | 31,204 |
| same answer text already used 3 times (keeps variety) | 72,758 |

Initial 45,000-record corpus years: `2015: 470`, `2016: 244`, `2017: 3,194`, `2018: 2,399`, `2019: 16,794`, `2020: 9,268`, `2021: 11,400`, `2022: 679`, `2023: 552`. Most records are 2019–2021; 2022–2023 are few because only the smaller source covers them. *(See the Multilingual Audit & Expansion section below for the updated 50,472-record totals.)*

Each record has: `question` (as typed by the call centre), `answer` (unchanged original), `answer_display` (same text with leading salutations/dashes removed, an echoed question removed, ALL-CAPS English put in sentence case keeping doses and acronyms), `embed_text` (`"crop: question"` with `"Farmer asked about…"` removed), `embed_text_q` (question only), `crop`, `query_type`, `state`, `district`, `date`, `answer_lang`.

Checks run on the 45,000-record baseline (`scripts/audit_corpus.py` + 15 Dec checks): 0 price answers, 0 phone/ID numbers (the only long numbers left are the KCC helpline `18001801551`). **Correction, 16 Dec re-check:** about 47 records contain landline numbers written with an area code in brackets, for example `"(02189) 233001"`, sometimes in Devanagari digits, and 2 contain office email addresses written like `"name(at)gmail(dot)com"`. The earlier check did not catch these formats. All of them are government offices (Krishi Vigyan Kendras, agriculture offices), not private people. They were left in because removing them would change the embedded corpus; 0 one-person case records, 4 display texts still starting with a greeting (written without a space, e.g. `"श्रीमानआप"`; left on purpose), no Devanagari questions, 6 answers starting with a broken vowel sign in the source itself.

Post-steps after the 15 Dec run (equivalent to re-running the current `scripts/clean_data.py`, which already has both fixes): place names trimmed of extra spaces (69 labels, e.g. `"Y S R "`), and `answer_display` recomputed with the corrected greeting rule. Neither field is used to select or de-duplicate records, so the sample is the same as a re-run. Greeting rule: whole words only; `"किसान"` counts only with भाई/जी after it (`"किसान सम्मान निधि"`, `"किसान क्रेडिट कार्ड"` are scheme names), so run-together greetings are left alone.

Call volumes for the officer board: `data/call_counts.json` (`scripts/aggregate_calls.py`), plain counts of all `14,248,464` archive rows by state/district/month, crop and query type. Archive only (the 1M mirror overlaps it). 1,070 of the 45,000 baseline corpus records (2.4%) are in districts absent from the archive (mostly Uttar Pradesh); the board says `"no call counts"` for those, never zero.

---

## Multilingual Audit & Expansion (`scripts/clean_data.py`, `reports/multilingual_data_audit.md`)

On 17–18 December 2026, we ran a full deterministic audit of **all `15,248,464` raw KCC rows** across both GODL-India archives (`data/raw/kcc_anmol/*.parquet` + `data/raw/kcc_omega.parquet`) to evaluate every Indian language present in KCC and expand `data/corpus.jsonl` without disturbing `kcc000000`–`kcc044999`.

### 1. Full 15.25M Audit Funnel & Cross-Dataset Overlap (`reports/multilingual_data_audit.md`)

| Stage / Filter | Exact Rows | Notes |
|---|---:|---|
| **Combined Raw Input** | **`15,248,464`** | `AnmolNimmala0` (`14,248,464`) + `Omegaindebt` (`1,000,000`) |
| `drop_old` (`year < 2015`) | `210,178` | Pre-2015 cutoff |
| `drop_weather` | `5,204,236` | Weather category / query type / forecast text |
| `drop_encoding_qmark` | `1,914,587` | `????` mojibake (>15% `?` in answer or >30%+1 in question) |
| `drop_template_or_empty` | `1,603,919` | Empty Q/A or `"Farmer asked query on ..."` template |
| `drop_pii` | `793,236` | Phone / registration ID / email / URL / long ASCII number |
| `drop_length` | `481,227` | Q `<3` or `>40` words; A `<4` or `>120` words |
| `drop_mandi_price` | `422,278` | Mandi / market rate / MSP / price queries |
| `drop_junk_referral_repeat` | `165,072` | Test calls, call dropped, referral-only, answer echoes question |
| `drop_personal_case` | `21,344` | Individual farmer application status / named cases |
| `drop_q_digits` | `474` | Excessive digits (`>30%`) in question |
| **Quality + PII Passed (Pre-Dedup)** | **`4,431,913`** | `AnmolNimmala0`: `4,128,874` + `Omegaindebt`: `303,039` |
| `drop_dup_pair` (within + cross-dataset) | `2,159,052` | Exact normalized `(Q, A)` duplicates (`2,027,774` within Anmol + `78,564` within Omega + **`52,714` exact `Anmol ∩ Omega` overlap**) |
| `drop_dup_question` (per answer language) | `1,370,025` | Normalized `strip_prefix(Q) + "\|" + a_lang` duplicates |
| **Final Unique Quality-Filtered Q–A Pairs** | **`902,836`** | Across all languages + separated `ambiguous_*` / `roman_hi` buckets |

- **Exact `Anmol ∩ Omega` Overlap:** **`52,714` shared pairs** (`23.5%` of all `224,475` unique `Omegaindebt` quality pairs also appear verbatim in `AnmolNimmala0`'s `2,101,100` unique quality pairs; top overlaps: `en` `19,821`, `hi` `18,436`, `gu` `4,482`, `ta` `3,779`, `mr` `2,679`, `pa` `1,529`, `ambiguous_code_mixed` `1,170`, `te` `514`, `roman_hi` `219`, `kn` `46`, `bn` `29`, `or` `7`, `ml` `2`, `ambiguous_dev` `1`).
- **Full-Archive Production-Cleaned Non-`Others` Agronomic Pairs (`data/clean_stats.json`):** Applying the full production cleaner rules (`Crop != "Others"`, `is_bad_crop()`, `drop_dup_embed_text`, and `MAX_SAME_ANSWER=3` cap) across all `15,248,464` rows yields **`131,520`** unique clean non-`Others` agronomic pairs across the 7 audited regional candidate languages:
  - **Tamil (`ta`):** **`70,453`** (`263` distinct crops; pre-cap audit `75,581` / `89,789` including `Others`)
  - **Gujarati (`gu`):** **`40,828`** (`254` distinct crops; pre-cap audit `51,809` / `65,315` including `Others`)
  - **Punjabi (`pa`):** **`11,056`** (`193` distinct crops; pre-cap audit `12,529` / `13,980` including `Others`; heavy dedup removed `281,929` boilerplate repeats)
  - **Telugu (`te`):** **`3,310`** (`146` distinct crops; pre-cap audit `10,901` monolingual + `12,921` Andhra Pradesh bilingual English+Telugu code-mixed pairs across `181` crops)
  - **Odia (`or`):** **`2,863`** (`106` distinct crops; pre-cap audit `3,766` / `4,125` including `Others`; `37.48%` code-mix Latin chemical names, `83%` from 2019)
  - **Bengali (`bn`):** **`1,770`** (`130` distinct crops; pre-cap audit `2,311` / `2,511` including `Others`)
  - **Kannada (`kn`):** **`1,240`** (`131` distinct crops; pre-cap audit `1,479` / `1,958` including `Others`)

### 2. Key Data Findings & Deterministic Cleaner Fixes
1. **`100%` Latin-Script `QueryText` Across All Retained Pairs:** Across all `15,248,464` raw rows, `99.93%` (`15,237,207`) of `QueryText` entries are Latin script (`en` `15,106,922` + `roman_hi` `130,277`), with only `475` Devanagari, `6` Kannada, `3` Punjabi, `2` Telugu, and `0` Gujarati/Tamil/Odia/Bengali/Malayalam/Urdu rows. Inside **all `902,836` retained quality-filtered Q–A pairs, `100.0%` of `QueryText` is Latin script** (`q_script_given_a = lat`). Consequently, native-script farmer searches in every Indian language are cross-script against KCC `QueryText`, making `embed_text_qa` (`"crop: question + answer"`) and Indic `bm25_ans` retrieval essential.
2. **`script_of()` and `answer_lang()` / `detect_answer_lang()` (`scripts/clean_data.py`):**
   - `script_of()` counts Indic base letters plus combining marks (`U+0900–U+0D7F`, excluding dandas `U+0964–U+0965` and digits) alongside Latin (`< 0x250`), flagging **`ambiguous_code_mixed`** whenever secondary scripts reach **`>= 35%`** (`_CODE_MIXED_SHARE = 0.35`) of alphabetic characters (preventing bilingual English+Telugu AP replies from polluting monolingual buckets).
   - `answer_lang()` / `detect_answer_lang()` separates **Devanagari** into **`mr` / `hi` / `ambiguous`** (via `MR_WORDS` vs `HI_WORDS` lexical counts and `MR_STATES` / `HI_STATES` tie-breakers, keeping untie-breakable Devanagari states in `ambiguous`), and separates **Bengali–Assamese (`U+0980–U+09FF`)** into **`bn` / `as` / `ambiguous_bn_as`** using Assamese letters (`\u09f0` ৰ / `\u09f1` ৱ), `BN_WORDS` vs `AS_WORDS`, and `BN_STATES` (`WEST BENGAL`, `TRIPURA`) vs `AS_STATES` (`ASSAM`).
3. **ASCII-Only PII Digit Matching:** `PHONE`, `LONGNUM`, and `REGNO` in `scripts/clean_data.py` use ASCII digit boundaries `(?<![0-9])...` so Indic-script fertilizer grades and doses (e.g., Gujarati `૨૦-૨૦-૦૦-૧૩`) are preserved rather than falsely dropped as phone numbers, while retaining `HELPLINE` (`1800-180-1551`), email, URL, phone, long-number, and `personal_case` drops.
4. **Multi-Script Tokenization (`_KEY_TOKEN` & `app/textutil.py` `TOKEN`):** Updated from Python's `\w` (which splits Indic words at vowel signs) to `[\w\u0900-\u0963\u0966-\u0DFF\u200c\u200d]+`, preserving all Indic combining vowel signs **`U+0900–U+0DFF`** (and ZWNJ/ZWJ, excluding dandas `U+0964–U+0965`) so distinct Indic words no longer collide during `norm_key()` deduplication or BM25 indexing. Also updated `is_bad_crop()` to allow Indic crop names, `THANK_YOU` for regional boilerplate, and `_is_indic()` (`U+0900–U+0D7F`) in `app/search.py` so all Indic scripts route to `bm25_ans`.
5. **Source Provenance Preservation:** `scripts/clean_data.py --keep-call-id` preserves `KCCCallID` as `kcc_call_id`, and all `5,472` added multilingual corpus records (`kcc045000`–`kcc050471` in `data/corpus.jsonl`) explicitly store `orig_call_id` (original `KCCCallID` on all `4,859` `AnmolNimmala0` rows; `None` / omitted on the `613` `Omegaindebt` rows — never fabricated), `source_dataset` (`"AnmolNimmala0"` or `"Omegaindebt"`), `source_file` (exact parquet filename), and `row_index` (0-based row inside that file).

### 3. Final Corpus & Held-Out Breakdown (`data/clean_stats.json`)

- **`data/corpus.jsonl` — `50,472` total records (`kcc000000`–`kcc050471`):**
  - **Initial baseline (`45,000` records, `kcc000000`–`kcc044999`):** `15,000` Marathi (`mr`), `15,000` Hindi (`hi`), `15,000` English (`en`).
  - **Multilingual expansion (`5,472` records, `kcc045000`–`kcc050471`):** **`912`** each for Tamil (`ta`), Gujarati (`gu`), Punjabi (`pa`), Telugu (`te`), Odia (`or` **[Beta]**), and Bengali (`bn` **[Beta]**), sampled from non-`Others` agronomic records (`MAX_CROP_SHARE = 0.12`, `MAX_SAME_ANSWER = 3`).
  - **Combined corpus years (`50,472` records):** `2015: 470`, `2016: 244`, `2017: 3,194`, `2018: 2,399`, `2019: 19,056`, `2020: 10,689`, `2021: 12,757`, `2022: 861`, `2023: 802`.
- **Held-Out Evaluation Splits (never in `data/corpus.jsonl`):**
  - **`data/heldout.jsonl` (`450` records):** `150` `mr`, `150` `hi`, `150` `en`.
  - **`data/heldout_multilingual.jsonl` (`800` records):** `150` `ta`, `150` `gu`, `150` `pa`, `150` `te`, `100` `or`, `100` `bn`.

### 4. Unsupported / Excluded Languages

Languages below our **`<1,500`** clean non-`Others` agronomic coverage threshold remain **excluded** from the UI and search corpus rather than padded with machine translations or low-recall records:
- **Kannada (`kn`):** **`1,240`** clean non-`Others` agronomic pairs across **`131`** crops (`data/clean_stats.json`: `unsupported_below_threshold: {"kn": 1240}`; `1,479` across `135` crops pre-cap; top crop Maize has only `73` rows).
- **Malayalam (`ml`):** **`655`** agronomic non-`Others` pairs across `81` crops (`688` total unique Q–A pairs).
- **Assamese (`as`):** **`308`** agronomic non-`Others` pairs across `58` crops (`351` total unique Q–A pairs, cleanly separated from Bengali).
- **Urdu (`ur`):** **`288`** agronomic non-`Others` pairs across `45` crops (`325` total unique Q–A pairs).

---

## Facts found in the data (15 Dec + 17 Dec Audit)
- Questions are `99.93%` Latin script raw (`100.0%` Latin script across all `902,836` retained unique Q–A pairs), median 33 characters; **native Indic-script questions do not exist in the retained corpus**. A query typed in Marathi, Hindi, Tamil, Gujarati, Punjabi, Telugu, Odia, or Bengali therefore matches English-typed KCC questions cross-lingually via `embed_text_qa` and Indic `bm25_ans`.
- `QueryType`/`Crop` labels are noisy in places (e.g. a weather answer labelled `"Post Harvest Preservation"`). We do not use them as ground truth.

## Language label (heuristic)
Language = language **of the answer**, from script plus fixed word lists and state tie-breakers (not a model): Latin script → English unless it contains romanised-Hindi words (then separated as `roman_hi`); Devanagari → Marathi or Hindi by counting `MR_WORDS` vs `HI_WORDS`, ties resolved only for clear `MR_STATES`/`HI_STATES` (otherwise `ambiguous`); Bengali–Assamese → `bn` or `as` via `\u09f0`/`\u09f1`, `BN_WORDS`/`AS_WORDS`, and `WEST BENGAL`/`TRIPURA` vs `ASSAM` (otherwise `ambiguous_bn_as`); single-script Indic blocks → `gu`, `pa`, `ta`, `te`, `or`, `kn`; `>= 35%` multi-script → `ambiguous_code_mixed`. Spot-checked 30 rows per language by eye on the initial baseline; still heuristic and imperfect.

## Personal data
District and state kept; block, farmer identifiers dropped. Records with ASCII phone numbers/IDs/emails/links dropped entirely. Names inside free text may remain in rare cases; a scan for digit runs, IDs and `"Shri/Mr"` patterns after the filter found none, not guaranteed. The KCC helpline number `1800-180-1551` is kept deliberately.

## Safety
Answers are old (2015–2023 in the shipped corpus; 2009–2024 raw) and may be unsafe or wrong today (pesticide doses, banned chemicals). The UI shows the date and a `"confirm with KVK / call 1800-180-1551"` warning.

## Alternative sources (15 Dec re-check + 17 Dec audit, Hugging Face + web search)
| Source | What it is | Verdict |
|---|---|---|
| `AnmolNimmala0/kcc-farmer-query-transcripts` | `14,248,464` KCC rows (1,000 parquet parts, 647 MB, 2017–2021, same columns + `KCCCallID`; mirror summary notes 17.5M raw). Underlying data GODL-India. | **Used** (primary archive mirror). |
| `Omegaindebt/Kisan_Call_Centre_Transcripts` | `1,000,000` KCC rows (2009–2024), omits `KCCCallID`. Underlying data GODL-India. | **Used** (`23.5%` overlap with `AnmolNimmala0`; `2022–2024` coverage). |
| `judicialmind/KCC-Pairs` | Gated KCC pairs dataset under **CC BY-NC-SA 4.0**. | **Excluded** (never downloaded or used due to CC BY-NC-SA 4.0 licence). |
| `DigiGreen/farmerchat-queries-large` | 1.45M Q&A from the FarmerChat app (238k India), CC-BY-4.0, English only | Questions are typed by real farmers, but **answers are AI-generated**. Do not use as corpus. Possible test-question source (English). |
| `sthanika-ai/Indic-KCC-Agri-Advisory-Benchmark` | 500 KCC questions × 11 languages, gated, GODL | **Evaluation reference only** (contains translations; LLM judge not used; never claimed as native human validation). |
| `tojpaj/kisan-advisory-multilingual-indic`, `vinod-anbalagan/indian-agri-advice-multilingual` | KCC-derived, rewritten/expanded by AI tools | Reject: AI-rewritten answers; doses can change. |
| `skylord/kcc-sample-110k` | KCC sample + `KccAns_eng` (translated answers) | Reject the translated field; otherwise a smaller duplicate of KCC. |
| `bharatgenai/BhashaBench-Krishi` | Gated benchmark, en/hi | Exam-style evaluation, not a corpus. |
| AgriGov (arXiv 2606.08272) | en/hi/mr text for 50 farmer schemes | Different task (schemes). |
