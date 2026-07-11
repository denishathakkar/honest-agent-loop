---
name: activity-dashboard
description: Use when the user wants a personal dashboard of their own computer/AI usage — laptop active time, app usage, AI assistant sessions, or token/cost consumption. Turns raw exported logs (screen-time export, Claude Code / Anthropic Console usage CSV, shell history, etc.) into a single visual dashboard. Trigger on requests like "dashboard for my activity tracker", "show my laptop usage", "how many tokens am I using", "visualize my AI usage".
---

# Activity Dashboard

Generates a personal dashboard covering two kinds of activity:

1. **Laptop use** — active/idle time, session lengths, app or window breakdown, daily
   streaks.
2. **AI use** — token consumption (input/output), request/session counts, cost, broken
   down by model, project, or day.

This skill only assembles what the user's own data says. It follows the same rule as
the rest of this repo (see `grounded-answers` / `catch-hallucinations`): **never invent
a number that isn't in the source data.** A dashboard that fabricates a plausible-looking
stat is worse than one that honestly shows a gap.

## The reusable prompt

Copy this and fill in the bracketed parts (or hand it to Claude as-is — it will ask for
whatever's missing):

```
Build me an activity dashboard from my own usage data.

Data I have:
- Laptop/screen activity: [paste CSV/JSON, or describe the export — e.g. macOS Screen
  Time export, RescueTime export, `last`/shell session log, a manual time log]
- AI usage: [paste CSV/JSON, or describe it — e.g. Anthropic Console usage export,
  Claude Code session logs, an API billing export]
- Date range: [e.g. last 7 days / last 30 days / all time]

Requirements:
1. Only use numbers that appear in the data I gave you. If a metric I'd want (e.g.
   idle time, cost per model, tokens per session) isn't derivable from what I provided,
   show it as "no data" instead of estimating or guessing.
2. Summarize at the top: total active laptop time, total AI sessions, total tokens
   (input/output split if available), and estimated cost if rate data is present.
3. Break laptop use down by day and, if available, by app/window.
4. Break AI use down by day and, if available, by model.
5. Call out anomalies only if they're actually in the data (e.g. a spike day) — don't
   speculate about causes.
6. Output as a single self-contained HTML dashboard (charts + summary tiles), following
   the dataviz skill for layout, color, and accessibility. Make it responsive and
   theme-aware (light/dark).
7. At the bottom, list exactly which files/fields you used for each number, so I can
   audit where every figure came from.
```

## How to execute it (for the agent)

1. **Get the real data first.** Ask the user for the actual export/log files or pasted
   data before generating anything — do not draft a dashboard from assumed or sample
   numbers and present it as theirs.
2. **Parse, don't estimate.** Compute totals and breakdowns directly from the rows
   given. If a requested metric requires a field that isn't present, mark it `no data`
   rather than interpolating.
3. **Design with the `dataviz` skill.** Load it before writing chart code — it covers
   chart choice, color, stat tiles, and dark/light theming so the dashboard reads as one
   coherent system.
4. **Ship as an Artifact.** A single HTML file with summary tiles up top and
   time-series/breakdown charts below is usually the right shape; use the `Artifact`
   tool to publish it.
5. **Cite the source of every figure.** Keep a short "where these numbers came from"
   section in the dashboard itself — this is the grounding check applied to a dashboard
   instead of a Q&A answer: every claim traces back to given data, or it doesn't appear.

## Important limit

If the user has no exported data yet, this skill cannot produce real numbers — point
them to how to get an export (Screen Time / RescueTime for laptop use, the Anthropic
Console usage page or Claude Code's local session logs for AI/token use) rather than
filling the gap with a plausible-looking mock dashboard.
