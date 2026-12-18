# Multilingual KCC Data Audit (`reports/multilingual_data_audit.md`)

**Audit Date:** 17 December 2026 (completed `17:59 IST`, runtime `6,242.2 s`)  
**Repository / Branch:** `madhavzanwar/embeddathon` (`claude/lucid-gauss-4mwa90`)  
**Scope:** Full deterministic audit of **all `15,248,464` raw Kisan Call Centre (KCC) rows** across both GODL-India local archives (`data/raw/kcc_anmol/*.parquet` + `data/raw/kcc_omega.parquet`), preserving original source provenance and separating `QueryText` language (`q_lang`), `KccAns` script (`a_script`), detected answer language (`a_lang`), code-mixed records, ambiguous records, and cross-dataset duplicates.  
**Production Corpus Protection:** `data/corpus.jsonl` (`45,000` records) and `data/vectors_*.npy` (`Param 2 Embedding`) were **not modified**.

---

## 1. Primary Sources, Mirrors, and Licence Compliance

| Source | Identifier / Path | Licence | Total Raw Rows Audited | Original Record ID Availability |
| --- | --- | --- | ---: | --- |
| **Canonical Government Source** | `data.gov.in` Resource ID `cef25fe2-9231-4128-8aec-2c948fedd43f` (`https://api.data.gov.in/resource/cef25fe2-9231-4128-8aec-2c948fedd43f`) — DA&FW, Ministry of Agriculture & Farmers Welfare | Government Open Data License – India (GODL-India) | — | Primary dataset (`api.data.gov.in` returned HTTP `400` without data.gov.in API key; landing page HTTP `200`) |
| **GODL-India Mirror 1 (Local)** | `AnmolNimmala0/kcc-farmer-query-transcripts` (`data/raw/kcc_anmol/part-000000..000999.parquet`, 1,000 files) | GODL-India (source mirror; 2017–2021) | **`14,248,464`** | Preserves original integer **`KCCCallID`** (`original_call_id`) + `source_file` + `row_index_in_file` |
| **GODL-India Mirror 2 (Local)** | `Omegaindebt/Kisan_Call_Centre_Transcripts` (`data/raw/kcc_omega.parquet`, 1 file) | GODL-India (source mirror; 2009–2024) | **`1,000,000`** | Omits `KCCCallID`; provenance tracked via `source_dataset` + `source_file` + `row_index_in_file` + `StateName`/`DistrictName`/`CreatedOn` (never synthesized sequential `kcc*` IDs) |
| **Excluded Third-Party Pack** | `huggingface.co/datasets/judicialmind/KCC-Pairs` | **CC BY-NC-SA 4.0** | Excluded | **Not downloaded or used** (gated; separate CC BY-NC-SA 4.0 share-alike/non-commercial licence) |
| **Eval Reference Note** | `sthanika-ai/Indic-KCC-Agri-Advisory-Benchmark` | GODL (gated) | Excluded | Contains machine-translated examples; must never be reported as native human validation |

**Combined Raw Rows Audited:** **`15,248,464`** (`14,248,464` AnmolNimmala0 + `1,000,000` Omegaindebt).

---

## 2. Deterministic Language & Script Rules Applied

