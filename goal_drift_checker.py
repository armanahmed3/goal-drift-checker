#!/usr/bin/env python3
"""Goal Drift Checker — long-horizon goal plan audit.

Long-horizon personal and business agents rarely fail in one step. They
drift: checkpoints slip, assumptions go stale, current activity stops
resembling the original goal, and nobody wrote down kill criteria or a
review date — so nothing ever forces a stop-or-change decision.

This tool audits a goal plan for checkpoint health, assumption freshness,
alignment between the original goal and current focus, kill criteria,
review date and success metric.

Verdicts: ON TRACK / DRIFTING / LOST. CI exit codes 0 / 1 / 2.
Python standard library only. No API keys, no network.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date

STOPWORDS = {"the", "and", "for", "with", "that", "this", "from", "into",
             "your", "you", "are", "will", "all", "any", "per", "via",
             "goal", "plan", "build", "make", "get", "new"}
STALE_ASSUMPTION_DAYS = 30


def _parse_date(value):
    try:
        return date.fromisoformat(str(value)[:10])
    except (ValueError, TypeError):
        return None


def _keywords(text) -> set:
    return {w for w in re.findall(r"[a-z]{3,}", str(text).lower())
            if w not in STOPWORDS}


def audit_goal(payload: dict, today: date | None = None) -> dict:
    as_of = _parse_date(payload.get("as_of")) or today or date.today()
    goal = str(payload.get("goal") or "")
    flags, score = [], 0

    # Checkpoints (30): exist, not overdue-incomplete, done ones evidenced.
    checkpoints = [c for c in (payload.get("checkpoints") or [])
                   if isinstance(c, dict)]
    overdue, unevidenced_done = [], []
    if not checkpoints:
        flags.append("no checkpoints — a long-horizon plan with no "
                     "checkpoints cannot be caught drifting")
    else:
        healthy = 0
        for c in checkpoints:
            due = _parse_date(c.get("due"))
            done = str(c.get("status") or "").lower() in (
                "done", "complete", "completed")
            if done and not c.get("evidence"):
                unevidenced_done.append(str(c.get("name") or "(unnamed)"))
            elif not done and due and due < as_of:
                overdue.append(str(c.get("name") or "(unnamed)"))
            else:
                healthy += 1
        score += 30 * healthy / len(checkpoints)
    for name in overdue:
        flags.append(f"checkpoint overdue and not done: \"{name}\"")
    for name in unevidenced_done:
        flags.append(f"checkpoint marked done with no evidence: \"{name}\"")

    # Assumptions (20): recorded and re-checked recently.
    assumptions = [a for a in (payload.get("assumptions") or [])
                   if isinstance(a, dict)]
    stale = []
    if not assumptions:
        flags.append("no assumptions recorded — the plan rests on things "
                     "nobody wrote down")
    else:
        fresh = 0
        for a in assumptions:
            checked = _parse_date(a.get("last_checked"))
            if checked is None or (as_of - checked).days > STALE_ASSUMPTION_DAYS:
                stale.append(str(a.get("text") or "(unnamed assumption)"))
            else:
                fresh += 1
        score += 20 * fresh / len(assumptions)
    for text in stale:
        flags.append(f"stale assumption (not re-checked in "
                     f"{STALE_ASSUMPTION_DAYS} days): \"{text}\"")

    # Alignment (25): current focus/activities still mention the goal.
    goal_words = _keywords(goal)
    focus_text = " ".join([str(payload.get("current_focus") or "")]
                          + [str(a) for a in payload.get("activities") or []])
    focus_words = _keywords(focus_text)
    overlap = (len(goal_words & focus_words) / len(goal_words)
               if goal_words else 0)
    score += 25 * min(1.0, overlap * 2)  # half the goal keywords = full marks
    if not goal:
        flags.append("no original goal recorded — drift from what?")
    elif overlap < 0.2:
        flags.append("current focus barely mentions the original goal "
                     f"(keyword overlap {overlap:.0%}) — likely drift")
    elif overlap < 0.35:
        flags.append(f"current focus only partly matches the goal "
                     f"(keyword overlap {overlap:.0%})")

    # Kill criteria (10), review date (10), success metric (5).
    if str(payload.get("kill_criteria") or "").strip():
        score += 10
    else:
        flags.append("no kill criteria — nothing defines when to stop "
                     "or change direction")
    review = _parse_date(payload.get("review_date"))
    if review is None:
        flags.append("no review date — nobody is scheduled to re-check "
                     "this plan")
    elif review < as_of:
        flags.append(f"review date {review.isoformat()} already passed "
                     f"as of {as_of.isoformat()}")
        score += 3
    else:
        score += 10
    if str(payload.get("success_metric") or "").strip():
        score += 5
    else:
        flags.append("no success metric — 'working' is undefined")

    score = max(0, min(100, round(score)))
    verdict = ("ON TRACK" if score >= 80
               else "DRIFTING" if score >= 55 else "LOST")
    return {"score": score, "verdict": verdict, "as_of": as_of.isoformat(),
            "goal": goal, "flags": flags,
            "checkpoints": len(checkpoints), "overdue": overdue,
            "stale_assumptions": stale,
            "goal_focus_overlap": round(overlap, 3)}


def render_report(result: dict) -> str:
    lines = [f"Goal Drift Checker — {result['verdict']} "
             f"({result['score']}/100, as of {result['as_of']})",
             f"Goal: {result['goal'] or '(none recorded)'}",
             f"Checkpoints: {result['checkpoints']} "
             f"({len(result['overdue'])} overdue) · stale assumptions: "
             f"{len(result['stale_assumptions'])} · goal/focus overlap: "
             f"{result['goal_focus_overlap']:.0%}", ""]
    lines += [f"- ⚠ {f}" for f in result["flags"]] or \
        ["- No drift signals found. Keep the review date."]
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plan", help="JSON goal plan file")
    parser.add_argument("--json", action="store_true",
                        help="machine-readable audit instead of the report")
    args = parser.parse_args(argv)
    with open(args.plan, encoding="utf-8") as fh:
        result = audit_goal(json.load(fh))
    print(json.dumps(result, indent=2) if args.json else render_report(result))
    return {"ON TRACK": 0, "DRIFTING": 1, "LOST": 2}[result["verdict"]]


if __name__ == "__main__":
    sys.exit(main())
