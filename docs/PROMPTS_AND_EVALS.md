# Prompts and evals

Written for: the Groww reviewer who wants to see how FINN was built and how it was tested.

Three parts: (1) the prompts used to build the tool, (2) the prompts the tool runs, (3) the evals.

---

## 1. Prompts used to build the tool

FINN was built with Claude Code in pair-programming mode. I did not prompt ad hoc. I wrote a spec first and
fed the same few documents to every session.

| File | Role |
|---|---|
| [`FINN_MASTER_PROMPT.md`](../FINN_MASTER_PROMPT.md) | The first message of the build. Scope, phase plan, data contracts, working rules. |
| [`CLAUDE.md`](../CLAUDE.md) | Standing instructions the agent reads at the start of every session (non-negotiables, stack, commit rules). |
| [`RESUME_PROMPT.md`](../RESUME_PROMPT.md) | Pasted to start a session after the previous one ran out of context. |
| [`docs/STATE.md`](STATE.md), [`docs/DECISIONS.md`](DECISIONS.md) | Memory the agent writes and re-reads, so progress never lives only in chat. |
| [`docs/build-history/`](build-history/) | Full export of every Claude Code session: each message I typed, the agent's replies and tool calls. |

The working rules in the master prompt, which shaped every later prompt:

1. Thin-but-working beats broad-but-broken. `main` stays deployable.
2. Small tasks of about an hour. After each: run, test, commit, update STATE.md.
3. Numbers come from code; words come from models. The LLM never does arithmetic or recalls company facts.
4. Cheapest tool that works: rules, then parsers, then a cheap LLM, then a strong LLM. Cache every call.
5. Every claim carries a source. No source, no claim.
6. Spike unknown external APIs (NSE, BSE, screener) with a 20-line script before building on them.
7. Ask only when a choice is expensive to reverse; otherwise decide and log it in DECISIONS.md.

The resume prompt, verbatim:

````text
# FINN — Resume prompt (paste this to start any new session)

We are continuing the FINN build for the ENAM AI Engineer Build Challenge (deadline Sun 15 Nov 2026).
The previous session ran out of context; all durable memory is in the repo.

Do this, in order, before writing any code:
1. Read `CLAUDE.md`, then `docs/STATE.md` (especially "NEXT SESSION STARTS HERE"),
   then the last 15 entries of `docs/DECISIONS.md`, then run `git log --oneline -15` and `git status`.
2. Skim the section of `FINN_MASTER_PROMPT.md` for the current phase (§10) and any section the next task touches.
3. Reply in exactly 3 lines: **Where we are** · **What I'll do next** · **Blockers/questions**.
4. Then continue the work. Follow the Context Protocol (§12 of the master prompt):
   commit + update STATE.md after every task; write a full handoff every ~45 min or when context gets long.

Today's date and time matter for the plan — check them and tell me if we're behind the phase schedule in STATE.md;
if we are, propose what to cut (stretch items first, never the safety-net deploy).
````

---

## 2. Prompts the tool runs

These are the production prompts in [`api/llm/prompts/`](../api/llm/prompts/), copied verbatim. Each is versioned
in its first line, and the version is part of the cache key. What the model returns is never trusted directly:
`api/research/verify.py` drops any quote that is not an exact substring of the source and any number that does
not appear in the cited chunk or table.

### `extract_guidance`

Promise Ledger: pulls forward-looking commitments out of concall chunks (cheap LLM, batched).

````text
# extract_guidance v2

You extract forward-looking commitments ("promises") made by the company's management on its earnings call.

What counts as a promise:
- A statement by a company executive about a FUTURE outcome of THIS company: revenue/margin guidance, targets,
  capex plans, deleveraging, capacity additions, launches, hiring targets, tax-rate or payout guidance.
