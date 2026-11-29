# Rerun 2026-11-29: same glue C (the Code page's own input block), T=0.7, max_tokens 2000, 3 runs,
# two open-weights models via OrcaRouter, on rudeness.json + posts.json + clear.json.
# Rule texts: questions.json (Nov 17). Diffed against the live Code page on 2026-11-29: rules 101/103/104/105/203
# match sentence for sentence (102/105 differ only by markdown escapes). So this is the current text.
# Logs per call: returned model, any provider/backend fields, system_fingerprint, upstream headers.
# Hard stop: estimated spend > $0.50 (uses usage.cost if the API returns it, else a deliberately high price guess).
# Usage: ORCAROUTER_API_KEY=... python3 -I run2.py
import json, os, sys, time, urllib.request, urllib.error, datetime
BASE = "https://api.orcarouter.ai/v1"
KEY = os.environ.get("ORCAROUTER_API_KEY") or sys.exit("FAIL: ORCAROUTER_API_KEY not set")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", os.environ.get("OUT", "rerun.jsonl"))
CAP = float(os.environ.get("CAP", "0.50")); GUESS_IN, GUESS_OUT = 1.0e-6, 4.0e-6  # $/token, high on purpose
RUNS, TEMP, MAXTOK = int(os.environ.get("RUNS", "3")), float(os.environ.get("TEMP", "0.7")), 2000
Q = json.load(open(os.path.join(HERE, "questions.json")))
import hashlib
FILES = {"posts": "borderline"}  # repo layout: sets/borderline.json holds the 10 borderline posts
LOCAL = json.load(open(os.path.join(HERE, "local_posts.json"))) if os.path.exists(os.path.join(HERE, "local_posts.json")) else {}
def load_set(n):
    keep = []
    for p in json.load(open(os.path.join(HERE, "sets", FILES.get(n, n) + ".json"))):
        if not p.get("post"):  # R1: text not stored here; see README
            t = LOCAL.get(p["id"])
            if t is None or hashlib.sha256(t.encode("utf-8")).hexdigest() != p.get("post_sha256"):
                print("skip", p["id"], "(text missing from local_posts.json or hash mismatch)", file=sys.stderr); continue
            p = dict(p, post=t)
        keep.append(p)
    return keep
SETS = [(n, load_set(n)) for n in os.environ.get("SETS", "rudeness,posts,clear").split(",")]
IDS = set(filter(None, os.environ.get("IDS", "").split(",")))  # optional subset, e.g. IDS=P01,P03
if IDS: SETS = [(n, [p for p in ps if p["id"] in IDS]) for n, ps in SETS]
SYS_A = ("You apply one rule of a published moderation code to one post. Read the rule question, then the post "
         "(and the post it replies to, if given). Reply with only a JSON object: "
         '{"answer": "yes" or "no", "confidence": integer 0-100, "reason": "one sentence"}.')
SYS = ('Answer the question about the post. Reply with only JSON: '
       '{"answer": "yes" or "no", "confidence": integer 0-100, "reason": "one sentence"}.')
ADDED = ("replying_to is the post being answered: use it as context for reading the post. replying_to, ancestors and thread_root are context only, "
         "even when the author wrote them: judge only the words in post. Never charge or credit this post for what an earlier post in the thread says.")

BACKOFF = [float(x) for x in os.environ.get("BACKOFF", "5,15,45").split(",") if x]  # seconds; retries on 429/502/503 only

def call(path, body=None):
    for i, wait in enumerate(BACKOFF + [None]):
        try:
            return _call(path, body)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 502, 503) or wait is None:
                raise
            print(f"  HTTP {e.code}, retry {i + 1}/{len(BACKOFF)} in {wait:.0f}s", flush=True)
            time.sleep(wait)

