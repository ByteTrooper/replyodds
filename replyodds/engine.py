"""Turn a job, a company and an applicant pool into the answer a candidate wants:
what are my real odds, and what does this company do to people who apply.
"""

from . import stats


def analyze(job, company=None, pool=None, insights=None, candidate_score=None):
    counts = (job.get("funnel") or {})
    f = stats.funnel(counts)

    company_f = stats.funnel((company or {}).get("funnel") or {}) if company else None

    rank = None
    if pool:
        scores = [p.get("score") for p in (pool.get("applicants") or []) if isinstance(p.get("score"), (int, float))]
        mine = candidate_score if candidate_score is not None else pool.get("score")
        if scores and mine is not None:
            rank = {
                "yours": mine,
                "pool": len(scores),
                "percentile": stats.rank_percentile(scores, mine),
                "top_score": max(scores),
                "median_score": sorted(scores)[len(scores) // 2],
            }

    pay = None
    band = job.get("salary") or job.get("salary_range")
    market = (insights or {}).get("pay") if insights else None
    if band and market:
        low = band.get("min") if isinstance(band, dict) else None
        high = band.get("max") if isinstance(band, dict) else None
        if low and market.get("median_ask"):
            pay = {
                "band_low": low, "band_high": high,
                "market_median_ask": market["median_ask"],
                "market_p75_ask": market.get("p75_ask"),
                "below_median": low < market["median_ask"],
                "note": ("The band starts below what candidates in this skill set ask for on median."
                         if low < market["median_ask"] else
                         "The band starts at or above the median ask for this skill set."),
            }

    real_odds = None
    if f["n"]:
        move_given_reply = (f["moved_forward"] / f["heard_back"]) if f["heard_back"] else 0.0
        real_odds = {
            "value": stats.odds(f["reply_rate"], move_given_reply),
            "reply_rate": f["reply_rate"],
            "move_given_reply": round(move_given_reply, 3),
            "note": (f"{f['heard_back']} of {f['applied']} applicants heard back at all, and "
                     f"{f['moved_forward']} moved forward. Two rates multiplied is the honest "
                     "number, not a vibe."),
        }

    return {
        "job": {k: job.get(k) for k in ("id", "job_id", "title", "company", "location", "salary", "url")},
        "funnel": f,
        "company_funnel": company_f,
        "rank": rank,
        "pay": pay,
        "odds": real_odds,
        "verdict": verdict(f, rank, company_f),
    }


def verdict(f, rank, company_f):
    """One sentence, and the reason for it. Never a score with no sentence."""
    if f["n"] == 0:
        return {"label": "no data", "line": "Nobody has applied through this pipeline yet, so there is nothing to say."}
    if f["confidence"] == "too small to trust":
        return {"label": "unproven",
                "line": f"Only {f['n']} applications on record. That is not a rate, it is an anecdote."}
    if f["ghost_rate"] >= 0.8:
        return {"label": "likely silence",
                "line": f"{int(f['ghost_rate'] * 100)} percent of applicants never heard anything back."}
    if rank and rank["percentile"] is not None and rank["percentile"] >= 0.75:
        return {"label": "strong position",
                "line": "You score above three quarters of the people who actually applied."}
    if f["reply_rate"] >= 0.5:
        return {"label": "worth applying", "line": "This pipeline answers most people who apply."}
    return {"label": "thin odds",
            "line": f"Only {f['heard_back']} of {f['applied']} applicants heard back."}
