# AI build history

FINN was built from 11 to 15 Nov 2026 through pair-programming with **Claude Code** (the VS Code extension, in auto mode),
mostly on Fable 5.1. Every Claude Code session is exported below in full: what I typed, what the agent replied,
its reasoning, every tool call it made and every result it got back.

## How I worked with the agent

1. **Spec first, then build.** Before writing any code I wrote [`FINN_MASTER_PROMPT.md`](../../FINN_MASTER_PROMPT.md).
   It is the single source of truth for what to build, the phase plan, and the working rules: thin-but-working,
   "numbers come from code, words come from models", spike unknown APIs first, every claim carries a source.
   The first session opens by pasting it in, along with the repo's memory files.
2. **Memory lives in the repo, not in chat.** [`CLAUDE.md`](../../CLAUDE.md), [`docs/STATE.md`](../STATE.md) and
   [`docs/DECISIONS.md`](../DECISIONS.md) hold the current status, the next tasks and every design decision.
   The agent updates them after each task. When a session ran out of context, I started the next one with
   [`RESUME_PROMPT.md`](../../RESUME_PROMPT.md), so each new session picked up exactly where the last one stopped.
3. **The agent decides small things; I decide expensive ones.** I asked it to check with me before acting on anything
   confusing in the spec, and otherwise to decide and log the choice in DECISIONS.md. I made the calls on:
   - which LLM provider to use (Gemini for both the cheap and strong tiers),
   - where secrets live (the agent made a `.env` template with key names only, and I filled in the values),
   - what goes to production (I ran the pushes and deploys myself).
4. **Small, tested commits.** Each task ended with a run, a test and a conventional commit. The 31 commits in
   `git log` line up with the sessions below.
5. **Debugging against production.** Once FINN was deployed I tested it on my phone. When something broke, I sent the
   agent the screenshot or pasted the terminal output. Examples: the Research SSE stream broke on CRLF event
   boundaries, the Brief crashed on generic filing cards, and the "30 day" filter threw an error. The agent traced
   each one to its root cause, fixed it and committed the fix.

## Sessions

| # | Date (IST) | Session | What got built | Prompts · tool calls |
|---|---|---|---|---|
| 1 | Wed 11 Nov, 19:28–20:05 | [Project build from prompt](2026-11-11-project-build-from-prompt.md) | Repo scaffold, contracts, API spikes, PWA shell, NSE/EOD ingestion, rule classifier, scorer | 6 · 134 |
| 2 | Wed 11 Nov, 23:34–00:51 | [Enam project status](2026-11-11-enam-project-status.md) | XBRL results enrichment, Brief on real data, LLM router + cache, research pipeline (promise ledger, synthesis, citation verifier, grounded Q&A) | 3 · 122 |
| 3 | Thu 12 Nov, 10:09–11:33 | [API key / venv setup](2026-11-12-api-key-venv-setup.md) | Research screen, switch to Gemini, `.env` setup, Supabase fixes, GitHub Actions crons + deploy script, alerts engine, phone testing over LAN | 8 · 117 |
| 4 | Fri 13 Nov, 04:09–06:06 | [Research section error](2026-11-13-research-section-error.md) | Rules + NL rule parsing, Web Push, production deploy (Render + Vercel), model-free retrieval for the 512 MB host, people cards, prod bug fixes from screenshots, UI redesign | 16 · 306 |
| 5 | Sun 15 Nov | [AI build history submission](2026-11-15-ai-build-history-submission.md) | This export | — |

## About these exports

- They were generated from the raw Claude Code `.jsonl` transcripts by [`export_sessions.py`](export_sessions.py).
- API keys, tokens, database passwords and email addresses are replaced with `[REDACTED]`.
- Very long tool outputs are truncated, and each truncation is marked.
- Thinking, tool calls and tool results are folded under ▸ toggles, so each file reads top to bottom as a conversation.
- Context the harness added automatically (system reminders, environment info) is left out. Everything I typed is kept.