Unicode script alone does **not** determine language:
- **Latin (`0041–024F`):** Separated into English (`en`) vs Romanised Hindi (`roman_hi`, when `>=2` `ROMAN_HI` tokens and `>=8%` of words; note some English scheme replies containing `kisan`/`yojna` also matched this rule) vs punctuation/`????` loss (`none`).
- **Devanagari (`0900–097F`):** Separated into Marathi (`mr`) vs Hindi (`hi`) by `MR_WORDS` vs `HI_WORDS` lexical counts, resolving ties only for unambiguously Marathi states (`MAHARASHTRA`, `GOA`) or Hindi-belt states (`UP`, `BIHAR`, `MP`, `RAJASTHAN`, `HARYANA`, `CHHATTISGARH`, `JHARKHAND`, `UTTARAKHAND`, `HP`, `DELHI`). Remaining tied/unmatched Devanagari records in states like `GUJARAT`, `JAMMU AND KASHMIR`, `KARNATAKA`, `PUNJAB`, `ASSAM` were placed in **`ambiguous_dev`** rather than forced into Hindi or Marathi.
- **Bengali–Assamese (`0980–09FF`):** Separated by state into Bengali (`bn` for `WEST BENGAL`, `TRIPURA`), Assamese (`as` for `ASSAM`), and **`ambiguous_bn_as`** for all other/unspecified states (`BIHAR`, `MANIPUR`, `MEGHALAYA`, `ODISHA`, `JHARKAND`, etc.).
- **Other Indic & Arabic Scripts:** Gujarati (`gu`: `0A80–0AFF`), Gurmukhi/Punjabi (`pa`: `0A00–0A7F`), Tamil (`ta`: `0B80–0BFF`), Telugu (`te`: `0C00–0C7F`), Kannada (`kn`: `0C80–0CFF`), Odia (`or`: `0B00–0B7F`), Malayalam (`ml`: `0D00–0D7F`), Urdu/Arabic (`ur`: `0600–06FF`).
- **Code-Mixed Detection:** Records where a secondary script has `>=3` letters and `>=15%` of total alphabetic characters are flagged as **code-mixed** (`code_mix_a_usable`). When two Indic scripts co-occur (`>=3` chars each) OR English+Indic split is `>=35%` secondary script (common in bilingual English+Telugu Andhra Pradesh answers), the record is separated into **`ambiguous_code_mixed`** rather than assigned to one monolingual bucket.
- **Privacy & Quality Filters:** Adapted ASCII-digit PII patterns (`(?<![0-9])...`) so Indic-digit fertilizer grades (e.g., Gujarati `૨૦-૨૦-૦૦-૧૩`) are not falsely dropped as phone numbers, while retaining `HELPLINE` preservation, `REGNO`/`EMAIL`/`URL`/phone/long-number drops, `personal_case`, `MIN_YEAR=2015`, weather/mandi/price/template/junk/referral-only/`????`-encoding-loss filters, and cross-dataset deduplication (`norm_key_multi` preserving all Indic combining vowel signs `U+0900–U+0DFF`).

---

## 3. Global Funnel, Drops, and Cross-Dataset Overlap

### 3.1 Filtering Funnel (`15,248,464` Total Raw Rows)

| Funnel Stage / Filter | Exact Rows | Notes |
| --- | ---: | --- |
| **Total Raw Input Rows** | **`15,248,464`** | `AnmolNimmala0` (`14,248,464`) + `Omegaindebt` (`1,000,000`) |
| `drop_old` (`year < 2015`) | `210,178` | Pre-2015 cutoff |
| `drop_weather` | `5,204,236` | Weather category / query type / forecast text |
| `drop_encoding_qmark` | `1,914,587` | `????` mojibake (>15% `?` in answer or >30%+1 in question) |
| `drop_template_or_empty` | `1,603,919` | Empty Q/A or `"Farmer asked query on ..."` template |
| `drop_pii` | `793,236` | Phone / registration ID / email / URL / long number |
| `drop_length` | `481,227` | Q `<3` or `>40` words; A `<4` or `>120` words |
| `drop_mandi_price` | `422,278` | Mandi / market rate / MSP / price queries |
| `drop_junk_referral_repeat` | `165,072` | Test calls, call dropped, referral-only, answer echoes question |
| `drop_personal_case` | `21,344` | Individual farmer application status / named cases |
| `drop_q_digits` | `474` | Excessive digits (`>30%`) in question |
| **Quality + PII Passed (Pre-Dedup)** | **`4,431,913`** | `AnmolNimmala0`: `4,128,874` + `Omegaindebt`: `303,039` |
| `drop_dup_pair` (across both datasets) | `2,159,052` | Exact normalized `(Q, A)` pair duplicates (within + cross-dataset) |
| `drop_dup_question` (per answer language) | `1,370,025` | Normalized `strip_prefix(Q) + "|" + a_lang` duplicates |
| **Final Unique Quality-Filtered Q–A Pairs** | **`902,836`** | Sum across all languages + separated ambiguous/romanised buckets |

### 3.2 Duplicates & Cross-Dataset Overlap (`AnmolNimmala0` ∩ `Omegaindebt`)