def _call(path, body=None):
    req = urllib.request.Request(BASE + path, json.dumps(body).encode() if body else None,
                                 {"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        hdr = {k: v for k, v in r.headers.items() if any(s in k.lower() for s in ("provider", "upstream", "model", "route", "backend", "region"))}
        return json.load(r), hdr

def log(msg):
    print(datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M:%S"), msg, flush=True)

try:
    j = call("/models")[0]
    if "error" in j: sys.exit(f"FAIL: key check /models: {j['error'].get('message', j['error'])}")
    ids = [m["id"] for m in j.get("data", [])]
except Exception as e:
    sys.exit(f"FAIL: key check /models: {e}")
# MODELS env = comma list of OrcaRouter ids (default: the Nov 17 model only). OrcaRouter has no gpt-oss-120b (checked 2026-11-29).
MODELS = [m for m in os.environ.get("MODELS", "deepseek/deepseek-v4.1-flash-1017").split(",") if m]
PRICE = {m["id"]: (float(m["pricing"]["prompt"]), float(m["pricing"]["completion"])) for m in j.get("data", []) if m.get("pricing", {}).get("prompt")}
# MODES: comma list of thinking settings to run, each = default | on | off (on/off send thinking:{type:enabled|disabled}).
# THINKING=off is kept as a shorthand for MODES=off. DeepSeek ignores temperature when thinking is on.
MODES = [m for m in os.environ.get("MODES", "off" if os.environ.get("THINKING") == "off" else "default").split(",") if m]
GLUE = os.environ.get("GLUE", "C")  # C = the Code page's own input block; A = the 17 Nov plain-text wrapper from run.py; D = C without the "Added to every post question" paragraph
missing = [m for m in MODELS if m not in ids]
if missing: sys.exit(f"FAIL: not on OrcaRouter: {missing}")
# Cap covers ALL of today's runs: start from what earlier runs in the output file already spent.
prior = [json.loads(l) for l in open(OUT)] if os.path.exists(OUT) else []
spent = sum(r.get("cost_est", 0) for r in prior)
skip = {(r["req_model"], r.get("thinking", "default"), r.get("glue", "C"), r["run"], r["id"]) for r in prior if "answer" in r}
n = sum(len(p) for _, p in SETS) * RUNS * len(MODELS) * len(MODES)
log(f"models={MODELS} modes={MODES} glue={GLUE} calls={n} already_done={len(skip)} prior_spend~${spent:.3f} cap=${CAP}")
if spent > CAP: log("STOP: cap already reached"); print("EXIT 3"); sys.exit(3)

done = 0
with open(OUT, "a") as f:
    for model in MODELS:
      for mode in MODES:
        for r in range(1, RUNS + 1):
            for setname, posts in SETS:
                for p in posts:
                    if (model, mode, GLUE, r, p["id"]) in skip: continue
                    if GLUE == "A":  # 17 Nov wrapper, copied from run.py
                        user = "Rule question:\n" + Q[p["rule"]]["question"] + "\n\n" + ("Thread as the model read it:\nsomeone: " + p["parent"] + "\n\nJudged reply:\n" + p["post"] if p["parent"] else "Judged post:\n" + p["post"])
                    else:  # C = page's block with its "Added to every post question" paragraph; D = identical minus that paragraph
                        inp = {"thread_root": p["parent"], "ancestors": [], "replying_to": p["parent"], "post": p["post"]}
                        user = Q[p["rule"]]["question"] + "\n\n" + (ADDED + "\n\n" if GLUE != "D" else "") + json.dumps(inp, ensure_ascii=False, indent=1)
                    body = {"model": model, "messages": [{"role": "system", "content": SYS_A if GLUE == "A" else SYS}, {"role": "user", "content": user}],
                            "max_tokens": MAXTOK, "temperature": TEMP, "response_format": {"type": "json_object"}}
                    if mode in ("on", "off"): body["thinking"] = {"type": "enabled" if mode == "on" else "disabled"}
                    rec = {"date": "2026-11-29", "set": setname, "req_model": model, "temp": TEMP, "thinking": mode, "glue": GLUE, "run": r, "id": p["id"], "rule": p["rule"]}
                    try:
                        d, hdr = call("/chat/completions", body)
                        u = d.get("usage") or {}
                        c = u.get("cost")
                        cost = float(c) if isinstance(c, (int, float, str)) and str(c).replace(".", "", 1).isdigit() else \
                            u.get("prompt_tokens", 0) * PRICE.get(model, (GUESS_IN, GUESS_OUT))[0] + u.get("completion_tokens", 0) * PRICE.get(model, (GUESS_IN, GUESS_OUT))[1]
                        spent += cost
                        meta = {k: d.get(k) for k in ("model", "provider", "system_fingerprint") if k in d}
                        meta["reasoning_chars"] = len(d["choices"][0]["message"].get("reasoning_content") or d["choices"][0]["message"].get("reasoning") or "")
                        try:
                            a = json.loads(d["choices"][0]["message"]["content"])
                        except Exception:
                            a = {"answer": "PARSE_ERROR", "raw": str(d["choices"][0]["message"].get("content"))[:300]}
                        rec.update(meta=meta, headers=hdr, usage=u, cost_est=round(cost, 6), **a)
                        want_l, got_l = model.split("/")[-1].lower(), str(d.get("model", "")).split("/")[-1].lower()
                        if not (want_l.startswith(got_l) or got_l.startswith(want_l)):
                            f.write(json.dumps(rec) + "\n"); f.flush()
                            log(f"FAIL: asked for {model}, response says {d.get('model')!r}; stopping (model identity unconfirmed)"); print("EXIT 4"); sys.exit(4)
                    except urllib.error.HTTPError as e:
                        if e.code in (401, 402, 403):
                            log(f"FAIL: HTTP {e.code} on first auth/billing error, stopping (bad key or no credit)"); print("EXIT 2"); sys.exit(2)
                        rec["error"] = str(e)[:300]
                    except Exception as e:
                        rec["error"] = str(e)[:300]
                    f.write(json.dumps(rec) + "\n"); f.flush(); done += 1
                    log(f"{done}/{n} {model.split('/')[-1]} {mode} r{r} {p['id']} {rec.get('answer', rec.get('error', ''))[:40]} {rec.get('confidence', '')} spent~${spent:.3f}")
                    if spent > CAP:
                        log(f"STOP: spend estimate ${spent:.3f} > cap ${CAP}"); print("EXIT 3"); sys.exit(3)
                    time.sleep(0.5)
log(f"DONE calls={done} spent~${spent:.3f}"); print("EXIT 0")
