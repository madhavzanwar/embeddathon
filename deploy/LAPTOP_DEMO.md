# Live demo from a laptop, with a free Cloudflare tunnel

Why: Hugging Face now requires a paid PRO plan for Docker Spaces (checked 16 Dec 2026, see `hf_space/SETUP.md`).
This way costs ₹0. The app runs on the owner's laptop, and Cloudflare's free "quick tunnel" gives it a public
https link. No account is needed.

**Limits:**
- The link works only while the laptop is on and both programs are running.
- The link changes every time the tunnel restarts.
- Cloudflare describes quick tunnels as meant for testing, with no uptime guarantee.

## Once
1. Install Python 3.11 or newer and Git. The app needs about 1 GB of free RAM; the download is about 470 MB.
2. Install cloudflared.
   - Windows: `winget install --id Cloudflare.cloudflared`
   - Mac: `brew install cloudflared`
   - Linux: the package from https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/
3. Get the code:
```bash
git clone --depth 1 -b claude/lucid-gauss-4mwa90 https://github.com/madhavzanwar/embeddathon.git
```
```bash
cd embeddathon
```
```bash
python -m pip install -r requirements.txt
```

## Each time (two terminals)

**Terminal 1: the app.** Type the key yourself; never save it in a file in the repo.

Windows PowerShell:
```bash
$env:BHARATGEN_API_KEY="your-key-here"; $env:SUBMISSION_MODE="1"; python -m uvicorn app.main:app --port 8000
```
Mac or Linux:
```bash
export BHARATGEN_API_KEY=your-key-here
```
```bash
SUBMISSION_MODE=1 python3 -m uvicorn app.main:app --port 8000
```
Wait until it prints "Application startup complete" (about 20 seconds; it loads 45,000 records).
Check it at http://localhost:8000.

**Terminal 2: the tunnel**
```bash
cloudflared tunnel --url http://localhost:8000
```
It prints a link like `https://some-words.trycloudflare.com`. That is the public link: open it on your phone and
share it with judges.

## Before showing it
- Run `git pull` to get the latest code and data, then restart Terminal 1.
- On the phone, open the link and try one Marathi, one Hindi and one English question, plus "आज क्रिकेट सामन्याचा
  स्कोअर काय आहे" (it should say "not sure"). Also open `/board`.
- `<link>/api/status` should show `"backend":"param2"` and `"records":45000`.

## Good to know
- Every search through the link makes one Param 2 call with your key, so anyone with the link uses your API budget.
  Share it only with judges.
- After 17 Dec 2026 6 pm IST the API ends. The app keeps working: word search, 7,018 prepared questions (typed questions close to one of them borrow its vector, and the screen says which) and saved
  examples. It says so on screen.
- To stop, press Ctrl+C in both terminals.
