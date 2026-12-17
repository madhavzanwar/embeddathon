# Demo only (not part of the product): run from the repo root with SUBMISSION_MODE=1 and no key.
# Demo only: runs the real app with the API-end clock forced to "ended" (no key is given either).
import sys, uvicorn
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2]))
import app.param2 as P
P._api_ended = lambda: True
import app.main as M
M._api_ended = P._api_ended
uvicorn.run(M.app, host="127.0.0.1", port=8001, log_level="warning")
