# Enam project status

- **Tool:** Claude Code (VS Code extension) · model: Fable 5.1
- **Session:** `dc5a1690-bcf6-4a25-a282-fed15e5fde54`
- **When:** Wed 11 Nov 2026 23:34 → Thu 12 Nov 00:51 IST
- **User prompts:** 3 · **tool calls:** 122

> Exported from the raw Claude Code transcript. Secrets/API keys and email addresses are redacted;
> long tool outputs are truncated. Thinking, tool calls and results are collapsed under ▸ toggles.

---
### 🧑 User · 11 Nov 23:34

what is the status , resume the working on the enam project

**🤖 Claude · 11 Nov 23:34**

I'll read the session-start files (STATE.md, DECISIONS.md tail, git log) and then continue from the handoff.

🔧 **Bash** — Show git log and STATE.md

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && git log --oneline -15 && echo ---- && cat docs/STATE.md
```

<details><summary>result</summary>

```
be12c16 fix(classify): recordings, board-meeting intimations, insolvency->litigation, PR filename hint; labelled set 100%
3074e31 feat(push): NSE/EOD ingestion, rule classifier, scorer with event collapsing, market-adjusted anomalies
e013a88 chore(state): Phase 0 handoff, README skeleton
28f8fe3 feat(web): PWA shell — tokens, bottom nav, Brief screen on fixtures, manifest + SW, icons
53c8337 fix(repo): track web/ as plain files, normalise line endings
28b773c chore(scaffold): repo layout, memory files, contracts, spikes
----
# FINN — STATE (living handoff)

> Update after every task. The section "NEXT SESSION STARTS HERE" must always be accurate.
> Last updated: 2026-11-11 21:10 IST

## Current phase
Phase 1 — Push backend + app shell (started early, evening of Wed 11 Nov). Phase 0 local acceptance met;
**deploys still pending user account steps** (see Blockers). Schedule: roughly on track again — ingestion,
classifier, scorer, anomalies and explain-move are done a day early; results enrichment + swipe UI remain for Thu.

## Deadline tracker
| Phase | Target | Status |
| --- | --- | --- |
| 0 De-risk + scaffold | Wed 11 Nov | local done; deploys pending accounts |
| 1 Push backend + app shell | Thu 12 Nov | ~60% (ingest, classify, score, collapse, anomalies, explain done) |
| 2 Pull engine + people + push delivery (tag v0.9) | Fri 13 Nov | not started |
| 3 Product polish, freeze 20:00 IST | Sat 14 Nov | not started |
| 4 Harden + submit | Sun 15 Nov | not started |

## Last 
… [4323 more chars truncated]
```

</details>

🔧 **Bash** — Read DECISIONS tail, git status, env key names, gh availability

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && tail -n 120 docs/DECISIONS.md && echo ---- && git status --short && echo ---- && ls && echo ---- && (test -f .env && echo ".env exists" && grep -oE '^[A-Z_]+=' .env || echo "no .env") && echo ---- && (where gh 2>/dev/null || echo "no gh")
```

<details><summary>result</summary>

```
## 2026-11-11 — Model routing
- Decision: rules → parsers → cheap model (Gemini Flash-class / Groq Llama) → strong model (Claude Sonnet / GPT-class)
  only for synthesis, once per ticker per quarter. All calls cached by (model, prompt_version, input hash).
- Why: efficiency is bonus-graded; most work is extraction, not reasoning.

## 2026-11-11 — Numbers from code
- Decision: financial/trajectory/balance-sheet/cash sections computed from screener tables; results via XBRL first,
  PDF table + cheap LLM fallback; EBITDA computed as PBT + finance costs + D&A when not reported (method recorded).
- Lenders (banks/NBFCs) use NII / PPOP / provisions / PAT variant.

## 2026-11-11 — Data resilience
- Decision: app reads only from DB; scrapers run in jobs. NSE primary, BSE fallback. Snapshot mode with "as of" stamp.
- Why: NSE often blocks cloud IPs; a demo that doesn't run is the worst outcome.

## 2026-11-11 — Management bios
- Decision: extract profile from the appointment filing (primary), enrich with one web-search snippet; never scrape LinkedIn.

## 2026-11-11 — Portfolio
- 18 stocks (weights sum 100): RELIANCE 10, HDFCBANK 10, INFY 8, BAJFINANCE 8, LT 7, SUNPHARMA 6, TRENT 6, TITAN 5,
  ETERNAL 5, ASIANPAINT 4, INDIGO 4, ADANIPORTS 4, DIXON 6, POLYCAB 4, PERSISTENT 4, CDSL 4, DEEPAKNTR 3, SUZLON 2.
- Research set: INFY, BAJFINANCE, POLYCAB, PIDILITIND, TATAPOWER. Verify all symbols in yfinance (Zomato → ETERNAL;
  avoid Tata Motors post-demerger).

## 2026-11-11 — Scope cuts
- O
… [8528 more chars truncated]
```

</details>

<details><summary>💭 thinking</summary>

Phase 1 is about 60% done, with the rule classifier and scorer committed and the brief working locally on 262 filings. Next I'll run the test sanity check and read the files the results enricher depends on, since there's still no `.env` or `gh` CLI, so everything stays local for now.

</details>

🔧 **Bash** — Run the test suite

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -m pytest api/tests -q 2>&1 | tail -5
```

<details><summary>result</summary>

```
...............                                                          [100%]
15 passed in 1.05s
```

</details>

🔧 **Bash** — Read XBRL spike and NSE client

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && cat spikes/s6_xbrl.py && echo ---- && cat api/ingest/nse.py
```

<details><summary>result</summary>

```
"""Spike 6: NSE financial results XBRL — find a results filing with XBRL for a symbol and parse key tags."""
import sys, re, json, time, datetime as dt
import httpx
from lxml import etree

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0 Safari/537.36",
     "Accept": "*/*", "Accept-Language": "en-US,en;q=0.9", "Referer": "https://www.nseindia.com/companies-listing/corporate-filings-financial-results"}
sym = sys.argv[1] if len(sys.argv) > 1 else "INFY"
with httpx.Client(headers=H, timeout=30, follow_redirects=True) as c:
    c.get("https://www.nseindia.com/"); c.get("https://www.nseindia.com/companies-listing/corporate-filings-financial-results")
    url = f"https://www.nseindia.com/api/corporates-financial-results?index=equities&symbol={sym}&period=Quarterly"
    r = c.get(url); print("results api", r.status_code)
    rows = r.json(); print("rows", len(rows));
    if rows: print("keys", sorted(rows[0].keys())); print(json.dumps(rows[0], ensure_ascii=False)[:800])
    xb = next((row for row in rows if row.get("xbrl")), None)
    if not xb: print("no xbrl link in rows"); sys.exit()
    xurl = xb["xbrl"]; print("xbrl url", xurl)
    r = c.get(xurl); print("xbrl fetch", r.status_code, len(r.content))
    root = etree.fromstring(r.content)
    ns = {k or "default": v for k, v in root.nsmap.items()}
    vals = {}
    for el in root.iter():
        tag = etree.QName(el).localname
        if el.get("contextRef") and el.text and re.match(r
… [6205 more chars truncated]
```

</details>

🔧 **Bash** — Read contracts, DB models, and directory layout

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && cat docs/CONTRACTS.md && echo ---- && cat api/db.py && echo ---- && ls api api/pipeline api/ingest api/tests jobs
```

<details><summary>result</summary>

```
# FINN — Data contracts (FROZEN in Phase 0, 2026-11-11)

Source of truth for shapes exchanged between `api/` and `web/`. Mirrors: `web/lib/types.ts` (TypeScript) and
`api/models.py` (pydantic). Any change requires a `docs/DECISIONS.md` entry and an update to all three files.

## Conventions
- All timestamps ISO-8601 with timezone (`2026-11-11T09:30:00+05:30`). Dates `YYYY-MM-DD`.
- Money in ₹ Cr (float, 2 dp). Changes in % (float, 1 dp). Margin changes in bps (int).
- `headline` ≤ 70 chars, `one_liner` ≤ 140 chars; enforced by pydantic + checked in tests.
- IDs: filings `f_<exchange>_<sha12>`; move cards `m_<ticker>_<date>`; promises `p_<ticker>_<sha8>`; sources
  `s_<sha8>`.
- Priority 0–100; tiers: lead ≥ 70, line 40–69, buried < 40.

## Endpoints (v1)
| Method | Path | Returns |
| --- | --- | --- |
| GET | `/health` | `{ok, db, as_of}` |
| GET | `/brief?window=24h|3d|7d&from=&to=&fixture=1` | `Brief` |
| POST | `/feedback` `{card_id, action: "noted"|"less"}` | `{ok}` |
| GET | `/alerts?limit=` | `Alert[]` |
| GET/POST/PUT/DELETE | `/rules` | `Rule[]` / `Rule` |
| POST | `/rules/parse` `{text}` | `Rule` (preview, not saved) |
| GET | `/research/{ticker}` | `Dossier` (cached) or 404 `{gaps}` |
| POST | `/research/{ticker}` | SSE: `progress` events then `dossier` |
| POST | `/qa` `{ticker, question, card_id?}` | `{claims: Claim[], sources: Source[], model, cost}` |
| POST | `/push/subscribe` | `{ok}` |
| GET | `/push/vapid` | `{public_key}` |
| POST | `/admin/replay?date=` | 
… [13822 more chars truncated]
```

</details>

🔧 **Bash** — Read scorer, scoring config, filings job, models, Makefile, config

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && cat api/pipeline/score.py && echo ---- && cat api/pipeline/scoring.yaml && echo ---- && cat jobs/run_filings.py && echo ---- && cat api/models.py | head -120 && echo ---- && cat Makefile && echo ---- && ls api/research api/llm api/routers && cat api/config.py
```

<details><summary>result</summary>

```
"""Priority scoring + tiering + deterministic headlines. All constants in scoring.yaml."""
from __future__ import annotations

import datetime as dt
import logging
import re
from functools import lru_cache
from pathlib import Path
from typing import Optional

import yaml
from sqlalchemy import func, select

from api import db
from api.pipeline.classify import clean_subject

log = logging.getLogger(__name__)
CFG_PATH = Path(__file__).with_name("scoring.yaml")


@lru_cache(maxsize=1)
def cfg() -> dict:
    return yaml.safe_load(CFG_PATH.read_text(encoding="utf-8"))


def tier_for(priority: float) -> str:
    t = cfg()["tiers"]
    return "lead" if priority >= t["lead"] else "line" if priority >= t["line"] else "buried"


def pos_weight_factor(weight_pct: float) -> float:
    p = cfg()["position"]
    return p["floor"] + p["slope"] * (weight_pct / 100.0)


def pref_factor(s, ticker: str, category: str) -> float:
    p = cfg()["pref"]
    less = s.scalar(select(func.count()).select_from(db.Feedback).where(db.Feedback.ticker == ticker, db.Feedback.category == category, db.Feedback.action == "less")) or 0
    noted = s.scalar(select(func.count()).select_from(db.Feedback).where(db.Feedback.ticker == ticker, db.Feedback.category == category, db.Feedback.action == "noted")) or 0
    f = (p["less_each"] ** less) * (p["noted_each"] ** noted)
    return max(p["min"], min(p["max"], f))


def surprise_factor(s, ticker: str, ts: dt.datetime, guidance_gap: bool = False) -> float:
    sp = cf
… [16569 more chars truncated]
```

</details>

<details><summary>💭 thinking</summary>

Tests pass; next I'm checking the filings in the local DB, the XBRL contexts, the brief router, and the screener comparatives fallback, all four at once.

</details>

🔧 **Bash** — List results filings and companies in local DB

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
from api import db
from sqlalchemy import select
with db.session() as s:
    rows = s.scalars(select(db.Filing).where(db.Filing.category=='results').order_by(db.Filing.ts)).all()
    print(len(rows), 'results filings')
    for f in rows:
        print(f.ticker, f.ts.date(), f.tier, f.priority, (f.payload or {}).get('has_xbrl'), '|', f.subject[:90], '|', f.headline)
    print('---companies')
    for c in s.scalars(select(db.Company)): print(c.ticker, c.is_lender, c.industry)