After quality/PII filtering, deduplicating `(Q, A)` pairs **within** each archive and **across** both archives combined:
- **Unique `(Q, A)` pairs inside `AnmolNimmala0` (`14.25M` rows):** `2,101,100` (`2,027,774` within-Anmol pair duplicates removed).
- **Unique `(Q, A)` pairs inside `Omegaindebt` (`1.00M` rows):** `224,475` (`78,564` within-Omega pair duplicates removed).
- **Exact `(Q, A)` Overlap (`AnmolNimmala0 ∩ Omegaindebt`):** **`52,714` shared pairs** (`23.5%` of all unique `Omegaindebt` quality pairs also appear verbatim in `AnmolNimmala0`), broken down by `a_lang`:
  - `en`: `19,821` | `hi`: `18,436` | `gu`: `4,482` | `ta`: `3,779` | `mr`: `2,679` | `pa`: `1,529` | `ambiguous_code_mixed`: `1,170` | `te`: `514` | `roman_hi`: `219` | `kn`: `46` | `bn`: `29` | `or`: `7` | `ml`: `2` | `ambiguous_dev`: `1`.

---

## 4. Script Counts, Question Language vs Answer Language, and Complete Language Table

### 4.1 Question Language vs Answer Language Asymmetry (Full Raw & Filtered)

A central structural finding across all `15,248,464` raw rows:
- **Raw `QueryText` Script (`by_q_script`):** `lat`: **`15,237,207` (`99.93%`)**, `none`: `10,771`, `dev`: `475`, `kn`: `6`, `pa`: `3`, `te`: `2`, and **`0`** in Gujarati, Tamil, Odia, Bengali, Malayalam, or Arabic.
- **Raw `QueryText` Language (`by_q_lang_raw`):** `en`: `15,106,922`, `roman_hi`: `130,277`, `none`: `10,771`, `hi`: `452`, `mr`: `19`, `ambiguous_code_mixed`: `16`, `kn`: `4`, `pa`: `3`.
- **Inside ALL `902,836` Unique Quality-Filtered Q–A Pairs:** **`100.0%` of `QueryText` is Latin script** (`q_script_given_a` = `lat` for every retained record across all languages: e.g., `gu`: `65,297 en + 18 roman_hi`; `ta`: `89,702 en + 87 roman_hi`; `pa`: `13,975 en + 5 roman_hi`; `te`: `11,464 en + 3 roman_hi`; `or`: `4,124 en + 1 roman_hi`; `bn`: `2,508 en + 3 roman_hi`; `kn`: `1,958 en`; `mr`: `75,515 en + 31 roman_hi`; `hi`: `269,981 en + 10,114 roman_hi`). Zero retained questions are written in Indic scripts, and `code_mix_q_usable = 0` (`<15%` multi-script).

### 4.2 Per-Language Complete Breakdown (All `15.25M` Raw Rows -> Unique Filtered Q–A Pairs)

