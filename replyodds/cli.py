"""Command line entry point.

    python -m replyodds build  --fixture fixtures/example.json --out docs/data.json
    python -m replyodds render --data docs/data.json --out docs/index.html
    python -m replyodds all
    python -m replyodds live   --job JOB_ID [--token tg_...]   # calls the MCP for real
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone

from . import engine, render as render_mod


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def cmd_build(args):
    raw = json.loads(_read(args.fixture))
    analysis = engine.analyze(raw.get("job") or {}, raw.get("company"), raw.get("pool"),
                              raw.get("insights"), candidate_score=(raw.get("pool") or {}).get("score"))
    data = {
        "label": raw.get("label", "fixture"),
        "fetched_at": raw.get("fetched_at"),
        "note": raw.get("note", ""),
        "analysis": analysis,
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    print(f"wrote {args.out}: reply {analysis['funnel']['reply_rate']}, "
          f"odds {analysis['odds']['value'] if analysis['odds'] else 'n/a'}, verdict {analysis['verdict']['label']}")
    return 0


def cmd_render(args):
    print(f"wrote {render_mod.render_to_file(json.load(open(args.data, encoding='utf-8')), args.out)}")
    return 0


def cmd_live(args):
    from .mcp import Client, MCPError
    client = Client(token=args.token)
    try:
        client.initialize()
        job = client.call("get_job", {"job_id": args.job})
        company = None
        name = job.get("company") or job.get("company_name") if isinstance(job, dict) else None
        if name:
            try:
                company = client.call("get_company", {"company": name})
            except MCPError:
                company = None
        analysis = engine.analyze(job if isinstance(job, dict) else {}, company)
    except MCPError as exc:
        print(f"hirist MCP unavailable: {exc}", file=sys.stderr)
        return 3
    if args.json:
        print(json.dumps({"job": job, "company": company, "analysis": analysis}, indent=1))
        return 0
    f = analysis["funnel"]
    print(f"{analysis['job']['title'] or args.job}")
    print(f"applied {f['applied']}, heard back {f['heard_back']} "
          f"({round(f['reply_rate']*100)}%, interval {round(f['reply_low']*100)} to {round(f['reply_high']*100)}%), "
          f"moved forward {f['moved_forward']}")
    print(f"verdict: {analysis['verdict']['label']}. {analysis['verdict']['line']}")
    return 0


def cmd_mcp_proxy(args):
    from .mcp_proxy import serve
    serve(port=args.port, mcp_url=args.url)
    return 0


def cmd_all(args):
    args.fixture = args.fixture or "fixtures/example.json"
    args.out = args.data or "docs/data.json"
    rc = cmd_build(args)
    if rc:
        return rc
    args.data = args.out
    args.out = args.page or "docs/index.html"
    return cmd_render(args)


def build_parser():
    p = argparse.ArgumentParser(prog="replyodds", description="What actually happens after you apply.")
    sub = p.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build", help="build the odds view from a fixture")
    b.add_argument("--fixture", required=True)
    b.add_argument("--out", required=True)
    b.set_defaults(func=cmd_build)

    r = sub.add_parser("render", help="render the page")
    r.add_argument("--data", required=True)
    r.add_argument("--out", required=True)
    r.set_defaults(func=cmd_render)

    l = sub.add_parser("live", help="fetch one job from the hirist MCP and analyze it")
    l.add_argument("--job", required=True)
    l.add_argument("--token")
    l.add_argument("--json", action="store_true")
    l.set_defaults(func=cmd_live)

    px = sub.add_parser("mcp-proxy", help="serve docs/ locally and proxy /mcp to hirist")
    px.add_argument("--port", type=int, default=8767)
    px.add_argument("--url")
    px.set_defaults(func=cmd_mcp_proxy)

    a = sub.add_parser("all", help="build then render")
    a.add_argument("--fixture")
    a.add_argument("--data")
    a.add_argument("--page")
    a.set_defaults(func=cmd_all)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)
