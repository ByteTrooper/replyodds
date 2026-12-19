"""The arithmetic. Small numbers, so every rate carries its interval.

A company that answered 2 of 3 applications has not answered 67 percent of the
time; it has answered somewhere between 21 and 94 percent of the time. Printing
the point estimate alone is how a dashboard lies with a straight face.
"""

import math


def wilson(successes, total, z=1.96):
    """Wilson score interval for a proportion. Returns (low, high, point)."""
    if total <= 0:
        return 0.0, 0.0, 0.0
    p = successes / total
    denom = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / denom
    margin = z * math.sqrt((p * (1 - p) + z * z / (4 * total)) / total) / denom
    return max(0.0, centre - margin), min(1.0, centre + margin), p


def funnel(counts):
    """Rates and intervals from an application funnel."""
    applied = int(counts.get("applied") or 0)
    heard = int(counts.get("heard_back") or 0)
    moved = int(counts.get("moved_forward") or 0)
    rejected = int(counts.get("rejected") or 0)
    silence = counts.get("silence")
    if silence is None:
        silence = max(0, applied - heard)
    lo, hi, point = wilson(heard, applied)
    mlo, mhi, mpoint = wilson(moved, applied)
    return {
        "applied": applied,
        "heard_back": heard,
        "moved_forward": moved,
        "rejected": rejected,
        "silence": silence,
        "reply_rate": round(point, 3),
        "reply_low": round(lo, 3),
        "reply_high": round(hi, 3),
        "move_rate": round(mpoint, 3),
        "move_low": round(mlo, 3),
        "move_high": round(mhi, 3),
        "ghost_rate": round(silence / applied, 3) if applied else 0.0,
        "n": applied,
        "confidence": confidence_label(applied),
    }


def confidence_label(n):
    if n >= 100:
        return "strong"
    if n >= 30:
        return "fair"
    if n >= 10:
        return "thin"
    return "too small to trust"


def rank_percentile(scores, yours):
    """Where a score sits among a pool. 1.0 means top."""
    if not scores:
        return None
    below = sum(1 for s in scores if s < yours)
    return round(below / len(scores), 3)


def odds(reply, move_given_reply):
    """Chance of a real conversation, as the product of two rates."""
    return round(reply * move_given_reply, 4)
