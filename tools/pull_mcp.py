"""Pull the real numbers from the hirist MCP.

    HIRIST_TOKEN=tg_... python3 tools/pull_mcp.py

Writes fixtures/hirist.json. The token is read from the environment and is never
written to a file, a log line or the page. This is the only script in the repo that
talks to the server; the page renders from the committed JSON.
"""
import json, os, urllib.request, urllib.error

URL = "https://www.hirist.com/hiristTechground/mcp"
TOKEN = os.environ["HIRIST_TOKEN"]
_S = {"sid": None, "id": 0}

def _post(payload):
    body = json.dumps(payload).encode()
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
         "MCP-Protocol-Version": "2025-06-18", "Authorization": "Bearer " + TOKEN}
    if _S["sid"]:
        h["Mcp-Session-Id"] = _S["sid"]
    req = urllib.request.Request(URL, data=body, headers=h, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            _S["sid"] = r.headers.get("Mcp-Session-Id") or _S["sid"]
            raw = r.read().decode("utf-8", "replace")
            ct = r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode()[:300]}")
    raw = raw.strip()
    if not raw:
        return {}
    if "event-stream" in ct or raw.startswith(("event:", "data:")):
        for line in raw.splitlines():
            if line.startswith("data:"):
                chunk = line[5:].strip()
                if chunk and chunk != "[DONE]":
                    return json.loads(chunk)
        return {}
    return json.loads(raw)

def rpc(method, params=None, notify=False):
    p = {"jsonrpc": "2.0", "method": method}
    if params is not None: p["params"] = params
    if not notify:
        _S["id"] += 1; p["id"] = _S["id"]
    r = _post(p)
    if notify: return None
    if "error" in r: raise RuntimeError(f"{method}: {r['error']}")
    return r.get("result", r)


def start():
    rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                       "clientInfo": {"name": "replyodds-pull", "version": "0.1"}})
    rpc("notifications/initialized", {}, notify=True)

def call(name, args):
    r = rpc("tools/call", {"name": name, "arguments": args})
    if isinstance(r, dict) and r.get("isError"):
        return {"__error": str(r.get("content"))[:300]}
    if isinstance(r, dict) and "structuredContent" in r:
        return r["structuredContent"]
    for b in (r.get("content") or []):
        if b.get("type") == "text":
            try: return json.loads(b["text"])
            except ValueError: return b["text"]
    return r


def main():
    import time
    start()
    rows = call("run_sql", {"sql": "SELECT status, COUNT(*) AS n FROM applications GROUP BY status"})
    top = call("run_sql", {"sql": (
        "SELECT j.id, j.title, j.applications_count, j.min_salary_lpa, j.max_salary_lpa, "
        "j.salary_disclosed, j.min_experience_yrs, j.max_experience_yrs, c.name AS company "
        "FROM jobs j LEFT JOIN companies c ON c.id=j.company_id "
        "WHERE j.status='active' AND j.applications_count > 300 "
        "ORDER BY j.applications_count DESC LIMIT 8")})["rows"]
    ids = [x["id"] for x in top]
    counts = call("run_sql", {"sql": (
        "SELECT job_id, status, COUNT(*) AS n FROM applications WHERE job_id IN ("
        + ",".join(str(i) for i in ids) + ") GROUP BY job_id, status")})["rows"]
    by_job = {}
    for row in counts:
        by_job.setdefault(str(row["job_id"]), {})[row["status"]] = row["n"]
    jobs = []
    for x in top:
        pool = call("match_candidates_to_job", {"job_id": x["id"], "only_applicants": True, "limit": 50})
        jobs.append({**x, "status_counts": by_job.get(str(x["id"]), {}),
                     "pool": {"job_skills": (pool or {}).get("job_skills"),
                              "applicants": [{"score": a.get("score"), "outcome": a.get("status") or a.get("outcome")}
                                             for a in ((pool or {}).get("results") or []) if isinstance(a, dict)]}})
    out = {"pulled_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "source": "hirist MCP (tools: run_sql, match_candidates_to_job, skill_market_insights, hiring_trends)",
           "platform": rows, "jobs": jobs,
           "insights": {"python_bengaluru": call("skill_market_insights", {"skill": "Python", "city": "Bengaluru"})},
           "trends": call("hiring_trends", {"top": 6})}
    with open("fixtures/hirist.json", "w") as f:
        json.dump(out, f, indent=1)
    print("wrote fixtures/hirist.json:", len(out["jobs"]), "jobs,", len(rows), "status rows")


if __name__ == "__main__":
    main()
