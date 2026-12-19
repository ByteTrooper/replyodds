# replyodds

What actually happens after you apply: the reply rate, the silence rate, your rank among the people who applied, and what the pay band looks like against what candidates ask for.

**Live page:** https://bytetrooper.github.io/replyodds/

## The problem

Every job tool reads the posting. None of them read the pipeline behind it. So a candidate sends an application into a black box and learns nothing: not whether this company answers anyone, not whether the last 190 applicants heard back, not whether they are competing with people who score above them on the employer's own ranking.

That data exists, inside the applicant tracking side of the platform, and it is invisible from the outside. This build reads it and puts it on one page: the funnel drawn to scale, every rate with its confidence interval, your position in the pool, and the pay band against the market's own ask.

## What it computes

| Number | How |
| --- | --- |
| Reply rate | `heard_back / applied`, with a Wilson 95 percent interval |
| Silence rate | `silence / applied`, where silence defaults to `applied - heard_back` |
| Your odds | reply rate times the chance of moving forward given a reply |
| Your rank | share of the applicant pool scoring below you, anonymised |
| Pay position | the posting's band against the median and p75 ask for the same skills |

Every rate carries its interval because these denominators are small. A company that answered 2 of 3 applications has not answered 67 percent of the time: the interval says 21 to 94, and the verdict says the sample is unproven. That is the whole discipline of the page.

## Run it in one command

```bash
python3 -m replyodds all
```

Reads `fixtures/example.json`, writes `docs/data.json` and `docs/index.html`. Python 3.10 or newer, standard library only.

Against the real server, with a key from the Techground brief page:

```bash
python3 -m replyodds live --job JOB_ID --token tg_...
```

## On stage, in ten seconds

Open the page, paste the key into the panel at the bottom, paste a job id from any hirist URL, press Fetch. The page calls `get_job`, `get_company`, and recomputes the funnel from the server's own numbers. The key stays in the tab's memory: no storage, no cookie, no log.

## Where the numbers come from

Every number on the page is real output from the hirist MCP, pulled once by `tools/pull_mcp.py` and committed
as `fixtures/hirist.json`. The key is read from `HIRIST_TOKEN` at pull time and is never written to a file, a
commit, a page or a log line. The page renders from the committed JSON with `tools/build_page.py`, so a judge
can rerun it and get the same page with no network and no key.

Jobs, skills, salaries and application outcomes are real. Company, institute and person names in that dataset
are fictional, and are shown as they came back.

## What is real, and what is not

- **The arithmetic is real and tested.** Wilson intervals, funnel rates, percentile, odds. `replyodds/stats.py`, 28 tests.
- **The page is real data now.** `fixtures/hirist.json` is actual MCP output. `fixtures/example.json` remains only as the unit-test fixture for the arithmetic, and is labelled as invented.
- **The tool names came from a public README, not from the server's docs.** `get_job`, `get_company`, `match_candidates_to_job` with `only_applicants`, `skill_market_insights`, from another attendee's techground build (github.com/Lokendra-egov/fairshot, read 19 December 2026). They have not been exercised against the live server from here, because the key is handed out at the venue door.
- **What was verified about the server:** it is reachable, it speaks JSON-RPC over HTTP, and a keyless request comes back with `{"code":-32001,"message":"Missing or invalid API key"}`. That was measured from a browser on the live page today, so the call path works and only the key is missing.
- **The applicant pool is anonymised by the server.** The page shows a score, a rank and an outcome, never a person. If the server ever returns identities, this page must not be used as it is.
- **No model call anywhere.**

## What this cannot do

It only knows what the platform knows. Companies that hire off their own site, referrals, and roles that never reach the board are invisible here. A good candidate can still be rejected for reasons no funnel records, and a bad pipeline can still hire well.

## Layout

```
replyodds/
  stats.py     Wilson intervals, funnel rates, percentile, odds
  mcp.py       the MCP client and the response shape it expects
  engine.py    one job, one company, one pool, one verdict
  render.py    one static page
  mcp_proxy.py a local proxy for when the browser is blocked cross-origin
  cli.py       build, render, live, mcp-proxy, all
fixtures/      the fixture, labelled
docs/          generated data.json and index.html (GitHub Pages)
tests/         28 tests, no network
```

## License

MIT. See `LICENSE`.