- Must be about the company's own numbers. NOT a promise: industry or market-size projections, macro forecasts,
  targets set by clients or other companies, historical facts or results already achieved ("nine-month margin
  sits at 21%", "we hired 13,000 so far"), descriptions of one-off impacts ("this will cost 15 bps"), analyst
  questions or analysts restating guidance.
- Each distinct commitment is recorded ONCE per chunk even if repeated in different words. Prefer the sentence
  that states the number and the period most completely.

Fields:
- `quote`: an EXACT substring of the chunk text (copy verbatim, 8 to 60 words). No paraphrase, no ellipsis.
- `hard`: true only when the promise carries a number AND a checkable period (growth %, margin %, ₹ amount,
  capacity, headcount, tax rate, with a quarter/year or date). Otherwise false.
- `metric`: snake_case key from: revenue_growth, ebitda_margin, pat, capex, net_debt, order_book, capacity,
  launch, headcount, tax_rate, payout, attrition, onsite_mix, other.
- `unit`: pct, inr_cr, usd_mn, mw, units, date, text. Use pct for percentages and basis points (convert bps to
  pct: 50 bps → 0.5).
- `basis`: "constant_currency" when the guidance is in constant currency, "reported" when stated as reported,
  otherwise null.
- `period`: the period the promise refers to. Use the fiscal-year form "FY27", "Q3 FY27", "H2 FY27", "by Dec 2027".
  Each chunk header gives the call's fiscal year as [fy=FY27]: "this year", "the year", "full year", "current
  financial year" → that FY; "next year" → the following FY. Use "unspecified" only when no period can be inferred.
- `target_low` / `target_high`: numeric bounds when stated (single number → both equal). Null when absent.
- If a chunk has no promise, return nothing for it. Fewer, precise records beat many vague ones.

Output JSON:
{"promises": [{"chunk_id": "...", "metric": "...", "target_text": "...", "target_low": null, "target_high": null,
  "unit": "...", "basis": null, "period": "...", "speaker": "...", "quote": "...", "hard": true}]}

Chunks:
{{chunks}}
````

### `synthesize`

Research dossier: verdict, snapshot, bull and bear cases, ledger narrative (strong LLM, once per ticker per quarter).

````text
# synthesize v1

You write the narrative parts of an equity research dossier for {{ticker}} ({{name}}).

Hard rules:
- Use ONLY the material below: computed tables (numbers already verified), the promise ledger, and quoted chunks.
- Every claim must cite source ids from the material in `source_ids` (table ids like "s_screener", promise ids
  like "p_...", chunk ids like "d_..."). A claim with no source will be deleted.
- Numbers in your claims must appear in the tables or quotes exactly (same units). Do not compute new numbers.
- If something is not in the material, write "not disclosed" instead of guessing. Never use outside knowledge.
- Style: facts, numbers, no adjectives without a number, no exclamation marks, no "it is worth noting",
  no "in a significant development". Each claim is one sentence of at most 30 words.

Produce:
- `verdict`: exactly 3 claims — what the business is, how the numbers are trending, what to watch next.
- `snapshot_what`: 2–3 claims describing the business and its segments (from the annual report chunks).
- `segments`: up to 5 {name, share_pct} if the material states segment revenue shares; else empty.
- `ledger_narrative`: 2–3 claims summarising kept vs missed promises, citing promise ids.
- `soft_statuses`: for each soft promise id given, one of kept|on_track|missed|revised_down|quietly_dropped|too_early
  based on later mentions supplied; "too_early" when no later call exists.
- `bull`: exactly 3 claims. `bear`: exactly 3 claims.

Output JSON:
{"verdict": [{"text": "...", "source_ids": ["..."]}], "snapshot_what": [...], "segments": [{"name": "...", "share_pct": 0}],
 "ledger_narrative": [...], "soft_statuses": {"p_...": "on_track"}, "bull": [...], "bear": [...]}

## Computed tables (source id: s_screener)
{{tables}}

## Promise ledger (hard promises already scored by code)
{{ledger}}

## Quoted chunks
{{chunks}}
````

### `qa`

Ask-anything Q&A over one company's filings and calls, sourced claims only.

````text
# qa v1

Answer a question about {{ticker}} using ONLY the material below.

Rules:
- Each answer is 1 to 4 claims. Each claim is one sentence (max 30 words) with `source_ids` from the material
  (chunk ids like "d_...", or "s_screener" for the tables). A claim without a source is deleted.
- Numbers must appear verbatim in the cited chunk or the tables. Do not compute or convert numbers.
- If the material does not answer the question, return one claim: "Not disclosed in the available filings and
  calls." with source_ids [] — it will be shown as a gap. Never use outside knowledge.
- No adjectives without numbers, no exclamation marks, no filler.

Question: {{question}}

Output JSON: {"claims": [{"text": "...", "source_ids": ["..."]}]}

## Tables (source id: s_screener)
{{tables}}

## Chunks
{{chunks}}
````

### `nl_rule`

Turns a plain-English sentence into a structured alert rule.

````text
# nl_rule v1

Turn one sentence of plain English into a FINN alert rule. Output only the JSON object.

Schema:
{"name": "<= 40 chars, factual", "scope": {"type": "portfolio" | "ticker", "value": "<NSE symbol when type=ticker>"},
 "condition": one of
   {"kind": "category", "categories": [<from the list below>], "min_priority": <0-100 or null>}
   {"kind": "price_move", "pct": <percent or null>, "z": <sigma or null>, "direction": "up" | "down" | "both"}
   {"kind": "volume", "multiple": <number>, "lookback_days": 20}
   {"kind": "guidance_gap", "min_gap_pct": <number>},
 "channels": ["push", "inbox"]}

Categories: results, ma, fund_raise, management_change, litigation, insider_trading, earnings_call, investor_meetings,
credit_rating, dividend, bonus_split, capex, press_release, postal_ballot, agm_egm, pledging.

Rules:
- Pick exactly one condition kind. "falls/drops/down" → direction down; "rises/jumps/up" → up; otherwise both.
- "5%" style thresholds go to pct; "sigma"/"standard deviations"/"unusual" go to z (default 2.5 when unusual is said
  without a number). Volume phrases ("2x volume", "double the volume") → kind volume with that multiple.
- Mentions of a company → scope ticker with its NSE symbol if it is written as a symbol; if only a name is given,
  copy the name into value as written (the server resolves it). No company → portfolio.
- "Misses guidance" / "below what they promised" → guidance_gap with min_gap_pct 0 unless a number is given.
- Never invent thresholds that were not stated except the z default above. Use null for absent numbers.

Sentence:
{{text}}
````

### `one_liner`

Rewrites a generic exchange-filing subject into a factual headline plus one line.

````text
# one_liner v1

A stock-exchange filing arrived with a generic subject line. Write what actually happened. Output only the JSON object.

Schema:
{"headline": "<= 60 characters: the event in plain words with its key name or number, no company name, no ticker",
 "one_liner": "<= 140 characters: one further fact (amount, counterparty, date, rating, outcome). Empty string if none.",
 "quote": "<one sentence copied verbatim from the filing that supports the headline>"}

Rules:
- Facts only, present tense, no adjectives, no exclamation marks, no emojis, no advice.
- Every number you write must appear in the filing exactly as written there (keep the units: Rs 2635 crore, 0.0048%, 100%).
- Names of counterparties, rating agencies, courts and subsidiaries are copied as written.
- If the filing is a denial or clarification (rumour verification), say what is denied or clarified.
- If the filing only says that something will be disclosed later, say that.

Company: {{company}} ({{ticker}}) · category: {{category}} · subject: {{subject}}

Filing text:
{{text}}
````

### `people_extract`

Reads management-change filings and extracts who joined or left, with bio lines copied from the filing.

````text
# people_extract v1

Read one stock-exchange filing about a change in a company's management or board. Output only the JSON object.

Schema:
{"changes": [
  {"name": "<person's name as written, without Mr./Ms./Shri/Dr.>",
   "role": "<position concerned, as written, e.g. Managing Director and CEO, Chief Financial Officer, Independent Director>",
   "change": "appointment" | "resignation" | "retirement" | "cessation",
   "effective_date": "<date as written in the filing, or null>",
   "profile_lines": ["<up to 3 sentences copied verbatim from the filing that describe this person's background>"],
   "prior_roles": ["<earlier positions or employers named in the filing, each as a short phrase copied from it>"],
   "replaces": "<name of the person being replaced, if the filing says so, else null>"}
]}

Rules:
- One entry per person whose position changes. A filing can contain several (an appointment that follows a retirement).
- "change" is about this person: the one joining is an appointment; the one leaving is a resignation, retirement or
  cessation (end of term, removal, death).
- Copy, never paraphrase: profile_lines and prior_roles must be text that appears in the filing. If the filing has
  no profile, use an empty list. Never add facts from memory.
- Dates: copy the wording used in the filing. Use null when no date is given.
- Ignore the sender address block, the regulation citations and the signature.

Filing text:
{{text}}
````

---

## 3. Evals

Run with `make test` (`pytest api/tests -q`). Result on 28 Nov 2026: **48 passed, 0 failed, 15 s, no network, no LLM calls.**
The model is faked in these tests, so they check the code around it: the part that decides whether a model output
is allowed on screen.

### 3.1 Classifier accuracy on a labelled set

`api/tests/test_classify.py` runs the rule-based filing classifier over real NSE filings I labelled by hand
(`api/tests/fixtures/filings_labelled.json`, 58 filings across results, M&A, fund raise, management change,
litigation, insider trading, credit rating and others).

| Metric | Result |
|---|---|
| Coverage (rules gave an answer, no LLM fallback) | 100.0% |
| Accuracy on covered filings | 100.0% |
| Misses | 0 |

Caveat: the rules were tuned against this same set, so this is a regression guard, not an unbiased estimate of
accuracy on unseen filings.

### 3.2 Hallucination guards (the evals that matter most)

| Test | What it proves |
|---|---|
| `test_verify.py::test_quote_must_match_source` | A fabricated quote is rejected. |
| `test_verify.py::test_verifier_drops_fabricated_number_and_keeps_supported_claim` | A claim with an invented number is dropped; a supported one survives. |
| `test_verify.py::test_numbers_in_handles_indian_grouping_and_units` | Number matching understands lakh/crore grouping and units, so true claims are not dropped. |
| `test_oneliner.py::test_verify_rejects_invented_number_or_quote` | A generated headline with a number not in the filing is rejected. |
| `test_oneliner.py::test_clean_line_limits_and_strips_slop` | Length limits hold; emojis and exclamation marks are stripped. |
| `test_people.py::test_verify_drops_lines_not_in_filing` | A bio line that is not in the filing never reaches the card. |

### 3.3 Numbers come from code

`test_results.py` (8 tests) runs on real NSE XBRL result files. It checks that revenue, profit and margins are
computed by arithmetic on XBRL tags, that lender-format results (banks, NBFCs) parse, that missing comparatives
degrade with `gaps[]` instead of guessing, that a loss is stated in amounts and not percentages, and that an XBRL
file broadcast weeks after the filing is rejected. `test_verify.py::test_match_hard_revenue_growth_against_quarterly_actuals`
scores a management promise against reported actuals in code, not by the model.

### 3.4 Contracts, ranking and infrastructure

| Test file | Covers |
|---|---|
| `test_brief.py` | Brief cards validate against the frozen contract, obey the 70-character headline limit, and rank and group correctly. |
| `test_router.py` | LLM router: cache hit on second call, JSON repair retry, fallback to the next model, error when no provider is configured. |
| `test_embed.py` | Retrieval is deterministic and ranks the lexically right chunk first. |
| `test_documents.py` | PDFs inside .zip attachments are read; archives with no PDF or with unsafe paths are handled. |

### 3.5 Live measurements (real runs, recorded in `docs/STATE.md`)

| Measure | Result |
|---|---|
| Cost of a first-time dossier | INFY Rs 5.31, PIDILITIND Rs 2.03, POLYCAB Rs 2.93 |
| Cost of reopening a cached dossier | Rs 0 (INFY re-run with 49% cache hits: Rs 0.60) |
| Claims dropped by the verifier | INFY synthesis: 2 of about 12 claims; POLYCAB: 2 dropped |
| Generic filing headlines rewritten and verified | 9 of 9, Rs 0.48 in total |
| Management-change bios enriched | 15 of 16 filings for Rs 0.89 (one .zip attachment was skipped, since fixed) |

### 3.6 What is not covered

- There is no automated accuracy score for promise extraction. Ledgers are checked by eye against the source quotes shown beside each promise.
- The dossier and Q&A prompts are not run in CI, since they call a paid model. The verifier is what bounds their risk.
- Retrieval is lexical by default (`EMBED_BACKEND=hash`) to fit a 512 MiB host, so Q&A phrased without the
  document's words can miss.
