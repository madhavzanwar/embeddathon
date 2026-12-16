> **Not used (16 Dec 2026):** Hugging Face refused to create the Space: "hosting Gradio and Docker Spaces on free cpu-basic requires a PRO subscription". The owner chose not to pay. The demo runs from a laptop instead: see `../LAPTOP_DEMO.md`. Kept for reference.

# Live demo on Hugging Face Spaces (free CPU tier)

Why this host (measured 15 Dec): the server needs about 490–800 MB RAM depending on vector length;
512 MB free tiers are too small. Hugging Face's free CPU Space has 16 GB. Cost: ₹0.

The Space holds only two small files (`Dockerfile`, `README.md` from this folder). Its Dockerfile downloads the
code and data from the public GitHub repo, branch `claude/lucid-gauss-4mwa90`, at build time. So the owner
creates the Space once; nothing is pushed to any other repository from this project.

## Once (owner, about 5 min)
1. huggingface.co → New Space. Name e.g. `kisan-sawal`. SDK: **Docker** (blank template). Hardware: **CPU basic (free)**.
   Visibility: public (judges must open it).
2. Files → Add file → Upload files: `deploy/hf_space/Dockerfile` and `deploy/hf_space/README.md` (replace the
   template README). Commit.
3. Settings → Variables and secrets → **New secret**: name `BHARATGEN_API_KEY`, value = the key. Only as a
   *secret* (never a plain variable, never in a file). Do this only once the key exists.
4. Wait for the build (a few minutes). Before API day the app runs in "word search only" mode and says so;
   the board's call counts work. That is the expected state until real vectors are pushed.

## After API day
1. Push the commit with the real vectors (`data/vectors_*.npy`) and prepared questions (`data/query_cache_*`) to GitHub.
2. Space → Settings → **Factory rebuild** (the build re-downloads the branch).
3. Check in a private window: no red or yellow banner; a Marathi, a Hindi and an English question; one "not sure"
   question; `/board`. `/api/status` should show `"backend": "param2"`, `"vectors_loaded": true`.

## Things to know (from Hugging Face's docs; re-check there)
- Free Spaces sleep after a period without visitors (48 h when last checked) and wake on the next visit,
  which takes a minute or two. Open the link yourself shortly before judging.
- The container runs as user 1000. Our Dockerfile already makes `logs/` writable for it (without that, every
  search failed with error 500 in the local test).
- After 17 Dec 6 pm IST the API ends: new typed questions can no longer be embedded. Prepared questions
  (`data/query_cache_*`, about 7,000) still get a real meaning search; others get word search + suggestions.
