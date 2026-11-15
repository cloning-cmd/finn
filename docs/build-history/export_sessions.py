"""Export Claude Code session transcripts (.jsonl) to readable, redacted Markdown.

usage: py -3.12 -I -X utf8 docs/build-history/export_sessions.py <transcripts_dir> <repo_dir>
"""
import json, re, sys, glob, os
from datetime import datetime, timezone, timedelta

SRC, REPO = sys.argv[1], sys.argv[2]
OUT = os.path.join(REPO, "docs", "build-history")
IST = timezone(timedelta(hours=5, minutes=30))

# ---- redaction ---------------------------------------------------------
secrets = set()
for envf in glob.glob(os.path.join(REPO, "**", ".env*"), recursive=True):
    if "node_modules" in envf or not os.path.isfile(envf):
        continue
    for line in open(envf, encoding="utf8", errors="ignore"):
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            v = v.strip().strip('"').strip("'")
            if len(v) >= 8 and re.search(r"KEY|TOKEN|SECRET|PASSWORD|PAT|DATABASE_URL|DSN|PRIVATE", k.upper()):
                secrets.add(v)
secrets = sorted(secrets, key=len, reverse=True)  # longest first, deterministic
PATTERNS = [
    r"sk-ant-[A-Za-z0-9_\-]{20,}", r"sk-[A-Za-z0-9_\-]{20,}", r"gsk_[A-Za-z0-9]{20,}",
    r"AIza[0-9A-Za-z_\-]{30,}", r"gh[pousr]_[A-Za-z0-9]{30,}", r"github_pat_[A-Za-z0-9_]{30,}",
    r"eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}",
    r"sb_(?:secret|publishable)_[A-Za-z0-9_\-]{10,}", r"tvly-[A-Za-z0-9\-]{10,}",
    r"rnd_[A-Za-z0-9]{20,}", r"(postgres(?:ql)?://[^:\s]+:)[^@\s]+(@)",
    r"[A-Za-z0-9._%+\-]+@gmail\.com",
]
hits = {"n": 0}

def redact(s):
    for v in secrets:
        if v in s:
            hits["n"] += s.count(v); s = s.replace(v, "[REDACTED]")
    for p in PATTERNS:
        def sub(m):
            hits["n"] += 1
            return (m.group(1) + "[REDACTED]" + m.group(2)) if m.re.groups == 2 else "[REDACTED]"
        s = re.sub(p, sub, s)
    return s

# ---- rendering ---------------------------------------------------------
def clip(s, n):
    s = s.strip()
    return s if len(s) <= n else s[:n] + f"\n… [{len(s) - n} more chars truncated]"

def fence(s):
    t = "````" if "```" in s else "```"
    return f"{t}\n{s}\n{t}"

def ts(d):
    t = d.get("timestamp")
    return datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(IST) if t else None

def tool_summary(b):
    n, i = b.get("name"), b.get("input") or {}
    desc = i.get("description")
    if n in ("Bash", "PowerShell"):
        body = fence(clip(i.get("command", ""), 1500))
    elif n in ("Read",):
        body = f"`{i.get('file_path')}`"
    elif n == "Write":
        body = f"`{i.get('file_path')}` ({len(i.get('content', ''))} chars)\n\n<details><summary>content</summary>\n\n{fence(clip(i.get('content', ''), 3000))}\n\n</details>"
    elif n == "Edit":
        body = (f"`{i.get('file_path')}`\n\n<details><summary>diff</summary>\n\n"
                f"{fence('- ' + clip(i.get('old_string', ''), 1200).replace(chr(10), chr(10) + '- ') + chr(10) + '+ ' + clip(i.get('new_string', ''), 1200).replace(chr(10), chr(10) + '+ '))}\n\n</details>")
    elif n in ("Agent", "Task"):
        body = f"**{i.get('description','')}** ({i.get('subagent_type','general')})\n\n" + fence(clip(i.get("prompt", ""), 2500))
    elif n == "TodoWrite":
        body = "\n".join(f"- [{'x' if t.get('status')=='completed' else ' '}] {t.get('content')}" for t in i.get("todos", []))
    else:
        body = fence(clip(json.dumps(i, ensure_ascii=False, indent=1), 1200))
    head = f"🔧 **{n}**" + (f" — {desc}" if desc else "")
    return f"{head}\n\n{body}"

def result_text(b):
    c = b.get("content")
    if isinstance(c, list):
        c = "\n".join(x.get("text", f"[{x.get('type')}]") for x in c if isinstance(x, dict))
    return str(c or "")