| Label / Category | Script | Raw Answer Rows (`by_a_lang_raw`) | Pre-Dedup Quality+PII (`Anmol` + `Omega`) | Within-Dataset Pair Dups (`Anmol` + `Omega`) | Anmol ∩ Omega Overlap | Unique Q–A Pairs (Final) | Code-Mixed Answers (`>=15%` 2nd script) | Distinct Crops (`non-Others` Q–A pairs) | Years Covered |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`en`** (English) | Latin | `3,997,109` | `1,048,158 + 167,001` | `352,815 + 54,459` | `19,821` | **`316,516`** | `1,561` (`0.49%`) | `291` (`268,026`) | `2015–2024` |
| **`hi`** (Hindi) | Devanagari | `3,896,855` | `1,643,696 + 90,285` | `947,140 + 29,049` | `18,436` | **`280,095`** | `11,638` (`4.15%`) | `293` (`216,087`) | `2019–2024` |
| **`ta`** (Tamil) | Tamil | `417,009` | `272,212 + 10,199` | `100,114 + 1,734` | `3,779` | **`89,789`** | `1,660` (`1.85%`) | `263` (`75,581`) | `2019–2023` |
| **`mr`** (Marathi) | Devanagari | `813,012` | `341,322 + 6,781` | `109,829 + 714` | `2,679` | **`75,546`** | `1,073` (`1.42%`) | `256` (`62,831`) | `2019–2023` |
| **`gu`** (Gujarati) | Gujarati | `514,971` | `347,552 + 12,339` | `164,587 + 4,329` | `4,482` | **`65,315`** | `645` (`0.99%`) | `261` (`51,809`) | `2019–2024` |
| **`pa`** (Punjabi) | Gurmukhi | `635,718` | `308,667 + 8,775` | `275,249 + 6,680` | `1,529` | **`13,980`** | `392` (`2.80%`) | `198` (`12,529`) | `2019–2023` |
| **`te`** (Telugu) | Telugu | `132,001` | `37,052 + 2,544` | `16,005 + 557` | `514` | **`11,467`** | `477` (`4.16%`) | `181` (`10,901`) | `2019–2023` |
| **`or`** (Odia) | Odia | `11,820` | `8,084 + 36` | `675 + 4` | `7` | **`4,125`** | `1,546` (`37.48%`) | `115` (`3,766`) | `2019–2023` (`3,432` in `2019`) |
| **`bn`** (Bengali) | Bengali–Assamese | `8,130` | `1,257 + 2,411` | `67 + 482` | `29` | **`2,511`** | `732` (`29.15%`) | `137` (`2,311`) | `2019–2023` |
| **`kn`** (Kannada) | Kannada | `129,453` | `8,204 + 60` | `1,719 + 1` | `46` | **`1,958`** | `109` (`5.57%`) | `135` (`1,479`) | `2019–2023` |
| **`ml`** (Malayalam) | Malayalam | `1,177` | `845 + 2` | `47 + 0` | `2` | **`688`** | `95` (`13.81%`) | `81` (`655`) | `2019–2021` |
| **`as`** (Assamese) | Bengali–Assamese | `486` | `394 + 1` | `8 + 0` | `0` | **`351`** | `46` (`13.11%`) | `58` (`308`) | `2019–2022` |
| **`ur`** (Urdu) | Arabic | `4,590` | `515 + 0` | `19 + 0` | `0` | **`325`** | `8` (`2.46%`) | `45` (`288`) | `2019–2020` |
| **`ambiguous_code_mixed`** | Multi-script (`>=35%`) | `254,207` | `80,615 + 5,123` | `35,525 + 937` | `1,170` | `22,941` | `22,941` (`100%`) | `236` (`21,217`) | `2019–2023` |
| **`roman_hi`** | Latin (Hindi markers) | `82,797` | `7,830 + 19,493` | `1,915 + 1,648` | `219` | `16,852` | `31` (`0.18%`) | `225` (`13,982`) | `2015–2023` |
| **`ambiguous_dev`** | Devanagari (unassigned) | `927` | `356 + 4` | `14 + 1` | `1` | `313` | `23` (`7.35%`) | `75` (`232`) | `2019–2023` |
| **`ambiguous_bn_as`** | Bengali–Assamese (unassigned) | `108` | `52 + 28` | `2 + 13` | `0` | `49` | `7` (`14.29%`) | `16` (`21`) | `2019–2024` |
| **`none`** | Punctuation / symbols only | `4,348,094` | `19 + 1` | `0` | `0` | `15` | `0` | `6` | `2016–2021` |

*(Raw answer script counts `by_a_script` before language/code-mix splitting: `dev`: `4,766,177`, `none`: `4,348,094`, `lat`: `4,172,933`, `pa`: `641,743`, `gu`: `522,385`, `ta`: `420,492`, `te`: `217,826`, `kn`: `131,542`, `or`: `12,399`, `bn`: `8,949`, `ur`: `4,630`, `ml`: `1,294`.)*

---

## 5. Top Crops & State Concentrations (Target Candidate Languages)

