# LinkedIn post — goal-drift-checker (attach social-card.png)

Long-horizon agents rarely fail in one bad step. They drift.

Checkpoints slip. The assumption the plan rests on was last checked two months ago. This week's activity is about something else entirely. And nobody wrote kill criteria, so nothing ever forces a stop-or-change decision.

Built: goal-drift-checker — audit a long-horizon goal plan (an agent's or a human's) before drift becomes the strategy.

What it checks:
• Checkpoint health: overdue, incomplete, or "done" with no evidence
• Assumption freshness: anything not re-checked in 30 days is named
• Goal/focus alignment: does current activity still mention the original goal?
• Kill criteria, review date and success metric — the forcing functions most plans skip
• 0–100 score, ON TRACK / DRIFTING / LOST, CI exit codes for a weekly gate

The bundled fictional plan — an AI receptionist for dental clinics — scores 28/100 LOST: two checkpoints overdue, a stale WhatsApp assumption, 0% overlap between the goal and current focus (viral videos), no kill criteria, review date already passed.

12 tests passing, Python stdlib only, no API keys.

GitHub: https://github.com/armanahmed3/goal-drift-checker
Live demo: https://huggingface.co/spaces/flexfitfury9/goal-drift-checker

I build AI receptionists, chatbots, voice agents and agent tooling for clinics and service businesses, and I'm open to remote AI roles and client projects. If your long-running agent needs a reality check, message me.

#AIAgents #LongHorizon #AgentEvals #LLMOps #BuildInPublic