def export(path):
    rows = [json.loads(l) for l in open(path, encoding="utf8")]
    title = next((r.get("aiTitle") for r in reversed(rows) if r.get("type") == "ai-title" and r.get("aiTitle")), "session")
    msgs = [r for r in rows if r.get("type") in ("user", "assistant")]
    model = next((r["attachment"]["identity"].get("marketingName") for r in rows
                  if r.get("type") == "attachment" and isinstance(r.get("attachment"), dict)
                  and r["attachment"].get("type") == "model"), None)
    start = next(ts(r) for r in msgs if ts(r)); end = next(ts(r) for r in reversed(msgs) if ts(r))
    out, stats = [], {"prompts": 0, "tools": 0}
    for r in msgs:
        m, t = r["message"], ts(r)
        stamp = t.strftime("%d %b %H:%M") if t else ""
        content = m.get("content")
        if isinstance(content, str):
            content = [{"type": "text", "text": content}]
        side = " *(subagent)*" if r.get("isSidechain") else ""
        for b in content:
            k = b.get("type")
            if r["type"] == "user" and k in ("text", "document", "image"):
                if k == "image":
                    out.append(f"\n---\n### 🧑 User · {stamp}{side}\n\n*[screenshot attached]*\n"); continue
                txt = b.get("text") or (b.get("source") or {}).get("data", "")
                if txt.startswith("<") and ("<system-reminder>" in txt[:40] or "<command-" in txt[:40] or "<local-command" in txt[:40] or "<ide_" in txt[:10]):
                    continue  # harness-injected context, not typed by the user
                if txt.lstrip().startswith("<task-notification>"):
                    st = re.search(r"<status>(.*?)</status>", txt, re.S); sm = re.search(r"<summary>(.*?)</summary>", txt, re.S)
                    out.append(f"\n*⏱ {stamp} — background task {st.group(1) if st else 'update'}: {sm.group(1).strip() if sm else ''}*\n")
                    continue
                if txt.lstrip().startswith("[Image:"):
                    continue  # harness placeholder for an image already shown above
                pm = re.fullmatch(r"\s*(.*?)<pasted_content[^>]*>(.*?)</pasted_content[^>]*>(.*)", txt, re.S)
                if pm:
                    txt = (pm.group(1).strip() + "\n\n*pasted terminal output:*\n\n" + fence(pm.group(2).strip()) + "\n\n" + pm.group(3).strip()).strip()
                stats["prompts"] += 1
                label = "pasted document" if k == "document" else ""
                body = clip(txt, 12000) if k == "document" else txt.strip()
                out.append(f"\n---\n### 🧑 User · {stamp}{side}\n\n" + (f"<details><summary>{label}</summary>\n\n{fence(body)}\n\n</details>\n" if label else body + "\n"))
            elif r["type"] == "assistant" and k == "text" and b.get("text", "").strip():
                out.append(f"\n**🤖 Claude · {stamp}**{side}\n\n{b['text'].strip()}\n")
            elif r["type"] == "assistant" and k == "thinking" and b.get("thinking", "").strip():
                out.append(f"\n<details><summary>💭 thinking</summary>\n\n{clip(b['thinking'], 4000)}\n\n</details>\n")
            elif r["type"] == "assistant" and k == "tool_use":
                stats["tools"] += 1
                out.append("\n" + tool_summary(b) + "\n")
            elif r["type"] == "user" and k == "tool_result":
                res = clip(result_text(b), 1500)
                if res:
                    tag = "⚠️ result (error)" if b.get("is_error") else "result"
                    out.append(f"\n<details><summary>{tag}</summary>\n\n{fence(res)}\n\n</details>\n")
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    name = f"{start:%Y-%m-%d}-{slug}.md"
    header = (f"# {title}\n\n"
              f"- **Tool:** Claude Code (VS Code extension){f' · model: {model}' if model else ''}\n"
              f"- **Session:** `{os.path.basename(path)[:-6]}`\n"
              f"- **When:** {start:%a %d %b %Y %H:%M} → {end:%a %d %b %H:%M} IST\n"
              f"- **User prompts:** {stats['prompts']} · **tool calls:** {stats['tools']}\n\n"
              "> Exported from the raw Claude Code transcript. Secrets/API keys and email addresses are redacted;\n"
              "> long tool outputs are truncated. Thinking, tool calls and results are collapsed under ▸ toggles.\n")
    open(os.path.join(OUT, name), "w", encoding="utf8").write(redact(header + "".join(out)))
    return name, title, start, end, stats, model

os.makedirs(OUT, exist_ok=True)
items = sorted((export(p) for p in glob.glob(os.path.join(SRC, "*.jsonl"))), key=lambda x: x[2])
for it in items:
    print(it[0], it[4], it[5])
print("secrets loaded:", len(secrets), "redactions:", hits["n"])

          
