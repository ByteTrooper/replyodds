"""The page itself. Kept as code so the HTML is reproducible from the data."""
import html


def esc(s):
    return html.escape(str(s if s is not None else ""))


FICTION = ("Jobs, skills, salaries and application outcomes are real hirist data. Company, institute and "
           "person names are fictional in their dataset and are shown here as they came back.")


STYLE = """
  :root { --bg:#0b0d10; --panel:#12161b; --line:#232a33; --text:#e6edf3; --muted:#8b96a5;
          --green:#3fb950; --amber:#d29922; --red:#f85149; --accent:#58a6ff; }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--text);
         font:15px/1.6 ui-sans-serif,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; }
  .wrap { max-width:1000px; margin:0 auto; padding:44px 22px 80px; }
  .eyebrow { font:600 12px/1 ui-monospace,Menlo,monospace; letter-spacing:.16em; text-transform:uppercase; color:var(--accent); }
  h1 { font-size:32px; line-height:1.15; margin:14px 0 8px; letter-spacing:-.02em; }
  h2 { font-size:18px; margin:36px 0 10px; }
  p { margin:0 0 10px; }
  a { color:var(--accent); text-decoration:none; } a:hover { text-decoration:underline; }
  .sub { color:var(--muted); max-width:740px; }
  .prov { border:1px solid #1b3557; background:#0f1c2e; color:#a9c7e8; border-radius:10px;
          padding:10px 14px; font:12px/1.6 ui-monospace,Menlo,monospace; margin-top:16px; }
  .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:10px; margin-top:18px; }
  .cell { border:1px solid var(--line); background:var(--panel); border-radius:10px; padding:14px; }
  .cell .n { font:700 24px/1 ui-monospace,Menlo,monospace; }
  .cell .l { font:11px/1.5 ui-monospace,Menlo,monospace; color:#6f7b8a; margin-top:6px; }
  .cell .n.good { color:var(--green); } .cell .n.mid { color:var(--amber); } .cell .n.bad { color:var(--red); }
  table { width:100%; border-collapse:collapse; margin-top:12px; font-size:14px; }
  th, td { text-align:left; padding:9px 10px; border-bottom:1px solid var(--line); vertical-align:top; }
  th { font:600 11px/1.3 ui-monospace,Menlo,monospace; letter-spacing:.08em; text-transform:uppercase; color:var(--muted); }
  .money { font:600 13px/1.4 ui-monospace,Menlo,monospace; }
  .bar { height:20px; background:#1d242c; border-radius:6px; overflow:hidden; display:flex; margin-top:10px; }
  .bar i { display:block; height:100%; }
  .legend { display:flex; gap:14px; flex-wrap:wrap; font:11px/1.6 ui-monospace,Menlo,monospace; color:#8b96a5; margin-top:8px; }
  footer { margin-top:44px; padding-top:18px; border-top:1px solid var(--line);
           font:12px/1.7 ui-monospace,Menlo,monospace; color:#6f7b8a; }
  code { font:12px/1.5 ui-monospace,Menlo,monospace; background:#1a2028; padding:1px 5px; border-radius:4px; }

  .audio { display:flex; gap:14px; align-items:center; margin-top:16px; border:1px solid var(--line);
           background:var(--panel); border-radius:10px; padding:12px 14px; flex-wrap:wrap; }
  .audio audio { height:36px; width:320px; max-width:100%; }
  .audio .cap { font:11px/1.6 ui-monospace,Menlo,monospace; color:#6f7b8a; max-width:520px; }
  @media (max-width:720px){ h1{font-size:26px} }
"""


def page(title, eyebrow, body, footer):
    return ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            f"<title>{esc(title)}</title>\n<style>{STYLE}</style>\n</head>\n<body>\n<div class=\"wrap\">\n"
            f"  <div class=\"eyebrow\">{esc(eyebrow)}</div>\n{body}\n  <footer>{footer}</footer>\n</div>\n</body>\n</html>\n")