- **Tamil (`ta`, `89,789` unique, `99.9%` `TAMILNADU`):** `Paddy (Dhan)` (`15,297`), `Others` (`14,208`), `Black Gram` (`3,567`), `Coconut` (`3,120`), `Groundnut` (`3,066`), `Banana` (`2,747`), `Brinjal` (`2,477`), `Chillies` (`2,474`), `Onion` (`2,008`), `Cotton` (`1,950`).
- **Gujarati (`gu`, `65,315` unique, `99.6%` `GUJARAT`):** `Others` (`13,506`), `Cotton` (`4,206`), `Groundnut` (`4,139`), `Bengal Gram` (`2,450`), `Cumin` (`2,356`), `Chillies` (`1,890`), `Sesame` (`1,838`), `Wheat` (`1,792`), `Castor` (`1,673`), `Mango` (`1,354`).
- **Punjabi (`pa`, `13,980` unique, `97.6%` `PUNJAB` + `216` `HARYANA`):** `Paddy (Dhan)` (`2,396`), `Wheat` (`1,705`), `Others` (`1,451`), `Cotton` (`427`), `Maize` (`381`), `Bottle Gourd` (`348`), `Citrus` (`315`), `Barseem` (`295`), `Green Gram` (`260`), `Onion` (`251`). *(Heavy deduplication removed 281,929 repeated boilerplate/template answers from pre-dedup Punjabi rows.)*
- **Telugu (`te`, `11,467` unique monolingual + `12,921` `ANDHRA PRADESH` bilingual code-mixed pairs):** `Paddy (Dhan)` (`1,434`), `Chillies` (`1,327`), `Cotton` (`905`), `Others` (`566`), `Groundnut` (`551`), `Black Gram` (`483`), `Tomato` (`471`), `Maize` (`325`), `Mango` (`293`), `Brinjal` (`289`).
- **Odia (`or`, `4,125` unique, `100%` `ODISHA`):** `Paddy (Dhan)` (`796`), `Others` (`359`), `Brinjal` (`313`), `Bhindi` (`202`), `Green Gram` (`190`), `Tomato` (`161`), `Pointed Gourd` (`149`), `Bitter Gourd` (`136`), `Chillies` (`135`), `Cucumber` (`130`). *(`37.5%` code-mix chemical names in Latin script inside Odia answers; `83%` of Odia rows are from 2019.)*
- **Bengali (`bn`, `2,511` unique: `WEST BENGAL` `1,412` + `TRIPURA` `1,099`):** `Paddy (Dhan)` (`351`), `Others` (`200`), `Potato` (`149`), `Brinjal` (`142`), `Cucumber` (`117`), `Chillies` (`115`), `Tomato` (`92`), `Mustard` (`73`), `Bitter Gourd` (`68`), `Bottle Gourd` (`67`).
- **Kannada (`kn`, `1,958` unique, `99.8%` `KARNATAKA`):** `Others` (`479` = `24.5%`), `Maize` (`73`), `Pigeon pea` (`62`), `Chillies` (`61`), `Bengal Gram` (`51`), `Onion` (`49`), `Cotton` (`42`), `Sugarcane` (`42`), `Arecanut` (`42`), `Coconut` (`39`).

---

## 6. Sample Original Q–A Pairs with Source Provenance

All examples retain exact original `QueryText`, original `KccAns`, and original `AnmolNimmala0` `KCCCallID` + file/row location:

- **Tamil (`ta`)** — `part-000017.parquet` row `836`, `KCCCallID=4757412` (`2021`, `Groundnut`):
  - Q (`en`): `"Asking about Top dressing fertilizer management for Groundnut"`
  - A (`ta`): `"கேள்வி:நிலக்கடலை மேல் உரமேலாண்மை பதில்: யூரியா 5.5கிலோ, பொட்டாஷ் 12 கிலோ,ஜிப்சம் 80 கிலோ,போராக்ஸ் 4 கிலோ/ஏக்கர் என்ற அளவில் இடவும்."`
- **Gujarati (`gu`)** — `part-000005.parquet` row `1638`, `KCCCallID=2539554` (`2020`, `Others` scheme sample; agronomic sample in `kcc_anmol` / `kcc_omega` includes Sesame/Cotton crop advice):
  - Q (`en`): `"Ask about required document for kisan credit card"`
  - A (`gu`): `"--કિસાન ક્રેડિટ કાર્ડ માટે જરૂરી દસ્તાવેજો ૧) ૭/૧૨,૮અ નો નમૂનો ,૬ નંબરની નકલ ૨)આધારકાર્ડની નકલ ૩)બેન્કપાસબુકની નકલ 4)૨ પાસપોર્ટ સાઈઝ ના ફોટા"` *(Note: shows why scheme/`Others` queries should also be filtered or bounded when sampling agronomic corpora.)*
