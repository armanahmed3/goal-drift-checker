# goal-drift-checker — Long-Horizon Agent Goal Plan Audit (Checkpoints, Stale Assumptions, Drift Score)

**Audit a long-horizon personal or agent goal plan for drift: overdue checkpoints, stale assumptions, current focus that no longer matches the original goal, missing kill criteria, passed review dates — scored 0–100 with an ON TRACK / DRIFTING / LOST verdict.**

Long-horizon agents and long-horizon humans fail the same way: not in one bad step, but by slow drift. Checkpoints slip, the assumption the plan rests on was last checked in October, this week's activity is about something else entirely, and nobody wrote kill criteria — so nothing ever forces a stop-or-change decision. This is the scheduled reality check.

## Features

- **Checkpoint health (30)** — checkpoints exist, are not overdue-incomplete, and "done" ones carry evidence
- **Assumption freshness (20)** — every recorded assumption re-checked within 30 days, stale ones named
- **Goal/focus alignment (25)** — keyword overlap between the original goal and current focus + activities; near-zero overlap is flagged as likely drift
- **Kill criteria (10), review date (10), success metric (5)** — the three forcing functions most plans skip
- **ON TRACK / DRIFTING / LOST verdict** with CI exit codes 0 / 1 / 2, so a weekly agent run can gate on it
- **Zero dependencies, no API keys, no network** — Python 3.9+ standard library only

## Quickstart

```bash
git clone https://github.com/armanahmed3/goal-drift-checker
cd goal-drift-checker

# Audit the bundled fictional drifted goal plan
python3 goal_drift_checker.py fixtures/clinic-agent-goal.json

# Machine-readable audit for a pipeline
python3 goal_drift_checker.py fixtures/clinic-agent-goal.json --json

# Run the tests (12 tests)
python3 -m unittest -v
```

Live demo (runs in your browser, nothing uploaded): https://huggingface.co/spaces/flexfitfury9/goal-drift-checker

## Example output

```text
Goal Drift Checker — LOST (28/100, as of 2026-12-28)
Goal: Launch an AI receptionist for dental clinics that books appointments and answers price questions on WhatsApp
Checkpoints: 3 (2 overdue) · stale assumptions: 1 · goal/focus overlap: 0%

- ⚠ checkpoint overdue and not done: "Working booking demo"
- ⚠ checkpoint overdue and not done: "First paying clinic"
- ⚠ stale assumption (not re-checked in 30 days): "Dental clinics in Karachi answer patients on WhatsApp"
- ⚠ current focus barely mentions the original goal (keyword overlap 0%) — likely drift
- ⚠ no kill criteria — nothing defines when to stop or change direction
- ⚠ review date 2026-12-01 already passed as of 2026-12-28
```

## Input format

```json
{"as_of": "2026-12-28",
 "goal": "Launch an AI receptionist for dental clinics",
 "current_focus": "Pilot with two clinics",
 "activities": ["Booking demo calls"],
 "success_metric": "3 paying clinics",
 "kill_criteria": "Stop if no paying clinic by March",
 "review_date": "2027-01-15",
 "checkpoints": [{"name": "Demo", "due": "2026-12-20", "status": "done", "evidence": "demo link"}],
 "assumptions": [{"text": "Clinics use WhatsApp", "last_checked": "2026-12-20"}]}
```

## Limitations (honest)

- Alignment is keyword overlap, not semantics: a legitimately reworded focus can score low, and keyword-stuffing the focus field games it. It is a prompt to look, not a judgement.
- Weights are defaults. A research goal and a revenue goal need different bars; read the flags.
- It cannot tell a good pivot from drift. If the goal changed on purpose, update the goal — the checker then guards the new one.

## Roadmap

- Snapshot diffing: score trend across weekly reviews
- Assumption expiry dates per assumption instead of a flat 30 days
- Embedding-based alignment as an optional mode

## GitHub topics to set

`ai-agents` `long-horizon` `goal-tracking` `agent-evals` `llmops` `productivity` `python` `ai-engineering` `automation` `personal-agent`

## Author

Built by **Arman Ahmed** (Karachi, Pakistan) — AI engineering: AI receptionists, chatbots, voice agents, MCP tooling and automation for clinics and service businesses. Open to remote AI roles and client projects: https://github.com/armanahmed3

## License

MIT — see [LICENSE](LICENSE).
