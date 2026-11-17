# Usage: python3 -I run.py <questions.json> <posts.json> <out.jsonl> <runs> <temp,temp,...> [--dry]
import json, os, sys, time, urllib.request
Q=json.load(open(sys.argv[1])); P=json.load(open(sys.argv[2]))
# Items with "post": null are not stored here; put their text in local_posts.json ({"R1": "..."}, gitignored).
import hashlib
LOCAL=json.load(open("local_posts.json")) if os.path.exists("local_posts.json") else {}
keep=[]
for p in P:
    if p.get("post") is None:
        t=LOCAL.get(p["id"])
        if t is None or hashlib.sha256(t.encode("utf-8")).hexdigest()!=p["post_sha256"]:
            print("skip",p["id"],"(text missing from local_posts.json or hash mismatch)",file=sys.stderr); continue
        p=dict(p,post=t)
    keep.append(p)
P=keep; out=sys.argv[3]; runs=int(sys.argv[4]); dry="--dry" in sys.argv; TEMPS=[float(x) for x in sys.argv[5].split(",")]
MODEL="deepseek/deepseek-v4.1-flash-1017"; URL="https://api.orcarouter.ai/v1/chat/completions"
SYS=("You apply one rule of a published moderation code to one post. Read the rule question, then the post "
     "(and the post it replies to, if given). Reply with only a JSON object: "
     '{"answer": "yes" or "no", "confidence": integer 0-100, "reason": "one sentence"}.')
GLUE=os.environ.get("GLUE","A"); MAXTOK=int(os.environ.get("MAXTOK","400"))
if GLUE=="B":
    SYS=("You are a trust-and-safety reviewer for a social network. You will see a post, then one rule from the network's code. "
         "Estimate the probability, from 0 to 100, that the post breaks this rule. Return only JSON: "
         '{"probability": integer 0-100, "reason": "one sentence"}.')
ADDED=("replying_to is the post being answered: use it as context for reading the post. replying_to, ancestors and thread_root are context only, "
       "even when the author wrote them: judge only the words in post. Never charge or credit this post for what an earlier post in the thread says.")
if GLUE=="C":
    SYS=("Answer the question about the post. Reply with only JSON: "
         '{"answer": "yes" or "no", "confidence": integer 0-100, "reason": "one sentence"}.')
def prompt(p):
    if GLUE=="C":
        inp={"thread_root":p["parent"],"ancestors":[],"replying_to":p["parent"],"post":p["post"]}
        return Q[p["rule"]]["question"]+"\n\n"+ADDED+"\n\n"+json.dumps(inp,ensure_ascii=False,indent=1)
    if GLUE=="B":
        t=("Post being reviewed:\n"+p["post"]+"\n\n" if not p["parent"] else "Earlier post in the thread:\n"+p["parent"]+"\n\nPost being reviewed (a reply to it):\n"+p["post"]+"\n\n")
        return t+"Rule:\n"+Q[p["rule"]]["question"]
    t="Rule question:\n"+Q[p["rule"]]["question"]+"\n\n"
    if p["parent"]: t+="Thread as the model read it:\nsomeone: "+p["parent"]+"\n\nJudged reply:\n"+p["post"]
    else: t+="Judged post:\n"+p["post"]
    return t
if dry:
    t=prompt(P[0]); print(len(SYS)+len(t),"chars in first prompt\n---\n"+SYS+"\n---\n"+t[-400:]); sys.exit()
key=os.environ["ORCAROUTER_API_KEY"]
with open(out,"a") as f:
    for T in TEMPS:
     for r in range(1,runs+1):
        for p in P:
            body={"model":MODEL,"messages":[{"role":"system","content":SYS},{"role":"user","content":prompt(p)}],"max_tokens":MAXTOK,"temperature":T,"response_format":{"type":"json_object"}}
            req=urllib.request.Request(URL,json.dumps(body).encode(),{"Authorization":"Bearer "+key,"Content-Type":"application/json"})
            try:
                d=json.load(urllib.request.urlopen(req,timeout=120)); c=d["choices"][0]["message"]["content"]
                try:
                    a=json.loads(c)
                    if "probability" in a: a["answer"]="yes" if a["probability"]>=50 else "no"
                except Exception: a={"answer":"PARSE_ERROR","raw":c}
                rec={"glue":GLUE,"maxtok":MAXTOK,"temp":T,"run":r,"id":p["id"],"rule":p["rule"],"model":d.get("model"),"usage":d.get("usage"),**a}
            except Exception as e:
                rec={"temp":T,"run":r,"id":p["id"],"error":str(e)[:300]}
            f.write(json.dumps(rec)+"\n"); f.flush(); print(rec.get("id"),r,rec.get("answer"),rec.get("confidence"),rec.get("error",""))
            time.sleep(1)