- **Punjabi (`pa`)** — `part-000059.parquet` row `1015`, `KCCCallID=1614132` (`2020`, `Cucumber`):
  - Q (`en`): `"Information regarding Fertilizer in CUCUMBER?"`
  - A (`pa`): `"--ਖੀਰੇ ਦੀ ਫ਼ਸਲ ਲਈ 30 ਕਿੱਲੋ ਯੂਰੀਆ ,125 ਕਿਲੋ ਸੁਪਰਫਾਸਫੇਟ ,35 ਕਿਲੋ ਮਿਊਰੇਟ ਆਫ ਪੋਟਾਸ਼ ਪ੍ਰਤੀ ਏਕੜ ਬਿਜਾਈ ਵੇਲੇ ਅਤੇ 60 ਕਿਲੋ ਯੂਰੀਆ ਇੱਕ ਮਹੀਨੇ ਬਾਅਦ ਪਾਓ"`
- **Telugu (`te`)** — `part-000000.parquet` row `3951`, `KCCCallID=764415` (`2019`, `Paddy (Dhan)`):
  - Q (`en`): `"PADDY STEM BORER MANAGEMENT"`
  - A (`te`): `"అసిపేట్ 300 గ్రాములు / 200 లీటర్ల నీటికి చొప్పున కలిపి ఒక ఎకరాకు పిచికారి చేయాలి"`
- **Telugu+English Code-Mixed (`ambiguous_code_mixed`)** — `part-000000.parquet` row `4000`, `KCCCallID=878354` (`2019`, `Maize`):
  - Q (`en`): `"maize fall army warm management"`
  - A: `"RECOMMENDED TO SPRAY CHLORANTRANILIPROLE 60 ML/200 LITRES OF WATER / ACRE క్లోరాంత్రనిలిప్రోల్ 60 మిల్లి లీటర్లు /200 లీటర్ల నీటికి చొప్పున కలిపి ఒక ఎకరాకు పిచికారి చేయాలి"`
- **Odia (`or`)** — `part-000807.parquet` row `3432`, `KCCCallID=775397` (`2019`, `Paddy (Dhan)`):
  - Q (`en`): `"For better growth in Paddy seedlings"`
  - A (`or`): `"ଧାନ ତଳି ର ବୃଦ୍ଧି ପାଇଁ Multi- K ୭.୫ଗ୍ରାମ ପ୍ରତି ଲିଟର ପାଣିରେ ସିଞ୍ଚନ କରନ୍ତୁ"`
- **Bengali (`bn`)** — `part-000993.parquet` row `95223`, `KCCCallID=67826` (`2019`, `Bottle Gourd`, `TRIPURA`):
  - Q (`en`): `"asking about the control measure of beetle in bottle gourd"`
  - A (`bn`): `"ম্যালাথিয়ন ৫০ ইসি @ ১ মিলি প্রতি লিটার জলে মিশিয়ে স্প্রে করবেন"`
- **Kannada (`kn`)** — `part-000397.parquet` row `9316`, `KCCCallID=893144` (`2019`, `Marigold`, `KARNATAKA`):
  - Q (`en`): `"Asked about Plant protection"`
  - A (`kn`): `"ಹೂ ಮೊಗ್ಗು ಕೊರಕ: ಹಾನಿಯ ಲಕ್ಷಣಗಳು: ಮೊಗ್ಗನ್ನು ಕೊರೆದು ರಂಧ್ರ ಮಾಡುತ್ತದೆ. ಹೂ ಭಾಗಗಳನ್ನು ತಿನ್ನುತ್ತದೆ..."`
- **Urdu (`ur`)** — `part-000375.parquet` row `7558`, `KCCCallID=434906` (`2019`, `Apple`, `JAMMU AND KASHMIR`):
  - Q (`en`): `"NUTRIENT MANAGEMENT FOR 12 YRS ORCHARDS OF APPLE ?"`
  - A (`ur`): `"یوریا اپپ ڈالینگے ٣٥٠ گرام ایک پید میں دیممونیم فاسفیٹ : ٥٢٥ گرام ایک پید میں..."`

---

## 7. Sufficiency Verdict for Actual Param 2 Multilingual Retrieval

Because **100% of retained KCC `QueryText` entries are Latin/English**, supporting a new language in **search** (not merely displaying answers) requires enough **non-`"Others"` crop/problem diversity** AND **Param 2 cross-lingual / same-script embeddings + multilingual BM25**:

| Language | Agronomic Non-`Others` Unique Q–A | Distinct Crops | Retrieval Readiness & Verdict |
| --- | ---: | ---: | --- |
| **Tamil (`ta`)** | `75,581` | `263` | **SUFFICIENT — Full Support Tier** (surpasses Marathi `62,831`; rich pest/disease/fertilizer coverage across 263 crops) |
| **Gujarati (`gu`)** | `51,809` | `261` | **SUFFICIENT — Full Support Tier** (strong cotton, groundnut, gram, cumin, chillies, sesame, wheat coverage across 261 crops) |
| **Punjabi (`pa`)** | `12,529` | `198` | **SUFFICIENT — Full Support Tier** (note: `95.6%` pre-dedup rows were repeated boilerplate; `12,529` unique agronomic pairs remain across 198 crops) |
| **Telugu (`te`)** | `10,901` *(+`12,921` AP bilingual code-mixed)* | `181` | **SUFFICIENT — Full Support Tier** (`10,901` pure Telugu agronomic pairs + `12,921` bilingual AP records if explicitly handled) |
| **Odia (`or`)** | `3,766` | `115` | **BORDERLINE / BETA** (`3,766` genuine crop pairs across `115` crops, concentrated in 2019; `37.5%` English chemical code-mixing; usable as smaller corpus tier with `not-sure` guard) |
| **Bengali (`bn`)** | `2,311` | `137` | **LIMITED / BETA** (~`2,311` agronomic pairs across `137` crops = ~`17` pairs/crop average; high recall gaps expected across unseen crops/problems; `Assamese` `308` separated cleanly) |
| **Kannada (`kn`)** | `1,479` | `135` | **INSUFFICIENT FOR FULL RETRIEVAL** (`1,479` non-`Others` records across `135` crops; top crop Maize has only `73` rows — high miss/"not sure" rate unless supplemented or marked unsupported/beta) |
| **Malayalam (`ml`) / Assamese (`as`) / Urdu (`ur`)** | `655` / `308` / `288` | `81` / `58` / `45` | **INSUFFICIENT** (kept out of supported search languages) |

### Additional Retrieval Findings for Phases 3–6
1. **Clean Filtering of `"Others"` Scheme / Thank-You Boilerplate:** Sampling `gu`/`ta`/`pa`/`or`/`kn` showed `PM-KISAN`, `Kisan Credit Card`, helpline/bank referrals, and `"thank you for calling"` messages clustered in `Crop == "Others"`. Filtering `"Others"` scheme-only boilerplate (or excluding/capping `Others`) is essential before building the multilingual index.
2. **BM25 Regional-Script Support Bug (`app/search.py` & `app/textutil.py`):** Currently `_is_devanagari(q)` (`0x0900..0x097F`) determines whether `word_search()` searches `bm25_ans` (answers) or `bm25` (`embed_text` = English questions). Non-Devanagari Indic queries (`ta`, `gu`, `pa`, `te`, `or`, `bn`, `kn`) currently hit `bm25` (English questions only!) and return **0 BM25 results**, AND `TOKEN` in `app/textutil.py` strips non-Devanagari vowel signs (`U+0980..U+0DFF`). Fixing both is required for fair multilingual BM25 and rank fusion.
3. **CRITICAL PARAM 2 API STATUS (`18:10 IST`):**
   - `config.json` specifies `"api_end_iso": "2026-12-17T18:00:00+05:30"`.
   - As of **`18:10 IST` on 17 Dec 2026**, `app.param2._api_ended()` now returns **`True`**, meaning `Embedder(backend="param2")` raises `ApiEnded("API access ended (17 Dec 2026 6 pm IST)")`.
   - Because `SUBMISSION_MODE=1` forbids `hash_standin` vectors and competition rules forbid bypassing `_api_ended()` or introducing another embedding model, **new Param 2 corpus vectors and new Param 2 query-cache vectors cannot be generated after `18:00 IST`**. Therefore, `data/corpus.jsonl` (`45,000` validated `mr`/`hi`/`en` records) and `data/vectors_000..004.npy` MUST remain intact to preserve the working Param 2 submission unless the Param 2 API window is officially extended.
