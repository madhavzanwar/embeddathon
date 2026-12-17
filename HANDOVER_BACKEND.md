# Handover: UI → backend (written 16 Dec 2026)

> **Working document from planning and building (15–17 Dec 2026), kept as an honest record; parts are out of date.** Current state of the product: `README.md`; results: `EVALUATION.md`.

> **Status (backend side, 16 Dec): a, b and c are done.**
> - a: `answer_display` uses the single letters (ॲ, ऑ, आ); `answer` keeps the original; `embed_text` never contained
>   these, so the corpus fingerprint and vectors are unaffected. Word search treats both spellings as the same word.
> - b: `notice_code` exists, spelled as class names: `Prepared`, `Saved`, `ApiEnded`, `ApiUnavailable`, `RateLimited`,
>   `NotConfigured` (plus `notice_date` for `Prepared`/`Saved`). `app.js` has `T[lang].codes` with Marathi/Hindi text
>   for all of them (draft wording, owner to review); English falls back to `notice`.
> - c: board source is now a public name; `scripts/aggregate_calls.py` writes the same text.

From the UI/UX session to whoever owns the backend (`app/*.py`, `scripts/`, `data/`, `config.json`, `Dockerfile`).
The UI session changed only `app/static/` (plus a font credit line in `README.md`, and `TODO.md`). No backend file, API field, ranking, threshold or test was changed. All 161 tests pass.

Each item below is a **request**: the UI side has not made it and will not. The same items are in `TODO.md` under "UI requests".

---

## Request a. Standard "ॲ" in `answer_display`

**Problem (fact).** 669 of 45,000 answers write the Marathi letter ॲ as two characters, अ + ॅ (U+0905 U+0945), e.g. "अॅसिड", "अॅक्टरा". Browsers show this with a dotted circle (अ◌ॅ). Tested in headless Chromium with FreeSans and with Noto Sans Devanagari (the usual Android font): the dotted circle appears in both, so a font cannot fix it. Unicode's standard form is the single character ॲ (U+0972). Not yet checked on a real phone.

**Why the UI cannot do it.** `HANDOVER_UI.md` section 7: the UI must not alter answer text in JS.

**Proposed change.** In `scripts/clean_data.py`, `display_answer()`: replace `"अॅ"` with `"ॲ"` in the display text only. Keep `answer` (the original) unchanged. Then rebuild `data/corpus.jsonl`.
- Also used by `app/themes.py` (`example_answer` falls back to `answer_display`), so the board's theme cards get the fix too.
- Optional, same rule: `"अाॅ"` (अ + ा + ॅ) → `"ऑ"` (ऑ), if any exist.

**Check after.** `answer_display` has 0 rows containing `"अॅ"`; `answer` still has 669.

**Question for the backend side.** Does this change `embed_text` (and so the vectors)? If `embed_text` is built from `answer_display`, decide whether to apply it before embedding the corpus with Param 2. It is the same letter, so it should not hurt; but the corpus must be embedded after the change, not before.

---

## Request b. `notice_code` next to `notice` in `/api/search`

**Problem (fact).** When meaning search is down, the response carries `notice` as an English sentence (`EmbedError.user_message` in `app/param2.py`, or the saved-example text in `app/main.py`). A Marathi or Hindi farmer sees English.

**Proposed change.** Add one field, keep `notice` as it is:

```
notice_code: null | "not_configured" | "api_unavailable" | "rate_limited" | "api_ended" | "error" | "saved"
```

| Where | Code |
|---|---|
| `app/search.py` `search()`, `except EmbedError as e` | from the class: `NotConfigured` → `not_configured`, `ApiUnavailable` → `api_unavailable`, `RateLimited` → `rate_limited`, `ApiEnded` → `api_ended`, other `EmbedError` → `error` |
| `app/main.py` `/api/search`, saved example returned | `saved` |
| normal answer | `null` |

A `code` class attribute on each `EmbedError` subclass is probably the simplest way. Add a test in `tests/test_main.py` or `tests/test_search.py` for at least one code.

**What the UI will then do.** Show a Marathi/Hindi/English sentence per code (the owner reviews the wording); fall back to `notice` for an unknown code. Until then the UI keeps showing `notice` as now.

---

## Request c. Public source name on the board

**Problem (fact).** `/api/board` → `volumes.source` is `"data/raw/kcc_full (1000 parquet parts), KCC full archive"`, shown under the chart to officers. It is an internal path.

**Proposed change.** In `scripts/aggregate_calls.py` (line ~57, `out = {"source": ...}`), write a public name, for example:
`"Kisan Call Centre query archive, 2017–2021 (Hugging Face mirror AnmolNimmala0/kcc-farmer-query-transcripts, 1,000 parts)"`, or whatever matches the credit in `README.md` / `DATA.md`. Then regenerate `data/call_counts.json`, or edit its `source` field directly if regenerating is slow. The UI shows the field as it is; no UI change needed.

---

## Found while checking (resolved)

The `Dockerfile` did not copy `data/call_counts.json`, so a deployed board would have had no real call numbers. **Already fixed on the backend side in `7c0fecc`** (the Dockerfile copies it and `tests/test_dockerfile.py` checks every data file the server reads). Nothing to do.

---

## What the backend side should know about the UI changes

- **API:** no field renamed, none added, none removed. The UI still uses only `/api/search`, `/api/status`, `/api/board/options` and `/api/board`. It still works with `tier` = `sure` / `weak` / `none` / `uncalibrated`.
- **New static files** (served by the existing `/static` mount; the Dockerfile copies `app/`, so they ship):
  - `app/static/fonts/plus-jakarta-sans.woff2`, `noto-sans-devanagari.woff2`: self-hosted, subset, no CDN. SIL Open Font License 1.1; licence texts next to them; credit added to `README.md` Credits.
  - `app/static/logo.svg`: own drawing, also the tab icon.
- **No outside requests** from the pages (checked with Playwright: every request goes to our own server).
- **UI text** in Marathi and Hindi is still developer draft; owner to review. Items that would need new mr/hi wording are listed in `TODO.md` (steps 3, 4, 5).
