# Kisan Sawal — past-answer finder for farmers (BharatGen Embeddathon 2026)

> **STATUS: OUTLINE / WORK IN PROGRESS.** The Param 2 API format is not implemented yet. Anything below marked TODO is not done. Nothing in this repo may be described as a Param 2 result until `data/vectors_meta.json` says `"backend": "param2"`.

## Timing disclosure
The published rules say building starts on 16 December 2026, 6 pm IST. **This project started on 15 December 2026** (first commits are timestamped 15 December, about 10:30 am IST, see `git log`) because the team WhatsApp group said the organisers allow building from 15 December, 9 am IST. The team later asked the organisers by phone and was told building from 15 December is allowed (**verbal confirmation only; no written record at the time of writing**). Work done before 6 pm on 16 December is: planning, repo skeleton, data cleaning, word search, screens, evaluation harness and a development stand-in. If the organisers say this is not allowed, that work should be discarded. Commit times are real and unedited.

## What it does
A farmer picks Marathi, Hindi or English, types a farm problem, and sees up to three real past answers from the Kisan Call Centre (KCC) to the same problem, each with the original question, crop, district, date and answer language. If the match is only fair, the cards are greyed with the helpline beside them; if nothing is close enough it says "we are not sure" and shows the KCC helpline 1800-180-1551. Past calls giving the same advice are merged into one card ("same advice in N past calls · years"), and crop/state chips narrow the results. A "words only" tab shows plain word search so the difference from meaning search is visible.

## Who it is for / the one thing they can do
Smallholder farmers (or helpers) on a phone: find what the call centre told others with the same problem, or be sent to the helpline. Phone-first, large text, three screens (Ask, Results, Not sure), no microphone.

## Multilingual Crop Names Across Indian Languages
![Illustration of onion names across multiple Indian languages and scripts](docs/assets/multilingual-onion-names.webp)

Farmers may refer to the same crop using different regional names and scripts. For example, onion may be written as 'pyaaz', 'onions', 'प्याज़' or 'कांदा'. This illustration highlights the importance of understanding regional crop terminology when designing a multilingual agricultural search experience.

*Note: The image above is an illustrative reference supplied by the project owner showing regional names for onion across multiple Indian languages and scripts (including English `Onions`, Hindi `प्याज़`, Tamil `வெங்காயம்`, Marathi `कांदा`, Gujarati `ડુંગળી`, Bengali `পেঁয়াজ`, Urdu `پیاز`, and other regional forms). It does not represent a screenshot of the current application: Kisan Sawal currently offers a manual Marathi, Hindi, or English interface selector and does **not** perform automatic translation, model-based language detection, or guaranteed synonym expansion across every language and script shown.*

## Every model call this product makes (TODO: fill counts at the end from `scripts/gen_readme_calls.py`)
Param 2 Embedding is the **only** AI model. No LLM, translation, OCR, voice, re-ranker, language-detection model or other embedding model is used. All calls go through one file, `app/param2.py`, and each attempt is logged (never the key; only counts, lengths, latency, status).

| # | Call | When | Input | Output | Count |
|---|---|---|---|---|---|
| 1 | Param 2 embed (documents) | once, offline, `scripts/embed_corpus.py` | 45,000 cleaned KCC "crop: question" strings (or a balanced first slice if the API is slow) | vectors saved to `data/vectors_*.npy` (shards under 40 MB each) | TODO |
| 2 | Param 2 embed (query) | each search | the user's typed question | 1 vector (compared locally with numpy) | TODO |
| 3 | Param 2 embed (evaluation) | `scripts/evaluate.py` | 84 draft questions, 16 out-of-scope questions, 450 held-out questions | vectors | TODO |
| 4 | Param 2 embed (prepared questions) | once, offline, before the API ends, `scripts/cache_queries.py` | 6,986 likely questions: 130 hand-written (mr/hi/en), 6,312 made by rule from crop × problem templates (`scripts/make_prepared.py`, only pairs KCC has ≥ 5 records on), the eval questions, 450 held-out KCC questions | query vectors saved to `data/query_cache_*`, used only when a live call is impossible | TODO |
| – | Anything else | never | – | – | 0 |