"
```

<details><summary>result</summary>

```
33 results filings
SUNPHARMA 2026-10-12 buried 33.1 True | Outcome of the Board Meeting held on 12 October 2026 | SUNPHARMA: Outcome of the Board Meeting held on 12 October 2026
POLYCAB 2026-10-15 buried 79.2 True | Polycab India Limited has submitted to the Exchange, the financial results for the period  | POLYCAB: Q2 FY27 results (consolidated, quarter ended 30 Sep 2026)
POLYCAB 2026-10-15 buried 79.2 True | Polycab India Limited has informed the Exchange regarding a press release dated October 15 | POLYCAB: Q2 FY27 results (consolidated, quarter ended 30 Sep 2026)
POLYCAB 2026-10-15 lead 79.2 True | Polycab India Limited has informed the Exchange about Unaudited Interim Condensed (Standal | POLYCAB: Q2 FY27 results (consolidated, quarter ended 30 Sep 2026)
PERSISTENT 2026-10-15 buried 79.2 True | Outcome of the Board Meeting | PERSISTENT: Q2 FY27 results (consolidated, quarter ended 30 Sep 2026)
PERSISTENT 2026-10-15 buried 79.2 True | Persistent Systems Limited has informed the Exchange regarding a press release dated Octob | PERSISTENT: Q2 FY27 results (consolidated, half-year ended 30 Sep 2…
PERSISTENT 2026-10-15 lead 79.2 True | Persistent Systems Limited has informed the Exchange about General Updates | PERSISTENT: Q2 FY27 results (consolidated, quarter ended 30 Sep 2026)
HDFCBANK 2026-10-17 lead 90.0 True | HDFC Bank Limited has submitted to the Exchange, the financial results for the period ende | HDFCBANK: Q2 FY27 results (standalone, quarter ended 30 Sep 2
… [5548 more chars truncated]
```

</details>

🔧 **Bash** — Probe NSE XBRL contexts and tags for INFY and HDFCBANK

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && cat > "$TMPDIR/xbrl_probe.py" <<'EOF'
import sys, re, json
from lxml import etree
sys.path.insert(0, ".")
from api.ingest.nse import NSEClient
c = NSEClient()
for sym in sys.argv[1:]:
    rows = c.financial_results(sym)
    print("=====", sym, len(rows), "rows")
    for r in rows[:6]:
        print({k: r.get(k) for k in ("consolidated","fromDate","toDate","relatingTo","bank","audited","cumulative","broadCastDate","xbrl","seqNumber")})
    xb = next((r for r in rows if r.get("xbrl")), None)
    if not xb: continue
    raw = c.c.get(xb["xbrl"]).content
    root = etree.fromstring(raw)
    print("contexts:")
    for ctx in root.iter("{*}context"):
        per = ctx.find("{*}period"); seg = ctx.find(".//{*}segment")
        segs = [(etree.QName(x).localname, x.get("dimension"), x.text) for x in seg] if seg is not None else []
        print("  ", ctx.get("id"), [(etree.QName(x).localname, x.text) for x in per], segs)
    vals = {}
    for el in root.iter():
        if el.get("contextRef") is not None and el.text is not None:
            vals.setdefault(etree.QName(el).localname, []).append((el.get("contextRef"), el.text.strip()[:40]))
    print("tags:", len(vals))
    for t in sorted(vals):
        if re.search(r"Revenue|Income|Finance|Deprec|Profit|Tax|Interest|Provision|Expense|Earnings|Operat|Result|Period|Date|Nature|Description|Level|Consolidat|Report|Audit|Bank", t):
            print("  ", t, vals[t][:4])
EOF
PYTHONUTF8=1 api
… [80 more chars truncated]
```

<details><summary>result</summary>

```
===== INFY 144 rows
{'consolidated': 'Non-Consolidated', 'fromDate': '01-Oct-2024', 'toDate': '31-Dec-2024', 'relatingTo': 'Third Quarter', 'bank': 'N', 'audited': 'Audited', 'cumulative': 'Non-cumulative', 'broadCastDate': '16-Jan-2025 19:42:10', 'xbrl': 'https://nsearchives.nseindia.com/corporate/xbrl/INDAS_117294_1348219_16012025074210.xml', 'seqNumber': '1189815'}
{'consolidated': 'Consolidated', 'fromDate': '01-Oct-2024', 'toDate': '31-Dec-2024', 'relatingTo': 'Third Quarter', 'bank': 'N', 'audited': 'Audited', 'cumulative': 'Non-cumulative', 'broadCastDate': '16-Jan-2025 19:40:13', 'xbrl': 'https://nsearchives.nseindia.com/corporate/xbrl/INDAS_117292_1348213_16012025074012.xml', 'seqNumber': '1189811'}
{'consolidated': 'Consolidated', 'fromDate': '01-Jul-2024', 'toDate': '30-Sep-2024', 'relatingTo': 'Second Quarter', 'bank': 'N', 'audited': 'Audited', 'cumulative': 'Non-cumulative', 'broadCastDate': '17-Oct-2024 19:45:51', 'xbrl': 'https://nsearchives.nseindia.com/corporate/xbrl/INDAS_112851_1276022_17102024074550.xml', 'seqNumber': '1181591'}
{'consolidated': 'Non-Consolidated', 'fromDate': '01-Jul-2024', 'toDate': '30-Sep-2024', 'relatingTo': 'Second Quarter', 'bank': 'N', 'audited': 'Audited', 'cumulative': 'Non-cumulative', 'broadCastDate': '17-Oct-2024 19:44:02', 'xbrl': 'https://nsearchives.nseindia.com/corporate/xbrl/INDAS_112850_1276017_17102024074402.xml', 'seqNumber': '1181589'}
{'consolidated': 'Consolidated', 'fromDate': '01-Apr-2024', 'toDate': '30-Jun
… [20703 more chars truncated]
```

</details>

<details><summary>💭 thinking</summary>

XBRL only has current-quarter and YTD contexts, so QoQ and YoY comparisons have to come from the earlier quarters' files, and banks use a separate Banking Format tag set. Next I'll check the results list recency, the NBFC tags for BAJFINANCE, the router, the screener spike, the documents cache helper, the existing tests, and the web results cards.

</details>

🔧 **Bash** — Check results-list recency and BAJFINANCE NBFC XBRL tags

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && cat > "$TMPDIR/xbrl_probe2.py" <<'EOF'
import sys, re, datetime as dt
from lxml import etree
sys.path.insert(0, ".")
from api.ingest.nse import NSEClient
c = NSEClient()
for sym in ["INFY", "BAJFINANCE", "POLYCAB"]:
    rows = c.financial_results(sym)
    def d(r): return dt.datetime.strptime(r["toDate"], "%d-%b-%Y").date()
    rows_s = sorted(rows, key=d, reverse=True)
    print("=====", sym, "latest toDates:", [(r["toDate"], r["consolidated"][:4], bool(r.get("xbrl")), r.get("broadCastDate")) for r in rows_s[:6]])
    print("  keys:", sorted(rows[0].keys()))
    if sym != "BAJFINANCE": continue
    xb = next((r for r in rows_s if r.get("xbrl") and r["consolidated"] == "Consolidated"), None)
    raw = c.c.get(xb["xbrl"]).content
    root = etree.fromstring(raw)
    print("  xbrl:", xb["xbrl"])
    for ctx in root.iter("{*}context"):
        if not re.search(r"Segment|Expenses|Reclassified", ctx.get("id")):
            per = ctx.find("{*}period"); print("  ctx", ctx.get("id"), [(etree.QName(x).localname, x.text) for x in per])
    vals = {}
    for el in root.iter():
        if el.get("contextRef") in ("OneD",) and el.text is not None:
            vals[etree.QName(el).localname] = el.text.strip()[:40]
    for t in sorted(vals): print("  ", t, vals[t])
EOF
PYTHONUTF8=1 api/.venv/Scripts/python.exe "$TMPDIR/xbrl_probe2.py" 2>&1 | head -150
```

<details><summary>result</summary>

```
===== INFY latest toDates: [('31-Dec-2024', 'Non-', True, '16-Jan-2025 19:42:10'), ('31-Dec-2024', 'Cons', True, '16-Jan-2025 19:40:13'), ('30-Sep-2024', 'Cons', True, '17-Oct-2024 19:45:51'), ('30-Sep-2024', 'Non-', True, '17-Oct-2024 19:44:02'), ('30-Jun-2024', 'Cons', True, '18-Jul-2024 19:45:07'), ('30-Jun-2024', 'Non-', True, '18-Jul-2024 19:42:49')]
  keys: ['audited', 'bank', 'broadCastDate', 'companyName', 'consolidated', 'cumulative', 'difference', 'exchdisstime', 'filingDate', 'financialYear', 'format', 'fromDate', 'indAs', 'industry', 'isin', 'oldNewFlag', 'params', 'period', 'reInd', 'relatingTo', 'resultDescription', 'resultDetailedDataLink', 'seqNumber', 'symbol', 'toDate', 'xbrl']
===== BAJFINANCE latest toDates: [('31-Dec-2024', 'Cons', True, '29-Jan-2025 19:49:23'), ('31-Dec-2024', 'Non-', True, '29-Jan-2025 19:47:36'), ('30-Sep-2024', 'Cons', True, '22-Oct-2024 19:42:44'), ('30-Sep-2024', 'Non-', True, '22-Oct-2024 19:40:32'), ('30-Jun-2024', 'Cons', True, '23-Jul-2024 19:55:51'), ('30-Jun-2024', 'Non-', True, '23-Jul-2024 19:51:14')]
  keys: ['audited', 'bank', 'broadCastDate', 'companyName', 'consolidated', 'cumulative', 'difference', 'exchdisstime', 'filingDate', 'financialYear', 'format', 'fromDate', 'indAs', 'industry', 'isin', 'oldNewFlag', 'params', 'period', 'reInd', 'relatingTo', 'resultDescription', 'resultDetailedDataLink', 'seqNumber', 'symbol', 'toDate', 'xbrl']
  xbrl: https://nsearchives.nseindia.com/corporate/xbrl/NBFC_INDAS_118072_136516
… [5357 more chars truncated]
```

</details>

<details><summary>💭 thinking</summary>

The results stop at Dec 2024, so the newer quarters are likely behind NSE's integrated filing endpoint. I'm probing candidate endpoints and reading the router, screener, cache helper, tests and card rendering in parallel.

</details>

🔧 **Bash** — Probe NSE for the integrated-filing results endpoint

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && cat > "$TMPDIR/probe_if.py" <<'EOF'
import sys, re, json
sys.path.insert(0, ".")
from api.ingest.nse import NSEClient
c = NSEClient(); c.warm()
# look at what the financial results page loads
r = c.c.get("https://www.nseindia.com/companies-listing/corporate-filings-financial-results")
print("page", r.status_code, len(r.text))
print(sorted(set(re.findall(r"/api/[A-Za-z0-9_\-]+", r.text)))[:60])
for js in sorted(set(re.findall(r'src="(/[^"]+\.js[^"]*)"', r.text)))[:40]:
    print("js", js)
cands = [
 ("/api/corporates-financial-results", {"index":"equities","symbol":"INFY","period":"Quarterly","from_date":"01-01-2025","to_date":"11-11-2026"}),
 ("/api/integrated-filing-results", {"index":"equities","symbol":"INFY","period":"Quarterly"}),
 ("/api/corporate-integrated-filing", {"index":"equities","symbol":"INFY","period":"Quarterly"}),
 ("/api/corporates-financial-results-integrated", {"index":"equities","symbol":"INFY","period":"Quarterly"}),
 ("/api/corporate-financial-results-integrated", {"index":"equities","symbol":"INFY","period":"Quarterly"}),
 ("/api/integrated-filing", {"index":"equities","symbol":"INFY","type":"Integrated Filing- Financials"}),
]
for path, params in cands:
    try:
        rr = c.c.get("https://www.nseindia.com"+path, params=params)
        ct = rr.headers.get("content-type","")
        print(path, rr.status_code, ct[:30], len(rr.content))
        if "json" in ct:
            d = rr.json()
            if 
… [429 more chars truncated]
```

<details><summary>result</summary>

```
page 200 369477
[]
js /assets/js/bootstrap-multiselect.min.js?v=06112026
js /assets/js/bootstrap.min.js?v=06112026
js /assets/js/excellentexport.js?v=06112026
js /assets/js/gijgo.min.js?v=06112026
js /assets/js/jquery-3.6.0.min.js?v=06112026
js /assets/js/jquery.pmCustomScrollbar.min.js?v=06112026
js /assets/js/jquery.responsivetabs.js?v=06112026
js /assets/js/metisMenu.min.js?v=06112026
js /assets/js/moment.min.js?v=06112026
js /assets/js/multilingual/P9_Language.js?v=06112026
js /assets/js/multilingual/library.js
js /assets/js/multilingual/multilang.js?v=06112026
js /assets/js/nse-min.js?v=06112026
js /assets/js/pagination.min.js?v=06112026
js /assets/js/polyfill.min.js?v=06112026
js /assets/js/popper.min.js?v=06112026
js /assets/js/rangeslider.min.js?v=06112026
js /assets/js/slick.min.js?v=06112026
js /assets/js/stock/highstock.js?v=06112026
js /assets/js/sweetalert.min.js?v=06112026
js /assets/js/tableExport.js?v=06112026
js /assets/js/typeahead.bundle.js?v=06112026
js /dist/js/blinkui/src/blinkui.js?v=06112026
js /dist/js/components/corporate-filing/corporate-governance.js?v=06112026
js /dist/js/components/corporate-filing/csps/financial-results-csp.js?v=06112026
js /dist/js/components/corporate-filing/financial-results-formats/format10.js?v=06112026
js /dist/js/components/corporate-filing/financial-results-formats/format11.js?v=06112026
js /dist/js/components/corporate-filing/financial-results-formats/format13.js?v=06112026
js /dist/js/comp
… [2705 more chars truncated]
```

</details>

<details><summary>💭 thinking</summary>

The `/api/integrated-filing-results` endpoint gives the post-Dec-2024 filings with inline XBRL links. I'm pulling INFY's filing list and parsing its latest Financials iXBRL, along with reading the local files in parallel.

</details>

🔧 **Bash** — Dump integrated-filing list and parse latest iXBRL for INFY and HDFCBANK

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && cat > "$TMPDIR/probe_ix.py" <<'EOF'
import sys, re, json, collections
sys.path.insert(0, ".")
from lxml import etree, html as lhtml
from api.ingest.nse import NSEClient
c = NSEClient()
for sym in ["INFY", "HDFCBANK"]:
    d = c.get_json("/api/integrated-filing-results", {"index":"equities","symbol":sym,"period":"Quarterly"})
    rows = d.get("data", [])
    print("=====", sym, "n", len(rows), "total", d.get("totalCount"), "keys", sorted(rows[0].keys()))
    for r in rows[:14]:
        print("  ", r.get("type"), "|", r.get("qe_Date"), "|", r.get("consolidated"), "|", r.get("audited"), "|", r.get("creation_Date"), "|", (r.get("ixbrl") or "")[-60:], "|", (r.get("xbrl") or r.get("pdf_attach") or "")[-50:])
    fin = [r for r in rows if "Financial" in (r.get("type") or "")]
    print("  financial rows:", len(fin), collections.Counter((r.get("qe_Date"), r.get("consolidated")) for r in fin).most_common(8))
    if not fin: continue
    r0 = sorted(fin, key=lambda r: r.get("creation_Date") or "", reverse=True)[0]
    print("  latest fin row:", json.dumps(r0, ensure_ascii=False)[:900])
    url = r0["ixbrl"]
    raw = c.c.get(url).content
    print("  ixbrl bytes", len(raw))
    open(f"{sys.argv[1]}/{sym}_ix.html", "wb").write(raw)
    try:
        root = etree.fromstring(raw, parser=etree.XMLParser(recover=True, huge_tree=True))
    except Exception as e:
        print("  xml parse err", e); root = lhtml.fromstring(raw)
    ctxs = {}
   
… [1119 more chars truncated]
```

<details><summary>result</summary>

```
===== INFY n 20 total 24 keys ['attFileSize', 'audited', 'broadcast_Date', 'cmName', 'consolidated', 'creation_Date', 'diff', 'ixbrl', 'ixbrlFileSize', 'pdf_attach', 'qe_Date', 'revised_Date', 'revision_Remark', 'seq_Id', 'smName', 'symbol', 'type', 'type_Sub', 'xbrl', 'xbrlFileSize']
   Integrated Filing- Governance | 30-JUN-2026 | None | None | 29-Oct-2026 17:05:35 | RATED_FILING_GOVERNANCE_206407_29102026170535_iXBRL_WEB.html | D_FILING_GOVERNANCE_1748956_29102026050535_WEB.xml
   Integrated Filing- Governance | 30-SEP-2026 | None | None | 29-Oct-2026 16:59:55 | RATED_FILING_GOVERNANCE_206393_29102026165955_iXBRL_WEB.html | D_FILING_GOVERNANCE_1748939_29102026045955_WEB.xml
   Integrated Filing- Governance | 30-SEP-2026 | None | None | 23-Oct-2026 20:43:16 | RATED_FILING_GOVERNANCE_203762_23102026204315_iXBRL_WEB.html | D_FILING_GOVERNANCE_1745102_23102026084315_WEB.xml
   Integrated Filing- Financials | 30-SEP-2026 | Standalone | Audited | 23-Oct-2026 20:21:12 | INTEGRATED_FILING_INDAS_203728_23102026202112_iXBRL_WEB.html | GRATED_FILING_INDAS_1745057_23102026082111_WEB.xml
   Integrated Filing- Financials | 30-SEP-2026 | Consolidated | Audited | 23-Oct-2026 20:21:18 | INTEGRATED_FILING_INDAS_203729_23102026202117_iXBRL_WEB.html | GRATED_FILING_INDAS_1745058_23102026082117_WEB.xml
   Integrated Filing- Governance | 30-JUN-2026 | None | None | 23-Jul-2026 20:30:01 | RATED_FILING_GOVERNANCE_177560_23072026203001_iXBRL_WEB.html | D_FILING_GOVERNANCE_1700389_23072026083
… [7178 more chars truncated]
```

</details>

**🤖 Claude · 11 Nov 23:37**

You've hit your 5-hour limit · resets 12:10am (Asia/Kolkata)

---
### 🧑 User · 12 Nov 00:13

resume now

**🤖 Claude · 12 Nov 00:14**

Continuing. The integrated-filing rows also carry a plain `xbrl` XML link, which is easier to parse than the iXBRL HTML. Checking the Sep 2026 XML for INFY and HDFCBANK, plus pagination.

🔧 **Bash** — Parse integrated-filing XBRL XML for latest quarter

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && cat > "$TMPDIR/probe_x2.py" <<'EOF'
import sys, re, json, collections, datetime as dt
sys.path.insert(0, ".")
from lxml import etree
from api.ingest.nse import NSEClient
c = NSEClient()
def qd(r): return dt.datetime.strptime(r["qe_Date"], "%d-%b-%Y").date()
for sym in ["INFY", "HDFCBANK", "BAJFINANCE"]:
    d = c.get_json("/api/integrated-filing-results", {"index":"equities","symbol":sym,"period":"Quarterly","size":100})
    rows = d.get("data", []); print("=====", sym, "n", len(rows), "total", d.get("totalCount"), "page", d.get("page"), d.get("size"))
    fin = [r for r in rows if "Financial" in (r.get("type") or "") and r.get("xbrl")]
    fin.sort(key=qd, reverse=True)
    print("  fin quarters:", sorted({r["qe_Date"] for r in fin}, key=lambda s: dt.datetime.strptime(s, "%d-%b-%Y")))
    r0 = next(r for r in fin if r["consolidated"] == "Consolidated")
    print("  latest:", r0["qe_Date"], r0["xbrl"])
    raw = c.c.get(r0["xbrl"]).content
    root = etree.fromstring(raw)
    ctxs = {}
    for ctx in root.iter("{*}context"):
        per = ctx.find("{*}period")
        ctxs[ctx.get("id")] = [(etree.QName(x).localname, x.text) for x in per]
    base = {k: v for k, v in ctxs.items() if not re.search(r"\d\d[DI]$", k)}
    print("  contexts", len(ctxs), "base:", base)
    vals = {}
    for el in root.iter():
        cr = el.get("contextRef")
        if cr in base and el.text is not None:
            vals.setdefault(etree.QName(el).l
… [380 more chars truncated]
```

<details><summary>result</summary>

```
===== INFY n 24 total 24 page -1 100
  fin quarters: ['31-MAR-2025', '30-JUN-2025', '30-SEP-2025', '31-DEC-2025', '31-MAR-2026', '30-JUN-2026', '30-SEP-2026']
  latest: 30-SEP-2026 https://nsearchives.nseindia.com/corporate/xbrl/INTEGRATED_FILING_INDAS_1745058_23102026082117_WEB.xml
  contexts 142 base: {'OneD': [('startDate', '2026-07-01'), ('endDate', '2026-09-30')], 'OneI': [('instant', '2026-09-30')], 'PY_I': [('instant', '2026-03-31')], 'FourD': [('startDate', '2026-04-01'), ('endDate', '2026-09-30')], 'OneExpenses1D': [('startDate', '2026-07-01'), ('endDate', '2026-09-30')], 'OneExpenses2D': [('startDate', '2026-07-01'), ('endDate', '2026-09-30')], 'OneExpenses3D': [('startDate', '2026-07-01'), ('endDate', '2026-09-30')], 'OneExpenses4D': [('startDate', '2026-07-01'), ('endDate', '2026-09-30')], 'OneExpenses5D': [('startDate', '2026-07-01'), ('endDate', '2026-09-30')], 'OneExpenses6D': [('startDate', '2026-07-01'), ('endDate', '2026-09-30')], 'FourExpenses1D': [('startDate', '2026-04-01'), ('endDate', '2026-09-30')], 'FourExpenses2D': [('startDate', '2026-04-01'), ('endDate', '2026-09-30')], 'FourExpenses3D': [('startDate', '2026-04-01'), ('endDate', '2026-09-30')], 'FourExpenses4D': [('startDate', '2026-04-01'), ('endDate', '2026-09-30')], 'FourExpenses5D': [('startDate', '2026-04-01'), ('endDate', '2026-09-30')], 'FourExpenses6D': [('startDate', '2026-04-01'), ('endDate', '2026-09-30')], 'I_OtherNoncurrentFinancialAssets1': [('instant', '2026-09-30')], 'I_OtherNonc
… [24457 more chars truncated]
```

</details>

<details><summary>💭 thinking</summary>

Comparatives will come from the earlier quarters in the integrated-filing list, so I'm pulling the router, the cache helper, the existing brief test, the results-card rendering, and how a March filing encodes its quarter before writing the enricher.

</details>

🔧 **Bash** — Read brief router, document helper, brief test, main app

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && cat api/routers/brief.py && echo ---- && cat api/ingest/documents.py && echo ---- && cat api/tests/test_brief.py && echo ---- && sed -n 1,80p api/main.py
```

<details><summary>result</summary>

```
"""GET /brief — the Finite Brief. POST /feedback — swipe feedback."""
from __future__ import annotations

import datetime as dt
import json
from collections import defaultdict
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from api import db
from api.models import Brief, BuriedGroup, BuriedItem, Card, Counts, Window

router = APIRouter(tags=["brief"])
FIXTURES = Path(__file__).resolve().parent.parent / "tests" / "fixtures" / "cards.json"
WINDOWS = {"24h": dt.timedelta(hours=24), "3d": dt.timedelta(days=3), "7d": dt.timedelta(days=7), "30d": dt.timedelta(days=30)}
MINUTES_PER_BURIED = 0.5


def build_brief(cards: list[Card], frm: dt.datetime, to: dt.datetime, as_of: Optional[str] = None) -> Brief:
    """Pure function: rank cards, split into visible (lead+line) and buried groups, compute counts."""
    visible = sorted([c for c in cards if c.tier != "buried"], key=lambda c: (-c.priority, c.ts))
    buried = [c for c in cards if c.tier == "buried"]
    groups: dict[str, list[Card]] = defaultdict(list)
    for c in buried:
        groups["unclassified" if c.type in ("price_move", "volume_spike") else c.type].append(c)
    buried_groups = [
        BuriedGroup(category=cat, count=len(items),
                    items=[BuriedItem(id=i.id, headline=i.headline, ticker=i.ticker) for i in
                           sorted(items, key=lamb
… [7764 more chars truncated]
```

</details>

🔧 **Bash** — Check web results rendering and fixture results card

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && grep -rn "metrics\|ResultsPayload\|qoq" web/components web/app web/lib --include=*.tsx --include=*.ts | head -30; echo ----; PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
import json; cs=json.load(open('api/tests/fixtures/cards.json',encoding='utf-8'))
r=[c for c in cs if c['type']=='results']; print(json.dumps(r[0],ensure_ascii=False,indent=1)[:1800])"
```

<details><summary>result</summary>

```
web/components/cards/CardView.tsx:2:import type { Card, ResultsPayload, PeoplePayload, MovePayload, GenericPayload } from "@/lib/types";
web/components/cards/CardView.tsx:14:function Results({ p }: { p: ResultsPayload }) {
web/components/cards/CardView.tsx:27:          {p.metrics.map((m) => (
web/components/cards/CardView.tsx:31:              <td className={`py-1 text-right ${dirClass(m.qoq_pct)}`}>{fmtPct(m.qoq_pct)}</td>
web/components/cards/CardView.tsx:39:          <span key={m.name} className="tabular">{m.name} {m.pct.toFixed(1)}% <span className={dirClass(m.qoq_bps)}>{fmtBps(m.qoq_bps)} QoQ</span></span>
web/components/cards/CardView.tsx:114:          {card.type === "results" && <Results p={p as ResultsPayload} />}
web/lib/types.ts:13:export interface MetricRow { name: string; value: number; prev_q: number; prev_y: number; qoq_pct: number; yoy_pct: number }
web/lib/types.ts:14:export interface MarginRow { name: string; pct: number; qoq_bps: number; yoy_bps: number }
web/lib/types.ts:18:export interface ResultsPayload {
web/lib/types.ts:23:  metrics: MetricRow[];
web/lib/types.ts:43:export type Payload = ResultsPayload | PeoplePayload | MovePayload | GenericPayload;
----
{
 "id": "fx_results_infy",
 "type": "results",
 "ticker": "INFY",
 "company": "Infosys",
 "ts": "2026-11-10T16:05:00+05:30",
 "tier": "lead",
 "priority": 91,
 "headline": "INFY Q2 FY27: revenue +3.1% QoQ, PAT +4.4% QoQ",
 "one_liner": "Guided 1-3% CC growth for FY27; Q2 delivered 1.5% YoY CC. 
… [1571 more chars truncated]
```

</details>

**🤖 Claude · 12 Nov 00:15**

Now I need just one more probe: how a March (Q4) filing encodes the quarter, and trimmed XBRL fixtures for tests. One script covers both.

🔧 **Bash** — Save trimmed XBRL fixtures and inspect the Q4 encoding

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && mkdir -p api/tests/fixtures/xbrl && cat > "$TMPDIR/fixtures.py" <<'EOF'
import sys, re, datetime as dt
sys.path.insert(0, ".")
from lxml import etree
from api.ingest.nse import NSEClient
c = NSEClient()
def qd(r): return dt.datetime.strptime(r["qe_Date"], "%d-%b-%Y").date()
KEEP_CTX = {"OneD", "FourD", "OneI", "PY_I"}
def trim(raw: bytes) -> bytes:
    root = etree.fromstring(raw)
    for el in list(root):
        tag = etree.QName(el).localname
        if tag == "context":
            if el.get("id") not in KEEP_CTX: root.remove(el)
        elif tag in ("unit", "schemaRef"):
            pass
        elif el.get("contextRef") is not None:
            if el.get("contextRef") not in KEEP_CTX or tag.endswith("TextBlock"): root.remove(el)
    return etree.tostring(root, xml_declaration=True, encoding="utf-8")
for sym, want in [("INFY", ["30-SEP-2026", "30-JUN-2026", "30-SEP-2025", "31-MAR-2026", "31-DEC-2025"]), ("HDFCBANK", ["30-SEP-2026", "30-JUN-2026", "30-SEP-2025"]), ("BAJFINANCE", ["30-SEP-2026", "30-JUN-2026", "30-SEP-2025"])]:
    d = c.get_json("/api/integrated-filing-results", {"index":"equities","symbol":sym,"period":"Quarterly","size":100})
    fin = [r for r in d["data"] if "Financial" in (r.get("type") or "") and r.get("xbrl") and r["consolidated"] == "Consolidated"]
    for q in want:
        r = next(x for x in fin if x["qe_Date"] == q)
        raw = c.c.get(r["xbrl"]).content
        out = trim(raw)
        name = 
… [746 more chars truncated]
```

<details><summary>result</summary>

```
INFY 30-SEP-2026 152312 -> 46874 [('startDate', '2026-07-01'), ('endDate', '2026-09-30')] [('startDate', '2026-04-01'), ('endDate', '2026-09-30')]
INFY 30-JUN-2026 53642 -> 13137 [('startDate', '2026-04-01'), ('endDate', '2026-06-30')] None
INFY 30-SEP-2025 107207 -> 44979 [('startDate', '2025-07-01'), ('endDate', '2025-09-30')] [('startDate', '2025-04-01'), ('endDate', '2025-09-30')]
INFY 31-MAR-2026 151244 -> 45674 [('startDate', '2026-01-01'), ('endDate', '2026-03-31')] [('startDate', '2025-04-01'), ('endDate', '2026-03-31')]
    TypeOfReportingPeriod OneD Quarterly
    ReportingQuarter OneD Fourth quarter
    RevenueFromOperations OneD 464020000000
    ProfitLossForPeriod OneD 85090000000
    RevenueFromOperations FourD 1786500000000
    ProfitLossForPeriod FourD 294740000000
INFY 31-DEC-2025 83419 -> 20919 [('startDate', '2025-10-01'), ('endDate', '2025-12-31')] [('startDate', '2025-04-01'), ('endDate', '2025-12-31')]
HDFCBANK 30-SEP-2026 80749 -> 34244 [('startDate', '2026-07-01'), ('endDate', '2026-09-30')] [('startDate', '2026-04-01'), ('endDate', '2026-09-30')]
HDFCBANK 30-JUN-2026 41511 -> 11611 [('startDate', '2026-04-01'), ('endDate', '2026-06-30')] None
HDFCBANK 30-SEP-2025 76902 -> 34261 [('startDate', '2025-07-01'), ('endDate', '2025-09-30')] [('startDate', '2025-04-01'), ('endDate', '2025-09-30')]
BAJFINANCE 30-SEP-2026 57385 -> 45160 [('startDate', '2026-07-01'), ('endDate', '2026-09-30')] [('startDate', '2026-04-01'), ('endDate', '2026-09-30')]
… [1248 more chars truncated]
```

</details>

<details><summary>💭 thinking</summary>

I'm writing the enricher next, covering the XBRL fetch and cache, the three NSE format parsers, metric computation, comparatives, and the filings job hook. I'm dropping the two unused INFY fixtures first.

</details>

🔧 **Bash** — Write enrich_results.py and check it imports

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && rm api/tests/fixtures/xbrl/INFY_2025-12-31_consolidated.xml api/tests/fixtures/xbrl/INFY_2026-03-31_consolidated.xml && cat > api/pipeline/enrich_results.py <<'EOF'
"""Results enrichment: every number on a results card comes from the NSE XBRL filing, never from a model.

Current quarter  = XBRL of the filing (NSE "integrated filing" endpoint, post Dec-2024; legacy endpoint before).
Comparatives     = XBRL of the previous quarter and the same quarter last year (same basis), fetched from the same index.
Three NSE formats are handled: Ind-AS corporate, banking (Schedule III bank format) and NBFC Ind-AS.
EBITDA is computed as PBT + finance costs + D&A - other income (method recorded on the card).
XBRL files are cached on disk by URL; a filing's XBRL never changes (revisions get a new URL).
"""
from __future__ import annotations

import datetime as dt
import logging
import re
from pathlib import Path
from typing import Optional

from lxml import etree
from sqlalchemy import select

from api import db
from api.config import settings
from api.ingest.documents import url_key
from api.ingest.nse import NSEClient
from api.models import MarginRow, MetricRow, ResultsPayload
from api.pipeline.score import fiscal_label, period_from_text

log = logging.getLogger(__name__)
XBRL_DIR = settings.data_path / "xbrl"
XBRL_DIR.mkdir(parents=True, exist_ok=True)
CR = 1e7  # XBRL values are in rupees; cards are in ₹ Cr

# ------------------------------
… [15850 more chars truncated]
```

<details><summary>⚠️ result (error)</summary>

```
Exit code 2
/usr/bin/bash: -c: line 8: unexpected EOF while looking for matching `''
```

</details>

**🤖 Claude · 12 Nov 00:17**

The long heredoc failed to parse, as the project notes warned. Using the editor tool for the file instead.

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\pipeline\enrich_results.py` (16791 chars)

<details><summary>content</summary>

```
"""Results enrichment: every number on a results card comes from the NSE XBRL filing, never from a model.

Current quarter  = XBRL of the filing (NSE "integrated filing" endpoint, post Dec-2024; legacy endpoint before).
Comparatives     = XBRL of the previous quarter and the same quarter last year (same basis), fetched from the same index.
Three NSE formats are handled: Ind-AS corporate, banking (Schedule III bank format) and NBFC Ind-AS.
EBITDA is computed as PBT + finance costs + D&A - other income (method recorded on the card).
XBRL files are cached on disk by URL; a filing's XBRL never changes (revisions get a new URL).
"""
from __future__ import annotations

import datetime as dt
import logging
import re
from typing import Optional

from lxml import etree
from sqlalchemy import select

from api import db
from api.config import settings
from api.ingest.documents import url_key
from api.ingest.nse import NSEClient
from api.models import MarginRow, MetricRow, ResultsPayload
from api.pipeline.score import fiscal_label, period_from_text

log = logging.getLogger(__name__)
XBRL_DIR = settings.data_path / "xbrl"
XBRL_DIR.mkdir(parents=True, exist_ok=True)
CR = 1e7  # XBRL values are in rupees; cards are in Rs Cr

# ----------------------------------------------------------------------------- index of results filings per symbol


def _d(s: str, fmt: str) -> Optional[dt.date]:
    try:
        return dt.datetime.strptime(s.strip(), fmt).date()
    except (ValueError, AttributeError):
        return None


def results_index(symbol: str, client: NSEClient) -> list[dict]:
    """All quarterly results filings with an XBRL link: [{qe, basis, url, audited, filed, src}] newest first."""
    out: list[dict] = []
    try:
        d = client.get_json("/api/integrated-filing-results", {"index": "equities", "symbol": symbol, "period": "Quarterly", "size": 100})
        for r in (d.get("data", []) if isinstance(d, dict) else []):
            if "Financial" not in (r.get("type") or "") or not r.get("xbrl"):
                continue
            qe = _d(r.get("qe_Date") or "", "%d-%b-%Y")
            if qe:
                out.append({"qe": qe, "basis": "consolidated" if (r.get("consolidated") or "").lower().startswith("cons") else "standalone",
                            "url": r["xbrl"], "audited": r.get("audited"), "filed": r.get("broadcast_Date") or r.get("creation_Date"),
                            "src": "integrated"})
    except Exception as e:  # NSE blocked / shape change: fall through to legacy
        log.warning("integrated-filing index failed for %s: %s", symbol, e)
    try:
        for r in client.financial_results(symbol) or []:
            if not r.get("xbrl") or r.get("period") not in (None, "Quarterly"):
                continue
            qe = _d(r.get("toDate") or "", "%d-%b-%Y")
            if qe:
                out.append({"qe": qe, "basis": "consolidated" if (r.get("consolidated") or "") == "Consolidated" else "standalone",
                
… [13790 more chars truncated]
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\pipeline\enrich_results.py (file state is current in your context — no need to Read it back)
```

</details>

**🤖 Claude · 12 Nov 00:18**

Smoke-testing the parser and metric math on the saved fixtures before wiring it into the job.

🔧 **Bash** — Smoke-test parser and payload math on fixtures

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && cat > "$TMPDIR/smoke.py" <<'EOF'
import sys, datetime as dt
sys.path.insert(0, ".")
from pathlib import Path
from api.pipeline import enrich_results as er
FX = Path("api/tests/fixtures/xbrl")
def load(sym, q): return er.parse_quarter((FX / f"{sym}_{q}_consolidated.xml").read_bytes())
for sym in ["INFY", "HDFCBANK", "BAJFINANCE"]:
    cur, pq, py = load(sym, "2026-09-30"), load(sym, "2026-06-30"), load(sym, "2025-09-30")
    print(sym, cur["format"], cur["basis"], cur["start"], cur["end"], "tags", len(cur["v"]))
    p, gaps = er.build_payload(cur, pq, py, "consolidated")
    for m in p.metrics: print("   ", m.name, m.value, m.prev_q, m.prev_y, m.qoq_pct, m.yoy_pct)
    print("   margins", p.margins, p.ebitda_method, "gaps", gaps)
    h = er.headline_from_payload(sym, p, dt.date(2026, 9, 30)); print("   H", len(h), h)
    o = er.one_liner_from_payload(p); print("   O", len(o or ""), o)
print(er._prev_quarter_end(dt.date(2026,9,30)), er._prev_quarter_end(dt.date(2026,3,31)), er._prev_quarter_end(dt.date(2026,12,31)), er.period_label(dt.date(2026,3,31)), er.inr(129359.4), er.inr(999), er.inr(1234567))
EOF
PYTHONUTF8=1 api/.venv/Scripts/python.exe "$TMPDIR/smoke.py"
```

<details><summary>result</summary>

```
INFY indas consolidated 2026-07-01 2026-09-30 tags 51
    Revenue 49244.0 48211.0 44490.0 2.1 10.7
    EBITDA 11689.0 11409.0 10535.0 2.5 11.0
    PBT 11063.0 11028.0 10229.0 0.3 8.2
    PAT 7838.0 7775.0 7375.0 0.8 6.3
   margins [MarginRow(name='EBITDA margin', pct=23.7, qoq_bps=7, yoy_bps=6), MarginRow(name='PAT margin', pct=15.9, qoq_bps=-21, yoy_bps=-66)] computed_excl_other_income gaps []
   H 60 INFY Q2 FY27: rev ₹49,244 Cr +10.7% YoY, PAT ₹7,838 Cr +6.3%
   O 99 EBITDA margin 23.7% (+7 bps QoQ, +6 bps YoY); EBITDA ₹11,689 Cr +2.5% QoQ. Consolidated, from XBRL.
HDFCBANK banking consolidated 2026-07-01 2026-09-30 tags 45
    NII 44464.2 42949.7 40252.98 3.5 10.5
    PPOP 32871.54 30996.0 30940.72 6.1 6.2
    Provisions 4209.0 3802.84 4281.83 10.7 -1.7
    PAT 20700.03 20382.69 19610.67 1.6 5.6
   margins None None gaps []
   H 65 HDFCBANK Q2 FY27: NII ₹44,464 Cr +10.5% YoY, PAT ₹20,700 Cr +5.6%
   O 51 PPOP ₹32,872 Cr +6.1% QoQ. Consolidated, from XBRL.
BAJFINANCE nbfc consolidated 2026-07-01 2026-09-30 tags 56
    NII 13334.66 12570.64 10784.69 6.1 23.6
    PPOP 10699.56 10137.33 8873.58 5.5 20.6
    Provisions 2166.09 1993.44 2268.75 8.7 -4.5
    PAT 6366.57 6080.6 4947.76 4.7 28.7
   margins None None gaps []
   H 67 BAJFINANCE Q2 FY27: NII ₹13,335 Cr +23.6% YoY, PAT ₹6,367 Cr +28.7%
   O 51 PPOP ₹10,700 Cr +5.5% QoQ. Consolidated, from XBRL.
2026-06-30 2025-12-31 2026-09-30 Q4 FY26 (Jan-Mar 2026) 1,29,359 999 12,34,567
```

</details>

**🤖 Claude · 12 Nov 00:18**

All three formats compute correctly, headlines stay under 70 chars. Now in parallel: write the test file, wire the enricher into the filings job and Makefile, and run it against the real local DB.

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\tests\test_results.py` (3778 chars)

<details><summary>content</summary>

```
"""Results enrichment on real NSE XBRL fixtures (trimmed to the OneD/FourD contexts). No network."""
import datetime as dt
from pathlib import Path

import pytest

from api.models import ResultsPayload
from api.pipeline import enrich_results as er

FX = Path(__file__).parent / "fixtures" / "xbrl"


def load(sym: str, q: str) -> dict:
    return er.parse_quarter((FX / f"{sym}_{q}_consolidated.xml").read_bytes())


def payload_for(sym: str):
    return er.build_payload(load(sym, "2026-09-30"), load(sym, "2026-06-30"), load(sym, "2025-09-30"), "consolidated")


def test_parse_quarter_reads_period_basis_and_format():
    cur = load("INFY", "2026-09-30")
    assert (cur["start"], cur["end"]) == (dt.date(2026, 7, 1), dt.date(2026, 9, 30))
    assert cur["basis"] == "consolidated" and cur["format"] == "indas"
    assert cur["v"]["RevenueFromOperations"] == pytest.approx(49244.0)  # rupees -> Rs Cr
    assert load("HDFCBANK", "2026-09-30")["format"] == "banking"
    assert load("BAJFINANCE", "2026-09-30")["format"] == "nbfc"


def test_standard_metrics_are_arithmetic_on_xbrl_tags():
    cur = load("INFY", "2026-09-30")
    v = cur["v"]
    m, method, gaps = er.compute_metrics(cur)
    assert gaps == [] and method == "computed_excl_other_income"
    assert m["Revenue"] == pytest.approx(v["RevenueFromOperations"])
    assert m["EBITDA"] == pytest.approx(v["ProfitBeforeTax"] + v["FinanceCosts"] + v["DepreciationDepletionAndAmortisationExpense"] - v["OtherIncome"])
    assert m["PBT"] == pytest.approx(v["ProfitBeforeTax"]) and m["PAT"] == pytest.approx(v["ProfitLossForPeriod"])


def test_lender_variants():
    bank = er.compute_metrics(load("HDFCBANK", "2026-09-30"))[0]
    vb = load("HDFCBANK", "2026-09-30")["v"]
    assert bank["NII"] == pytest.approx(vb["InterestEarned"] - vb["InterestExpended"])
    assert set(bank) == {"NII", "PPOP", "Provisions", "PAT"}
    nbfc = er.compute_metrics(load("BAJFINANCE", "2026-09-30"))[0]
    vn = load("BAJFINANCE", "2026-09-30")["v"]
    assert nbfc["NII"] == pytest.approx(vn["InterestEarned"] - vn["FinanceCosts"])
    assert nbfc["PPOP"] == pytest.approx(vn["ProfitBeforeTax"] + vn["ImpairmentOnFinancialInstruments"])


@pytest.mark.parametrize("sym", ["INFY", "HDFCBANK", "BAJFINANCE"])
def test_payload_validates_contract_and_copy_limits(sym):
    p, gaps = payload_for(sym)
    assert isinstance(p, ResultsPayload) and p.extraction == "xbrl" and gaps == []
    assert len(p.metrics) == 4 and all(m.prev_q > 0 and m.prev_y > 0 for m in p.metrics)
    for m in p.metrics:
        assert m.qoq_pct == pytest.approx((m.value - m.prev_q) / m.prev_q * 100, abs=0.06)
        assert m.yoy_pct == pytest.approx((m.value - m.prev_y) / m.prev_y * 100, abs=0.06)
    assert p.period == "Q2 FY27 (Jul-Sep 2026)"
    assert p.variant == ("standard" if sym == "INFY" else "lender")
    h = er.headline_from_payload(sym, p, dt.date(2026, 9, 30))
    assert len(h) <= 70 and "!" not in h and h.startswith(f"{sym} Q2 FY27:")
    o = er.one_liner_fro
… [777 more chars truncated]
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\tests\test_results.py (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\jobs\run_filings.py`

<details><summary>diff</summary>

```
- print("classified:", classify_pending())
-         print("scored:", score_pending())
-     except ImportError:
-         print("classify/score: pipeline not built yet")
+ print("classified:", classify_pending())
+         print("scored:", score_pending())
+     except ImportError:
+         print("classify/score: pipeline not built yet")
+     from api.pipeline.enrich_results import enrich_results
+     print("results:", enrich_results())
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\jobs\run_filings.py has been updated successfully.
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\Makefile`

<details><summary>diff</summary>

```
- eod: ## load EOD prices, compute anomalies, explain moves
+ enrich: ## attach XBRL numbers to results cards (re-run with FORCE=1 to rebuild)
+ 	$(PY) -c "from api.pipeline.enrich_results import enrich_results; print(enrich_results(force=bool('$(FORCE)')))"
+ 
+ eod: ## load EOD prices, compute anomalies, explain moves
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\Makefile has been updated successfully.
```

</details>

**🤖 Claude · 12 Nov 00:19**

Tests and the real-DB run are independent, so I'm running both now, plus adding the new target to the Makefile's phony list.

🔧 **Bash** — Run the full test suite

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -m pytest api/tests -q 2>&1 | tail -8
```

<details><summary>result</summary>

```
.......................                                                  [100%]
23 passed in 1.26s
```

</details>

🔧 **Bash** — Run results enrichment against the local DB (fetches NSE XBRL)

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
import logging; logging.basicConfig(level=logging.WARNING)
from api.pipeline.enrich_results import enrich_results
print(enrich_results())
" 2>&1 | tail -15
```

<details><summary>result</summary>

```
{'enriched': 20, 'skipped': 0, 'failed': 0}
```

</details>

<details><summary>💭 thinking</summary>

All 20 primary results filings are enriched with no failures; I'm checking the stored headlines and gaps and the brief endpoint's results cards, then fixing the phony target list.

</details>

🔧 **Bash** — Inspect enriched headlines, gaps, and the brief output

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && sed -i 's/^.PHONY: dev api web ingest eod research test seed vapid spikes/.PHONY: dev api web ingest enrich eod research test seed vapid spikes/' Makefile && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
from api import db
from sqlalchemy import select
with db.session() as s:
    for f in s.scalars(select(db.Filing).where(db.Filing.category=='results').order_by(db.Filing.ts)):
        p = f.payload or {}
        if p.get('collapsed_into'): continue
        r = p.get('results', {}); pl = p.get('payload', {})
        print(f.tier, f.ticker, f.ts.date(), '|', f.headline, '|', pl.get('basis'), pl.get('variant'), r.get('format'), '| gaps:', r.get('gaps'))
        print('      ', f.one_liner)
print('--- brief 30d')
from fastapi.testclient import TestClient
from api.main import app
with TestClient(app) as c:
    b = c.get('/brief?window=30d').json()
    print(b['counts'], b['minutes_saved'])
    rc = [x for x in b['cards'] if x['type']=='results']
    print(len(rc), 'results cards visible;', sum(1 for x in rc if x['payload'].get('extraction')=='xbrl'), 'with xbrl payload')
    import json; print(json.dumps(rc[0], ensure_ascii=False)[:900])
"
```

<details><summary>result</summary>

```
buried SUNPHARMA 2026-10-12 | SUNPHARMA Q2 FY27: rev ₹16,199 Cr +11.9% YoY, PAT ₹1,995 Cr -36.2% | consolidated standard indas | gaps: []
       EBITDA margin 21.5% (-609 bps QoQ, -982 bps YoY); EBITDA ₹3,475 Cr -17.5% QoQ. Consolidated, from XBRL.
lead POLYCAB 2026-10-15 | POLYCAB Q2 FY27: rev ₹9,899 Cr +52.8% YoY, PAT ₹990 Cr +42.9% | consolidated standard indas | gaps: []
       EBITDA margin 14.4% (+53 bps QoQ, -139 bps YoY); EBITDA ₹1,422 Cr +25.2% QoQ. Consolidated, from XBRL.
lead PERSISTENT 2026-10-15 | PERSISTENT Q2 FY27: rev ₹4,664 Cr +30.3% YoY, PAT ₹352 Cr -25.4% | consolidated standard indas | gaps: []
       EBITDA margin 13.6% (-261 bps QoQ, -549 bps YoY); EBITDA ₹633 Cr -9.1% QoQ. Consolidated, from XBRL.
lead HDFCBANK 2026-10-17 | HDFCBANK Q2 FY27: NII ₹44,464 Cr +10.5% YoY, PAT ₹20,700 Cr +5.6% | consolidated lender banking | gaps: []
       PPOP ₹32,872 Cr +6.1% QoQ. Consolidated, from XBRL.
lead BAJFINANCE 2026-10-19 | BAJFINANCE Q2 FY27: NII ₹13,335 Cr +23.6% YoY, PAT ₹6,367 Cr +28.7% | consolidated lender nbfc | gaps: []
       PPOP ₹10,700 Cr +5.5% QoQ. Consolidated, from XBRL.
lead ETERNAL 2026-10-21 | ETERNAL Q2 FY27: rev ₹24,138 Cr +77.6% YoY, PAT ₹125 Cr +92.3% | consolidated standard indas | gaps: []
       EBITDA margin 3.1% (+18 bps QoQ, +136 bps YoY); EBITDA ₹752 Cr +26.6% QoQ. Consolidated, from XBRL.
lead INFY 2026-10-23 | INFY Q2 FY27: rev ₹49,244 Cr +10.7% YoY, PAT ₹7,838 Cr +6.3% | consolidated standard indas | gaps: []
       
… [4350 more chars truncated]
```

</details>

<details><summary>💭 thinking</summary>

Two issues showed up: a SUNPHARMA board-meeting notice got Q2 numbers filed 18 days later, and INDIGO's loss displays as a positive percentage. I'm adding a filed-date check, loss-aware headlines, a timezone fix, and tests for both.

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\pipeline\enrich_results.py`

<details><summary>diff</summary>

```
- rows = [r for r in index if r["qe"] == qe]
-     if not rows:
-         return {"gaps": [f"no XBRL in NSE results index for quarter ended {qe}"]}
-     row = next((r for r in rows if r["basis"] == "consolidated"), rows[0])
+ rows = [r for r in index if r["qe"] == qe]
+     if not rows:
+         return {"gaps": [f"no XBRL in NSE results index for quarter ended {qe}"]}
+     # The XBRL is broadcast the same day as the results filing (next morning at the latest). A results-looking
+     # filing whose XBRL arrived weeks later (board-meeting notice, listing update) must not get those numbers.
+     near = [r for r in rows if _filed_within(r, f.ts, MAX_FILED_GAP_DAYS)]
+     if not near:
+         return {"gaps": [f"no XBRL filed within {MAX_FILED_GAP_DAYS} days of this filing (quarter ended {qe})"]}
+     row = next((r for r in near if r["basis"] == "consolidated"), near[0])
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\pipeline\enrich_results.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\pipeline\enrich_results.py`

<details><summary>diff</summary>

```
- def _year_ago(qe: dt.date) -> dt.date:
+ MAX_FILED_GAP_DAYS = 2
+ 
+ 
+ def _filed_date(r: dict) -> Optional[dt.date]:
+     s = (r.get("filed") or "").strip()
+     return _d(s[:11], "%d-%b-%Y") or _d(s[:10], "%Y-%m-%d")
+ 
+ 
+ def _filed_within(r: dict, ts: dt.datetime, days: int) -> bool:
+     fd = _filed_date(r)
+     if fd is None:
+         return True  # index row without a date: do not block on it
+     return abs((fd - ts.date()).days) <= days
+ 
+ 
+ def _year_ago(qe: dt.date) -> dt.date:
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\pipeline\enrich_results.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\pipeline\enrich_results.py`

<details><summary>diff</summary>

```
- q = fiscal_label(quarter_end)
-     tname = "rev" if "Revenue" in by else "NII"
-     if top and pat:
-         for h in (f"{ticker} {q}: {tname} ₹{inr(top.value)} Cr {signed(top.yoy_pct)} YoY, PAT ₹{inr(pat.value)} Cr {signed(pat.yoy_pct)}",
-                   f"{ticker} {q}: {tname} {signed(top.yoy_pct)} YoY, PAT {signed(pat.yoy_pct)} YoY",
-                   f"{ticker} {q}: PAT ₹{inr(pat.value)} Cr {signed(pat.yoy_pct)} YoY"):
-             if len(h) <= 70:
-                 return h
-     if pat:
-         return f"{ticker} {q}: PAT ₹{inr(pat.value)} Cr"[:70]
-     return f"{ticker} {q} results ({p.basis})"[:70]
+ q = fiscal_label(quarter_end)
+     tname = "rev" if "Revenue" in by else "NII"
+     if pat and pat.value < 0:  # a loss: percentages against a negative base mislead, state both amounts instead
+         was = f" (vs ₹{inr(pat.prev_y)} Cr)" if pat.prev_y else ""
+         if pat.prev_y > 0:
+             was = f" (profit ₹{inr(pat.prev_y)} Cr yr ago)"
+         cands = ([f"{ticker} {q}: {tname} ₹{inr(top.value)} Cr {signed(top.yoy_pct)} YoY, loss ₹{inr(pat.value)} Cr{was}"] if top else []) + \
+                 [f"{ticker} {q}: {tname} {signed(top.yoy_pct)} YoY, loss ₹{inr(pat.value)} Cr{was}" if top else "",
+                  f"{ticker} {q}: loss ₹{inr(pat.value)} Cr{was}", f"{ticker} {q}: loss ₹{inr(pat.value)} Cr"]
+         return next(h for h in cands if h and len(h) <= 70)
+     if top and pat:
+         for h in (f"{ticker} {q}: {tname} ₹{inr(top.value)} Cr {signed(top.yoy_pct)} YoY, PAT ₹{inr(pat.value)} Cr {signed(pat.yoy_pct)}",
+                   f"{ticker} {q}: {tname} {signed(top.yoy_pct)} YoY, PAT {signed(pat.yoy_pct)} YoY",
+                   f"{ticker} {q}: PAT ₹{inr(pat.value)} Cr {signed(pat.yoy_pct)} YoY"):
+             if len(h) <= 70:
+                 return h
+     if pat:
+         retu
+ … [101 more chars truncated]
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\pipeline\enrich_results.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\routers\brief.py`

<details><summary>diff</summary>

```
- def filing_to_card(f: db.Filing) -> Card:
-     return Card(id=f.id, type=f.card_type or f.category or "unclassified", ticker=f.ticker, company=f.payload.get("company", f.ticker) if f.payload else f.ticker,
-                 ts=f.ts.isoformat(), tier=f.tier or "buried", priority=f.priority or 0, headline=f.headline or (f.subject or "")[:70],
+ IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
+ 
+ 
+ def filing_to_card(f: db.Filing) -> Card:
+     ts = f.ts if f.ts.tzinfo else f.ts.replace(tzinfo=IST)  # SQLite drops the offset; filings are stamped in IST
+     return Card(id=f.id, type=f.card_type or f.category or "unclassified", ticker=f.ticker, company=f.payload.get("company", f.ticker) if f.payload else f.ticker,
+                 ts=ts.isoformat(), tier=f.tier or "buried", priority=f.priority or 0, headline=f.headline or (f.subject or "")[:70],
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\routers\brief.py has been updated successfully.
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\tests\test_results.py`

<details><summary>diff</summary>

```
- def test_quarter_helpers():
+ def test_loss_headline_states_amounts_not_percentages():
+     p, _ = payload_for("INFY")
+     pat = next(m for m in p.metrics if m.name == "PAT")
+     pat.value, pat.prev_y, pat.yoy_pct = -1879.0, -2582.0, 27.2
+     h = er.headline_from_payload("INDIGO", p, dt.date(2026, 9, 30))
+     assert len(h) <= 70 and "loss ₹1,879 Cr" in h and "+27.2%" not in h.split("loss")[1]
+     pat.prev_y = 500.0
+     assert "profit ₹500 Cr yr ago" in er.headline_from_payload("INDIGO", p, dt.date(2026, 9, 30))
+ 
+ 
+ def test_filed_window_rejects_xbrl_broadcast_weeks_later():
+     ts = dt.datetime(2026, 10, 12, 18, 0, tzinfo=dt.timezone(dt.timedelta(hours=5, minutes=30)))
+     assert not er._filed_within({"filed": "30-Oct-2026 19:05:00"}, ts, er.MAX_FILED_GAP_DAYS)
+     assert er._filed_within({"filed": "13-Oct-2026 09:05:00"}, ts, er.MAX_FILED_GAP_DAYS)
+     assert er._filed_within({"filed": None}, ts, er.MAX_FILED_GAP_DAYS)
+ 
+ 
+ def test_quarter_helpers():
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\tests\test_results.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**🤖 Claude · 12 Nov 00:21**

Running the tests and the forced re-enrichment together.

🔧 **Bash** — Run the full test suite

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -m pytest api/tests -q 2>&1 | tail -8
```

<details><summary>result</summary>

```
>       assert len(h) <= 70 and "loss ₹1,879 Cr" in h and "+27.2%" not in h.split("loss")[1]
E       AssertionError: assert (63 <= 70 and 'loss ₹1,879 Cr' in 'INDIGO Q2 FY27: rev +10.7% YoY, loss ₹-1,879 Cr (vs ₹-2,582 Cr)')
E        +  where 63 = len('INDIGO Q2 FY27: rev +10.7% YoY, loss ₹-1,879 Cr (vs ₹-2,582 Cr)')

api\tests\test_results.py:78: AssertionError
=========================== short test summary info ===========================
FAILED api/tests/test_results.py::test_loss_headline_states_amounts_not_percentages
1 failed, 24 passed in 1.32s
```

</details>

**🤖 Claude · 12 Nov 00:21**

The headline keeps the minus sign on a loss. Fixing to use absolute amounts.

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\pipeline\enrich_results.py`

<details><summary>diff</summary>

```
- was = f" (vs ₹{inr(pat.prev_y)} Cr)" if pat.prev_y else ""
-         if pat.prev_y > 0:
-             was = f" (profit ₹{inr(pat.prev_y)} Cr yr ago)"
-         cands = ([f"{ticker} {q}: {tname} ₹{inr(top.value)} Cr {signed(top.yoy_pct)} YoY, loss ₹{inr(pat.value)} Cr{was}"] if top else []) + \
-                 [f"{ticker} {q}: {tname} {signed(top.yoy_pct)} YoY, loss ₹{inr(pat.value)} Cr{was}" if top else "",
-                  f"{ticker} {q}: loss ₹{inr(pat.value)} Cr{was}", f"{ticker} {q}: loss ₹{inr(pat.value)} Cr"]
+ loss, prev = inr(abs(pat.value)), inr(abs(pat.prev_y))
+         was = f" (vs ₹{prev} Cr loss)" if pat.prev_y < 0 else f" (profit ₹{prev} Cr yr ago)" if pat.prev_y > 0 else ""
+         cands = ([f"{ticker} {q}: {tname} ₹{inr(top.value)} Cr {signed(top.yoy_pct)} YoY, loss ₹{loss} Cr{was}"] if top else []) + \
+                 [f"{ticker} {q}: {tname} {signed(top.yoy_pct)} YoY, loss ₹{loss} Cr{was}" if top else "",
+                  f"{ticker} {q}: loss ₹{loss} Cr{was}", f"{ticker} {q}: loss ₹{loss} Cr"]
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\pipeline\enrich_results.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Bash** — Run the full test suite

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -m pytest api/tests -q 2>&1 | tail -4
```

<details><summary>result</summary>

```
.........................                                                [100%]
25 passed in 0.85s
```

</details>

🔧 **Bash** — Force re-enrich and list resulting headlines and gaps

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
import logging; logging.basicConfig(level=logging.WARNING)
from api.pipeline.enrich_results import enrich_results
print(enrich_results(force=True))
from api import db
from sqlalchemy import select
with db.session() as s:
    for f in s.scalars(select(db.Filing).where(db.Filing.category=='results').order_by(db.Filing.ts)):
        p = f.payload or {}
        if p.get('collapsed_into'): continue
        r = p.get('results', {})
        print(f.tier, f.ticker, f.ts.date(), '|', f.headline, '| gaps:', r.get('gaps'))
" 2>&1 | tail -25
```

<details><summary>result</summary>

```
{'enriched': 18, 'skipped': 0, 'failed': 2}
buried SUNPHARMA 2026-10-12 | SUNPHARMA Q2 FY27: rev ₹16,199 Cr +11.9% YoY, PAT ₹1,995 Cr -36.2% | gaps: ['no XBRL filed within 2 days of this filing (quarter ended 2026-09-30)']
lead POLYCAB 2026-10-15 | POLYCAB Q2 FY27: rev ₹9,899 Cr +52.8% YoY, PAT ₹990 Cr +42.9% | gaps: []
lead PERSISTENT 2026-10-15 | PERSISTENT Q2 FY27: rev ₹4,664 Cr +30.3% YoY, PAT ₹352 Cr -25.4% | gaps: []
lead HDFCBANK 2026-10-17 | HDFCBANK Q2 FY27: NII ₹44,464 Cr +10.5% YoY, PAT ₹20,700 Cr +5.6% | gaps: []
lead BAJFINANCE 2026-10-19 | BAJFINANCE Q2 FY27: NII ₹13,335 Cr +23.6% YoY, PAT ₹6,367 Cr +28.7% | gaps: []
lead ETERNAL 2026-10-21 | ETERNAL Q2 FY27: rev ₹24,138 Cr +77.6% YoY, PAT ₹125 Cr +92.3% | gaps: []
lead INFY 2026-10-23 | INFY Q2 FY27: rev ₹49,244 Cr +10.7% YoY, PAT ₹7,838 Cr +6.3% | gaps: []
lead LT 2026-10-27 | LT Q2 FY27: rev ₹78,750 Cr +15.8% YoY, PAT ₹5,949 Cr +27.2% | gaps: []
lead RELIANCE 2026-10-27 | RELIANCE Q2 FY27: rev ₹3,32,861 Cr +28.6% YoY, PAT ₹29,550 Cr +33.8% | gaps: ['no XBRL filed within 2 days of this filing (quarter ended 2026-09-30)']
lead ADANIPORTS 2026-10-28 | ADANIPORTS Q2 FY27: rev ₹11,340 Cr +23.7% YoY, PAT ₹3,682 Cr +18.0% | gaps: []
lead ASIANPAINT 2026-10-29 | ASIANPAINT Q2 FY27: rev ₹9,977 Cr +16.9% YoY, PAT ₹1,085 Cr +6.6% | gaps: []
lead SUZLON 2026-10-29 | SUZLON Q2 FY27: rev ₹4,876 Cr +26.0% YoY, PAT ₹394 Cr -69.2% | gaps: []
lead INDIGO 2026-10-29 | INDIGO Q2 FY27: rev +25.9% YoY, loss ₹1,879 Cr 
… [735 more chars truncated]
```

</details>

<details><summary>💭 thinking</summary>

Two filings rejected by the new window check still hold stale numbers, so I'm making the failure path reset the card to its generic form. I'll record the design decisions alongside that.

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\pipeline\enrich_results.py`

<details><summary>diff</summary>

```
- if not res or "payload" not in res:
-                 p["results"] = {"gaps": (res or {}).get("gaps", ["no quarter end found"])}
-                 f.payload = p
-                 failed += 1
-                 continue
+ if not res or "payload" not in res:
+                 p["results"] = {"gaps": (res or {}).get("gaps", ["no quarter end found"])}
+                 if (p.get("payload") or {}).get("extraction") == "xbrl":  # stale numbers from an earlier run: revert
+                     p["payload"] = {"summary": clean_subject(f.ticker, f.subject or "")}
+                     p["sources"] = [x for x in p.get("sources", []) if not x["id"].startswith("s_x_")]
+                     p["chips"] = [c for c in p.get("chips", []) if c.get("label") != "Open XBRL"]
+                     f.headline = headline_for(f.ticker, f.subject or "", "results", f.body_text or "")
+                     f.one_liner = None
+                 f.payload = p
+                 failed += 1
+                 continue
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\pipeline\enrich_results.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\pipeline\enrich_results.py`

<details><summary>diff</summary>

```
- from api.pipeline.score import fiscal_label, period_from_text
+ from api.pipeline.classify import clean_subject
+ from api.pipeline.score import fiscal_label, headline_for, period_from_text
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\pipeline\enrich_results.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Bash** — Force re-enrich and show the reverted filings

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
import logging; logging.basicConfig(level=logging.WARNING)
from api.pipeline.enrich_results import enrich_results
print(enrich_results(force=True))
from api import db
from sqlalchemy import select
with db.session() as s:
    for f in s.scalars(select(db.Filing).where(db.Filing.category=='results').order_by(db.Filing.ts)):
        p = f.payload or {}
        if p.get('collapsed_into') or not p.get('results',{}).get('gaps'): continue
        print(f.tier, f.ticker, f.ts.date(), '|', f.headline, '|', p.get('payload'), '|', [x['label'] for x in p.get('sources',[])], [c['label'] for c in p.get('chips',[])])
" 2>&1 | tail -6
```

<details><summary>result</summary>

```
{'enriched': 18, 'skipped': 0, 'failed': 2}
buried SUNPHARMA 2026-10-12 | SUNPHARMA: Outcome of the Board Meeting held on 12 October 2026 | {'summary': 'Outcome of the Board Meeting held on 12 October 2026'} | ['Filing (NSE)'] ['Open filing', 'Research']
lead RELIANCE 2026-10-27 | RELIANCE: Q2 FY27 results (consolidated, half-year ended 30 Sep 2026) | {'summary': 'Trading in equity shares of Jio Platforms Limited (JPL) will commence from October 28, 2026.Further, a meeting of board of directors of JPL is scheduled to be held on Friday, October 30, 2026, inter alia, to consider and approve the standalone and consolidated unaudited financial results of JPL for the quarter and half year ended September 30, 2026'} | ['Filing (NSE)'] ['Open filing', 'Research']
```

</details>

**🤖 Claude · 12 Nov 00:22**

Reverts work. Now the test run, the DECISIONS entry, and the STATE handoff can all go at once.

🔧 **Bash** — Run the full test suite

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -m pytest api/tests -q 2>&1 | tail -3
```

<details><summary>result</summary>

```
.........................                                                [100%]
25 passed in 0.85s
```

</details>

🔧 **Bash** — Append the results-enrichment decision entry

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && cat >> docs/DECISIONS.md <<'EOF'

## 2026-11-12 (00:30) — Results numbers: NSE integrated-filing XBRL, comparatives from earlier quarters
- Finding: `/api/corporates-financial-results` stops at the Dec-2024 quarter. From the quarter ended 31 Dec 2024
  (SEBI integrated filing) results live at `/api/integrated-filing-results?index=equities&symbol=X&period=Quarterly&size=100`
  → `data[]` with `type` ("Integrated Filing- Financials" / "- Governance"), `qe_Date` (DD-MON-YYYY), `consolidated`
  ("Consolidated"/"Standalone"), `audited`, `broadcast_Date`, `xbrl` (plain XML, the one we parse) and `ixbrl` (HTML).
  7 quarters are listed (Mar-2025 → Sep-2026), enough for QoQ and YoY; the legacy endpoint is merged in for older quarters.
- XBRL contexts: only `OneD` (the quarter, also for Q4), `FourD` (YTD), `OneI`/`PY_I` (instants). No prior-period facts
  in the file → comparatives come from the previous quarter's and the year-ago quarter's XBRL (same basis).
  Values are in rupees (÷1e7 → ₹ Cr) even though `LevelOfRounding` says Crores.
- Three tag sets (format detected from tags, not from `Company.is_lender`): Ind-AS corporate (`RevenueFromOperations`,
  `ProfitBeforeTax`, `FinanceCosts`, `DepreciationDepletionAndAmortisationExpense`, `OtherIncome`, `ProfitLossForPeriod`);
  banking (`InterestEarned`, `InterestExpended`, `OperatingProfitBeforeProvisionAndContingencies`,
  `ProvisionsOtherThanTaxAndContingencies`, `ProfitLossForThePeri
… [1395 more chars truncated]
```

<details><summary>result</summary>

```
ok
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md`

<details><summary>diff</summary>

```
- > Last updated: 2026-11-11 21:10 IST
- 
- ## Current phase
- Phase 1 — Push backend + app shell (started early, evening of Wed 11 Nov). Phase 0 local acceptance met;
- **deploys still pending user account steps** (see Blockers). Schedule: roughly on track again — ingestion,
- classifier, scorer, anomalies and explain-move are done a day early; results enrichment + swipe UI remain for Thu.
+ > Last updated: 2026-11-12 00:40 IST
+ 
+ ## Current phase
+ Phase 1 — Push backend + app shell. Phase 0 local acceptance met; **deploys still pending user account steps**
+ (see Blockers). Backend side of Phase 1 is done (ingest, classify, score, collapse, anomalies, explain, results
+ numbers); the swipe UI on real data remains for Thu.
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md has been updated successfully.
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md`

<details><summary>diff</summary>

```
- | 1 Push backend + app shell | Thu 12 Nov | ~60% (ingest, classify, score, collapse, anomalies, explain done) |
+ | 1 Push backend + app shell | Thu 12 Nov | ~75% (backend done incl. results numbers; swipe UI + deploys left) |
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md has been updated successfully.
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md`

<details><summary>diff</summary>

```
- ## Last completed
- - Ingestion:
+ ## Last completed
+ - **Results enrichment** `api/pipeline/enrich_results.py` (2026-11-12 00:30): NSE integrated-filing XBRL → Revenue/
+   EBITDA/PBT/PAT (+ margins) or NII/PPOP/Provisions/PAT for banks and NBFCs, QoQ/YoY from the previous quarters'
+   XBRL, numeric headlines + one-liners, XBRL source + "Open XBRL" chip, 2-day filed-date guard, loss-aware copy.
+   Wired into `jobs/run_filings.py` and `make enrich`. 18/20 primary results cards on the 30-day backfill carry
+   numbers (0 LLM calls); tests `api/tests/test_results.py` on trimmed real XBRL fixtures (INFY, HDFCBANK, BAJFINANCE).
+ - Ingestion:
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md has been updated successfully.
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md`

<details><summary>diff</summary>

```
- ## Next 3 tasks
- 1. **enrich_results.py** — XBRL from `/api/corporates-financial-results` (fields per DECISIONS spike), compute
-    Revenue/EBITDA/PBT/PAT + QoQ/YoY + margins in code; lender variant (HDFCBANK, BAJFINANCE); comparatives from
-    previous filings' XBRL (contexts) else screener quarterly table; attach `ResultsPayload` + headline with numbers.
-    Acceptance: ≥ 1 real results card shows all four metrics with QoQ/YoY.
- 2. **Brief UI on real data** — swipe (framer-motion drag: right=noted, left=less → `POST /feedback`, toast+undo),
-    "+N related" chip, source bottom sheet (PDF link), `NEXT_PUBLIC_FIXTURE` off by default once API deployed.
- 3. **Deploys + cron** — user steps below; then `.github/workflows/{filings,eod}.yml` (best-effort; NSE may block
-    Actions IPs → fallback is `make ingest` locally against Supabase).
+ ## Next 3 tasks
+ 1. **Brief UI on real data** — point `web/` at `http://127.0.0.1:8000/brief` (env `NEXT_PUBLIC_API_URL`, fixture
+    off), check the results card renders the XBRL payload (lender variant has no margins), swipe (framer-motion
+    drag: right=noted, left=less → `POST /feedback` with ticker+category, toast+undo), "+N related" chip from
+    `payload.related_count`, source bottom sheet (XBRL + PDF links).
+ 2. **Deploys + cron** — user steps below; then `.github/workflows/{filings,eod}.yml` (best-effort; NSE may block
+    Actions IPs → fallback is `make ingest` locally against Supabase).
+ 3. **Phase 2 kick-off** — cheap-LLM `one_liner` for generic "Disclosure under Reg 30" leads and the SUZLON credit
+    rating cards (LLM router + SQL cache first: `api/llm/router.py`), then the pull engine (`make research T=INFY`).
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md has been updated successfully.
```

</details>

**🤖 Claude · 12 Nov 00:23**

Finishing the STATE handoff (known issues, metrics, resume pointer), then committing.

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md`

<details><summary>diff</summary>

```
- - Anomalies computed with default thresholds only; user rules (Phase 2) must re-run `run_anomalies` with overrides.
+ - Anomalies computed with default thresholds only; user rules (Phase 2) must re-run `run_anomalies` with overrides.
+ - Classifier false positives into `results`: RELIANCE 27 Oct "Trading in equity shares of Jio Platforms…" and the
+   SUNPHARMA 12 Oct board-meeting outcome (both mention "financial results" in the body). The enricher rejects them
+   (XBRL not filed within 2 days) so they show generic copy, but the category/priority is still wrong → add a
+   "subsidiary results / board meeting scheduled" rule in Phase 2.
+ - SQLite drops timezone on `filings.ts`; `filing_to_card` re-attaches IST. Postgres keeps it.
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md has been updated successfully.
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md`

<details><summary>diff</summary>

```
- | ₹ per day (push side) | ₹0 so far (no LLM calls yet) |
+ | Results cards with XBRL numbers | 18 of 20 primary results filings (30 days), 0 LLM calls, 0 gaps; 2 rejected by the 2-day guard |
+ | ₹ per day (push side) | ₹0 so far (no LLM calls yet) |
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md has been updated successfully.
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md`

<details><summary>diff</summary>

```
- - If `.env` now has keys/DATABASE_URL: run migration, `make seed`, `make eod`, `make ingest` against Supabase.
- - Then Next 3 tasks #1 (`api/pipeline/enrich_results.py`). Reuse `NSEClient.financial_results()` in
-   `api/ingest/nse.py` and the XBRL tag list in DECISIONS "Spike findings". Spike script: `spikes/s6_xbrl.py`.
- - No files mid-edit. No failing tests.
+ - If `.env` now has keys/DATABASE_URL: run migration, `make seed`, `make eod`, `make ingest` against Supabase
+   (`make ingest` now also runs results enrichment; `make enrich FORCE=1` rebuilds all results cards).
+ - Then Next 3 tasks #1 (Brief UI on real data). Start in `web/components/cards/CardView.tsx` (Results renderer
+   already exists) and `web/app/page.tsx` (fixture toggle). Real brief: `GET /brief?window=30d` → 35 lead · 35 line ·
+   209 buried; 19 visible results cards carry XBRL payloads.
+ - No files mid-edit. No failing tests (25 passed).
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md has been updated successfully.
```

</details>

🔧 **Bash** — Stage all changes and commit

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && git status --short && git add -A && git commit -q -F - <<'EOF'
feat(results): XBRL results enrichment — numbers, QoQ/YoY, lender variant, numeric headlines

NSE integrated-filing endpoint (post Dec-2024) + legacy endpoint merged into one index per ticker.
Three tag sets (Ind-AS, banking, NBFC) parsed; EBITDA computed in code; comparatives from the
previous quarters' XBRL; 2-day filed-date guard; loss-aware headlines; disk cache for XBRL.
Wired into jobs/run_filings.py and `make enrich`. Tests on trimmed real XBRL fixtures.

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
EOF
git log --oneline -3 && git status --short | head
```

<details><summary>result</summary>

```
M Makefile
 M api/routers/brief.py
 M docs/DECISIONS.md
 M docs/STATE.md
 M jobs/run_filings.py
?? api/pipeline/enrich_results.py
?? api/tests/fixtures/xbrl/
?? api/tests/test_results.py
2bd17ca feat(results): XBRL results enrichment — numbers, QoQ/YoY, lender variant, numeric headlines
be12c16 fix(classify): recordings, board-meeting intimations, insolvency->litigation, PR filename hint; labelled set 100%
3074e31 feat(push): NSE/EOD ingestion, rule classifier, scorer with event collapsing, market-adjusted anomalies
```

</details>

**🤖 Claude · 12 Nov 00:24**

Task #1 is done and committed as `2bd17ca`. Recap:

**Status when I started:** Phase 1 at ~60%. Ingestion, classifier, scorer and anomalies were done. Next task was results enrichment. No `.env` and no `gh` CLI, so everything stays local.

**What I found:** the NSE endpoint from the spike stops at the Dec 2024 quarter. Newer results live at `/api/integrated-filing-results`, which lists 7 quarters with plain XBRL links. Each XBRL holds only the current quarter and YTD, so comparatives have to come from the earlier quarters' files.

**What I built** in [enrich_results.py](api/pipeline/enrich_results.py):
- One index call per ticker, XBRL cached on disk by URL.
- Parsers for the three NSE tag sets: Ind-AS corporate, banking, and NBFC. Format is detected from the tags, not from the seed.
- Standard cards show Revenue, EBITDA, PBT, PAT plus EBITDA and PAT margins. Lender cards show NII, PPOP, Provisions, PAT. All arithmetic is in code, EBITDA method recorded.
- QoQ and YoY from the previous quarter's and year-ago XBRL, same basis.
- Numeric headlines under 70 chars, one-liners with margin deltas, Indian digit grouping, and loss-aware copy so INDIGO reads "loss ₹1,879 Cr (vs ₹2,582 Cr loss)" instead of a percentage against a negative base.
- A 2-day filed-date guard. It caught two misclassified filings that would otherwise have carried numbers filed weeks later, and reverts them to generic copy.
- Wired into the filings job and a new `make enrich` target. The brief router now re-attaches IST to timestamps SQLite had stripped.

**Verified:** 18 of 20 primary results filings in the 30-day backfill now carry XBRL numbers with zero gaps and zero LLM calls. The 30-day brief serves 19 visible results cards with valid payloads. 25 tests pass, including new ones on trimmed real XBRL fixtures for INFY, HDFCBANK and BAJFINANCE.

**Docs updated:** DECISIONS has the endpoint findings and the metric definitions. STATE has the handoff, metrics, and two new known issues, including a classifier false positive on the RELIANCE Jio Platforms listing notice.

**Next:** Brief UI on real data, which is the swipe interaction, "+N related" chip, and source sheet in `web/`. The deploy blockers are unchanged: GitHub CLI, `.env` with Supabase and LLM keys, Vercel and Render setup.

---
### 🧑 User · 12 Nov 00:25

whatever permision and api keys you need ask from me , and complete the project

**🤖 Claude · 12 Nov 00:25**

I'll check what accounts and keys the project actually needs, then ask you for everything in one go, and keep building the parts that don't depend on keys meanwhile.

🔧 **Bash** — Read env template, memory, render config, and web layout

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && cat .env.example && echo ---- && cat "/c/Users/adhee/.claude/projects/c--Users-adhee-Downloads-ENAM-assignment/memory/finn-build-context.md" && echo ---- && cat render.yaml && echo ---- && ls web web/app web/components web/components/cards web/lib && cat web/.env* 2>/dev/null; cat web/package.json | head -40
```

<details><summary>result</summary>

```
# ---- FINN API (api/) ----
# Database: SQLite locally; Supabase Postgres in prod (use the "connection pooling" URI, port 6543, sslmode=require)
DATABASE_URL=[REDACTED]
# DATABASE_URL=postgresql+psycopg://postgres.<ref>:<password>@aws-0-ap-south-1.pooler.supabase.com:6543/postgres?sslmode=require

# LLM providers (LiteLLM model strings). Leave blank to disable a provider.
GEMINI_API_KEY=
GROQ_API_KEY=
ANTHROPIC_API_KEY=
OPENAI_API_KEY=
# Model routing (override per task if needed; see api/config.py)
CHEAP_MODEL=gemini/gemini-2.5-flash-lite
CHEAP_MODEL_FALLBACK=groq/llama-3.3-70b-versatile
STRONG_MODEL=anthropic/claude-sonnet-4-5
STRONG_MODEL_FALLBACK=gemini/gemini-2.5-pro

# Web search for management bios (optional)
TAVILY_API_KEY=

# Web Push (generate with: make vapid)
VAPID_PUBLIC_KEY=
VAPID_PRIVATE_KEY=
VAPID_SUBJECT=mailto:you@example.com

# Admin endpoints (replay, costs) — simple shared secret
ADMIN_TOKEN=dev

# CORS: comma-separated web origins
WEB_ORIGINS=http://localhost:3000

# Data dirs (PDF/HTML caches)
DATA_DIR=data

# ---- FINN web (web/.env.local) ----
# NEXT_PUBLIC_API_URL=http://localhost:8000
----
---
name: finn-build-context
description: "FINN (ENAM AI Engineer challenge) build — accounts the user has, tooling quirks on this Windows box, and how the user wants decisions handled"
metadata:
  node_type: memory
  type: project
  originSessionId: 85e4b243-3a44-443a-8d12-f750d716e824
  modified: 2026-11-11T14:21:07.155Z
---

FINN build for the ENAM 
… [3258 more chars truncated]
```

</details>

🔧 **Bash** — Read the web Brief screen, card view, API client, and layout

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && cat web/components/BriefScreen.tsx web/components/cards/CardView.tsx web/lib/api.ts web/app/page.tsx web/lib/format.ts web/app/layout.tsx web/components/BottomNav.tsx
```

<details><summary>result</summary>

```
"use client";
import { useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import type { Brief } from "@/lib/types";
import { CATEGORY_LABEL } from "@/lib/types";
import { api } from "@/lib/api";
import CardView from "@/components/cards/CardView";

const WINDOWS = ["24h", "3d", "7d"] as const;

export default function BriefScreen() {
  const params = useSearchParams();
  const fixture = params.get("fixture") === "1" || process.env.NEXT_PUBLIC_FIXTURE === "1";
  const [win, setWin] = useState<(typeof WINDOWS)[number]>("24h");
  const [brief, setBrief] = useState<Brief | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [openBuried, setOpenBuried] = useState<string | null>(null);

  useEffect(() => {
    setBrief(null); setErr(null);
    api.brief(win, fixture).then(setBrief).catch((e) => setErr(String(e)));
  }, [win, fixture]);

  const matter = brief ? brief.counts.lead + brief.counts.line : 0;

  return (
    <main>
      <header className="sticky top-0 z-30 -mx-4 border-b border-line bg-bg/95 px-4 pb-2 pt-3 backdrop-blur" style={{ top: "env(safe-area-inset-top, 0px)" }}>
        <div className="flex items-center gap-2">
          <h1 className="text-[17px] font-semibold tracking-tight">Brief</h1>
          <div className="ml-auto flex gap-1">
            {WINDOWS.map((w) => (
              <button key={w} onClick={() => setWin(w)} className={`rounded-full px-2.5 py-1 text-[12px] ${w === win ? "bg-fg text-bg" : "b
… [14006 more chars truncated]
```

</details>

🔧 **AskUserQuestion**

```
{
 "questions": [
  {
   "question": "How do you want to hand over the API keys and database URL? I need: GEMINI_API_KEY (cheap model) and ANTHROPIC_API_KEY (strong model) — or GROQ/OPENAI as alternatives — plus the Supabase pooled DATABASE_URL (Project settings → Database → Connection pooling URI, port 6543). TAVILY_API_KEY is optional (management bios).",
   "header": "Secrets",
   "multiSelect": false,
   "options": [
    {
     "label": "I'll create .env myself (Recommended)",
     "description": "Copy .env.example to .env in the repo root, fill the values, then reply 'done'. Keys never enter the chat."
    },
    {
     "label": "I'll paste them in chat",
     "description": "Paste the values in the 'Other' box, one per line as KEY=value. I will write them into .env for you."
    }
   ]
  },
  {
   "question": "How should I get the code onto GitHub? (Needed for Vercel and Render deploys.)",
   "header": "GitHub",
   "multiSelect": false,
   "options": [
    {
     "label": "Install gh CLI + login (Recommended)",
     "description": "Run `winget install GitHub.cli`, then `gh auth login` in a new terminal, then reply 'done'. I'll create the repo and push."
    },
    {
     "lab
… [1752 more chars truncated]
```

<details><summary>result</summary>

```
Your questions have been answered: "How do you want to hand over the API keys and database URL? I need: GEMINI_API_KEY (cheap model) and ANTHROPIC_API_KEY (strong model) — or GROQ/OPENAI as alternatives — plus the Supabase pooled DATABASE_URL (Project settings → Database → Connection pooling URI, port 6543). TAVILY_API_KEY is optional (management bios)."="I'll paste them in chat", "How should I get the code onto GitHub? (Needed for Vercel and Render deploys.)"="Install gh CLI + login (Recommended)", "How should the deploys happen? Vercel hosts web/, Render hosts the API (render.yaml is ready)."="Give you tokens to deploy via CLI", "Supabase: has the schema migration been run? (supabase/migrations/001_init.sql in the SQL editor)"="Not yet, you run it". You can now continue with these answers in mind.
```

</details>

**🤖 Claude · 12 Nov 00:29**

I'll keep building the Brief UI (no keys needed) while you gather the secrets. Reading the remaining web files first.

🔧 **Bash** — Read types, CSS tokens, stub pages, and check framer-motion

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && cat web/lib/types.ts | sed -n 1,80p && echo ---- && cat web/app/globals.css && echo ---- && cat web/app/research/page.tsx web/app/alerts/page.tsx web/app/rules/page.tsx && echo ---- && node -e "console.log(require('./web/node_modules/framer-motion/package.json').version)" && cat web/next.config.ts && ls web/public
```

<details><summary>result</summary>

```
// FINN data contracts — mirrors docs/CONTRACTS.md and api/models.py. FROZEN; change only via DECISIONS.md.

export type Tier = "lead" | "line" | "buried";
export type Category =
  | "results" | "ma" | "fund_raise" | "management_change" | "litigation" | "insider_trading" | "earnings_call"
  | "investor_meetings" | "credit_rating" | "dividend" | "bonus_split" | "capex" | "press_release" | "postal_ballot"
  | "agm_egm" | "pledging" | "unclassified";
export type CardType = Category | "price_move" | "volume_spike";

export interface Source { id: string; label: string; url: string; page?: number; quote?: string }
export interface Chip { label: string; action: "ask" | "open_source" | "open_research" | "mute"; arg?: string }

export interface MetricRow { name: string; value: number; prev_q: number; prev_y: number; qoq_pct: number; yoy_pct: number }
export interface MarginRow { name: string; pct: number; qoq_bps: number; yoy_bps: number }

export type PromiseStatus = "kept" | "on_track" | "missed" | "revised_down" | "quietly_dropped" | "too_early";

export interface ResultsPayload {
  period: string;
  basis: "consolidated" | "standalone";
  unit: "₹ Cr";
  variant: "standard" | "lender";
  metrics: MetricRow[];
  margins?: MarginRow[];
  ebitda_method?: "reported" | "computed_incl_other_income" | "computed_excl_other_income";
  vs_guidance?: { status: PromiseStatus; text: string; promise_id: string };
  extraction: "xbrl" | "pdf_table" | "llm_fallback";
}
export interface PeoplePayl
… [5302 more chars truncated]
```

</details>

<details><summary>💭 thinking</summary>

I'm building the Brief UI now: a swipe wrapper, a source bottom sheet, an undo toast, "+N related" sources with a chip, and fixture mode off by default.

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\web\components\cards\SwipeCard.tsx` (1893 chars)

<details><summary>content</summary>

```
"use client";
import { motion, useMotionValue, useTransform, useReducedMotion, animate } from "framer-motion";
import type { ReactNode } from "react";

export type SwipeAction = "noted" | "less";
const THRESHOLD = 96; // px of drag before a release commits

/** Horizontal swipe: right = noted (keep showing this kind), left = less (show fewer). Click-through is preserved. */
export default function SwipeCard({ children, onSwipe }: { children: ReactNode; onSwipe: (a: SwipeAction) => void }) {
  const x = useMotionValue(0);
  const reduce = useReducedMotion();
  const notedOpacity = useTransform(x, [20, THRESHOLD], [0, 1]);
  const lessOpacity = useTransform(x, [-THRESHOLD, -20], [1, 0]);
  const rotate = useTransform(x, [-240, 240], [-4, 4]);

  return (
    <div className="relative">
      <div className="pointer-events-none absolute inset-0 flex items-center justify-between rounded-xl px-4 text-[12px] font-medium uppercase tracking-wide">
        <motion.span style={{ opacity: notedOpacity }} className="rounded-full bg-up/15 px-2 py-1 text-up">Noted</motion.span>
        <motion.span style={{ opacity: lessOpacity }} className="rounded-full bg-down/15 px-2 py-1 text-down">Less of this</motion.span>
      </div>
      <motion.div
        drag="x"
        dragElastic={0.6}
        dragConstraints={{ left: 0, right: 0 }}
        dragSnapToOrigin
        style={{ x, rotate: reduce ? 0 : rotate }}
        onDragEnd={(_, info) => {
          const dx = info.offset.x;
          if (Math.abs(dx) < THRESHOLD) return;
          const action: SwipeAction = dx > 0 ? "noted" : "less";
          const to = dx > 0 ? 480 : -480;
          animate(x, to, { duration: reduce ? 0 : 0.22, ease: "easeIn" }).then(() => onSwipe(action));
        }}
        whileTap={{ cursor: "grabbing" }}
        className="touch-pan-y"
      >
        {children}
      </motion.div>
    </div>
  );
}
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\web\components\cards\SwipeCard.tsx (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\web\components\SourceSheet.tsx` (3291 chars)

<details><summary>content</summary>

```
"use client";
import { AnimatePresence, motion } from "framer-motion";
import type { Card, Source } from "@/lib/types";

function host(url: string): string {
  try { return new URL(url).hostname.replace(/^www\./, ""); } catch { return ""; }
}

/** Bottom sheet listing every source behind a card (filing PDF, XBRL, related filings). */
export default function SourceSheet({ card, focus, onClose }: { card: Card | null; focus?: string; onClose: () => void }) {
  const related: Source[] = card ? card.sources.filter((s) => s.id.startsWith("s_rel_")) : [];
  const primary: Source[] = card ? card.sources.filter((s) => !s.id.startsWith("s_rel_")) : [];
  return (
    <AnimatePresence>
      {card && (
        <>
          <motion.div key="bd" className="fixed inset-0 z-40 bg-black/50" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onClick={onClose} />
          <motion.section
            key="sheet"
            role="dialog"
            aria-label="Sources"
            className="fixed inset-x-0 bottom-0 z-50 mx-auto max-h-[80dvh] max-w-md overflow-y-auto rounded-t-2xl border border-line bg-card px-4 pb-8 pt-3"
            style={{ paddingBottom: "calc(env(safe-area-inset-bottom, 0px) + 2rem)" }}
            initial={{ y: "100%" }} animate={{ y: 0 }} exit={{ y: "100%" }} transition={{ type: "spring", stiffness: 420, damping: 38 }}
          >
            <div className="mx-auto mb-3 h-1 w-10 rounded-full bg-line" />
            <header className="flex items-baseline gap-2">
              <span className="text-[13px] font-semibold">{card.ticker}</span>
              <span className="truncate text-[12.5px] text-muted">{card.headline}</span>
            </header>
            <ul className="mt-3 space-y-1.5">
              {primary.map((s) => (
                <li key={s.id}>
                  <a href={s.url} target="_blank" rel="noopener noreferrer"
                     className={`block rounded-lg border px-3 py-2 ${focus === s.id ? "border-accent" : "border-line"}`}>
                    <div className="text-[13px] text-fg">{s.label}{s.page ? <span className="text-muted"> · p.{s.page}</span> : null}</div>
                    <div className="truncate text-[11.5px] text-muted">{host(s.url)}</div>
                    {s.quote && <blockquote className="mt-1 border-l-2 border-line pl-2 text-[12px] text-muted">“{s.quote}”</blockquote>}
                  </a>
                </li>
              ))}
            </ul>
            {related.length > 0 && (
              <>
                <h3 className="mt-4 text-[11px] uppercase tracking-wide text-muted">{related.length} related filing{related.length > 1 ? "s" : ""} folded into this card</h3>
                <ul className="mt-1.5 space-y-1">
                  {related.map((s) => (
                    <li key={s.id}>
                      <a href={s.url} target="_blank" rel="noopener noreferrer" className="block rounded-lg border border-line px-3 py-1.5 text-[12.5px] text-fg">{s.label}</a>
   
… [290 more chars truncated]
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\web\components\SourceSheet.tsx (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\web\components\Toast.tsx` (1049 chars)

<details><summary>content</summary>

```
"use client";
import { AnimatePresence, motion } from "framer-motion";

export interface ToastState { id: string; text: string; onUndo?: () => void }

export default function Toast({ toast }: { toast: ToastState | null }) {
  return (
    <AnimatePresence>
      {toast && (
        <motion.div
          key={toast.id}
          role="status"
          className="fixed inset-x-0 z-50 mx-auto flex w-[calc(100%-2rem)] max-w-md items-center gap-3 rounded-lg border border-line bg-card px-3 py-2 text-[13px] shadow-lg"
          style={{ bottom: "calc(env(safe-area-inset-bottom, 0px) + 4.25rem)" }}
          initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: 12 }} transition={{ duration: 0.18 }}
        >
          <span className="text-fg">{toast.text}</span>
          {toast.onUndo && (
            <button onClick={toast.onUndo} className="ml-auto rounded-full border border-line px-2.5 py-0.5 text-[12px] text-accent">Undo</button>
          )}
        </motion.div>
      )}
    </AnimatePresence>
  );
}
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\web\components\Toast.tsx (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\web\components\cards\CardView.tsx`

<details><summary>diff</summary>

```
- export default function CardView({ card, compact = false }: { card: Card; compact?: boolean }) {
-   const p = card.payload;
-   return (
-     <article className={`rounded-xl border border-line bg-card ${compact ? "px-3 py-2.5" : "p-3.5"}`}>
-       <header className="flex items-center gap-2 text-[11px] text-muted">
-         <span className="font-semibold text-fg">{card.ticker}</span>
-         <TypeTag card={card} />
-         <span className="ml-auto tabular">{fmtWhen(card.ts)}</span>
-         <span className="tabular rounded-sm bg-accent/15 px-1.5 text-accent" title="priority">{Math.round(card.priority)}</span>
-       </header>
-       <h2 className={`mt-1 ${compact ? "text-[14px]" : "text-[15px]"} font-medium leading-snug text-fg`}>{card.headline}</h2>
-       {card.one_liner && !compact && <p className="mt-0.5 text-[12.5px] leading-snug text-muted">{card.one_liner}</p>}
-       {!compact && (
-         <>
-           {card.type === "results" && <Results p={p as ResultsPayload} />}
-           {card.type === "management_change" && <People p={p as PeoplePayload} />}
-           {(card.type === "price_move" || card.type === "volume_spike") && <Move p={p as MovePayload} card={card} />}
-           {!["results"
- … [485 more chars truncated]
+ export default function CardView({ card, compact = false, onChip, onExpand }: {
+   card: Card; compact?: boolean; onChip?: (chip: Chip, card: Card) => void; onExpand?: (card: Card) => void;
+ }) {
+   const p = card.payload;
+   const related = card.sources.filter((s) => s.id.startsWith("s_rel_")).length;
+   const chips: Chip[] = related > 0 ? [{ label: `+${related} related`, action: "open_source", arg: "related" }, ...card.chips] : card.chips;
+   return (
+     <article className={`rounded-xl border border-line bg-card ${compact ? "px-3 py-2.5" : "p-3.5"}`} onClick={compact && onExpand ? () => onExpand(card) : undefined}>
+       <header className="flex items-center gap-2 text-[11px] text-muted">
+         <span className="font-semibold text-fg">{card.ticker}</span>
+         <TypeTag card={card} />
+         {compact && related > 0 && <span className="tabular">+{related}</span>}
+         <span className="ml-auto tabular">{fmtWhen(card.ts)}</span>
+         <span className="tabular rounded-sm bg-accent/15 px-1.5 text-accent" title="priority">{Math.round(card.priority)}</span>
+       </header>
+       <h2 className={`mt-1 ${compact ? "text-[14px]" : "text-[15px]"} font-medium leading-snug text-fg`}>{card.h
+ … [972 more chars truncated]
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\web\components\cards\CardView.tsx has been updated successfully.
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\web\components\cards\CardView.tsx`

<details><summary>diff</summary>

```
- import type { Card, ResultsPayload, PeoplePayload, MovePayload, GenericPayload } from "@/lib/types";
+ import type { Card, Chip, ResultsPayload, PeoplePayload, MovePayload, GenericPayload } from "@/lib/types";
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\web\components\cards\CardView.tsx has been updated successfully.
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\web\components\BriefScreen.tsx` (6969 chars)

<details><summary>content</summary>

```
"use client";
import { useCallback, useEffect, useRef, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { AnimatePresence, motion } from "framer-motion";
import type { Brief, Card, Chip } from "@/lib/types";
import { CATEGORY_LABEL } from "@/lib/types";
import { api } from "@/lib/api";
import CardView from "@/components/cards/CardView";
import SwipeCard, { type SwipeAction } from "@/components/cards/SwipeCard";
import SourceSheet from "@/components/SourceSheet";
import Toast, { type ToastState } from "@/components/Toast";

const WINDOWS = ["24h", "3d", "7d", "30d"] as const;
type Win = (typeof WINDOWS)[number];
const UNDO_MS = 4000;

export default function BriefScreen() {
  const params = useSearchParams();
  const router = useRouter();
  const fixture = params.get("fixture") === "1" || process.env.NEXT_PUBLIC_FIXTURE === "1";
  const [win, setWin] = useState<Win>("7d");
  const [brief, setBrief] = useState<Brief | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [openBuried, setOpenBuried] = useState<string | null>(null);
  const [gone, setGone] = useState<Record<string, SwipeAction>>({});
  const [expanded, setExpanded] = useState<Record<string, boolean>>({});
  const [sheet, setSheet] = useState<{ card: Card; focus?: string } | null>(null);
  const [toast, setToast] = useState<ToastState | null>(null);
  const timers = useRef<Record<string, ReturnType<typeof setTimeout>>>({});

  useEffect(() => {
    setBrief(null); setErr(null); setGone({});
    api.brief(win, fixture).then(setBrief).catch((e) => setErr(String(e)));
  }, [win, fixture]);

  useEffect(() => () => { Object.values(timers.current).forEach(clearTimeout); }, []);

  // Swipe: hide the card now, send feedback after the undo window. Undo cancels the send and restores the card.
  const onSwipe = useCallback((card: Card, action: SwipeAction) => {
    setGone((g) => ({ ...g, [card.id]: action }));
    const category = card.type === "price_move" || card.type === "volume_spike" ? undefined : card.type;
    timers.current[card.id] = setTimeout(() => {
      api.feedback(card.id, action, card.ticker, category).catch(() => undefined);
      delete timers.current[card.id];
      setToast((t) => (t?.id === card.id ? null : t));
    }, UNDO_MS);
    setToast({
      id: card.id,
      text: action === "noted" ? `Noted · ${card.ticker}` : `Fewer ${category ? CATEGORY_LABEL[category as keyof typeof CATEGORY_LABEL] ?? category : "move"} cards for ${card.ticker}`,
      onUndo: () => {
        clearTimeout(timers.current[card.id]);
        delete timers.current[card.id];
        setGone((g) => { const n = { ...g }; delete n[card.id]; return n; });
        setToast(null);
      },
    });
  }, []);

  const onChip = useCallback((chip: Chip, card: Card) => {
    if (chip.action === "open_source") setSheet({ card, focus: chip.arg });
    else if (chip.action === "open_research") router.push(`/research?t=${chip.arg ?? card.ticker
… [3968 more chars truncated]
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\web\components\BriefScreen.tsx has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**🤖 Claude · 12 Nov 00:31**

Wiring the "+N related" sources into the API, switching the web app off fixture mode, and building to typecheck.

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\routers\brief.py`

<details><summary>diff</summary>

```
- filings = s.scalars(select(db.Filing).where(db.Filing.ts >= start, db.Filing.ts <= end, db.Filing.tier.is_not(None))).all()
-     anomalies = s.scalars(select(db.Anomaly).where(db.Anomaly.date >= start.date().isoformat(), db.Anomaly.date <= end.date().isoformat(),
-                                                    db.Anomaly.payload.is_not(None))).all()
-     cards = [filing_to_card(f) for f in filings] + [anomaly_to_card(a) for a in anomalies]
-     return build_brief(cards, start, end)
+ filings = s.scalars(select(db.Filing).where(db.Filing.ts >= start, db.Filing.ts <= end, db.Filing.tier.is_not(None))).all()
+     anomalies = s.scalars(select(db.Anomaly).where(db.Anomaly.date >= start.date().isoformat(), db.Anomaly.date <= end.date().isoformat(),
+                                                    db.Anomaly.payload.is_not(None))).all()
+     by_id = {f.id: f for f in filings}
+     cards = [with_related(filing_to_card(f), f, by_id) for f in filings] + [anomaly_to_card(a) for a in anomalies]
+     return build_brief(cards, start, end)
+ 
+ 
+ def with_related(card: Card, f: db.Filing, by_id: dict[str, db.Filing]) -> Card:
+     """Filings collapsed into this event (same ticker+category within 48h) ride along as `s_rel_` sources, so the
+     UI can show "+N related" and open each one without a contract change."""
+     ids = (f.payload or {}).get("related_ids") or []
+     extra = []
+     for rid in ids:
+         r = by_id.get(rid)
+         if r is None:
+             continue
+         extra.append(Source(id=f"s_rel_{rid[-12:]}", label=(r.headline or r.subject or rid)[:90],
+                             url=r.attachment_url or f"https://www.nseindia.com/companies-listing/corporate-filings-annou
+ … [109 more chars truncated]
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\routers\brief.py has been updated successfully.
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\routers\brief.py`

<details><summary>diff</summary>

```
- from api.models import Brief, BuriedGroup, BuriedItem, Card, Counts, Window
+ from api.models import Brief, BuriedGroup, BuriedItem, Card, Counts, Source, Window
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\routers\brief.py has been updated successfully.
```

</details>

🔧 **Bash** — Turn fixture mode off and build the web app to typecheck

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && printf 'NEXT_PUBLIC_API_URL=http://localhost:8000\nNEXT_PUBLIC_FIXTURE=\n' > web/.env.local && cat web/.env.local && cd web && npm run build 2>&1 | tail -30
```

<details><summary>result</summary>

```
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_FIXTURE=

   ▲ Next.js 15.5.29
   - Environments: .env.local

   Creating an optimized production build ...
 ✓ Compiled successfully in 7.2s
   Linting and checking validity of types ...
   Collecting page data ...
   Generating static pages (0/8) ...
   Generating static pages (2/8) 
   Generating static pages (4/8) 
   Generating static pages (6/8) 
 ✓ Generating static pages (8/8)
   Finalizing page optimization ...
   Collecting build traces ...

Route (app)                                 Size  First Load JS
┌ ○ /                                    63.1 kB         166 kB
├ ○ /_not-found                            991 B         104 kB
├ ○ /alerts                                131 B         103 kB
├ ○ /research                              131 B         103 kB
└ ○ /rules                                 131 B         103 kB
+ First Load JS shared by all             103 kB
  ├ chunks/255-73938ce8a8eac1ad.js       46.6 kB
  ├ chunks/4bd1b696-c023c6e3521b1417.js  54.2 kB
  └ other shared chunks (total)          1.99 kB


○  (Static)  prerendered as static content
```

</details>

**🤖 Claude · 12 Nov 00:32**

Build is clean. Verifying the API side (tests plus a live check that related sources appear), then committing.

🔧 **Bash** — Run tests and check related sources in the 7-day brief

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -m pytest api/tests -q 2>&1 | tail -2 && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
from fastapi.testclient import TestClient
from api.main import app
with TestClient(app) as c:
    b = c.get('/brief?window=7d').json()
    print(b['counts'], 'cards', len(b['cards']))
    rel = [x for x in b['cards'] if any(s['id'].startswith('s_rel_') for s in x['sources'])]
    print(len(rel), 'cards with related sources')
    for x in rel[:3]: print(' ', x['ticker'], x['headline'], '|', [s['label'][:50] for s in x['sources']])
    print('ts sample', b['cards'][0]['ts'])
"
```

<details><summary>result</summary>

```
.........................                                                [100%]
25 passed in 1.11s
{'lead': 3, 'line': 8, 'buried': 47} cards 11
3 cards with related sources
  ADANIPORTS ADANIPORTS: Disclosure under Regulation 30 of the SEBI (Listing Obl… | ['Filing (NSE)', 'ADANIPORTS: General Updates']
  BAJFINANCE BAJFINANCE: Outcome of QIP 2026 - Special Committee meeting | ['Filing (NSE)', 'BAJFINANCE: Allotment of 5,74,25,740 securities pu']
  ASIANPAINT ASIANPAINT: Appointment of Mr Leo Puri as Independent Director of t… | ['Filing (NSE)', 'ASIANPAINT: Change in Director(s) of the company']
ts sample 2026-11-05T15:30:00+05:30
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md`

<details><summary>diff</summary>

```
- ## Next 3 tasks
- 1. **Brief UI on real data** — point `web/` at `http://127.0.0.1:8000/brief` (env `NEXT_PUBLIC_API_URL`, fixture
-    off), check the results card renders the XBRL payload (lender variant has no margins), swipe (framer-motion
-    drag: right=noted, left=less → `POST /feedback` with ticker+category, toast+undo), "+N related" chip from
-    `payload.related_count`, source bottom sheet (XBRL + PDF links).
- 2. **Deploys + cron** — user steps below; then `.github/workflows/{filings,eod}.yml` (best-effort; NSE may block
-    Actions IPs → fallback is `make ingest` locally against Supabase).
- 3. **Phase 2 kick-off** — cheap-LLM `one_liner` for generic "Disclosure under Reg 30" leads and the SUZLON credit
-    rating cards (LLM router + SQL cache first: `api/llm/router.py`), then the pull engine (`make research T=INFY`).
+ ## Next 3 tasks
+ 1. **Deploys + cron** — waiting on user: keys pasted in chat → `.env`; `gh` installed + authed; Vercel token +
+    Render API key. Then: migration on Supabase, seed/eod/ingest against Supabase, `gh repo create` + push, Vercel
+    (root `web`, `NEXT_PUBLIC_API_URL`), Render blueprint + env vars, `.github/workflows/{filings,eod}.yml`.
+ 2. **Phase 2 kick-off** — LLM router + SQL cache (`api/llm/router.py`), cheap-LLM `one_liner` for generic
+    "Disclosure under Reg 30" leads and the SUZLON credit-rating cards, Tier-1 LLM classify for the 5 fallbacks.
+ 3. **Pull engine** — `make research T=INFY`: screener tables → financials/trajectory/balance sheet/cash; annual
+    report + concall ingestion → chunks/embeddings; promise ledger; verifier; dossier endpoint + Research screen.
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md has been updated successfully.
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md`

<details><summary>diff</summary>

```
- ## Last completed
- - **Results enrichment**
+ ## Last completed
+ - **Brief UI on real data** (2026-11-12 01:10): `web/.env.local` fixture off, default window 7d (+30d option),
+   `SwipeCard` (framer-motion drag; right=noted, left=less; feedback POST delayed 4s so Undo just cancels),
+   `Toast`, `SourceSheet` (bottom sheet: filing PDF, XBRL, related filings), chips wired (open_source → sheet,
+   open_research/ask → /research?t=, mute → less), line cards expand on tap. API: collapsed filings ride along as
+   `s_rel_*` sources (`with_related` in `api/routers/brief.py`) so the UI shows "+N related" without a contract
+   change. `npm run build` clean.
+ - **Results enrichment**
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\docs\STATE.md has been updated successfully.
```

</details>

🔧 **Bash** — Commit the Brief UI work

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && sed -i 's/^> Last updated: .*/> Last updated: 2026-11-12 01:10 IST/' docs/STATE.md && git add -A && git commit -q -F - <<'EOF'
feat(web): Brief on real data — swipe feedback with undo, source sheet, related filings, fixture off

SwipeCard (framer-motion), Toast with 4s undo window before POST /feedback, SourceSheet bottom
sheet listing filing/XBRL/related sources, chips wired, line cards expand on tap, 30d window.
API: collapsed filings attached as s_rel_* sources so "+N related" needs no contract change.

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
EOF
git log --oneline -2
```

<details><summary>result</summary>

```
b8ed15b feat(web): Brief on real data — swipe feedback with undo, source sheet, related filings, fixture off
2bd17ca feat(results): XBRL results enrichment — numbers, QoQ/YoY, lender variant, numeric headlines
[This command modified 1 file you've previously read: docs\STATE.md. Call Read before editing.]
```

</details>

**🤖 Claude · 12 Nov 00:32**

Both tasks are committed. Now I need the secrets from you to proceed with deploys. Everything else (LLM router, pull engine) I can build in parallel, but the deploy chain is blocked on these.

🔧 **AskUserQuestion**

```
{
 "questions": [
  {
   "question": "Please paste the secrets now (choose 'Other' and paste one per line as KEY=value). Needed: GEMINI_API_KEY, ANTHROPIC_API_KEY (or GROQ_API_KEY / OPENAI_API_KEY as substitutes), DATABASE_URL (Supabase → Project Settings → Database → Connection pooling URI, port 6543, with your password filled in), VERCEL_TOKEN (vercel.com → Account Settings → Tokens), RENDER_API_KEY (render.com → Account Settings → API Keys). Optional: TAVILY_API_KEY. Also confirm whether `gh auth login` is done.",
   "header": "Secrets",
   "multiSelect": false,
   "options": [
    {
     "label": "Not ready yet, keep building",
     "description": "I'll continue with the LLM router and the pull engine (no keys needed to write them) and you paste the secrets later."
    },
    {
     "label": "Skip deploys entirely",
     "description": "Local demo only; I'll finish features and the writeup without Supabase/Vercel/Render."
    }
   ]
  }
 ]
}
```

<details><summary>result</summary>

```
The user answered: "Please paste the secrets now (choose 'Other' and paste one per line as KEY=value). Needed: GEMINI_API_KEY, ANTHROPIC_API_KEY (or GROQ_API_KEY / OPENAI_API_KEY as substitutes), DATABASE_URL (Supabase → Project Settings → Database → Connection pooling URI, port 6543, with your password filled in), VERCEL_TOKEN (vercel.com → Account Settings → Tokens), RENDER_API_KEY (render.com → Account Settings → API Keys). Optional: TAVILY_API_KEY. Also confirm whether `gh auth login` is done."="Other". Read the answers carefully — they may request clarification, changes, or that you not proceed — and follow what they actually say.
```

</details>

<details><summary>💭 thinking</summary>

Your "Other" answer came through empty, so I still need those values; please paste them as KEY=value lines in chat and I'll write them into `.env`. Meanwhile I'm starting the Phase 2 pieces that need no keys, the LLM router and pull-engine work.

</details>

🔧 **Bash** — Survey the master prompt headings, prompts dir, requirements, screener spike

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && wc -l FINN_MASTER_PROMPT.md && grep -n "^#" FINN_MASTER_PROMPT.md | head -60 && echo ---- && ls api/llm/prompts && cat api/requirements.txt && echo ---- && cat spikes/s4_screener.py
```

<details><summary>result</summary>

```
516 FINN_MASTER_PROMPT.md
1:# FINN — Master Build Prompt
9:## 0. Your role and how to work
27:## 1. The assignment (what ENAM grades)
73:## 2. Product thesis (our point of view)
105:## 3. Tech stack (decided; change only via DECISIONS.md)
124:## 4. Repository layout
158:## 5. Domain reference (from the challenge's companion doc)
177:## 6. Data contracts (freeze in Phase 0 → `docs/CONTRACTS.md` and `web/lib/types.ts` + pydantic models)
270:## 7. Backend specs
272:### 7.1 Database (Supabase migration `001_init.sql`)
285:### 7.2 Ingestion
300:### 7.3 Push pipeline
339:### 7.4 Pull / research engine (works for ANY NSE symbol)
367:### 7.5 LLM router (`llm/router.py`)
375:## 8. Frontend specs (the heart of the grade)
417:## 9. Portfolio seed (`supabase/seed/portfolio.csv`) — verify every symbol with yfinance in Phase 0
426:## 10. Phases and acceptance criteria
463:## 11. Testing and quality gates
472:## 12. CONTEXT PROTOCOL (survive context limits and new sessions)
501:## 13. Out of scope (say so in the writeup)
506:## 14. Writeup skeleton (`docs/WRITEUP.md`)
----
beautifulsoup4==4.15.0
fastapi==0.162.4
fastembed==0.9.1
httpx==0.28.1
litellm==1.109.0
lxml==6.1.3
numpy==2.5.4
pandas==3.1.1
pdfplumber==0.11.10
psycopg==3.3.8
psycopg-binary==3.3.8
pydantic==2.14.3
pydantic-settings==2.16.2
pymupdf==2.1
pytest==9.2.0
python-dotenv==1.2.4
pywebpush==2.5.0
PyYAML==6.0.3
RapidFuzz==3.14.6
selectolax==1.0.2
SQLAlchemy==2.1.8
sse-starlette==3.7.0
uvicorn==0.54.0
yfinance==1.8.0
----
"""Spik
… [1699 more chars truncated]
```

</details>

🔧 **Bash** — Read the pull-engine, LLM router, DB and phase sections of the spec

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && sed -n 339,375p FINN_MASTER_PROMPT.md && echo ---- && sed -n 270,300p FINN_MASTER_PROMPT.md && echo ---- && sed -n 426,472p FINN_MASTER_PROMPT.md
```

<details><summary>result</summary>

```
### 7.4 Pull / research engine (works for ANY NSE symbol)
Endpoint `POST /research/{ticker}` → SSE stream of progress events, then final `Dossier`. `GET` returns cached.
Steps:
1. Resolve symbol (yfinance `.NS` check + screener page exists). Unknown → clear error.
2. **Code-only sections**: financials, trajectory (5y revenue/EBITDA/PAT, CAGR, margin direction), balance sheet
   (D/E, net debt, working-capital days), cash quality (CFO/PAT, FCF; flag if CFO/PAT < 0.7 for 3 of 5 years).
3. **Docs**: latest annual report + last 4–6 concall transcripts. Chunk transcripts by speaker turn (merge to
   ~800 tokens, keep speaker + page); AR by headings, but only parse: business overview, MD&A, segment note.
   Embed chunks → pgvector.
4. **Guidance extraction** (cheap model, batched 5 chunks/call, JSON mode): only management speakers; output
   PromiseRec drafts with exact `quote`. Prompt file `prompts/extract_guidance.md` (v1). Drop any record whose quote
   isn't found in the chunk text.
5. **Matching** (code): hard promises (revenue growth, margin, capex amount, debt) → compare against screener
   quarterly/annual actuals for the target period → status. Track `later_mentions` by searching subsequent calls'
   chunks for the metric (embedding + keyword). Absent in next 2 calls → `quietly_dropped`.
6. **Synthesis** (strong model, ONE call per ticker per quarter): input = PromiseRecs + code-computed tables + top-k
   chunks for soft promises; output = narrative claims, soft-promise st
… [6892 more chars truncated]
```

</details>

🔧 **Bash** — Read dossier models, frontend research spec, prompts dir

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && sed -n 120,220p api/models.py && echo ---- && sed -n 375,417p FINN_MASTER_PROMPT.md && echo ---- && ls -la api/llm/prompts
```

<details><summary>result</summary>

```
priority: float = Field(ge=0, le=100)
    headline: str = Field(max_length=70)
    one_liner: Optional[str] = Field(default=None, max_length=140)
    payload: Payload
    sources: list[Source] = Field(default_factory=list)
    chips: list[Chip] = Field(default_factory=list)
    explained_by: Optional[list[str]] = None
    unexplained: Optional[bool] = None


class BuriedItem(BaseModel):
    id: str
    headline: str
    ticker: str


class BuriedGroup(BaseModel):
    category: Category
    count: int
    items: list[BuriedItem]


class Window(BaseModel):
    from_: str = Field(alias="from")
    to: str
    model_config = {"populate_by_name": True}


class Counts(BaseModel):
    lead: int
    line: int
    buried: int


class Brief(BaseModel):
    window: Window
    counts: Counts
    minutes_saved: float
    cards: list[Card]
    buried: list[BuriedGroup]
    as_of: Optional[str] = None


class CategoryCondition(BaseModel):
    kind: Literal["category"] = "category"
    categories: list[Category]
    min_priority: Optional[float] = None


class PriceMoveCondition(BaseModel):
    kind: Literal["price_move"] = "price_move"
    pct: Optional[float] = None
    z: Optional[float] = None
    direction: Optional[Literal["up", "down", "both"]] = "both"


class VolumeCondition(BaseModel):
    kind: Literal["volume"] = "volume"
    multiple: float
    lookback_days: int = 20


class GuidanceGapCondition(BaseModel):
    kind: Literal["guidance_gap"] = "guidance_gap"
    min_gap_pct: flo
… [3605 more chars truncated]
```

</details>

🔧 **Bash** — Read the remaining dossier models

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && sed -n 220,300p api/models.py
```

<details><summary>result</summary>

```
id: str
    ticker: str
    metric: str
    target_text: str
    target_low: Optional[float] = None
    target_high: Optional[float] = None
    unit: Optional[str] = None
    period: str
    said_in: str
    speaker: Optional[str] = None
    quote: str
    source: Source
    actual_text: Optional[str] = None
    actual_value: Optional[float] = None
    actual_source: Optional[Source] = None
    status: PromiseStatus
    later_mentions: list[LaterMention] = Field(default_factory=list)
    hard: bool


class Claim(BaseModel):
    text: str
    source_ids: list[str] = Field(default_factory=list)
    verified: bool = False


class Segment(BaseModel):
    name: str
    share_pct: float


class Snapshot(BaseModel):
    what: list[Claim]
    segments: list[Segment] = Field(default_factory=list)


class Financials(BaseModel):
    ttm: dict[str, float] = Field(default_factory=dict)
    ratios: dict[str, float] = Field(default_factory=dict)


class Trajectory(BaseModel):
    years: list[str] = Field(default_factory=list)
    series: dict[str, list[float]] = Field(default_factory=dict)
    notes: list[Claim] = Field(default_factory=list)


class BalanceSheet(BaseModel):
    de: list[float] = Field(default_factory=list)
    net_debt: list[float] = Field(default_factory=list)
    wc_days: list[float] = Field(default_factory=list)
    notes: list[Claim] = Field(default_factory=list)


class CashQuality(BaseModel):
    cfo_pat: list[float] = Field(default_factory=list)
    fcf: list[float] 
… [715 more chars truncated]
```

</details>

🔧 **Bash** — Run the screener spike for INFY to see table shapes

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe spikes/s4_screener.py INFY 2>&1 | head -90
```

<details><summary>result</summary>

```
status 200 0.3s 255873
title: Infosys Ltd
section#chart: 0 tables
section#analysis: 0 tables
section#peers: 0 tables
section#quarters: 1 tables
   head: ['', 'Sep 2023', 'Dec 2023', 'Mar 2024', 'Jun 2024', 'Sep 2024', 'Dec 2024', 'Mar 2025']
   row: ['Sales+', '38,994', '38,821', '37,923', '39,315', '40,986', '41,764', '40,925']
   row: ['YoY Sales growth', '+7%', '+1%', '+1%', '+4%', '+5%', '+8%', '+8%']
   row: ['Expenses+', '29,554', '29,684', '29,139', '29,878', '31,177', '31,649', '31,051']
   row: ['Operating Profit', '9,440', '9,137', '8,784', '9,437', '9,809', '10,115', '9,874']
section#profit-loss: 5 tables
   head: ['', 'Mar 2015', 'Mar 2016', 'Mar 2017', 'Mar 2018', 'Mar 2019', 'Mar 2020', 'Mar 2021']
   row: ['Sales+', '53,319', '62,441', '68,484', '70,522', '82,675', '90,791', '100,472']
   row: ['Sales growth', '+6%', '+17%', '+10%', '+3%', '+17%', '+10%', '+11%']
   row: ['Expenses+', '38,436', '45,362', '49,880', '51,700', '62,505', '68,524', '72,583']
   row: ['Operating Profit', '14,883', '17,079', '18,604', '18,822', '20,170', '22,267', '27,889']
section#balance-sheet: 1 tables
   head: ['', 'Mar 2015', 'Mar 2016', 'Mar 2017', 'Mar 2018', 'Mar 2019', 'Mar 2020', 'Mar 2021']
   row: ['Equity Capital', '572', '1,144', '1,144', '1,088', '2,170', '2,122', '2,124']
   row: ['Reserves', '50,164', '60,600', '67,838', '63,835', '62,778', '63,328', '74,227']
   row: ['Borrowings+', '0', '0', '0', '0', '0', '4,633', '5,325']
   row: ['Other Liab
… [7396 more chars truncated]
```

</details>

🔧 **Bash** — Inspect screener table row labels and concall/document markup

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
import re
from selectolax.lexbor import LexborHTMLParser as P
t = P(open('spikes/out/screener_INFY.html', encoding='utf-8').read())
for sid in ['quarters','profit-loss','balance-sheet','cash-flow','ratios','shareholding']:
    sec = t.css_first(f'section#{sid}')
    tb = sec.css_first('table')
    print(sid, [th.text(strip=True) for th in tb.css('thead th')][-3:], '| rows:', [tr.css_first('td').text(strip=True) for tr in tb.css('tbody tr')])
docs = t.css_first('section#documents')
cc = docs.css_first('.concalls') or docs.css_first('div.documents.concalls')
print('concalls container:', bool(cc))
html = docs.html
i = html.find('Transcript'); print(html[max(0,i-900):i+200])
print('---annual')
i = html.find('Annual Report 2026'); print(html[max(0,i-300):i+100])
print('--- top ratios')
for li in t.css('#top-ratios li'): print(re.sub(r'\s+',' ',li.text(strip=True)))
print('--- company info')
cp = t.css_first('.company-profile'); print(re.sub(r'\s+',' ',cp.text(strip=True))[:600] if cp else None)
"
```

<details><summary>result</summary>

```
quarters ['Mar 2026', 'Jun 2026', 'Sep 2026'] | rows: ['Sales+', 'YoY Sales growth', 'Expenses+', 'Operating Profit', 'OPM %', 'Other Income+', 'Interest', 'Depreciation', 'Profit before tax', 'Tax %', 'Net Profit+', 'EPS in Rs', 'Raw PDF']
profit-loss ['Mar 2025', 'Mar 2026', 'TTM'] | rows: ['Sales+', 'Sales growth', 'Expenses+', 'Operating Profit', 'OPM %', 'Other Income+', 'Interest', 'Depreciation', 'Profit before tax', 'Tax %', 'Net Profit+', 'EPS in Rs', 'Dividend Payout %']
balance-sheet ['Mar 2025', 'Mar 2026', 'Sep 2026'] | rows: ['Equity Capital', 'Reserves', 'Borrowings+', 'Other Liabilities+', 'Total Liabilities', 'Fixed Assets+', 'CWIP', 'Investments', 'Other Assets+', 'Total Assets']
cash-flow ['Mar 2024', 'Mar 2025', 'Mar 2026'] | rows: ['Cash from Operating Activity+', 'Cash from Investing Activity+', 'Cash from Financing Activity+', 'Net Cash Flow', 'Free Cash Flow', 'CFO/EBITDAShare of operating profit converting into cash: CFO (before tax) / Operating Profit']
ratios ['Mar 2024', 'Mar 2025', 'Mar 2026'] | rows: ['Debtor Days', 'Inventory Days', 'Days Payable', 'Cash Conversion Cycle', 'Working Capital Days', 'ROCE %']
shareholding ['Mar 2026', 'Jun 2026', 'Sep 2026'] | rows: ['Promoters+', 'FIIs+', 'DIIs+', 'Government+', 'Public+', 'Others+', 'No. of Shareholders']
concalls container: True
05:30">29 Oct</time></span>
          
        </a>
      </li>
    
      <li class="overflow-wrap-anywhere">
        <a href="https://www.bseindia.com/sto
… [2180 more chars truncated]
```

</details>

**🤖 Claude · 12 Nov 00:35**

Building the pull-engine ingestion next. One more look at the concall markup, and starting the embedding-model download in the background.

🔧 **Bash** — Dump the concall list markup

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
import re
from selectolax.lexbor import LexborHTMLParser as P
t = P(open('spikes/out/screener_INFY.html', encoding='utf-8').read())
cc = t.css_first('section#documents .concalls')
lis = cc.css('li')
print(len(lis), 'items')
for li in lis[:3]:
    print(re.sub(r'\s+',' ', li.html)[:700]); print('..')
"
```

<details><summary>result</summary>

```
41 items
<li class="flex flex-gap-8 flex-wrap-420"> <div class="ink-600 font-size-15 font-weight-500 nowrap" style="width: 74px">Oct 2026</div> <a class="button-chip" href="https://www.bseindia.com/stockinfo/AnnPdfOpen.aspx?Pname=7982fc61-7765-4981-ab3d-6aec36ba2137.pdf" target="_blank" rel="noopener noreferrer" title="Raw Transcript">Transcript</a> <button class="button-chip plausible-event-name=Concall+Notes plausible-event-user=premium plausible-event-source=transcript" type="button" data-url="/concalls/summary/23345117/" onclick="Modal.openInModal(event)" data-title="Concall Summary - Oct 2026" data-is-bottom-modal="true">AI Summary</button> <div class="button-chip">PPT</div> <a href="https://www
..
<li class="flex flex-gap-8 flex-wrap-420"> <div class="ink-600 font-size-15 font-weight-500 nowrap" style="width: 74px">Jul 2026</div> <a class="button-chip" href="https://www.bseindia.com/stockinfo/AnnPdfOpen.aspx?Pname=95f8af86-dc92-49dc-a7cf-ecce287f8cce.pdf" target="_blank" rel="noopener noreferrer" title="Raw Transcript">Transcript</a> <button class="button-chip plausible-event-name=Concall+Notes plausible-event-user=premium plausible-event-source=transcript" type="button" data-url="/concalls/summary/23257046/" onclick="Modal.openInModal(event)" data-title="Concall Summary - Jul 2026" data-is-bottom-modal="true">AI Summary</button> <div class="button-chip">PPT</div> </li>
..
<li class="flex flex-gap-8 flex-wrap-420"> <div class="ink-600 font-size-15 font-weight-500 n
… [611 more chars truncated]
```

</details>

**🤖 Claude · 12 Nov 00:36**

Everything needed to write the screener parser and the LLM router is in hand. Writing both, and kicking off the embedding model download in the background.

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\ingest\screener.py` (7233 chars)

<details><summary>content</summary>

```
"""screener.in tables + document links for any NSE symbol. HTML cached 24h; 1.5s between live requests.

Everything here is deterministic parsing: numbers in Rs Cr (as screener shows them), percentages as floats.
Sections: quarters (13 quarters), profit-loss (12 years + TTM), balance-sheet, cash-flow, ratios, shareholding.
Documents: annual reports [{year, url}] and concalls [{period, transcript, ppt}] (BSE/company PDFs).
"""
from __future__ import annotations

import datetime as dt
import logging
import re
import time
from pathlib import Path
from typing import Optional

import httpx
from selectolax.lexbor import LexborHTMLParser

from api.config import settings

log = logging.getLogger(__name__)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36",
      "Accept-Language": "en-US,en;q=0.9"}
CACHE_DIR = settings.data_path / "screener"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
CACHE_TTL = 24 * 3600
MIN_GAP = 1.5
_last_call = 0.0
SECTIONS = ("quarters", "profit-loss", "balance-sheet", "cash-flow", "ratios", "shareholding")


class ScreenerError(RuntimeError):
    pass


def _fetch(url: str) -> Optional[str]:
    global _last_call
    wait = MIN_GAP - (time.time() - _last_call)
    if wait > 0:
        time.sleep(wait)
    _last_call = time.time()
    try:
        r = httpx.get(url, headers=UA, timeout=30, follow_redirects=True)
    except httpx.HTTPError as e:
        log.info("screener fetch error %s: %s", url, e)
        return None
    if r.status_code != 200:
        log.info("screener %s -> %s", url, r.status_code)
        return None
    return r.text


def fetch_page(symbol: str, force: bool = False) -> tuple[str, str]:
    """Return (html, basis). Consolidated page first, standalone fallback. Cached 24h on disk."""
    symbol = symbol.upper()
    for basis, path in (("consolidated", f"/company/{symbol}/consolidated/"), ("standalone", f"/company/{symbol}/")):
        p = CACHE_DIR / f"{symbol}_{basis}.html"
        if not force and p.exists() and time.time() - p.stat().st_mtime < CACHE_TTL and p.stat().st_size > 1000:
            return p.read_text(encoding="utf-8"), basis
        html = _fetch(f"https://www.screener.in{path}")
        if html and "section" in html and 'id="profit-loss"' in html:
            tree = LexborHTMLParser(html)
            pl = tree.css_first("section#profit-loss table")
            if pl is not None and pl.css("tbody tr") and basis == "consolidated" and not _has_numbers(pl):
                continue  # consolidated page exists but is empty (standalone-only company)
            p.write_text(html, encoding="utf-8")
            return html, basis
    raise ScreenerError(f"screener.in has no page for {symbol}")


def _has_numbers(table) -> bool:
    return any(num(td.text(strip=True)) is not None for tr in table.css("tbody tr") for td in tr.css("td")[1:])


def num(s: str) -> Optional[float]:
    s = (s or "").strip().replace(",", "").rep
… [4232 more chars truncated]
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\ingest\screener.py (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Bash** — Test the screener parser on cached INFY HTML

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
import json
from api.ingest import screener as sc
d = sc.parse(open('spikes/out/screener_INFY.html', encoding='utf-8').read())
print(d['name']); print('top', d['top']); print('about', d['about'][:200])
for s in sc.SECTIONS:
    sec = d['sections'][s]; print(s, sec['cols'][-3:], {k: v[-3:] for k, v in list(sec['rows'].items())[:6]})
print('AR', d['annual_reports'][:3]); print('concalls', d['concalls'][:3], len(d['concalls']))
print(sc.series(d, 'profit-loss', 'Net Profit'), sc.fy_cols(d))
"
```

<details><summary>result</summary>

```
Infosys Ltd
top {'Market Cap': 468814.0, 'Current Price': 1155.0, 'High / Low': None, 'Stock P/E': 14.8, 'Book Value': 244.0, 'Dividend Yield': 4.16, 'ROCE': 40.0, 'ROE': 31.9, 'Face Value': 5.0}
about Infosys Ltd provides consulting, technology, outsourcing and next-generation digital services to enable clients to execute strategies for their digital transformation.  It is the 2nd largest Informati
quarters ['Mar 2026', 'Jun 2026', 'Sep 2026'] {'Sales': [46402.0, 48211.0, 49244.0], 'YoY Sales growth': [13.0, 14.0, 11.0], 'Expenses': [35235.0, 36802.0, 37555.0], 'Operating Profit': [11167.0, 11409.0, 11689.0], 'OPM %': [24.0, 24.0, 24.0], 'Other Income': [1159.0, 984.0, 848.0]}
profit-loss ['Mar 2025', 'Mar 2026', 'TTM'] {'Sales': [162990.0, 178650.0, 189336.0], 'Sales growth': [6.0, 10.0, 12.0], 'Expenses': [123754.0, 136370.0, 144437.0], 'Operating Profit': [39236.0, 42280.0, 44899.0], 'OPM %': [24.0, 24.0, 24.0], 'Other Income': [3600.0, 3033.0, 2841.0]}
balance-sheet ['Mar 2025', 'Mar 2026', 'Sep 2026'] {'Equity Capital': [2073.0, 2024.0, 2026.0], 'Reserves': [93745.0, 90828.0, 97051.0], 'Borrowings': [8227.0, 9176.0, 8525.0], 'Other Liabilities': [43750.0, 52260.0, 55878.0], 'Total Liabilities': [147795.0, 154288.0, 163480.0], 'Fixed Assets': [30961.0, 33770.0, 38536.0]}
cash-flow ['Mar 2024', 'Mar 2025', 'Mar 2026'] {'Cash from Operating Activity': [25210.0, 35694.0, 33986.0], 'Cash from Investing Activity': [-5093.0, -1864.0, 3546.0], 'Cash from Financing Activit
… [1759 more chars truncated]
```

</details>

<details><summary>💭 thinking</summary>

Screener parsing checks out against the XBRL figures, with Operating Profit at 11,689 Cr for Sep 2026. I'm moving on to the LLM router, the code-only financial sections, the embedding download, and the transcript spike for the chunker.

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\llm\router.py` (7433 chars)

<details><summary>content</summary>

````
"""LLM router with SQL cache. `call(task, prompt_version, prompt, schema)`:
cache key = sha256(model | prompt_version | canonical inputs); on miss → model mapped for the task (cheap/strong),
JSON-mode completion, pydantic validation with ONE repair retry, fallback model on 429/5xx/transport errors.
Tokens and Rs cost stored per call; `costs_summary()` feeds GET /admin/costs. Numbers never come from here —
callers use the router for words (classification, one-liners, extraction, synthesis) only.
"""
from __future__ import annotations

import hashlib
import json
import logging
import re
import time
from typing import Any, Optional, Type, TypeVar

from pydantic import BaseModel, ValidationError
from sqlalchemy import func, select

from api import db
from api.config import settings

log = logging.getLogger(__name__)
T = TypeVar("T", bound=BaseModel)
PROVIDER_KEYS = {"gemini": "gemini_api_key", "groq": "groq_api_key", "anthropic": "anthropic_api_key", "openai": "openai_api_key"}


class LLMUnavailable(RuntimeError):
    """No configured provider could answer. Callers degrade (gaps[]) instead of inventing."""


def _canonical(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def cache_key(model: str, prompt_version: str, inputs: Any) -> str:
    return hashlib.sha256(f"{model}|{prompt_version}|{_canonical(inputs)}".encode()).hexdigest()


def provider_configured(model: str) -> bool:
    prov = model.split("/", 1)[0]
    attr = PROVIDER_KEYS.get(prov)
    return bool(getattr(settings, attr, "")) if attr else True


def _strip_json(text: str) -> str:
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    i, j = t.find("{"), t.rfind("}")
    return t[i:j + 1] if i >= 0 and j > i else t


def _complete(model: str, messages: list[dict], max_tokens: int, temperature: float) -> tuple[str, int, int, float]:
    """One provider call. Returns (text, tokens_in, tokens_out, cost_inr). Patched in tests."""
    import litellm
    litellm.drop_params = True
    kwargs: dict = {"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": temperature, "timeout": 90}
    if not model.startswith("anthropic/"):
        kwargs["response_format"] = {"type": "json_object"}
    r = litellm.completion(**kwargs)
    text = r.choices[0].message.content or ""
    usage = getattr(r, "usage", None)
    tin = int(getattr(usage, "prompt_tokens", 0) or 0)
    tout = int(getattr(usage, "completion_tokens", 0) or 0)
    try:
        usd = float(litellm.completion_cost(completion_response=r) or 0.0)
    except Exception:
        usd = 0.0
    return text, tin, tout, round(usd * settings.usd_inr, 4)


def _retryable(e: Exception) -> bool:
    code = getattr(e, "status_code", None)
    name = type(e).__name__
    return code in (408, 409, 425, 429, 500, 502, 503, 504) or any(k in name for k in ("RateLimit", "Timeout", "ServiceUnavailable", "APIConnection", "InternalServe
… [4432 more chars truncated]
````

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\llm\router.py (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Bash** — Download and warm the fastembed bge-small model

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
import time; t=time.time()
from fastembed import TextEmbedding
m = TextEmbedding('BAAI/bge-small-en-v1.5')
v = list(m.embed(['hello world']))[0]
print('dim', len(v), 'secs', round(time.time()-t,1))
"
```

<details><summary>result</summary>

```
Command running in background with ID: b5h4l7flh. Output is being written to: C:\Users\adhee\AppData\Local\Temp\claude\3b09b84c2a688fc3\dc5a1690-bcf6-4a25-a282-fed15e5fde54\tasks\b5h4l7flh.output. You will be notified when it completes — do not poll that file or sleep while waiting. Read the file only if the user asks for progress, or if you need a line it prints before you can go on, such as a server's ready line or port.
Session cwd remains c:\Users\adhee\Downloads\ENAM assignment; directory changes made by the backgrounded command do not apply to subsequent commands.
```

</details>

🔧 **Bash** — Read the transcript spike for the speaker-turn logic

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && cat spikes/s5_pdf.py && ls spikes/out | head
```

<details><summary>result</summary>

```
"""Spike 5: download one concall transcript PDF (URL from s4 output or argv) and extract text with PyMuPDF."""
import sys, time, pathlib, hashlib, re
import httpx, fitz

url = sys.argv[1]
out = pathlib.Path("spikes/out"); out.mkdir(exist_ok=True)
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0 Safari/537.36", "Referer": "https://www.bseindia.com/"}
t0 = time.time(); r = httpx.get(url, headers=H, timeout=60, follow_redirects=True)
print("status", r.status_code, r.headers.get("content-type"), len(r.content), f"{time.time()-t0:.1f}s")
p = out / (hashlib.sha256(r.content).hexdigest()[:12] + ".pdf"); p.write_bytes(r.content)
doc = fitz.open(p); print("pages", doc.page_count)
total = 0; speakers = {}
for i, page in enumerate(doc):
    t = page.get_text(); total += len(t)
    for m in re.finditer(r"^([A-Z][A-Za-z .'-]{2,40}):", t, re.M): speakers[m.group(1)] = speakers.get(m.group(1), 0) + 1
    if i < 2: print(f"--- page {i+1} ---\n{t[:800]}")
print("total chars", total, "chars/page", total // max(doc.page_count, 1))
print("speaker-like prefixes:", sorted(speakers.items(), key=lambda x: -x[1])[:12])
b8e9a931ed54.pdf
screener_INFY.html
to_label.json
```

</details>

🔧 **Bash** — Inspect transcript PDF layout for speaker-turn chunking

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
import pymupdf, re
d = pymupdf.open('spikes/out/b8e9a931ed54.pdf'); print('pages', d.page_count)
for i in [0,1,2,5]:
    t = d[i].get_text(); print(f'=== page {i+1} ===', repr(t[:1200]))
# candidate speaker lines: short lines, Title Case, no trailing punctuation
from collections import Counter
c = Counter()
for i in range(d.page_count):
    for ln in d[i].get_text().splitlines():
        s = ln.strip()
        if 3 <= len(s) <= 40 and re.fullmatch(r\"[A-Z][A-Za-z.'\-]+(?: [A-Z][A-Za-z.'\-]+){0,4}\", s): c[s]+=1
print(c.most_common(25))
"
```

<details><summary>result</summary>

```
pages 48
=== page 1 === " \n \nTO ALL STOCK EXCHANGES \nBSE LIMITED \nNATIONAL STOCK EXCHANGE OF INDIA LIMITED  \nNEW YORK STOCK EXCHANGE \n \nOctober 28, 2026  \nDear Sir/ Madam, \nSub: Transcripts of the press conference and earnings call conducted after the Meeting of \n Board of directors on October 23, 2026 \n \nPlease find enclosed the transcripts of the press conference and earnings call conducted after the Board \nmeeting held on October 23, 2026, for your information and records. \n \nThis \ninformation \nwill \nalso \nbe \nhosted \non \nthe \nCompany’s \nwebsite, \nat \nhttps://www.infosys.com/investors/reports-filings/quarterly-results/2026-2027/q2.html  \n \nThe audio/video recordings of the press conference and earnings call are also made available on the \nCompany’s website, at https://www.infosys.com/investors/reports-filings/quarterly-results/2026-\n2027/q2.html \nThis is for your information and records.  \nYours Sincerely, \nFor Infosys Limited \n \n \n \nA.G.S. Manikantha \nCompany Secretary \nMembership No: A21918 \n \nAnur \nGurugopala \nRaju \nSuryanarayana \nManikantha\nDigitally signed by \nAnur Gurugopala \nRaju Suryanarayana \nManikantha \nDate: 2026.10.28 \n14:29:09 +05'30'\n"
=== page 2 === ' \nExternal Document © 2025 Infosys Limited 1   \n  \n                                                 \n                                                       Infosys Limited \n                          Media Conference Call \nOctober 23, 2026 \n   \nCORPORA
… [2503 more chars truncated]
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\financials.py` (8456 chars)

<details><summary>content</summary>

```
"""Code-only dossier sections from screener tables: financials (TTM + ratios), trajectory (5y), balance sheet,
cash quality. No model touches these numbers. Every note is a Claim whose numbers come from the table itself,
with source_id "s_screener" so the verifier can check it against the same rows.
"""
from __future__ import annotations

import math
from typing import Optional

from api.ingest import screener as sc
from api.models import BalanceSheet, CashQuality, Claim, Financials, Trajectory

SRC = "s_screener"


def _last(vals: list[Optional[float]], n: int, idx: Optional[list[int]] = None) -> list[Optional[float]]:
    if idx is not None:
        vals = [vals[i] if i < len(vals) else None for i in idx]
    return vals[-n:]


def _f(v: Optional[float], dp: int = 0) -> str:
    if v is None:
        return "n/a"
    return f"{v:,.{dp}f}"


def _cagr(first: Optional[float], last: Optional[float], years: int) -> Optional[float]:
    if not first or not last or first <= 0 or last <= 0 or years <= 0:
        return None
    return round((math.pow(last / first, 1 / years) - 1) * 100, 1)


def _ratio(a: Optional[float], b: Optional[float], dp: int = 2) -> Optional[float]:
    if a is None or b in (None, 0):
        return None
    return round(a / b, dp)


def financials(data: dict) -> Financials:
    pl = data["sections"]["profit-loss"]
    cols = pl["cols"]
    ttm_i = cols.index("TTM") if "TTM" in cols else (len(cols) - 1 if cols else -1)
    ttm: dict[str, float] = {}
    if ttm_i >= 0:
        for label, key in (("Sales", "revenue"), ("Operating Profit", "ebitda"), ("Profit before tax", "pbt"), ("Net Profit", "pat"), ("OPM %", "opm_pct"), ("EPS in Rs", "eps")):
            _, v = sc.series(data, "profit-loss", label)
            if v and ttm_i < len(v) and v[ttm_i] is not None:
                ttm[key] = v[ttm_i]
    ratios: dict[str, float] = {}
    for label, key in (("Stock P/E", "pe"), ("ROCE", "roce_pct"), ("ROE", "roe_pct"), ("Dividend Yield", "div_yield_pct"), ("Market Cap", "mcap_cr"), ("Book Value", "book_value")):
        v = data["top"].get(label)
        if v is not None:
            ratios[key] = v
    if ttm.get("revenue") and ttm.get("pat"):
        ratios["pat_margin_pct"] = round(100 * ttm["pat"] / ttm["revenue"], 1)
    return Financials(ttm=ttm, ratios=ratios)


def trajectory(data: dict, years: int = 5) -> Trajectory:
    idx = sc.fy_cols(data, "profit-loss")[-years:]
    cols = data["sections"]["profit-loss"]["cols"]
    labels = [cols[i].replace("Mar ", "FY") for i in idx]
    series: dict[str, list[float]] = {}
    for label, key in (("Sales", "revenue"), ("Operating Profit", "ebitda"), ("Net Profit", "pat"), ("OPM %", "opm_pct")):
        _, v = sc.series(data, "profit-loss", label)
        if v:
            series[key] = [x if x is not None else 0.0 for x in _last(v, years, idx)]
    notes: list[Claim] = []
    rev, pat, opm = series.get("revenue"), series.get("pat"), series.get("opm_pct")
    n = len(labels) - 1
    if
… [5455 more chars truncated]
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\research\financials.py (file state is current in your context — no need to Read it back)
```

</details>

**🤖 Claude · 12 Nov 00:38**

Embedding model is downloaded. Writing the document ingestion and chunker, the router test, and the admin costs endpoint.

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\docs.py` (13526 chars)

<details><summary>content</summary>

```
"""Documents for the pull engine: latest annual report + last N concall transcripts (links from screener.in).
PDF → per-page text (PyMuPDF, cached) → chunks → embeddings (fastembed bge-small, 384-d, stored as float32 bytes).

Transcript chunking: the participant roster (page 1-3) names the speakers; each turn starts with a roster name
on its own line (or "Name:" prefix). Turns are merged up to ~800 tokens keeping speaker + page.
Annual reports: only pages under business-overview / MD&A / segment headings are chunked.
Scanned PDFs (no text layer) are skipped and recorded as a gap. No model is involved here.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import logging
import re
from pathlib import Path
from typing import Iterable, Optional

import numpy as np
from sqlalchemy import select

from api import db
from api.config import settings
from api.ingest.documents import fetch_pdf, pdf_pages, sha256_file

log = logging.getLogger(__name__)
TEXT_DIR = settings.data_path / "doctext"
TEXT_DIR.mkdir(parents=True, exist_ok=True)
TOKENS_PER_CHAR = 1 / 4.2
TARGET_TOKENS = 800
MGMT_ROLE = re.compile(r"chief|officer|president|managing director|chairman|chairperson|head|director|founder|ceo|cfo|coo|cto|md\b|group|executive", re.I)
MGMT_HEADERS = re.compile(r"^(CORPORATE PARTICIPANTS|MANAGEMENT|COMPANY PARTICIPANTS|PARTICIPANTS FROM .*MANAGEMENT|MANAGEMENT PARTICIPANTS)\b", re.I)
OTHER_HEADERS = re.compile(r"^(JOURNALISTS|ANALYSTS|CONFERENCE CALL PARTICIPANTS|PARTICIPANTS|MODERATOR|ANALYST PARTICIPANTS|INVESTORS)\b", re.I)
NAME_LINE = re.compile(r"^[A-Z][A-Za-z.'\-]+(?: [A-Z][A-Za-z.'\-]+){0,4}$")
AR_HEADINGS = re.compile(r"management discussion|management's discussion|business overview|company overview|segment|our business|operating review|review of operations|business review|about the company|chairman's message|letter to shareholders", re.I)

_embedder = None


def embedder():
    global _embedder
    if _embedder is None:
        from fastembed import TextEmbedding
        _embedder = TextEmbedding("BAAI/bge-small-en-v1.5")
    return _embedder


def embed_texts(texts: list[str]) -> list[bytes]:
    if not texts:
        return []
    vecs = list(embedder().embed(texts, batch_size=32))
    return [np.asarray(v, dtype=np.float32).tobytes() for v in vecs]


def embed_query(text: str) -> np.ndarray:
    return np.asarray(list(embedder().query_embed(text))[0], dtype=np.float32)


# ----------------------------------------------------------------------------- transcripts


def roster(pages: list[str]) -> tuple[set[str], set[str]]:
    """(management names, all roster names) from the participant list on the first pages."""
    mgmt: set[str] = set()
    names: set[str] = set()
    section = None
    for text in pages[:4]:
        lines = [ln.strip() for ln in text.splitlines()]
        for i, ln in enumerate(lines):
            if not ln:
                continue
            if MGMT_HEADERS.match(ln):
                section = "mgm
… [10525 more chars truncated]
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\research\docs.py (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Bash** — Test transcript chunker and code-only financial sections

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
import pymupdf, json
from api.research import docs, financials as fin
from api.ingest import screener as sc
d = pymupdf.open('spikes/out/b8e9a931ed54.pdf'); pages=[p.get_text() for p in d]
mgmt, names = docs.roster(pages); print('mgmt', mgmt); print('names', len(names))
chunks, _ = docs.chunk_transcript(pages); print('chunks', len(chunks), 'mgmt chunks', sum(c['management'] for c in chunks))
for c in chunks[:3]+chunks[40:42]: print(' ', c['speaker'], c['page'], c['management'], len(c['text']), repr(c['text'][:100]))
data = sc.parse(open('spikes/out/screener_INFY.html', encoding='utf-8').read())
print(fin.financials(data)); print(fin.trajectory(data)); print(fin.balance_sheet(data)); print(fin.cash_quality(data))
print(list(fin.quarterly_actuals(data).items())[-2:]); print(list(fin.annual_actuals(data).items())[-2:])
"
```

<details><summary>result</summary>

```
mgmt {'Rishi Basu', 'Chief Financial Officer', 'Salil Parekh', 'Jayesh Sanghrajka'}
names 25
chunks 122 mgmt chunks 81
  Salil Parekh 2 True 45 'Chief Executive Officer and Managing Director'
  Rishi Basu 2 True 79 'Associate Vice President and Global Head - Corporate Communications\nJOURNALISTS'
  Meghna Sen 2 False 9 'CNBC-TV18'
  Salil Parekh 15 True 603 'So, on the first one, I think overall attrition number that Jayesh shared is lower this quarter than'
  Shilpa Phadnis 15 False 11 'On margins?'
ttm={'revenue': 189336.0, 'ebitda': 44899.0, 'pbt': 42117.0, 'pat': 30788.0, 'opm_pct': 24.0, 'eps': 75.8} ratios={'pe': 14.8, 'roce_pct': 40.0, 'roe_pct': 31.9, 'div_yield_pct': 4.16, 'mcap_cr': 468814.0, 'book_value': 244.0, 'pat_margin_pct': 16.3}
years=['FY2022', 'FY2023', 'FY2024', 'FY2025', 'FY2026'] series={'revenue': [121641.0, 146767.0, 153670.0, 162990.0, 178650.0], 'ebitda': [31491.0, 35130.0, 36425.0, 39236.0, 42280.0], 'pat': [22146.0, 24108.0, 26248.0, 26750.0, 29474.0], 'opm_pct': [26.0, 24.0, 24.0, 24.0, 24.0]} notes=[Claim(text='Revenue 121,641 → 178,650 Cr over FY2022–FY2026 (+10.1% CAGR).', source_ids=['s_screener'], verified=True), Claim(text='Net profit 22,146 → 29,474 Cr (+7.4% CAGR).', source_ids=['s_screener'], verified=True), Claim(text='Operating margin compressed: 26% in FY2022 to 24% in FY2026.', source_ids=['s_screener'], verified=True)]
de=[0.07, 0.11, 0.09, 0.09, 0.1] net_debt=[-14850.0, -11179.0, -16264.0, -15314.0, -12704.0] wc_days=[28.
… [1074 more chars truncated]
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\docs.py`

<details><summary>diff</summary>

```
- if section and NAME_LINE.match(ln) and len(ln) <= 40:
-                 nxt = lines[i + 1] if i + 1 < len(lines) else ""
-                 names.add(ln)
+ if section and NAME_LINE.match(ln) and len(ln) <= 40 and not MGMT_ROLE.search(ln):
+                 nxt = lines[i + 1] if i + 1 < len(lines) else ""
+                 names.add(ln)
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\research\docs.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\docs.py`

<details><summary>diff</summary>

```
- known = {n.lower() for n in names} | {"moderator", "operator"}
-     for pno, text in enumerate(pages, start=1):
-         for raw in text.splitlines():
+ known = {n.lower() for n in names} | {"moderator", "operator"}
+     for pno, text in enumerate(pages, start=1):
+         if pno <= 4 and (MGMT_HEADERS.search(text) or OTHER_HEADERS.search(text)) and not re.search(r"\?\s*$|\. ", text[:1500]):
+             continue  # roster page: names + roles only, no speech
+         for raw in text.splitlines():
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\research\docs.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\docs.py`

<details><summary>diff</summary>

```
- c["management"] = c["speaker"] in mgmt or c["speaker"].lower() in ("moderator", "operator") and False
+ c["management"] = c["speaker"] in mgmt
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\research\docs.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\financials.py`

<details><summary>diff</summary>

```
- .replace("Mar ", "FY")
+ .replace("Mar 20", "FY")
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\research\financials.py has been updated. All occurrences were successfully replaced. (file state is current in your context — no need to Read it back)
```

</details>

**🤖 Claude · 12 Nov 00:40**

Fixing the fiscal-year labels, then writing the router test and the admin costs endpoint.

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\financials.py`

<details><summary>diff</summary>

```
- .replace('Mar ', 'FY')
+ .replace('Mar 20', 'FY')
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\research\financials.py has been updated. All occurrences were successfully replaced. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\tests\test_router.py` (2765 chars)

<details><summary>content</summary>

````
"""LLM router: cache hit, JSON repair retry, provider fallback. The provider call is patched; no network."""
import pytest
from pydantic import BaseModel

from api import db
from api.llm import router


class Out(BaseModel):
    one_liner: str
    confidence: float


@pytest.fixture(autouse=True)
def _configured(monkeypatch):
    monkeypatch.setattr(router.settings, "gemini_api_key", "test")
    monkeypatch.setattr(router.settings, "anthropic_api_key", "test")
    db.init_db()
    with db.session() as s:
        for row in s.query(db.LLMCache).filter(db.LLMCache.task.like("t_%")).all():
            s.delete(row)


def test_cache_hit_on_second_call(monkeypatch):
    calls = []

    def fake(model, messages, max_tokens, temperature):
        calls.append(model)
        return '{"one_liner": "Revenue up 10%", "confidence": 0.9}', 100, 20, 0.05

    monkeypatch.setattr(router, "_complete", fake)
    a, m1 = router.call("t_cache", "v1", "prompt A", Out, models=["gemini/x"])
    b, m2 = router.call("t_cache", "v1", "prompt A", Out, models=["gemini/x"])
    assert a == b and m1["cached"] is False and m2["cached"] is True
    assert len(calls) == 1 and m1["cost_inr"] == 0.05
    c, m3 = router.call("t_cache", "v2", "prompt A", Out, models=["gemini/x"])  # new prompt version = new key
    assert m3["cached"] is False and len(calls) == 2
    summary = router.costs_summary()
    assert summary["by_task"]["t_cache"]["calls"] == 2 and summary["by_task"]["t_cache"]["cache_hits"] == 1


def test_repair_retry_on_bad_json(monkeypatch):
    seq = iter(['```json\n{"one_liner": "x"}\n```', '{"one_liner": "x", "confidence": 0.5}'])

    def fake(model, messages, max_tokens, temperature):
        if len(messages) > 2:
            assert "failed validation" in messages[-1]["content"]
        return next(seq), 10, 5, 0.0

    monkeypatch.setattr(router, "_complete", fake)
    out, meta = router.call("t_repair", "v1", "p", Out, models=["gemini/x"])
    assert out.confidence == 0.5 and meta["tokens_in"] == 20


def test_fallback_to_next_model(monkeypatch):
    class RateLimitError(Exception):
        status_code = 429

    def fake(model, messages, max_tokens, temperature):
        if model == "gemini/x":
            raise RateLimitError("429")
        return '{"one_liner": "ok", "confidence": 1}', 1, 1, 0.0

    monkeypatch.setattr(router, "_complete", fake)
    out, meta = router.call("t_fallback", "v1", "p", Out, models=["gemini/x", "anthropic/y"])
    assert meta["model"] == "anthropic/y" and out.one_liner == "ok"


def test_unconfigured_provider_raises(monkeypatch):
    monkeypatch.setattr(router.settings, "groq_api_key", "")
    with pytest.raises(router.LLMUnavailable):
        router.call("t_none", "v1", "p", Out, models=["groq/z"])
````

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\tests\test_router.py (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\routers\admin.py` (736 chars)

<details><summary>content</summary>

```
"""Admin endpoints: cost receipt and replay. Guarded by a shared token (X-Admin-Token header or ?token=)."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Header, HTTPException, Query

from api.config import settings
from api.llm.router import costs_summary

router = APIRouter(prefix="/admin", tags=["admin"])


def _check(token_q: Optional[str], token_h: Optional[str]) -> None:
    if (token_h or token_q) != settings.admin_token:
        raise HTTPException(status_code=401, detail="admin token required")


@router.get("/costs")
def costs(token: Optional[str] = Query(None), x_admin_token: Optional[str] = Header(None)):
    _check(token, x_admin_token)
    return costs_summary()
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\routers\admin.py (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\main.py`

<details><summary>diff</summary>

```
- from api.routers import brief
+ from api.routers import admin, brief
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\main.py has been updated successfully.
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\main.py`

<details><summary>diff</summary>

```
- app.include_router(brief.router)
+ app.include_router(brief.router)
+ app.include_router(admin.router)
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\main.py has been updated successfully.
```

</details>

🔧 **Bash** — Run the full test suite including router tests

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -m pytest api/tests -q 2>&1 | tail -6
```

<details><summary>result</summary>

```
.............................                                            [100%]
29 passed in 1.19s
```

</details>

**🤖 Claude · 12 Nov 00:41**

All 29 tests pass. Re-checking the transcript chunker after the roster fixes, and running a real document ingestion for INFY (annual report plus 5 transcripts, embedded locally).

🔧 **Bash** — Re-test the transcript chunker

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
import pymupdf
from api.research import docs
d = pymupdf.open('spikes/out/b8e9a931ed54.pdf'); pages=[p.get_text() for p in d]
mgmt, names = docs.roster(pages); print('mgmt', mgmt)
chunks, _ = docs.chunk_transcript(pages); print('chunks', len(chunks), 'mgmt', sum(c['management'] for c in chunks), 'avg chars', sum(len(c['text']) for c in chunks)//len(chunks))
for c in chunks[:4]: print(' ', c['speaker'], c['page'], c['management'], len(c['text']), repr(c['text'][:90]))
"
```

<details><summary>result</summary>

```
mgmt {'Jayesh Sanghrajka', 'Salil Parekh', 'Rishi Basu'}
chunks 123 mgmt 82 avg chars 784
  Salil Parekh 2 True 45 'Chief Executive Officer and Managing Director'
  Jayesh Sanghrajka 2 True 23 'Chief Financial Officer'
  Rishi Basu 2 True 79 'Associate Vice President and Global Head - Corporate Communications\nJOURNALISTS'
  Meghna Sen 2 False 9 'CNBC-TV18'
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\docs.py`

<details><summary>diff</summary>

```
- if pno <= 4 and (MGMT_HEADERS.search(text) or OTHER_HEADERS.search(text)) and not re.search(r"\?\s*$|\. ", text[:1500]):
-             continue  # roster page: names + roles only, no speech
+ long_lines = sum(len(l.strip()) > 70 for l in text.splitlines())
+         if pno <= 4 and re.search(MGMT_HEADERS.pattern + "|" + OTHER_HEADERS.pattern, text, re.I | re.M) and long_lines < 3:
+             continue  # roster page: names + roles only, no speech
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\research\docs.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\docs.py`

<details><summary>diff</summary>

```
- txt = re.sub(r"[ \t]+", " ", t["text"]).strip()
-         if not txt:
-             continue
+ txt = re.sub(r"[ \t]+", " ", t["text"]).strip()
+         if len(txt) < 30:  # role line or a bare "Thank you."
+             continue
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\research\docs.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Bash** — Verify chunker, then ingest INFY annual report and transcripts with embeddings

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
import pymupdf, time, logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s %(name)s: %(message)s')
from api import db; db.init_db()
from api.research import docs
from api.ingest import screener as sc
d = pymupdf.open('spikes/out/b8e9a931ed54.pdf'); pages=[p.get_text() for p in d]
chunks, _ = docs.chunk_transcript(pages); print('chunks', len(chunks), 'mgmt', sum(c['management'] for c in chunks))
for c in chunks[:3]: print(' ', c['speaker'], c['page'], c['management'], len(c['text']), repr(c['text'][:90]))
t=time.time(); data = sc.load('INFY'); print('screener', data['name'], data['basis'], round(time.time()-t,1))
t=time.time(); r = docs.ingest_for_ticker('INFY', data, n_calls=5, progress=lambda a,b,c: print('  ..', a, b, c))
print('ingest secs', round(time.time()-t,1)); print(r['gaps'])
for x in r['documents']: print(' ', x['kind'], x['period'], x['chunks'], x['scanned'], x['cached'], x.get('management'))
hits = docs.search_chunks('INFY', 'revenue growth guidance for FY27', k=3, management_only=True)
for h in hits: print(round(h['score'],3), h['period'], h['speaker'], h['page'], repr(h['text'][:160]))
" 2>&1 | grep -v "^INFO httpx" | tail -40
```

<details><summary>result</summary>

```
chunks 107 mgmt 73
  Rishi Basu 4 True 269 "A very good evening, everyone, and thank you for joining Infosys' Second Quarter Financial"
  Salil Parekh 4 True 1922 'Thanks, Rishi. It is good to see that everyone listens to you so well. So good evening, an'
  Rishi Basu 4 True 187 'Thank you, Salil. We will now open the floor for questions. Joining Salil is Mr. Jayesh Sa'
screener Infosys Ltd consolidated 0.5
  .. annual_report start AR 2026
  .. transcript start Oct 2026
  .. transcript start Jul 2026
  .. transcript start Apr 2026
  .. transcript start Feb 2026
  .. transcript start Jan 2026
ingest secs 133.9
[]
  ar FY26 19 False False []
  concall Oct 2026 107 False False ['Jayesh Sanghrajka', 'Rishi Basu', 'Salil Parekh']
  concall Jul 2026 102 False False ['Jayesh Sanghrajka', 'Nandan Nilekani', 'Rishi Basu', 'Salil Parekh']
  concall Apr 2026 114 False False ['Avik Das', 'Business Standard', 'Chandra R. Srikanth', 'Deccan Herald', 'ET Now', 'JOUNALISTS', 'Jas Bardia', 'Jayesh Sanghrajka', 'Mansee Dave', 'Moneycontrol', 'Padmini Dhruvaraj', 'Poulomi Chatterjee', 'Reuters News', 'Rishi Basu', 'Ritu Singh', 'Sai Ishwar', 'Salil Parekh', 'Sanjana B.', 'Shilpa Phadnis', 'Srishti Achar', 'The Economic Times', 'The Financial Express', 'The Hindu BusinessLine', 'The Mint', 'The New Indian Express', 'Uma Kannan']
  concall Feb 2026 60 False False ['Ambeshwar Nath', 'Anand Swaminathan', 'Ashiss Kumar Dash', 'Balakrishna D.R', 'Dennis Gada', 'Dinesh Rao', 'Jasmeet Singh', 'Mohammed
… [806 more chars truncated]
```

</details>

<details><summary>💭 thinking</summary>

Ingestion is working end to end, with 487 chunks for INFY and a semantic search surfacing the CFO's guidance remarks. I'm committing this, then writing the prompt files and the citation verifier.

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\docs.py`

<details><summary>diff</summary>

```
- OTHER_HEADERS = re.compile(r"^(JOURNALISTS|ANALYSTS|CONFERENCE CALL PARTICIPANTS|PARTICIPANTS|MODERATOR|ANALYST PARTICIPANTS|INVESTORS)\b", re.I)
+ OTHER_HEADERS = re.compile(r"^(JOU?RNALISTS|ANALYSTS|CONFERENCE CALL PARTICIPANTS|PARTICIPANTS|MODERATOR|ANALYST PARTICIPANTS|INVESTORS|MEDIA)\b", re.I)
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\research\docs.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Bash** — Commit research engine foundations

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && git add -A && git commit -q -F - <<'EOF'
feat(research): LLM router with SQL cache + /admin/costs, screener parser, code-only sections, document ingestion

- api/llm/router.py: cache by sha256(model|prompt_version|inputs), JSON repair retry, provider fallback, Rs cost
- api/ingest/screener.py: 24h-cached tables (quarters, P&L, BS, CF, ratios, shareholding), AR + concall links
- api/research/financials.py: TTM/ratios, 5y trajectory, D/E + net debt + WC days, CFO/PAT + FCF (all code)
- api/research/docs.py: PDF -> speaker-turn chunks (~800 tokens) -> fastembed bge-small, numpy cosine search
- tests: router cache/repair/fallback

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
EOF
git log --oneline -1
```

<details><summary>result</summary>

```
51848c7 feat(research): LLM router with SQL cache + /admin/costs, screener parser, code-only sections, document ingestion
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\llm\prompts\extract_guidance.md` (1468 chars)

<details><summary>content</summary>

```
# extract_guidance v1

You extract forward-looking commitments ("promises") made by company management on an earnings call.

Rules:
- Use ONLY the chunks supplied. Never add facts from memory.
- A promise is a statement by management about a FUTURE outcome: guidance, targets, timelines, capex plans,
  margin bands, deleveraging, launches, capacity additions. Analyst questions are not promises.
- `quote` must be an EXACT substring of the chunk text (copy it verbatim, 8 to 60 words). No paraphrase.
- `hard` = true only when the promise carries a number or a date that can be checked later (growth %, margin %,
  ₹ amount, capacity, quarter/year). Otherwise `hard` = false.
- `metric` is a short snake_case key: revenue_growth, ebitda_margin, pat, capex, net_debt, order_book, capacity,
  launch, headcount, other. `unit` is one of: pct, inr_cr, usd_mn, mw, units, date, text.
- `period` is the period the promise refers to, in the company's words normalised like "FY27", "Q3 FY27",
  "H2 FY27", "by Dec 2027", or "unspecified".
- `target_low` / `target_high`: numeric bounds when stated (single number → both equal). Null when absent.
- If a chunk has no promise, return nothing for it. Fewer, precise records beat many vague ones.

Output JSON:
{"promises": [{"chunk_id": "...", "metric": "...", "target_text": "...", "target_low": null, "target_high": null,
  "unit": "...", "period": "...", "speaker": "...", "quote": "...", "hard": true}]}

Chunks:
{{chunks}}
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\llm\prompts\extract_guidance.md (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\llm\prompts\synthesize.md` (1878 chars)

<details><summary>content</summary>

```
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
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\llm\prompts\synthesize.md (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\verify.py` (4039 chars)

<details><summary>content</summary>

```
"""Citation verifier. Quotes must fuzzy-match their source text (rapidfuzz partial_ratio >= 85); every number in a
claim must appear in the cited sources or the computed tables (±1% after unit normalisation). Unverified claims are
dropped and counted, never rewritten.
"""
from __future__ import annotations

import re
from typing import Iterable

from rapidfuzz import fuzz

from api.models import Claim

QUOTE_MIN = 85
NUM_RE = re.compile(r"(?<![\w.])[-+]?\d{1,3}(?:,\d{2,3})+(?:\.\d+)?|(?<![\w.])[-+]?\d+(?:\.\d+)?")
UNIT_MULT = {"lakh": 0.01, "lakhs": 0.01, "crore": 1.0, "crores": 1.0, "cr": 1.0, "bn": 100.0, "billion": 100.0, "mn": 0.1, "million": 0.1, "k": 0.001}


def quote_in_text(quote: str, text: str) -> bool:
    q = re.sub(r"\s+", " ", quote or "").strip()
    if len(q) < 8:
        return False
    t = re.sub(r"\s+", " ", text or "")
    return fuzz.partial_ratio(q.lower(), t.lower()) >= QUOTE_MIN


def numbers_in(text: str) -> list[float]:
    out = []
    for m in NUM_RE.finditer(text or ""):
        raw = m.group(0).replace(",", "")
        try:
            v = float(raw)
        except ValueError:
            continue
        # unit words right after the number scale it to Rs Cr where relevant
        tail = text[m.end(): m.end() + 12].strip().lower()
        for unit, mult in UNIT_MULT.items():
            if tail.startswith(unit):
                v *= mult
                break
        out.append(v)
    return out


def _close(a: float, b: float, tol: float = 0.01) -> bool:
    if a == b:
        return True
    if abs(a) < 1e-9 or abs(b) < 1e-9:
        return abs(a - b) < 0.05
    return abs(a - b) / abs(b) <= tol


def number_supported(v: float, pool: Iterable[float]) -> bool:
    # years and small ordinals/percent points are not "facts" to verify against tables
    if 1990 <= v <= 2040 and float(v).is_integer():
        return True
    if abs(v) < 10 and float(v).is_integer():
        return True
    return any(_close(v, p) for p in pool)


def verify_claims(claims: list[Claim], source_texts: dict[str, str], table_numbers: Iterable[float]) -> tuple[list[Claim], int, list[str]]:
    """Keep claims whose every number appears in the cited sources (text numbers) or the table pool.
    Returns (kept, dropped_count, reasons)."""
    kept: list[Claim] = []
    dropped = 0
    reasons: list[str] = []
    table_pool = list(table_numbers)
    for c in claims:
        if not c.source_ids:
            dropped += 1
            reasons.append(f"no source: {c.text[:60]}")
            continue
        cited = [source_texts.get(sid, "") for sid in c.source_ids]
        if not any(cited) and not any(sid.startswith("s_screener") for sid in c.source_ids):
            dropped += 1
            reasons.append(f"unknown source {c.source_ids}: {c.text[:60]}")
            continue
        pool = list(table_pool)
        for t in cited:
            pool.extend(numbers_in(t))
        bad = [v for v in numbers_in(c.text) if not number_supported(v, pool)]
   
… [1038 more chars truncated]
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\research\verify.py (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\promises.py` (11555 chars)

<details><summary>content</summary>

```
"""Promise Ledger. Extraction (cheap model, 5 chunks per call, exact quotes verified against the chunk) →
matching (code only: hard promises vs screener quarterly/annual actuals) → later mentions (embedding + keyword
search in subsequent calls; absent in the next 2 calls → quietly_dropped).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import logging
import re
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field

from api.llm import router
from api.models import LaterMention, PromiseRec, Source
from api.research import docs
from api.research.verify import numbers_in, quote_in_text

log = logging.getLogger(__name__)
PROMPT_VERSION = "v1"
PROMPT_PATH = Path(__file__).resolve().parent.parent / "llm" / "prompts" / "extract_guidance.md"
BATCH = 5
MONTHS = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], start=1)}
METRIC_WORDS = {
    "revenue_growth": ["revenue", "growth", "guidance", "constant currency"], "ebitda_margin": ["margin", "ebitda", "operating margin"],
    "pat": ["profit", "pat", "net income"], "capex": ["capex", "capital expenditure", "investment"], "net_debt": ["debt", "leverage", "deleverag"],
    "order_book": ["order", "deal", "tcv", "book"], "capacity": ["capacity", "mw", "plant", "expansion"], "launch": ["launch", "go live", "roll out"],
    "headcount": ["headcount", "hiring", "employees"], "other": [],
}


class PromiseDraft(BaseModel):
    chunk_id: str
    metric: str = "other"
    target_text: str
    target_low: Optional[float] = None
    target_high: Optional[float] = None
    unit: Optional[str] = None
    period: str = "unspecified"
    speaker: Optional[str] = None
    quote: str
    hard: bool = False


class GuidanceOut(BaseModel):
    promises: list[PromiseDraft] = Field(default_factory=list)


def period_date(label: str) -> dt.date:
    """'Oct 2026' → 2026-10-01 (concall label)."""
    m = re.match(r"([A-Z][a-z]{2}) (\d{4})", label or "")
    return dt.date(int(m.group(2)), MONTHS.get(m.group(1), 1), 1) if m else dt.date(1900, 1, 1)


# ----------------------------------------------------------------------------- extraction


def _render(chunks: list[dict]) -> str:
    tpl = PROMPT_PATH.read_text(encoding="utf-8")
    body = "\n\n".join(f"[chunk_id={c['id']}] [call={c['period']}] [speaker={c['speaker']}]\n{c['text']}" for c in chunks)
    return tpl.replace("{{chunks}}", body)


def extract_promises(ticker: str, chunks: list[dict], progress=None) -> tuple[list[PromiseRec], dict, list[str]]:
    """Management chunks of concalls → PromiseRec drafts with verified quotes. Returns (promises, cost, gaps)."""
    by_id = {c["id"]: c for c in chunks}
    out: list[PromiseRec] = []
    cost = {"inr": 0.0, "tokens_in": 0, "tokens_out": 0, "calls": 0, "cached": 0, "models": set()}
    gaps: list[str] = []
    seen_quotes: set[str] = set()
    batches = [chunks[i:i + BATCH] for i in range(0, len(
… [8554 more chars truncated]
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\research\promises.py (file state is current in your context — no need to Read it back)
```

</details>

**🤖 Claude · 12 Nov 00:46**

Writing the synthesis step, the dossier orchestrator, and verifier tests; checking the promises module imports.

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\synthesize.py` (4680 chars)

<details><summary>content</summary>

```
"""Synthesis: ONE strong-model call per ticker per document set. Input = code-computed tables + promise ledger +
top-k chunks; output = claims with source ids. Every claim then passes verify.py; unverified ones are dropped."""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field

from api.llm import router
from api.models import Claim, PromiseRec, PromiseStatus, Segment
from api.research import docs
from api.research.verify import table_number_pool, verify_claims

log = logging.getLogger(__name__)
PROMPT_VERSION = "v1"
PROMPT_PATH = Path(__file__).resolve().parent.parent / "llm" / "prompts" / "synthesize.md"


class ClaimOut(BaseModel):
    text: str = Field(max_length=400)
    source_ids: list[str] = Field(default_factory=list)


class SynthOut(BaseModel):
    verdict: list[ClaimOut] = Field(default_factory=list)
    snapshot_what: list[ClaimOut] = Field(default_factory=list)
    segments: list[Segment] = Field(default_factory=list)
    ledger_narrative: list[ClaimOut] = Field(default_factory=list)
    soft_statuses: dict[str, PromiseStatus] = Field(default_factory=dict)
    bull: list[ClaimOut] = Field(default_factory=list)
    bear: list[ClaimOut] = Field(default_factory=list)


def _tables_text(tables: dict) -> str:
    return json.dumps(tables, ensure_ascii=False, indent=0)[:9000]


def _ledger_text(promises: list[PromiseRec]) -> str:
    rows = []
    for p in promises:
        rows.append({"id": p.id, "metric": p.metric, "target": p.target_text, "period": p.period, "said_in": p.said_in, "hard": p.hard,
                     "status": p.status, "actual": p.actual_text, "later": [f"{m.call}:{m.stance}" for m in p.later_mentions], "quote": p.quote[:220]})
    return json.dumps(rows, ensure_ascii=False)[:9000]


def pick_chunks(ticker: str, k_each: int = 4) -> list[dict]:
    qs = ["what the company does and its main business segments", "revenue share by segment", "outlook and guidance for the coming year",
          "key risks and headwinds", "growth drivers and opportunities", "capital allocation, capex and debt"]
    seen: dict[str, dict] = {}
    for q in qs:
        for h in docs.search_chunks(ticker, q, k=k_each, management_only=True):
            seen.setdefault(h["id"], h)
    return list(seen.values())[:24]


def synthesize(ticker: str, name: str, tables: dict, promises: list[PromiseRec], chunks: list[dict]) -> tuple[dict, dict, list[str]]:
    """Returns (sections dict with verified Claims, cost meta, gaps)."""
    gaps: list[str] = []
    tpl = PROMPT_PATH.read_text(encoding="utf-8")
    chunk_text = "\n\n".join(f"[{c['id']}] ({c['kind']} {c['period']}, p.{c['page']}, {c['speaker'] or 'report'})\n{c['text'][:1500]}" for c in chunks)
    prompt = (tpl.replace("{{ticker}}", ticker).replace("{{name}}", name).replace("{{tables}}", _tables_text(tables))
              .replace("{{ledger}}", _ledger_text(promises)).replace("{{chunks}}", chu
… [1679 more chars truncated]
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\research\synthesize.py (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\dossier.py` (6747 chars)

<details><summary>content</summary>

```
"""Dossier orchestration for ANY NSE symbol: resolve → screener tables → code-only sections → documents → promises →
synthesis → verify → cache by (ticker, latest_doc_sha, prompt_version). Degrades with gaps[]; never fills from memory."""
from __future__ import annotations

import datetime as dt
import logging
from typing import Callable, Optional

from sqlalchemy import select

from api import db
from api.ingest import screener as sc
from api.models import Cost, Dossier, Ledger, Snapshot, Source
from api.research import docs, financials as fin, promises as pr, synthesize as syn

log = logging.getLogger(__name__)
PROMPT_VERSION = f"g{pr.PROMPT_VERSION}-s{syn.PROMPT_VERSION}"
Progress = Callable[[str, str, Optional[str]], None]


class UnknownTicker(ValueError):
    pass


def _noop(step: str, status: str, detail: Optional[str] = None) -> None:
    return None


def resolve(ticker: str) -> tuple[str, dict]:
    t = ticker.strip().upper()
    if not t.isalnum() and "-" not in t and "&" not in t:
        raise UnknownTicker(f"'{ticker}' is not an NSE symbol")
    try:
        data = sc.load(t)
    except sc.ScreenerError as e:
        raise UnknownTicker(str(e)) from e
    return t, data


def cached(ticker: str) -> Optional[Dossier]:
    with db.session() as s:
        row = s.get(db.DossierRow, ticker.upper())
    if row is None:
        return None
    try:
        return Dossier.model_validate(row.json)
    except Exception:
        return None


def build(ticker: str, progress: Progress = _noop, force: bool = False, n_calls: int = 5) -> Dossier:
    progress("resolve", "start", ticker)
    t, data = resolve(ticker)
    name = data.get("name") or t
    progress("resolve", "done", f"{name} ({data['basis']})")
    gaps: list[str] = []
    sources: list[Source] = [Source(id="s_screener", label="screener.in tables", url=data["source_url"])]

    progress("tables", "start", None)
    financials = fin.financials(data)
    trajectory = fin.trajectory(data)
    balance = fin.balance_sheet(data)
    cash = fin.cash_quality(data)
    if not trajectory.years:
        gaps.append("no annual P&L table on screener.in")
    progress("tables", "done", f"{len(trajectory.years)} years")

    progress("documents", "start", None)
    ing = docs.ingest_for_ticker(t, data, n_calls=n_calls, progress=progress)
    gaps.extend(ing["gaps"])
    n_chunks = sum(d["chunks"] for d in ing["documents"])
    progress("documents", "done", f"{len(ing['documents'])} documents")
    doc_sha = docs.latest_doc_sha(t)

    if not force:
        with db.session() as s:
            row = s.get(db.DossierRow, t)
        if row is not None and row.doc_sha == doc_sha and row.prompt_version == PROMPT_VERSION:
            progress("cache", "done", "dossier unchanged")
            d = Dossier.model_validate(row.json)
            d.cost.cache_hit_pct = 100.0
            return d

    for d in ing["documents"]:
        kind = "Annual report" if d["kind"] == "ar" else "Concall"
        url = nex
… [3746 more chars truncated]
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\research\dossier.py (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\tests\test_verify.py` (3773 chars)

<details><summary>content</summary>

```
"""Verifier rejects a fabricated quote and a fabricated number; promise matching is pure code."""
from api.models import Claim, PromiseRec, Source
from api.research import promises as pr
from api.research.verify import numbers_in, quote_in_text, table_number_pool, verify_claims

CHUNK = ("Our revenue guidance for FY27 is 1% to 2% in constant currency. Operating margin guidance remains 20% to 22%. "
         "We added 8,203 employees this quarter and free cash flow was ₹5,231 crore.")


def test_quote_must_match_source():
    assert quote_in_text("revenue guidance for FY27 is 1% to 2% in constant currency", CHUNK)
    assert quote_in_text("Operating  margin guidance remains 20% to 22%", CHUNK)  # whitespace tolerant
    assert not quote_in_text("revenue guidance for FY27 is 4% to 6% in constant currency", CHUNK)
    assert not quote_in_text("we expect to double revenue next year", CHUNK)


def test_numbers_in_handles_indian_grouping_and_units():
    assert 8203.0 in numbers_in(CHUNK) and 5231.0 in numbers_in(CHUNK)
    assert numbers_in("PAT of ₹1,29,359 crore and 2.5 bn") == [129359.0, 250.0]


def test_verifier_drops_fabricated_number_and_keeps_supported_claim():
    tables = {"ttm": {"revenue": 189336.0, "pat": 30788.0}, "opm_pct": 24.0}
    pool = table_number_pool(tables)
    claims = [
        Claim(text="TTM revenue of 189,336 Cr with 24% operating margin.", source_ids=["s_screener"]),
        Claim(text="TTM revenue of 199,000 Cr with 24% operating margin.", source_ids=["s_screener"]),
        Claim(text="Management guided 1% to 2% constant-currency growth.", source_ids=["c1"]),
        Claim(text="Management guided 5% growth.", source_ids=["c1"]),
        Claim(text="A claim with no source at all.", source_ids=[]),
    ]
    kept, dropped, reasons = verify_claims(claims, {"c1": CHUNK}, pool)
    assert [c.text[:12] for c in kept] == ["TTM revenue ", "Management g"]
    assert dropped == 3 and all(c.verified for c in kept)
    assert any("199000" in r or "199,000" in r for r in reasons)


def _p(metric, period, low, high, unit="pct", hard=True):
    return PromiseRec(id="p_x", ticker="X", metric=metric, target_text="t", target_low=low, target_high=high, unit=unit, period=period,
                      said_in="Apr 2026", quote="q", source=Source(id="c", label="l", url="u"), status="too_early", hard=hard)


def test_match_hard_revenue_growth_against_quarterly_actuals():
    q = {"Jun 2026": {"yoy_sales_pct": 14.0, "opm_pct": 24.0}, "Sep 2026": {"yoy_sales_pct": 11.0, "opm_pct": 24.0}}
    p = _p("revenue_growth", "FY27", 1.0, 2.0)
    pr.match_hard([p], q, {})
    assert p.status == "on_track" and p.actual_value == 12.5 and "Jun 2026, Sep 2026" in p.actual_text
    m = _p("ebitda_margin", "FY27", 20.0, 22.0)
    pr.match_hard([m], q, {})
    assert m.status == "on_track" and m.actual_value == 24.0
    miss = _p("ebitda_margin", "Q2 FY27", 26.0, 27.0)
    pr.match_hard([miss], q, {})
    assert miss.status == "missed"
    done = _p("revenue_g
… [772 more chars truncated]
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\tests\test_verify.py (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Bash** — Run tests and import-check the research modules

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -m pytest api/tests -q 2>&1 | tail -15 && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "import api.research.dossier, api.research.promises, api.research.synthesize; print('imports ok')"
```

<details><summary>result</summary>

```
Claim(text="Management guided 5% growth.", source_ids=["c1"]),
            Claim(text="A claim with no source at all.", source_ids=[]),
        ]
        kept, dropped, reasons = verify_claims(claims, {"c1": CHUNK}, pool)
>       assert [c.text[:12] for c in kept] == ["TTM revenue ", "Management g"]
E       AssertionError: assert ['TTM revenue...Management g'] == ['TTM revenue...Management g']
E         
E         Left contains one more item: 'Management g'
E         Use -v to get more diff

api\tests\test_verify.py:33: AssertionError
=========================== short test summary info ===========================
FAILED api/tests/test_verify.py::test_quote_must_match_source - AssertionErro...
FAILED api/tests/test_verify.py::test_verifier_drops_fabricated_number_and_keeps_supported_claim
2 failed, 32 passed in 1.77s
imports ok
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\verify.py`

<details><summary>diff</summary>

```
- t = re.sub(r"\s+", " ", text or "")
-     return fuzz.partial_ratio(q.lower(), t.lower()) >= QUOTE_MIN
- 
- 
- def numbers_in(text: str) -> list[float]:
-     out = []
-     for m in NUM_RE.finditer(text or ""):
-         raw = m.group(0).replace(",", "")
-         try:
-             v = float(raw)
-         except ValueError:
-             continue
+ t = re.sub(r"\s+", " ", text or "")
+     if fuzz.partial_ratio(q.lower(), t.lower()) < QUOTE_MIN:
+         return False
+     # near-identical wording with a changed number still fails: every number in the quote must be in the text
+     src = set(numbers_in(t))
+     return all(any(_close(v, s) for s in src) for v in numbers_in(q))
+ 
+ 
+ def numbers_in(text: str, facts_only: bool = False) -> list[float]:
+     """Numbers in text (Indian grouping, unit words scaled to Rs Cr). facts_only skips years and small counts
+     ("3 lines", "2 segments") unless they carry %/x/bps."""
+     out = []
+     for m in NUM_RE.finditer(text or ""):
+         raw = m.group(0).replace(",", "")
+         try:
+             v = float(raw)
+         except ValueError:
+             continue
+         if facts_only:
+             after = text[m.end(): m.end() + 4].lstrip()
+             measured = after.startswith(("%", "x", "×", "bps", "pp", "crore", "cr", "lakh", "bn", "mn"))
+             if (1990 <= v <= 2040 and float(v).is_integer() and not measured) or (abs(v) < 10 and float(v).is_integer() and not measured):
+                 continue
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\research\verify.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\verify.py`

<details><summary>diff</summary>

```
- def number_supported(v: float, pool: Iterable[float]) -> bool:
-     # years and small ordinals/percent points are not "facts" to verify against tables
-     if 1990 <= v <= 2040 and float(v).is_integer():
-         return True
-     if abs(v) < 10 and float(v).is_integer():
-         return True
-     return any(_close(v, p) for p in pool)
+ def number_supported(v: float, pool: Iterable[float]) -> bool:
+     return any(_close(v, p) for p in pool)
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\research\verify.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**🤖 Claude · 12 Nov 00:48**

Tightening the verifier so a quote with a changed number fails, then re-running tests and writing the research endpoint and job.

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\verify.py`

<details><summary>diff</summary>

```
- bad = [v for v in numbers_in(c.text) if not number_supported(v, pool)]
+ bad = [v for v in numbers_in(c.text, facts_only=True) if not number_supported(v, pool)]
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\research\verify.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Bash** — Run the test suite

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -m pytest api/tests -q 2>&1 | tail -4
```

<details><summary>result</summary>

```
..................................                                       [100%]
34 passed in 1.43s
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\routers\research.py` (2302 chars)

<details><summary>content</summary>

```
"""GET /research/{ticker} → cached Dossier or 404 {gaps}. POST /research/{ticker} → SSE progress events then dossier.
POST /qa → grounded answer as verified claims + sources."""
from __future__ import annotations

import json
import queue
import threading
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

from api.research import dossier as dz
from api.research import qa as qa_mod

router = APIRouter(tags=["research"])


@router.get("/research/{ticker}")
def get_research(ticker: str):
    d = dz.cached(ticker)
    if d is None:
        raise HTTPException(status_code=404, detail={"gaps": [f"no dossier yet for {ticker.upper()}; POST to build"]})
    return d.model_dump()


@router.post("/research/{ticker}")
async def post_research(ticker: str, force: int = 0, calls: int = 5):
    q: queue.Queue = queue.Queue()

    def progress(step: str, status: str, detail: Optional[str] = None) -> None:
        q.put({"event": "progress", "data": json.dumps({"step": step, "status": status, "detail": detail})})

    def work() -> None:
        try:
            d = dz.build(ticker, progress=progress, force=bool(force), n_calls=max(1, min(calls, 8)))
            q.put({"event": "dossier", "data": d.model_dump_json()})
        except dz.UnknownTicker as e:
            q.put({"event": "error", "data": json.dumps({"detail": str(e), "gaps": [str(e)]})})
        except Exception as e:  # noqa: BLE001
            q.put({"event": "error", "data": json.dumps({"detail": f"research failed: {e}", "gaps": [str(e)]})})
        finally:
            q.put(None)

    threading.Thread(target=work, daemon=True).start()

    async def gen():
        import asyncio
        loop = asyncio.get_event_loop()
        while True:
            item = await loop.run_in_executor(None, q.get)
            if item is None:
                break
            yield item

    return EventSourceResponse(gen(), ping=15)


class QAIn(BaseModel):
    ticker: str
    question: str
    card_id: Optional[str] = None


@router.post("/qa")
def post_qa(body: QAIn):
    try:
        return qa_mod.answer(body.ticker, body.question)
    except dz.UnknownTicker as e:
        raise HTTPException(status_code=404, detail=str(e))
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\routers\research.py (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\qa.py` (3712 chars)

<details><summary>content</summary>

```
"""Grounded Q&A: top-8 chunks (ticker, optional period) + computed tables → cheap model; escalate to the strong model
when the question asks why/compare/should/risk or the cheap answer has < 2 verified claims. Same verifier."""
from __future__ import annotations

import json
import re
from pathlib import Path

from pydantic import BaseModel, Field

from api.ingest import screener as sc
from api.llm import router
from api.models import Claim, Source
from api.research import docs, financials as fin
from api.research.verify import table_number_pool, verify_claims

PROMPT_VERSION = "v1"
PROMPT_PATH = Path(__file__).resolve().parent.parent / "llm" / "prompts" / "qa.md"
ESCALATE = re.compile(r"\bwhy\b|\bcompare|\bshould\b|\brisk|\bversus\b|\bvs\.?\b|\bbetter\b|\bworse\b", re.I)


class ClaimOut(BaseModel):
    text: str = Field(max_length=400)
    source_ids: list[str] = Field(default_factory=list)


class QAOut(BaseModel):
    claims: list[ClaimOut] = Field(default_factory=list)


def _tables(ticker: str) -> dict:
    try:
        data = sc.load(ticker)
    except sc.ScreenerError:
        return {}
    return {"financials": fin.financials(data).model_dump(), "trajectory": fin.trajectory(data).model_dump(),
            "quarterly": {k: v for k, v in list(fin.quarterly_actuals(data).items())[-6:]}}


def answer(ticker: str, question: str, k: int = 8) -> dict:
    t = ticker.upper()
    chunks = docs.search_chunks(t, question, k=k)
    tables = _tables(t)
    tpl = PROMPT_PATH.read_text(encoding="utf-8")
    chunk_text = "\n\n".join(f"[{c['id']}] ({c['kind']} {c['period']}, p.{c['page']}, {c['speaker'] or 'report'})\n{c['text'][:1400]}" for c in chunks)
    prompt = tpl.replace("{{ticker}}", t).replace("{{question}}", question.strip()[:500]).replace("{{tables}}", json.dumps(tables, ensure_ascii=False)[:6000]).replace("{{chunks}}", chunk_text or "(no documents ingested for this ticker)")
    source_texts = {c["id"]: c["text"] for c in chunks}
    pool = table_number_pool(tables)
    task = "qa_strong" if ESCALATE.search(question) else "qa"
    try:
        out, meta = router.call(task, PROMPT_VERSION, prompt, QAOut, max_tokens=900)
    except router.LLMUnavailable as e:
        return {"claims": [], "sources": [], "model": None, "cost": 0.0, "gaps": [str(e)]}
    kept, dropped, _ = verify_claims([Claim(text=c.text, source_ids=c.source_ids) for c in out.claims], source_texts, pool)
    cost = meta["cost_inr"]
    model = meta["model"]
    if task == "qa" and len(kept) < 2 and chunks:
        try:
            out2, meta2 = router.call("qa_strong", PROMPT_VERSION, prompt, QAOut, max_tokens=900)
            kept2, dropped2, _ = verify_claims([Claim(text=c.text, source_ids=c.source_ids) for c in out2.claims], source_texts, pool)
            if len(kept2) > len(kept):
                kept, dropped, cost, model = kept2, dropped2, cost + meta2["cost_inr"], meta2["model"]
        except router.LLMUnavailable:
            pass
    used = {sid for c in kept for sid
… [711 more chars truncated]
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\research\qa.py (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\api\llm\prompts\qa.md` (812 chars)

<details><summary>content</summary>

```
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
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\api\llm\prompts\qa.md (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Write**

`c:\Users\adhee\Downloads\ENAM assignment\jobs\run_research.py` (1214 chars)

<details><summary>content</summary>

```
"""Build (or refresh) a dossier from the CLI: python -m jobs.run_research INFY [--force] [--calls 5]"""
from __future__ import annotations

import argparse
import json
import logging

from api import db
from api.research import dossier as dz

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("ticker")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--calls", type=int, default=5)
    a = ap.parse_args()
    db.init_db()

    def progress(step: str, status: str, detail=None) -> None:
        print(f"  [{status:5}] {step}: {detail or ''}")

    d = dz.build(a.ticker, progress=progress, force=a.force, n_calls=a.calls)
    print(json.dumps({"ticker": d.ticker, "name": d.name, "as_of": d.as_of, "basis": d.basis, "verdict": [c.text for c in d.verdict],
                      "ledger": d.ledger.summary, "promises": len(d.ledger.promises), "bull": len(d.bull), "bear": len(d.bear),
                      "gaps": d.gaps, "cost": d.cost.model_dump()}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
```

</details>

<details><summary>result</summary>

```
File created successfully at: c:\Users\adhee\Downloads\ENAM assignment\jobs\run_research.py (file state is current in your context — no need to Read it back)
```

</details>

**🤖 Claude · 12 Nov 00:49**

Wiring the research router into the app and running a no-key dossier build for INFY to confirm it degrades cleanly with gaps.

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\main.py`

<details><summary>diff</summary>

```
- from api.routers import admin, brief
+ from api.routers import admin, brief, research
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\main.py has been updated successfully.
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\main.py`

<details><summary>diff</summary>

```
- app.include_router(admin.router)
+ app.include_router(admin.router)
+ app.include_router(research.router)
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\main.py has been updated successfully.
```

</details>

🔧 **Bash** — Build an INFY dossier without LLM keys (expect gaps, no crash)

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -m jobs.run_research INFY 2>&1 | grep -v "^INFO" | tail -40
```

<details><summary>result</summary>

```
[start] transcript: Jul 2026
  [start] transcript: Apr 2026
  [start] transcript: Feb 2026
  [start] transcript: Jan 2026
  [done ] documents: 6 documents
  [start] guidance: 
  [start] guidance: batch 1/71
  [done ] guidance: 0 promises from 355 management chunks
  [start] synthesis: 
  [done ] synthesis: 0 claims dropped by verifier
  [done ] done: ₹0.00
{
 "ticker": "INFY",
 "name": "Infosys Ltd",
 "as_of": "2026-11-12T00:49+05:30",
 "basis": "consolidated",
 "verdict": [],
 "ledger": {
  "kept": 0,
  "on_track": 0,
  "missed": 0,
  "revised_down": 0,
  "quietly_dropped": 0,
  "too_early": 0
 },
 "promises": 0,
 "bull": 0,
 "bear": 0,
 "gaps": [
  "guidance extraction unavailable: no provider configured for task 'guidance_extract'",
  "synthesis unavailable: no provider configured for task 'synthesize'"
 ],
 "cost": {
  "inr": 0.0,
  "tokens_in": 0,
  "tokens_out": 0,
  "cache_hit_pct": 0.0,
  "models": []
 }
}
```

</details>

<details><summary>💭 thinking</summary>

The no-key path works: tables, documents and chunks are built, and the LLM steps flag their gaps. Next I'm adding a keyword prefilter so guidance extraction skips chunks without forward-looking language, then committing and building the Research screen.

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\promises.py`

<details><summary>diff</summary>

```
- seen_quotes: set[str] = set()
-     batches = [chunks[i:i + BATCH] for i in range(0, len(chunks), BATCH)]
+ seen_quotes: set[str] = set()
+     candidates = [c for c in chunks if FORWARD.search(c["text"])]  # cheap prefilter: forward-looking language only
+     batches = [candidates[i:i + BATCH] for i in range(0, len(candidates), BATCH)]
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\research\promises.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\api\research\promises.py`

<details><summary>diff</summary>

```
- BATCH = 5
- MONTHS =
+ BATCH = 5
+ FORWARD = re.compile(r"guidance|guide|expect|target|aim|outlook|we plan|will be|going forward|next (?:year|quarter|few)|FY\s?\d{2}|by (?:the )?end|"
+                      r"over the (?:next|coming)|medium term|long term|trajectory|commit|should (?:be|see|reach)|on track|deliver|capex|margin band", re.I)
+ MONTHS =
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\api\research\promises.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

🔧 **Bash** — Check prefilter, run tests, commit research engine

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -c "
from api.research import docs, promises as pr
ch = docs.chunks_for('INFY', kind='concall', management_only=True)
print(len(ch), 'mgmt chunks ->', sum(1 for c in ch if pr.FORWARD.search(c['text'])), 'forward-looking')
" && PYTHONUTF8=1 api/.venv/Scripts/python.exe -m pytest api/tests -q 2>&1 | tail -2 && git add -A && git commit -q -F - <<'EOF'
feat(research): promise ledger, synthesis, citation verifier, dossier cache, SSE endpoint, grounded Q&A

- prompts: extract_guidance v1, synthesize v1, qa v1 (exact quotes, source ids, "not disclosed")
- promises.py: cheap-model extraction with quote verification, code-only matching vs screener actuals,
  later-mention tracking (reiterated/raised/lowered/absent -> revised_down / quietly_dropped)
- verify.py: fuzzy quote match + number check (fabricated quote/number tests)
- dossier.py: orchestration with progress callback, gaps[], cost receipt, cache by doc sha + prompt version
- routers/research.py: GET cached, POST SSE stream, POST /qa with escalation; jobs/run_research.py

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
EOF
git log --oneline -1
```

<details><summary>result</summary>

```
355 mgmt chunks -> 182 forward-looking
..................................                                       [100%]
34 passed in 1.43s
b35f8dd feat(research): promise ledger, synthesis, citation verifier, dossier cache, SSE endpoint, grounded Q&A
```

</details>

🔧 **Bash** — Read Dossier types, Sparkline props, category labels

```
cd "/c/Users/adhee/Downloads/ENAM assignment" && sed -n 80,140p web/lib/types.ts && cat web/components/charts/Sparkline.tsx | head -20 && grep -n "CATEGORY_LABEL" -A 3 web/lib/types.ts | head -8
```

<details><summary>result</summary>

```
target_text: string; target_low?: number; target_high?: number; unit?: string; period: string;
  said_in: string; speaker?: string; quote: string; source: Source;
  actual_text?: string; actual_value?: number; actual_source?: Source;
  status: PromiseStatus;
  later_mentions: { call: string; stance: "reiterated" | "raised" | "lowered" | "absent" }[];
  hard: boolean;
}

export interface Claim { text: string; source_ids: string[]; verified: boolean }
export interface Dossier {
  ticker: string; name: string; as_of: string; basis: "consolidated" | "standalone";
  verdict: Claim[];
  snapshot?: { what: Claim[]; segments: { name: string; share_pct: number }[] };
  financials: { ttm: Record<string, number>; ratios: Record<string, number> };
  trajectory: { years: string[]; series: Record<string, number[]>; notes: Claim[] };
  balance_sheet: { de: number[]; net_debt: number[]; wc_days: number[]; notes: Claim[] };
  cash_quality: { cfo_pat: number[]; fcf: number[]; flag?: string; notes: Claim[] };
  ledger: { summary: Record<PromiseStatus, number>; promises: PromiseRec[]; narrative: Claim[] };
  bull: Claim[]; bear: Claim[];
  sources: Source[]; gaps: string[];
  cost: { inr: number; tokens_in: number; tokens_out: number; cache_hit_pct: number; models: string[] };
}
export interface ProgressEvent { step: string; status: "start" | "done" | "skip" | "error"; detail?: string; pct?: number }

export const CATEGORY_LABEL: Record<Category, string> = {
  results: "Results", ma: "M&A", fund
… [1761 more chars truncated]
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\web\lib\api.ts`

<details><summary>diff</summary>

```
- export const api = {
-   brief: (window = "24h", fixture = false) => j<Brief>(`/brief?window=${window}${fixture ? "&fixture=1" : ""}`),
-   feedback: (card_id: string, action: "noted" | "less", ticker?: string, category?: string) =>
-     j<{ ok: boolean }>("/feedback", { method: "POST", body: JSON.stringify({ card_id, action, ticker, category }) }),
-   alerts: () => j<Alert[]>("/alerts"),
-   rules: () => j<Rule[]>("/rules"),
-   research: (ticker: string) => j<Dossier>(`/research/${ticker}`),
-   health: () => j<{ ok: boolean; db: boolean; as_of: string }>("/health"),
- };
+ export interface QAResponse { claims: Claim[]; sources: Source[]; model: string | null; cost: number; gaps: string[] }
+ 
+ /** POST /research/{ticker} streams SSE (progress events, then one dossier). fetch + ReadableStream since EventSource is GET-only. */
+ export async function researchStream(ticker: string, onProgress: (e: ProgressEvent) => void, force = false): Promise<Dossier> {
+   const r = await fetch(`${API_URL}/research/${encodeURIComponent(ticker)}${force ? "?force=1" : ""}`, { method: "POST", headers: { accept: "text/event-stream" } });
+   if (!r.ok || !r.body) throw new Error(`${r.status} research`);
+   const reader = r.body.getReader();
+   const dec = new TextDecoder();
+   let buf = "";
+   let dossier: Dossier | null = null;
+   let error: string | null = null;
+   const handle = (block: string) => {
+     let event = "message";
+     const data: string[] = [];
+     for (const line of block.split("\n")) {
+       if (line.startsWith("event:")) event = line.slice(6).trim();
+       else if (line.startsWith("data:")) data.push(line.slice(5).trim());
+     }
+     if (!data.length) return;
+     const payload = data.join("\n");
+     if (event === "progress") onProgress(JSON.parse(payload) as ProgressEv
+ … [1328 more chars truncated]
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\web\lib\api.ts has been updated successfully.
```

</details>

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\web\lib\api.ts`

<details><summary>diff</summary>

```
- import type { Brief, Dossier, Rule, Alert } from "./types";
+ import type { Brief, Dossier, Rule, Alert, Claim, Source, ProgressEvent } from "./types";
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\web\lib\api.ts has been updated successfully.
```

</details>

**🤖 Claude · 12 Nov 00:51**

Writing the Research screen now: the ledger timeline, the screen itself, and the page wrapper, plus a small generalisation of the source sheet so the dossier can reuse it.

🔧 **Edit**

`c:\Users\adhee\Downloads\ENAM assignment\web\components\SourceSheet.tsx`

<details><summary>diff</summary>

```
- import type { Card, Source } from "@/lib/types";
- 
- function host(url: string): string {
-   try { return new URL(url).hostname.replace(/^www\./, ""); } catch { return ""; }
- }
- 
- /** Bottom sheet listing every source behind a card (filing PDF, XBRL, related filings). */
- export default function SourceSheet({ card, focus, onClose }: { card: Card | null; focus?: string; onClose: () => void }) {
+ import type { Source } from "@/lib/types";
+ 
+ export interface SheetTarget { ticker: string; headline: string; sources: Source[] }
+ 
+ function host(url: string): string {
+   try { return new URL(url).hostname.replace(/^www\./, ""); } catch { return ""; }
+ }
+ 
+ /** Bottom sheet listing every source behind a card or claim (filing PDF, XBRL, transcript page, related filings). */
+ export default function SourceSheet({ card, focus, onClose }: { card: SheetTarget | null; focus?: string; onClose: () => void }) {
```

</details>

<details><summary>result</summary>

```
The file c:\Users\adhee\Downloads\ENAM assignment\web\components\SourceSheet.tsx has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**🤖 Claude · 12 Nov 00:51**

You've hit your 5-hour limit · resets 5:10am (Asia/Kolkata)