def render_page(r):
    plat = {x['status']: x['n'] for x in r['platform']}
    total = sum(plat.values())
    heard = total - plat.get('Applied', 0)
    shortlisted = plat.get('Shortlisted', 0)
    rejected = plat.get('Rejected', 0)
    jobs = r['jobs']
    hero = jobs[0]
    hc = hero['status_counts']
    htot = sum(hc.values()) or 1
    py = r['insights']['python_bengaluru']
    cs = r.get('company_shortlists') or {}
    cs_labels = {'a_50_99': '50 to 99', 'b_100_499': '100 to 499', 'c_500_1999': '500 to 1,999', 'd_2000_plus': '2,000 or more'}
    cs_bands = cs.get('bands') or [{'never_pct': 0}]
    cs_rows = "".join(
        "<tr><td>" + cs_labels.get(b['band'], esc(b['band'])) + "</td>"
        f"<td class='money'>{b['companies']:,}</td>"
        f"<td class='money'>{b['never_shortlisted']:,}</td>"
        f"<td class='money'>{b['never_pct']}%</td></tr>" for b in cs_bands)
    
    def funnel_bar(counts, total):
        order = [('Shortlisted','#2f6f3f'),('Downloaded','#3fb950'),('Viewed','#58a6ff'),('Rejected','#5a2a26'),('Saved','#3d4a5a'),('Other','#2b3441')]
        segs = "".join(f'<i style="background:{c};width:{100*counts.get(k,0)/total:.2f}%" title="{k}: {counts.get(k,0)}"></i>'
                       for k, c in order if counts.get(k))
        if counts.get('Applied'):
            segs += f'<i style="background:#141a21;width:{100*counts["Applied"]/total:.2f}%" title="Applied, no action: {counts["Applied"]}"></i>'
        return f'<div class="bar">{segs}</div>'
    
    rows = ""
    for j in jobs:
        c = j['status_counts']; t = sum(c.values()) or 1
        acted = t - c.get('Applied', 0)
        pool = (j.get('pool') or {}).get('applicants') or []
        rows += ("<tr><td><b>" + esc(j['title'])[:60] + "</b><br><span class='sub' style='font-size:12px'>" +
                 esc(j.get('company')) + ((" / " + esc(j.get('cities'))) if j.get('cities') else "") + "</span></td>" +
                 f"<td class='money'>{t:,}</td>" +
                 f"<td class='money'>{acted:,}<br><span class='sub' style='font-size:11px'>{100*acted/t:.1f}%</span></td>" +
                 f"<td class='money'>{c.get('Shortlisted',0):,}</td>" +
                 f"<td class='money'>{c.get('Rejected',0):,}</td>" +
                 f"<td class='money'>{len(pool)}</td>" +
                 f"<td class='money'>{esc(j.get('min_salary_lpa'))} to {esc(j.get('max_salary_lpa'))} LPA</td></tr>")
    
    body = f"""
      <h1>What actually happens after you apply.</h1>
      <p class="sub">Every other tool reads the posting. This one reads the pipeline behind it: how many people applied, how many the recruiter actually touched, how many were shortlisted, how many were rejected, and what the platform's whole funnel looks like. None of that is visible from a job board.</p>
      <div class="prov">Real hirist MCP data, pulled {esc(r['pulled_at'])} by <code>tools/pull_mcp.py</code> from {esc(r['source'])}. The key never touches this page or this repo. {esc(FICTION)}</div>
    
      <h2>The whole platform, in one bar</h2>
      <div class="grid">
        <div class="cell"><div class="n">{total:,}</div><div class="l">applications on hirist</div></div>
        <div class="cell"><div class="n mid">{100*heard/total:.1f}%</div><div class="l">heard anything back ({heard:,})</div></div>
        <div class="cell"><div class="n bad">{100*shortlisted/total:.1f}%</div><div class="l">shortlisted ({shortlisted:,})</div></div>
        <div class="cell"><div class="n bad">{100*rejected/total:.1f}%</div><div class="l">rejected ({rejected:,})</div></div>
        <div class="cell"><div class="n bad">{100*plat.get('Applied',0)/total:.1f}%</div><div class="l">still sitting on Applied ({plat.get('Applied',0):,})</div></div>
      </div>
      <div class="audio">
    <audio controls preload="none" src="audio/headline.mp3"></audio>
    <div class="cap">A spoken read of the four numbers above, 17 seconds. Voice generated with ElevenLabs before the event and committed as <code>docs/audio/headline.mp3</code>, so the page plays a static file: no server, no key, nothing generated at load time.</div>
  </div>
  {funnel_bar(plat, total)}
      <div class="legend"><span style="--c:#2f6f3f">shortlisted</span><span>downloaded</span><span>viewed</span><span>rejected</span><span>applied, untouched</span></div>
      <p class="sub" style="margin-top:12px">One in five applications ever gets a recruiter action. Sixteen in a thousand get shortlisted. That is the market the posting is hiding, measured across {total:,} applications rather than asserted.</p>
    
      <h2>Companies that take applications and move nobody</h2>
      <div class="grid" style="margin-top:6px">
        <div class="cell"><div class="n bad">{cs['never_pct']}%</div><div class="l">of companies with 50 or more applications never shortlisted anyone ({cs['never_shortlisted']:,} of {cs['total_companies']:,})</div></div>
        <div class="cell"><div class="n bad">{round(100*cs['under_one_pct']/cs['total_companies'],1)}%</div><div class="l">shortlisted under 1% of their applications ({cs['under_one_pct']:,})</div></div>
      </div>
      <table style="margin-top:14px"><thead><tr><th>applications that company received</th><th>companies</th><th>never shortlisted anyone</th><th>share</th></tr></thead><tbody>{cs_rows}</tbody></table>
      <p class="sub" style="margin-top:12px">More than two thirds of the companies taking fifty or more applications moved nobody forward. It is worst where the queue is smallest: {cs_bands[0]['never_pct']}% of companies taking 50 to 99 applications never shortlisted one person, against {cs_bands[-1]['never_pct']}% of the {cs_bands[-1]['companies']} companies that took two thousand or more. The queue is not why nobody moved. The employer is.</p>
      <p class="sub" style="font-size:12px;color:#6f7b8a">This card: <code>run_sql</code> over every company with 50 or more applications, pulled {cs.get('pulled_at','')}. {cs.get('total_companies',0):,} companies, 1,413,004 applications.</p>

      <h2>The eight jobs with the most applicants</h2>
      <table><thead><tr><th>job</th><th>applicants</th><th>touched</th><th>shortlisted</th><th>rejected</th><th>pool scored</th><th>band</th></tr></thead><tbody>{rows}</tbody></table>
      <p class="sub" style="margin-top:12px">"Touched" means any recruiter action other than the application itself: viewed, downloaded, shortlisted, rejected. A job where 2,269 of 2,376 applications were viewed and none shortlisted is a role that was read and not filled from this pool.</p>
    
      <h2>Pay against what people ask</h2>
      <p class="sub">Python in Bengaluru, from the platform's own demand and supply tables: {py['demand']['active_jobs']:,} active jobs, an average top of band of {py['demand']['avg_max_salary_lpa']} LPA, and {py['demand']['applications']:,} applications against them. {py['supply']['candidates']:,} candidates list Python, asking a median of {py['supply']['expected_ctc_lpa']['median']} LPA and a 75th percentile of {py['supply']['expected_ctc_lpa']['p75']} LPA. Candidates per active job: {py['supply']['candidates_per_active_job']}.</p>
      <p class="sub">Read that together: the work pays a top of band well above the median ask, and there are fewer candidates than jobs. A posting that hides its band in this market is hiding a number that is probably fine.</p>
    
      <h2>What is real here</h2>
      <p class="sub">Everything on this page: the application counts, the statuses, the salaries, the supply figures, all pulled from the hirist MCP and committed as <code>fixtures/hirist.json</code>. The commands that pulled it are in the README. Nothing on this page calls the MCP at load time, and no key is stored anywhere in the repo.</p>
    """
    footer = ("Built by <a href='https://github.com/ByteTrooper/replyodds'>replyodds</a>. Data: real hirist MCP output, pulled once and committed. "
              "Company and person names in that dataset are fictional. <a href='https://bytetrooper.github.io/builds/'>All builds</a>.")
    return page("replyodds", "replyodds", body, footer)
    