Measured from the call log (`logs/model_calls.jsonl`, written by `app/param2.py`; filled by `scripts/gen_readme_calls.py --write-readme`). Offline calls are counted on the machine that ran them; the live site makes 1 query call per meaning search.

<!-- MODEL-CALLS:START -->
| Purpose (kind) | Outcome | HTTP calls | Texts embedded |
|---|---|---|---|
| document | ApiUnavailable | 1 | 128 |
| document | ok | 729 | 91918 |
| query | ApiUnavailable | 85 | 1355 |
| query | ok | 2803 | 10509 |

Total Param 2 calls in this log: 3618 (counted 2026-12-16). Stand-in rows (not a model, excluded): 7066.
<!-- MODEL-CALLS:END -->

Not model calls: BM25 word search, cosine similarity, same-language preference, the "not sure" and "weak" cut-offs (two thresholds on the cosine score, chosen from labelled test queries; not a trained classifier), grouping of same advice (word overlap), looking up a prepared question's saved vector (exact text match) and suggesting prepared questions (shared words), the dose chip (number + unit pattern), crop/state filters, script-based language label of records.

## Architecture
![How Kisan Sawal works: offline, Param 2 turns 45,000 past KCC questions and answers into vectors once; live, Param 2 turns the farmer's question into a vector, numpy finds the closest past questions, and a cut-off decides sure / weak / not sure](docs/architecture.png)

Purple boxes are the only places Param 2 Embedding is called. Diagram sources: `docs/diagram/*.html` (render: `NODE_PATH=$(npm root -g) node docs/diagram/render.js`).

### Detailed workflow
![Detailed workflow: the 10 offline steps (clean, embed 45,000 records, prepared questions, test, calibrate, saved examples, check, deploy) and the live path of one question, including what happens when the Param 2 API is down or has ended](docs/workflow.png)

Browser (static HTML/JS) → FastAPI → `search.py` → BM25 + numpy cosine over saved vectors; query embedding via `app/param2.py`. No vector database. API key only on the server. If the API fails or has ended (17 Dec 6 pm IST), word search still works. 6,986 likely questions were turned into vectors by Param 2 before the API ended. If a typed question matches one exactly (ignoring spaces, capitals and end punctuation), the server still runs a real meaning search and says so on screen. If not, it borrows the vector of the closest prepared question when the crop agrees and the problem words match (word rules in `app/query_cache.py` and `app/agri_words.py`, no model), and the screen names the question used. Anything else gets word search plus a list of prepared questions to tap.

## Data
KCC records, Ministry of Agriculture & Farmers Welfare, Government of India, via data.gov.in, Government Open Data License – India (attribution required). Cleaned to 45,000 records (15,000 per language); all 45,000 are embedded with Param 2 as "crop: question" plus the answer (first 600 characters), chosen by a test fixed in advance (see `EVALUATION.md` section 3) (rule-based; records with mobile numbers, ID numbers, emails or links removed; a 16 Dec re-check still found about 47 records with landline numbers of government offices such as Krishi Vigyan Kendras and 2 with office email addresses, all public office contacts; see `DATA.md`). Details and limits: `DATA.md`.

## Evaluation
Full details: [`EVALUATION.md`](EVALUATION.md). Real Param 2 vectors, small samples, automatic "right answer" rule; human judgement pending.

- **Which text to embed:** "crop: question + answer" beat "crop: question" by 9 of 84 test questions on a 2,000-record sample (rule fixed in advance), mainly for Marathi; on held-out questions typed by KCC staff it did worse. Details and both sides in `EVALUATION.md`.
- **Meaning search, right answer in top 3:** English 88%, Hindi (Devanagari) 71%, Marathi (Devanagari) 53%; word search gets 88%, 76% and 82%. The app shows both lists side by side.
- **Romanised Marathi/Hindi:** weak for both methods (41% or less).
- **Off-topic vs farming questions:** median best score 0.60 vs 0.82; below 0.709 the app says "not sure" and shows the KCC helpline. Every other answer is shown with a warning for now (cut-offs to be set from human judgements).
- **Speed:** 0.45 to 0.77 s per search (median), including the Param 2 call; it depends on the API's response time.

## Limits and safety
Answers are 2012–2023 call-centre replies: may be outdated or unsafe. The app shows the date and tells farmers to confirm with a Krishi Vigyan Kendra or the helpline before spraying. Language labels are heuristic. Test questions are written by the developer, not farmers.

## Future Roadmap

### Future Roadmap: Voice-Assisted Agricultural Search
**Not implemented in the current competition submission.** As a post-competition accessibility enhancement, a future version of Kisan Sawal could allow farmers to interact using spoken language instead of having to type every agricultural question. Potential future capabilities include:

1. **Spoken agricultural questions** — letting farmers describe crop issues aloud.
2. **Regional language speech support** — allowing farmers to speak in their preferred regional language.
3. **Spoken responses explaining search results** — reading out past KCC answers and safety reminders for low-literacy users.
4. **Hands-free / low-typing assistance** — helping users who have difficulty typing on small mobile keyboards.
5. **Simple spoken navigation** — guiding users through Ask, Results, and helpline actions by voice.

**Competition compliance notice:** The current BharatGen Embeddathon 2026 competition rules explicitly prohibit voice input, browser speech recognition (`SpeechRecognition` / `webkitSpeechRecognition`), text-to-speech / speech synthesis, translation APIs, other AI models, and hidden model calls, and `scripts/check_submission.py` enforces this restriction. Accordingly, **no voice, microphone, speech-recognition, or text-to-speech functionality is implemented in the current build**; the application remains strictly text-based with Param 2 Embedding as the sole AI model. Any future voice assistant is strictly out of scope for the current submission and would require explicit organiser approval before implementation.

## Cost
₹0 to the team. The Param 2 API is provided by the organisers: about 393 API credits used by 16 Dec (292 for the current 45,000-record index), counted from our call log and matching the portal. Hosting: the owner's laptop with a free Cloudflare quick tunnel (`deploy/LAPTOP_DEMO.md`); Hugging Face Docker Spaces now need a paid plan, so they are not used. Each live search makes 1 Param 2 call of about 15–30 tokens.

## Run it yourself
Everything the app needs (cleaned records, Param 2 vectors, prepared questions) is in this repository.
```bash
git clone -b claude/lucid-gauss-4mwa90 https://github.com/madhavzanwar/embeddathon.git
cd embeddathon
pip install -r requirements.txt
export BHARATGEN_API_KEY=your-key-here      # Windows PowerShell: $env:BHARATGEN_API_KEY="your-key-here"
SUBMISSION_MODE=1 uvicorn app.main:app --port 8000
```
Open http://localhost:8000 (search) and http://localhost:8000/board (officer board). The key is read only from the
environment variable; never put it in a file in this repository. Without a key, or after 17 Dec 2026 6 pm IST, the
app still runs: word search, prepared questions and saved examples. Public demo link from a laptop: see `deploy/LAPTOP_DEMO.md`.

Development only (stand-in, NOT Param 2; shows a red banner, refused when `SUBMISSION_MODE=1`):
`EMBED_BACKEND=hash_standin python scripts/embed_corpus.py`, then
`EMBED_BACKEND=hash_standin VECTORS_DIR=data/standin uvicorn app.main:app`.

## Credits
KCC data: Government of India (GODL-India). Diagrams: drawn in code with rough.js (Preet Shihn, MIT, licence in `docs/diagram/vendor/`) and the app's Plus Jakarta Sans font (credited in this paragraph). Open-source libraries: FastAPI, uvicorn, numpy, httpx, pandas, pyarrow. Fonts (self-hosted, subset, no CDN): Plus Jakarta Sans (The Plus Jakarta Sans Project Authors) and Noto Sans Devanagari (The Noto Project Authors), both SIL Open Font License 1.1; licence texts in `app/static/fonts/`. Coding assisted by an AI coding tool (allowed by the rules). No code copied from other projects.
