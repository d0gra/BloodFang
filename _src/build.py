#!/usr/bin/env python3
"""Builds the BloodFang GitHub Pages site from the page content below.

Run from anywhere:  python3 _src/build.py
Output goes to the branch root (index.html, <page>/index.html, sitemap.xml, ...).
Only the Python standard library is used.
"""
import csv
import html
import io
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://d0gra.github.io/BloodFang"
REPO = "https://github.com/d0gra/BloodFang"
START = REPO + "/tree/bloodfang-start"
BLOB = REPO + "/blob/bloodfang-start"
UPDATED = "2027-01-01"
NAME = "BloodFang"
OG_IMAGE = SITE + "/assets/img/og.png"

NAV = [
    ("features/", "Features"),
    ("how-it-works/", "How it works"),
    ("rules/", "Rules"),
    ("exploit-aware/", "Exploit-aware"),
    ("benchmark/", "Benchmark"),
    ("roadmap/", "Roadmap"),
    ("faq/", "FAQ"),
]

GH_ICON = ('<svg viewBox="0 0 16 16" aria-hidden="true" fill="currentColor"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 '
           '2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82'
           '-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-'
           '3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.6'
           '8 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.'
           '65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>')

LOGO = ('<svg viewBox="0 0 64 64" width="30" height="30" aria-hidden="true"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#ff3b52"/><stop offset="1" stop-color="#9e0016"/></linearGradient></defs>'
        '<rect width="64" height="64" rx="15" fill="url(#lg)"/><path d="M9 15c7 4 15 6 23 6s16-2 23-6v6c-4 2-7 3-10 '
        '4l-4 21-5-20c-3 .3-5 .3-8 0l-5 20-4-21c-3-1-6-2-10-4z" fill="#140406"/><path d="M44 49c0 2.6-1.6 4.4-3.6 '
        '4.4S36.8 51.6 36.8 49c0-2.3 3.6-6.6 3.6-6.6S44 46.7 44 49z" fill="#140406"/></svg>')

ICONS = {
    "target": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg>',
    "flow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="5" cy="6" r="2"/><circle cx="19" cy="18" r="2"/><path d="M7 6h6a4 4 0 0 1 4 4v6"/></svg>',
    "key": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="8" cy="15" r="4"/><path d="m11 12 9-9M17 6l3 3M15 8l2 2"/></svg>',
    "file": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/></svg>',
    "term": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="m7 9 3 3-3 3M13 15h4"/></svg>',
    "bolt": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/></svg>',
    "box": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/></svg>',
    "chart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 20V4M4 20h16M8 16v-5M12 16V8M16 16v-3"/></svg>',
    "bot": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 8V4M9 14h.01M15 14h.01"/></svg>',
    "git": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="6" cy="6" r="2"/><circle cx="6" cy="18" r="2"/><circle cx="18" cy="9" r="2"/><path d="M6 8v8M18 11a6 6 0 0 1-6 6H8"/></svg>',
    "drop": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M12 3s6 7 6 11a6 6 0 0 1-12 0c0-4 6-11 6-11z"/></svg>',
}


def badge(kind):
    return {
        "ok": '<span class="badge b-ok">Available</span>',
        "wip": '<span class="badge b-wip">In progress</span>',
        "plan": '<span class="badge b-plan">Planned</span>',
    }[kind]


def esc(s):
    return html.escape(s, quote=True)


def code_block(label, body, lang=""):
    return (f'<div class="code"><div class="code-head"><span>{esc(label)}</span>'
            f'<button class="copy" type="button" aria-label="Copy {esc(label)}">Copy</button></div>'
            f'<pre><code{(" class=lang-" + lang) if lang else ""}>{body}</code></pre></div>')


def card(icon, title, text, href=None, status=None, more="Learn more"):
    inner = (f'{badge(status) if status else ""}<div class="ico">{ICONS[icon]}</div>'
             f'<h3>{title}</h3><p>{text}</p>')
    if href:
        return f'<a class="card" href="{href}">{inner}<span class="more">{more} →</span></a>'
    return f'<div class="card">{inner}</div>'


# ---------------------------------------------------------------- shared pieces

TUI = """<div class="term" role="img" aria-label="Design preview of the BloodFang terminal interface: a red title bar, tabs for code, secrets, deps and compare, severity bars, a findings list with an OS command injection selected, its taint path from request input through a string to a shell call, and a key bar.">
<div class="term-bar"><i></i><i></i><i></i><span>bloodfang scan ./flask-demo</span></div>
<div class="scan"></div>
<pre aria-hidden="true"><span class="t-inv"> ☠ bloodfang 0.1                 flask-demo · 83e8837 </span>
 <span class="t-inv"> 1 code 7 </span><span class="t-d">  2 secrets 2  3 deps 12  4 compare</span>
 <span class="t-d">crit </span><span class="t-r">███████</span><span class="t-d">░░░░░░░░░</span> 2
 <span class="t-d">high </span><span class="t-r">███████████</span><span class="t-d">░░░░░</span> 3
 <span class="t-d">med  </span><span class="t-r">███████</span><span class="t-d">░░░░░░░░░</span> 2
 <span class="t-d">12 files · 64 rules · 0.8s · </span><span class="t-r">●</span><span class="t-d"> 2 known-exploited</span>
<span class="t-d">──────────────────────────────────────────────────────</span>
<span class="t-sel">▸ CRIT os-command-injection               views.py:13 </span>
  <span class="t-r">CRIT</span> pickle-from-request                views.py:28 
  <span class="t-r">HIGH</span> sql-string-format                  views.py:21 
<span class="t-d">──────────────────────────────────────────────────────</span>
 <span class="t-b">os-command-injection</span><span class="t-d">              CWE-78 · conf high </span>
 <span class="t-d">taint path</span>
 <span class="t-r">◉</span> source <span class="t-d">views.py:11</span>  host = request.args["host"]
 <span class="t-r">│</span>        <span class="t-d">views.py:12</span>  cmd = "ping " + host
 <span class="t-inv">▶ sink   views.py:13  check_output(cmd, shell=True)</span>
 <span class="t-d">fix   </span>  pass args as a list, drop shell=True
 <span class="t-d">intel </span>  CWE-78 has known-exploited CVEs
<span class="t-d">──────────────────────────────────────────────────────</span>
 <span class="t-inv"> j k </span> move <span class="t-inv"> ⏎ </span> code <span class="t-inv"> / </span> filter <span class="t-inv"> i </span> ignore <span class="t-inv"> q </span> quit</pre>
</div>
<p class="caption">Design preview from <a href="__P__terminal/">the TUI design</a>. The interface in version 0.1 has the code and secrets tabs.</p>"""

RULE_YAML = """<span class="c"># excerpt: the full rule lists about 40 shell and process sinks</span>
<span class="k">id</span>: <span class="s">py.injection.os-command</span>
<span class="k">title</span>: <span class="s">User input reaches a shell command</span>
<span class="k">severity</span>: <span class="n">critical</span>
<span class="k">confidence</span>: <span class="n">high</span>
<span class="k">languages</span>: [<span class="s">python</span>]
<span class="k">cwe</span>: [<span class="n">78</span>]
<span class="k">owasp</span>: [<span class="s">A03</span>]
<span class="k">taint</span>:
  <span class="k">sources</span>:
    - <span class="k">model</span>: <span class="s">python.web.request-input</span>
    - <span class="k">model</span>: <span class="s">python.lambda-event</span>
  <span class="k">sinks</span>:
    - <span class="k">pattern</span>: <span class="s">subprocess.$FN(..., shell=True, ...)</span>
    - <span class="k">pattern</span>: <span class="s">os.system($CMD)</span>
    - <span class="k">pattern</span>: <span class="s">os.popen($CMD, ...)</span>
    - <span class="k">pattern</span>: <span class="s">asyncio.create_subprocess_shell($CMD, ...)</span>
    <span class="c"># ...</span>
  <span class="k">sanitizers</span>:
    - <span class="k">pattern</span>: <span class="s">shlex.quote($X)</span>
<span class="k">message</span>: <span class="s">Input from $SOURCE reaches a shell at $SINK.</span>
<span class="k">fix</span>: <span class="s">Pass the command as a list of arguments and drop shell=True.</span>"""

SECRET_YAML = """<span class="k">id</span>: <span class="s">secret.aws.access-key-id</span>
<span class="k">title</span>: <span class="s">AWS access key ID in source</span>
<span class="k">severity</span>: <span class="n">high</span>
<span class="k">confidence</span>: <span class="n">high</span>
<span class="k">languages</span>: [<span class="s">any</span>]
<span class="k">cwe</span>: [<span class="n">798</span>]
<span class="k">secret</span>:
  <span class="k">keywords</span>: [<span class="s">AKIA</span>, <span class="s">ASIA</span>]
  <span class="k">regex</span>: <span class="s">'\\b(AKIA|ASIA)[A-Z2-7]{16}\\b'</span>
  <span class="k">allow</span>:
    - <span class="k">regex</span>: <span class="s">'AKIAIOSFODNN7EXAMPLE'</span>
    - <span class="k">path</span>: <span class="s">'\\.md$'</span>
<span class="k">message</span>: <span class="s">An AWS access key ID is committed at $LOCATION.</span>
<span class="k">fix</span>: <span class="s">Remove the key, rotate it in AWS, and load credentials from the environment.</span>"""

PIPELINE = """<ol class="pipeline">
<li><b>Walk</b><span>Walks the repository, hidden files included, and skips binary files, copied libraries and tests.</span></li>
<li><b>Tokenize</b><span>One lexer reads 18 languages into tokens and statements, with exact positions.</span></li>
<li><b>Match</b><span>Token-level structural patterns with <code>$X</code> placeholders, <code>...</code> and filters.</span></li>
<li><b>Trace taint</b><span>Follows request input to sinks, past sanitizers, and through named calls across files.</span></li>
<li><b>Find secrets</b><span>Keyword-prefiltered regex rules with placeholder filtering, in any file.</span></li>
<li><b>Report</b><span>Red TUI, text, JSON and SARIF 2.1.0 with code flows, plus CI exit codes.</span></li>
</ol>"""

STATUS_NOTE = ('<div class="note"><b>Honest status:</b> BloodFang 0.1 is an early release. You build it from source with '
               'Blood, which is itself pre-alpha, and it scans today with 807 rules across 18 languages. Matching works on '
               'tokens rather than a full syntax tree, and taint crosses functions only through named calls. Anything marked Planned is a '
               'goal, not a feature you can use today.</div>')

BENCH_JSON = json.loads((ROOT / "_src" / "data" / "benchmark.json").read_text(encoding="utf-8"))
BENCH_DATA = BENCH_JSON["apps"]
BENCH_APPS = len(BENCH_DATA)
NOISE_KINDS = ("vendored", "test", "docs", "samples")
REAL_KINDS = ("known", "real", "hygiene")


def _verdicts(tool, key="verdicts"):
    total = {}
    for a in BENCH_DATA:
        for k, v in (a[tool].get(key) or {}).items():
            total[k] = total.get(k, 0) + v
    return total


def _summary(v):
    real = sum(v.get(k, 0) for k in REAL_KINDS)
    fp = v.get("fp", 0)
    noise = sum(v.get(k, 0) for k in NOISE_KINDS)
    return {"real": real, "fp": fp, "noise": noise, "prec": real / (real + fp)}


def wilson(k, n, z=1.96):
    """95% Wilson score interval, in whole percent."""
    import math
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{round((c - h) * 100)}–{round((c + h) * 100)}%"


BF_NOW = _summary(_verdicts("bloodfang"))
SG = _summary(_verdicts("semgrep"))
BF_CI = wilson(BF_NOW["real"], BF_NOW["real"] + BF_NOW["fp"])
SG_CI = wilson(SG["real"], SG["real"] + SG["fp"])

_KB = list(csv.DictReader(io.StringIO((ROOT / "_src" / "data" / "known-bugs.csv").read_text(encoding="utf-8"))))
KB_ALL = len(_KB)
_KBD = [r for r in _KB if r["a_scanner_can_see_it"] == "yes"]
KB_DET = len(_KBD)
KB_BOTH = sum(1 for r in _KBD if r["bloodfang"] and r["semgrep"])
KB_BF_ONLY = sum(1 for r in _KBD if r["bloodfang"] and not r["semgrep"])
KB_SG_ONLY = sum(1 for r in _KBD if not r["bloodfang"] and r["semgrep"])
KB_NONE = KB_DET - KB_BOTH - KB_BF_ONLY - KB_SG_ONLY
BF_FOUND = sum(a["bloodfang"]["found_known"] for a in BENCH_DATA)
SG_FOUND = sum(a["semgrep"]["found_known"] for a in BENCH_DATA)
assert BF_FOUND == KB_BOTH + KB_BF_ONLY and SG_FOUND == KB_BOTH + KB_SG_ONLY and KB_DET == sum(
    a["known_detectable"] for a in BENCH_DATA)
BF_SECONDS = sum(a["bloodfang"]["seconds"] for a in BENCH_DATA)
SG_SECONDS = sum(a["semgrep"]["seconds"] for a in BENCH_DATA)
BENCH_SPEEDUP = round(SG_SECONDS / BF_SECONDS)
HAND_CHECKED = [a["name"] for a in BENCH_DATA if a["hand_checked"]]
WS = next(a for a in BENCH_DATA if a["id"] == "wrongsecrets")
NOISY_APPS = ", ".join(a["name"] for a in sorted(BENCH_DATA, key=lambda a: -a["bloodfang"]["verdicts"].get("fp", 0))[:3])


def pct(x):
    return f"{100 * x:.0f}%"


def app_line(app_id):
    a = next(x for x in BENCH_DATA if x["id"] == app_id)
    return (f"<li><b>{esc(a['name'])}:</b> BloodFang found {a['bloodfang']['found_known']} and Semgrep "
            f"{a['semgrep']['found_known']} of {a['known_detectable']} documented bugs a scanner can see.</li>")

# ---------------------------------------------------------------- FAQ (used on home and /faq/)

UNSEEN = json.loads((ROOT / "_src" / "data" / "unseen.json").read_text(encoding="utf-8"))
_U1, _UH = UNSEEN["first_run"], UNSEEN["held_back"]


FAQ = [
    ("What is BloodFang?",
     "BloodFang is an open-source static application security testing (SAST) scanner written in the Blood programming "
     "language. It reads source code without running it and reports security bugs such as command injection, SQL "
     "injection, cross-site scripting, unsafe deserialization, cloud misconfigurations and hard-coded secrets. It has "
     "its own rule language, taint tracking inside functions, a secrets scanner, SARIF output and a red terminal "
     "interface."),
    ("Can I download and run BloodFang today?",
     "Yes, by building it from source. Install Blood 0.0.28, clone the repository, and run blood build -o bloodfang. "
     "There are no prebuilt binaries yet. BloodFang 0.1 is an early release and Blood is pre-alpha, so expect rough "
     "edges."),
    ("Which languages does BloodFang scan?",
     "Version 0.1 has 807 rules and reads 18 languages: Python, JavaScript and TypeScript, PHP, Java, Go, Ruby, C#, "
     "Kotlin, Scala, Swift, C and C++, Rust, Solidity, Apex, OCaml, Elixir, Clojure and Bash, plus Terraform, "
     "Kubernetes, Dockerfiles, CI workflows and other config files. Taint tracking is deepest for Python and "
     "JavaScript."),
    ("How does BloodFang compare with Semgrep?",
     f"On {BENCH_APPS} deliberately vulnerable apps, with every finding checked against each app's documented bugs, "
     f"BloodFang found {BF_FOUND} of {KB_DET} bugs a scanner can see and Semgrep found {SG_FOUND}. {pct(BF_NOW['prec'])} "
     f"of BloodFang's findings in app code were real against {pct(SG['prec'])} for Semgrep, and BloodFang finished all "
     f"scans {BENCH_SPEEDUP} times faster. Most BloodFang fixes came from studying these same apps, so it may do less "
     "well on code it has not seen. The benchmark page has the method, every bug and the caveats."),
    ("How does BloodFang do on code it was not tuned on?",
     f"On OWASP Benchmark for Python, which was never used to write its rules, BloodFang's first run scored "
     f"{_U1['bloodfang']['score']} against {_U1['semgrep']['score']} for Semgrep and {_U1['bandit']['score']} for Bandit, a narrow lead. "
     f"After fixes made while looking at only half of the test cases, it scored {_UH['bloodfang']['score']} on the "
     f"held-back half against {_UH['semgrep']['score']} for both others. Those cases come from the same generator, so "
     "it is a fair test within that benchmark, not proof on different real-world code."),
    ("What does exploit-aware mean?",
     "Every finding carries a CWE, the standard ID for a kind of weakness. BloodFang is designed to link that CWE to real "
     "CVE data, including whether bugs of that kind are on the known-exploited list and whether public exploit code "
     "exists, and to sort findings so the ones attackers actually use come first. This ranking is planned, using CVE "
     "data from cvefeed, and is not in version 0.1."),
    ("Is BloodFang free and open source?",
     "Yes. The code is released under the GNU General Public License v3.0 (GPL-3.0). You can read, run, change and share "
     "it under the terms of that license."),
    ("Does BloodFang output SARIF?",
     "Yes. bloodfang scan --format sarif writes SARIF 2.1.0 with code flows for taint findings, so results can be "
     "uploaded to code-scanning dashboards. JSON and text output are available too, and --fail-on sets the exit code "
     "for CI."),
    ("Why is it written in Blood?",
     "Blood compiles to a native binary and to WebAssembly from one build, has structured concurrency checked by the "
     "compiler, and ships packages for YAML, regex and file walking. That fits a fast, portable scanner. Blood is "
     "pre-alpha, so BloodFang pins one compiler version and treats hostile input with care."),
    ("How is BloodFang different from a linter?",
     "A linter mostly checks one line or one expression at a time. BloodFang's taint engine follows data from where it "
     "enters a function, such as a web request, to where it becomes dangerous, such as a shell call or SQL query, and "
     "stays quiet when the data passes through a sanitizer on the way. It also follows calls to named functions and "
     "methods across files; values kept in the session and functions passed under another name are not followed yet."),
    ("How does BloodFang keep false positives down?",
     "Each rule has a severity and a separate confidence rating, rules can say where a pattern must and must not appear, "
     "sanitizers break taint paths, secret rules filter placeholders, minified and vendored files are skipped, and every "
     "code rule ships with vulnerable and safe test files. The benchmark shows where it is still noisy, such as "
     "unminified library copies checked into apps."),
    ("Does BloodFang upload my code anywhere?",
     "No. BloodFang runs locally or in your own CI and reads only the files you point it at."),
    ("Can AI coding agents use BloodFang?",
     "Agents can run the command line and read its JSON or SARIF output today. A dedicated MCP server mode is planned. "
     "Version 0.1 also has a rule pack for AI apps and agents, covering things like request data in system prompts and "
     "MCP tools that reach a shell."),
    ("How can I help?",
     "Star or watch the repository, run BloodFang and the evaluation runner on your own projects, and open issues or pull "
     "requests with false-positive reports, missed bugs and test cases. Each rule needs a vulnerable and a safe example "
     "file, which makes good first contributions."),
]


def faq_html(items):
    out = ['<div class="faq">']
    for q, a in items:
        out.append(f'<details><summary>{esc(q)}</summary><div class="a"><p>{esc(a)}</p></div></details>')
    out.append('</div>')
    return "\n".join(out)


def faq_ld(items):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items],
    }


def bar(label, value, maxv, text, cls=""):
    pct = 0 if not maxv else max(1.5, 100 * value / maxv)
    return (f'<div class="bar-row"><span class="bar-label">{label}</span>'
            f'<span class="bar-track"><span class="bar-fill {cls}" style="width:{pct:.1f}%"></span></span>'
            f'<span class="bar-val">{text}</span></div>')


# ---------------------------------------------------------------- pages

PAGES = []


def page(path, title, description, h1, body, *, crumb=None, kicker=None, lead=None, ld=None, priority="0.8",
         hero_html=None, keywords=None):
    PAGES.append(dict(path=path, title=title, description=description, h1=h1, body=body, crumb=crumb,
                      kicker=kicker, lead=lead, ld=ld or [], priority=priority, hero_html=hero_html,
                      keywords=keywords))


# ---- home
HOME_HERO = f"""<div class="hero"><div class="wrap hero-grid">
<div>
<span class="eyebrow">Open-source SAST · written in Blood</span>
<h1><span class="grad">BloodFang</span>, the exploit-aware SAST scanner</h1>
<p class="lead">Static application security testing with its own rule language, taint tracking, built-in secret
scanning, SARIF output and a red terminal interface. 807 rules across 18 languages in one small binary, built to
grow into telling you which findings attackers actually exploit.</p>
<div class="actions">
<a class="btn btn-red" href="{REPO}">{GH_ICON} Star on GitHub</a>
<a class="btn btn-ghost" href="__P__benchmark/">See the benchmark</a>
</div>
<ul class="meta-row"><li>GPL-3.0</li><li>807 rules</li><li>18 languages</li><li>SARIF 2.1.0</li><li>Version 0.1</li></ul>
</div>
<div>{TUI}</div>
</div></div>"""

HOME = f"""
<section>
<div class="wrap">
<div class="sec-head"><span class="kicker">Why BloodFang</span>
<h2>Fewer findings to read. More of them that matter.</h2>
<p>Most static analysis tools hand you a long list sorted by a severity label someone picked years ago. BloodFang is
built around a different question: which of these bugs do attackers actually go after?</p></div>
<div class="grid g3">
{card("flow", "Taint you can follow", "Findings show the path from where untrusted input enters a function to the dangerous call, so you can see why it fired and where to fix it.", "__P__how-it-works/", "ok")}
{card("file", "Rules you can read", "Rules are short YAML files in BloodFang's own format, and every code rule ships with a vulnerable and a safe test file.", "__P__rules/", "ok")}
{card("target", "Ranked by real-world risk", "Each finding carries a CWE. BloodFang is designed to link it to CVE, known-exploited and public-exploit data, and put the bugs attackers use at the top.", "__P__exploit-aware/", "plan")}
</div>
</div>
</section>

<section class="tight">
<div class="wrap">
<div class="stats" role="list">
<div role="listitem"><b>807</b><span>rules in version 0.1</span></div>
<div role="listitem"><b>18</b><span>languages the lexer reads</span></div>
<div role="listitem"><b>151</b><span>secret rules</span></div>
<div role="listitem"><b>{BENCH_APPS}</b><span>vulnerable apps benchmarked</span></div>
</div>
</div>
</section>

<section>
<div class="wrap split">
<div>
<span class="kicker">Benchmark</span>
<h2>Measured against Semgrep on {BENCH_APPS} vulnerable apps</h2>
<p class="lead">We ran BloodFang and Semgrep on {BENCH_APPS} deliberately vulnerable apps and checked every finding
against each app's documented bugs.</p>
<ul class="checks">
<li><b>More known bugs found:</b> {BF_FOUND} of {KB_DET} for BloodFang, {SG_FOUND} for Semgrep.</li>
<li><b>Fewer false alarms:</b> {pct(BF_NOW['prec'])} of BloodFang's findings in app code were real, against {pct(SG['prec'])}.</li>
<li><b>{BENCH_SPEEDUP}× faster in total:</b> {BF_SECONDS/60:.1f} minutes against {SG_SECONDS/60:.1f}.</li>
<li><b>Tuned on these apps:</b> most BloodFang fixes came from studying them, so expect less on unseen code.</li>
</ul>
<p style="margin-top:22px"><a class="btn btn-ghost btn-sm" href="__P__benchmark/">Read the full benchmark</a></p>
</div>
<div class="card">
<h3>Documented bugs found, of {KB_DET}</h3>
{bar("BloodFang", BF_FOUND, KB_DET, str(BF_FOUND))}
{bar("Semgrep", SG_FOUND, KB_DET, str(SG_FOUND), "dim")}
<h3 style="margin-top:24px">Findings in app code that are real</h3>
{bar("BloodFang", BF_NOW['prec'], 1, pct(BF_NOW['prec']))}
{bar("Semgrep", SG['prec'], 1, pct(SG['prec']), "dim")}
<h3 style="margin-top:24px">Total scan time, {BENCH_APPS} apps</h3>
{bar("BloodFang", BF_SECONDS, SG_SECONDS, f"{BF_SECONDS/60:.1f} min")}
{bar("Semgrep", SG_SECONDS, SG_SECONDS, f"{SG_SECONDS/60:.1f} min", "dim")}
<p class="caption" style="text-align:left">Deliberately vulnerable apps, every finding checked by hand. Results on ordinary code will differ.</p>
</div>
</div>
</section>

<section>
<div class="wrap">
<div class="sec-head"><span class="kicker">Features</span>
<h2>Everything a code scanner needs, in one binary</h2>
<p>A structural pattern matcher, taint tracking, secret detection and machine-readable output, with exploit
intelligence to come. Each card shows where that feature stands today.</p></div>
<div class="grid g4">
{card("flow", "Taint tracking", "Follows request input to sinks, through named calls across files, and respects sanitizers.", "__P__how-it-works/", "ok")}
{card("file", "Own rule language", "YAML rules with placeholders, filters and tests beside each rule.", "__P__rules/", "ok")}
{card("key", "Secret scanning", "151 keyword-prefiltered regex rules with placeholder filtering.", "__P__secret-scanning/", "ok")}
{card("term", "Red terminal UI", "Code and secrets tabs, a findings list and the taint path, in the terminal.", "__P__terminal/", "ok")}
{card("box", "SARIF, JSON and CI", "SARIF 2.1.0 with code flows, JSON, text and exit codes for CI.", "__P__sarif-ci/", "ok")}
{card("chart", "Evaluation runner", "Compare SAST scanners on any git repo, with precision and recall.", "__P__benchmarks/", "ok")}
{card("target", "Exploit-aware ranking", "CWE to CVE, KEV and exploit data, so real risk sorts first.", "__P__exploit-aware/", "plan")}
{card("bot", "MCP server for agents", "Let AI coding agents scan their own output before it lands.", "__P__features/#agents", "plan")}
</div>
</div>
</section>

<section>
<div class="wrap">
<div class="sec-head"><span class="kicker">How it works</span>
<h2>Six steps, in a straight line</h2>
<p>Every rule reaches the engine in BloodFang's own format, and every finding leaves it with a location, a CWE and a
fix.</p></div>
{PIPELINE}
<p style="margin-top:24px"><a href="__P__how-it-works/">Read how the engine works →</a></p>
</div>
</section>

<section>
<div class="wrap split">
<div>
<span class="kicker">Rule language</span>
<h2>A rule is a page you can read in a minute</h2>
<p class="lead">This is an excerpt of a real BloodFang rule. It says what is dangerous, where untrusted input comes
from, what makes it safe, and how to fix it.</p>
<ul class="checks">
<li><b>Four kinds of rule:</b> structural matches, taint rules, regex rules and secret rules.</li>
<li><b>Shared source models:</b> describe how a framework hands over user input once, and every rule uses it.</li>
<li><b>Tests beside every code rule:</b> <code>bloodfang test-rules</code> checks each rule flags its bad file and stays silent on its good file.</li>
<li><b>Severity and confidence:</b> two separate ratings, so you can filter out noisy rules.</li>
</ul>
<p style="margin-top:22px"><a class="btn btn-ghost btn-sm" href="__P__rules/">Explore the rule format</a></p>
</div>
<div>{code_block("rules/python/os-command.yaml", RULE_YAML, "yaml")}</div>
</div>
</section>

<section>
<div class="wrap split">
<div>{code_block("Planned: findings ranked by exploit data", '''<span class="c"># planned output, not in version 0.1</span>
<span class="k">CRIT</span> os-command-injection   views.py:13  CWE-78
     <span class="c">intel: CWE-78 has known-exploited CVEs</span>
<span class="k">HIGH</span> sql-string-format      views.py:21  CWE-89
     <span class="c">intel: public exploit code exists for CWE-89</span>
<span class="k">MED </span> flask-debug-enabled    app.py:4     CWE-489''')}</div>
<div>
<span class="kicker">Exploit-aware {badge("plan")}</span>
<h2>Sorted by what attackers actually do</h2>
<p class="lead">A severity label tells you how bad a bug could be. Exploit data tells you how often bugs like it are being
used. BloodFang is designed to use both.</p>
<ul class="checks">
<li><b>CWE to CVE:</b> each finding links to recent CVEs of the same weakness class.</li>
<li><b>Known exploited:</b> classes with entries on the known-exploited list rise to the top.</li>
<li><b>Reachable dependencies:</b> vulnerable packages your code actually calls come first.</li>
<li><b>Rules from real fixes:</b> CVE fix commits become new rules and test cases.</li>
</ul>
<p style="margin-top:22px"><a class="btn btn-ghost btn-sm" href="__P__exploit-aware/">How exploit-aware ranking works</a></p>
</div>
</div>
</section>

<section>
<div class="wrap">
<div class="sec-head"><span class="kicker">Languages</span>
<h2>Web apps, cloud config and smart contracts</h2>
<p>Version 0.1 reads 18 languages and the config formats around them. Taint tracking is deepest for Python and
JavaScript.</p></div>
<div class="grid g3">
{card("drop", "Python", "95 rules for Flask, Django, Pyramid, aiohttp and Lambda: injection, XSS, SSRF, deserialization and more.", "__P__python/", "ok")}
{card("drop", "JavaScript and TypeScript", "84 rules for Express, Koa, NestJS, Next.js, React and the browser.", "__P__javascript-typescript/", "ok")}
{card("key", "Secrets in any file", "151 rules for cloud, Git hosting, payment, chat, CI and AI provider tokens.", "__P__secret-scanning/", "ok")}
{card("box", "Infrastructure as code", "86 Terraform rules for AWS, Google Cloud and Azure, plus Kubernetes, Docker and CI config.", "__P__features/#languages", "ok")}
{card("file", "Java, Go, PHP, Ruby, C#", "Rule packs for Spring, net/http, Laravel, Rails, ASP.NET and more.", "__P__features/#languages", "ok")}
{card("bot", "AI apps and agents", "28 rules for prompt injection paths, code-running agent tools and risky MCP setups.", "__P__features/#languages", "ok")}
</div>
</div>
</section>

<section>
<div class="wrap">
<div class="sec-head"><span class="kicker">Questions</span><h2>Frequently asked questions</h2></div>
{faq_html(FAQ[:6])}
<p><a href="__P__faq/">All questions →</a></p>
</div>
</section>
"""

page("", "BloodFang: open-source SAST scanner written in Blood",
     "Open-source SAST scanner written in Blood: 807 rules across 18 languages, taint tracking, secret scanning, "
     "SARIF output and a red terminal UI. Benchmarked against Semgrep.",
     None, HOME, hero_html=HOME_HERO, priority="1.0",
     ld=["home"], keywords="SAST scanner, static application security testing, open source SAST, taint analysis, secret scanning, Python security scanner, JavaScript security scanner, Terraform security, SARIF, Semgrep comparison, Blood language")

# ---- languages table (features page)
PACKS = [
    ("Python", 95, "Injection (SQL, NoSQL, shell, code, templates, XML, XPath, LDAP), XSS including strings a route returns, SSRF, path traversal, redirects, deserialization, weak crypto and TLS, JWT, Flask, Django and Pyramid settings"),
    ("JavaScript and TypeScript", 84, "Express, Koa, NestJS, Next.js and the browser: injection, DOM and jQuery XSS, postMessage, prototype pollution, React, Angular, Vue, Node crypto, JWT, CORS"),
    ("PHP", 49, "Plain PHP, Laravel, Symfony, Doctrine and WordPress: injection, file inclusion, XSS, SSRF, unserialize, sessions, weak crypto"),
    ("Java", 57, "Servlets, Spring, JAX-RS and Lambda: injection (SQL, shell, expression languages, LDAP, XPath), XSS, SSRF, XXE, deserialization, weak crypto, trust-all TLS"),
    ("Go", 33, "net/http, gin, echo, chi, gorilla, gorm: injection, XSS, SSRF, path traversal, zip slip, weak crypto and TLS, pprof"),
    ("Ruby", 32, "Rails and Sinatra: injection, XSS and ERB, SSRF, deserialization, mass assignment, CSRF, settings"),
    ("C#", 43, "ASP.NET Core and MVC: injection, SSRF, path traversal, unsafe deserializers, weak crypto, XXE, antiforgery"),
    ("Kotlin, Scala, Swift, C", 19, "JVM checks plus Gradle, Play and sbt; Swift SQLite and WebView; C string and format functions"),
    ("Terraform", 86, "AWS, Google Cloud and Azure: public exposure, missing encryption, old TLS, logging, IAM wildcards, metadata service v1"),
    ("Config files", 57, "Kubernetes, docker-compose, Dockerfiles, GitHub Actions, OpenAPI, nginx, shell scripts, package manager settings"),
    ("Solidity", 25, "Re-entrancy through call.value, unchecked send and call, unprotected selfdestruct and admin functions, delegatecall, reentrancy, weak randomness, signature replay"),
    ("Rust, OCaml, Clojure, Apex", 24, "TLS checks off, weak hashes and unsafe blocks; Apex SOQL injection and sharing"),
    ("AI apps and agents", 28, "Request data in system prompts, model output run as code, MCP tools that reach shells, secrets in MCP configs"),
    ("Templates", 13, "Jinja, Django, EJS, Handlebars, Mustache, Pug and Vue: autoescape off, unescaped output, forms without CSRF tokens"),
    ("Cleartext transport", 9, "Plain HTTP, FTP and telnet clients, and unsafe TLS renegotiation"),
    ("Secrets", 151, "Tokens with a known shape, vendor keys found next to the vendor's name, 64-character hex keys, passwords in .properties, .env, .ini, JSON and YAML config files, and secrets hidden in base64 text, with placeholder filtering"),
    ("Any file", 1, "Hidden text-direction characters (Trojan Source)"),
]
PACK_ROWS = "\n".join(f"<tr><td>{esc(n)}</td><td>{c}</td><td>{esc(d)}</td></tr>" for n, c, d in PACKS)

FEATURES = f"""
<section><div class="wrap">{STATUS_NOTE}</div></section>
<section><div class="wrap prose">
<h2 id="engine">The scanning engine {badge("ok")}</h2>
<p>BloodFang's engine is written in <a href="https://github.com/anomalyco/blood">Blood</a>. A single lexer reads 18
languages into tokens and statements, and rules match on those tokens with structural patterns. It walks the repository
on its own and skips binary files, copied libraries and test code by default (<code>--include-vendored</code> and
<code>--include-tests</code> bring them back).</p>
<ul>
<li><b>Structural pattern matching:</b> write patterns as code. <code>$X</code> binds any expression, <code>...</code>
skips any run of arguments, <code>"..."</code> matches any string, and <code>not</code>, <code>inside</code> and
function filters narrow the match.</li>
<li><b>Today:</b> matching works on tokens, not a full syntax tree. {badge("ok")}</li>
<li><b>Next:</b> syntax trees, sandboxed parsing and parallel scanning. {badge("plan")}</li>
</ul>

<h2 id="taint">Taint tracking {badge("ok")}</h2>
<p>Taint tracking answers the question a pattern alone cannot: can attacker-controlled data actually reach this
dangerous call? BloodFang follows values from <b>sources</b> (request parameters, route and annotated parameters, Lambda
events) through assignments, loops and interpolated strings to <b>sinks</b> (shell calls, SQL queries, deserializers),
and drops the path when the value passes a <b>sanitizer</b>.</p>
<ul>
<li>Taint inside each function. {badge("ok")}</li>
<li>Taint across functions and files through summaries, for calls to named functions and to methods with longer
names such as <code>dao.findByUser(...)</code>, when every definition of the name agrees. High-confidence rules, and rules
that opt in with <code>follow_calls</code>, are followed into calls. {badge("ok")}</li>
<li>Values kept in the session, framework callbacks with no request object, functions passed under another name, and framework models for Django, Express and FastAPI. {badge("plan")}</li>
</ul>

<h2 id="rules">Own rule language {badge("ok")}</h2>
<p>Rules are YAML files with an ID, title, severity, confidence, CWE tags, a match, taint, regex or secret spec, a
message, a fix and test files. <a href="__P__rules/">Read the rule format</a>.</p>

<h2 id="languages">807 rules across 18 languages {badge("ok")}</h2>
<div class="table-wrap"><table class="stack">
<thead><tr><th scope="col">Pack</th><th scope="col">Rules</th><th scope="col">Covers</th></tr></thead>
<tbody>
{PACK_ROWS}
</tbody></table></div>

<h2 id="secrets">Secret scanning {badge("ok")}</h2>
<p>151 secret rules pair a fast keyword check with a regex, plus allow lists and placeholder filtering, so a leaked
cloud key is caught without flagging every example value. <a href="__P__secret-scanning/">More on secret scanning</a>.</p>

<h2 id="tui">Red terminal interface {badge("ok")}</h2>
<p>Run <code>bloodfang scan</code> in a terminal and get a full-screen interface with code and secrets tabs, a findings
list and the taint path, fix and CWE for the selected finding. <a href="__P__terminal/">See the interface</a>.</p>

<h2 id="output">SARIF, JSON, text and CI exit codes {badge("ok")}</h2>
<p>SARIF 2.1.0 with code flows for code-scanning dashboards, JSON for your own tooling, red text for logs, and
<code>--fail-on</code> and <code>--min-severity</code> for CI gates. <a href="__P__sarif-ci/">Output and CI</a>.</p>

<h2 id="eval">Evaluation runner {badge("ok")}</h2>
<p>A standard-library Python script that scans any git repository with every installed scanner and reports precision,
recall, overlap and timing. It produced the <a href="__P__benchmark/">Semgrep comparison</a>.
<a href="__P__benchmarks/">Use it yourself</a>.</p>

<h2 id="exploit">Exploit-aware ranking {badge("plan")}</h2>
<p>Findings are designed to be ranked using CVE, known-exploited and public-exploit data from cvefeed, so you fix the
kinds of bugs attackers actually use first. <a href="__P__exploit-aware/">How it will work</a>.</p>

<h2 id="deps">Dependency checks with reachability {badge("plan")}</h2>
<p>Read lockfiles, check package versions against CVE data, then use BloodFang's own call graph to tell whether the
vulnerable function is actually called.</p>

<h2 id="agents">MCP server for AI coding agents {badge("plan")}</h2>
<p>Agents can already run the command line and read JSON or SARIF. A dedicated MCP server mode will expose the engine
directly, so code an AI writes can be scanned before a human reviews it.</p>

<h2 id="wasm">WebAssembly build {badge("plan")}</h2>
<p>Blood builds a native binary and a WebAssembly module from one codebase, which makes an in-browser playground and a
sandboxed mode possible.</p>
</div></section>
"""
page("features/", "BloodFang features: taint tracking, secret scanning, SARIF, 807 rules",
     "Every BloodFang feature and its status: 807 rules in 18 languages, taint tracking, secret scanning, SARIF and "
     "JSON output, a red TUI, and planned exploit-aware ranking.",
     "Features", FEATURES, crumb="Features", kicker="Features",
     lead="What BloodFang does today, how each part works, and what is still planned.")

# ---- how it works
HOW = f"""
<section><div class="wrap">
<div class="sec-head"><span class="kicker">Architecture</span><h2>From source file to finding</h2>
<p>Version 0.1 works in six steps. Rules and shared source models feed the matcher and the taint engine.</p></div>
{PIPELINE}
</div></section>
<section><div class="wrap prose">
<h2>The parts of version 0.1 {badge("ok")}</h2>
<div class="table-wrap"><table class="stack">
<thead><tr><th scope="col">Part</th><th scope="col">File</th><th scope="col">What it does</th></tr></thead>
<tbody>
<tr><td>Lexer</td><td><code>src/lexer.blood</code></td><td>Tokens for 18 languages, with statements split at newlines, <code>;</code> and blocks</td></tr>
<tr><td>Patterns</td><td><code>src/pattern.blood</code></td><td>Token-level structural matching with placeholders, <code>...</code> and string patterns</td></tr>
<tr><td>Rules</td><td><code>src/rules.blood</code></td><td>Loads YAML rules and shared source models</td></tr>
<tr><td>Engine</td><td><code>src/engine.blood</code></td><td>Match rules with statement, function and file filters, taint inside functions and across them through summaries, regex and secret rules, base64 decoding for secrets</td></tr>
<tr><td>Scan</td><td><code>src/scan.blood</code></td><td>Walks the tree, hidden files included, skips binary files, copied libraries and tests, and scans in two passes</td></tr>
<tr><td>Output</td><td><code>src/output.blood</code></td><td>Text, JSON and SARIF 2.1.0 with code flows</td></tr>
<tr><td>Interface</td><td><code>src/ui.blood</code></td><td>The red full-screen interface</td></tr>
</tbody></table></div>
<h2>Taint tracking</h2>
<p>Sources are request input from shared models, parameters of route handlers and annotated functions, and named
parameters such as a Lambda <code>event</code>. Taint flows through assignments, loops and interpolated strings, stops
at sanitizers, and is reported when it reaches a sink. A sink can name a <code>focus</code>, so only tainted data in the
dangerous argument counts.</p>
<p>BloodFang scans in two passes. The first records which functions return request input or pass a parameter to a
sink, so the second can follow taint across files through calls to named functions, and to methods with longer names
such as <code>dao.findByUser(...)</code>, when every definition of the name agrees. This applies to high-confidence rules
and to rules that opt in with <code>follow_calls</code>. Values kept in the session, framework callbacks with no request
object, and functions passed around under another name are not followed yet.</p>
<h2>Where the engine is going {badge("plan")}</h2>
<ul>
<li><b>Syntax trees:</b> tree-sitter grammars and a shared node set, in place of token matching.</li>
<li><b>Deeper taint:</b> longer call chains, calls on objects, and framework models for Django, Express and FastAPI.</li>
<li><b>Sandboxed parsing:</b> run parsers inside the WebAssembly build, with time and memory limits per file, because a
scanner reads code it should not trust.</li>
<li><b>Exploit intelligence:</b> link each finding's CWE to CVE and known-exploited data.</li>
</ul>
<h2>Built to scan code it does not trust</h2>
<p>A security scanner runs inside CI, often next to secrets, and reads files written by anyone. Blood is pre-alpha and
its memory-safety checker is not yet complete, so BloodFang pins one compiler version, and the plan adds sandboxed
parsing and continuous fuzzing. Signed, immutable releases are planned too.</p>
<p>Read the code in <a href="{START}/src">src/</a> and the plan in <a href="{BLOB}/docs/PLAN.md">docs/PLAN.md</a>.</p>
</div></section>
"""
page("how-it-works/", "How BloodFang works: lexer, pattern matcher and taint engine",
     "Inside BloodFang 0.1: one lexer for 18 languages, token-level structural patterns, taint inside functions, "
     "secret rules and SARIF output, plus where the engine is going next.",
     "How BloodFang works", HOW, crumb="How it works", kicker="Architecture",
     lead="A SAST engine written in Blood: what version 0.1 does, and what comes next.")

# ---- rules
RULES = f"""
<section><div class="wrap split">
<div class="prose">
<h2>Taint rules {badge("ok")}</h2>
<p>A taint rule names where untrusted data comes from, where it becomes dangerous and what makes it safe. Sources usually
point at a shared <b>model</b> such as <code>python.web.request-input</code>, which lists the ways a web framework hands
user input to your code.</p>
<p>This rule flags user input reaching a shell, through <code>subprocess</code> with <code>shell=True</code>,
<code>os.system</code>, <code>os.popen</code> and dozens of other process APIs, unless it passes through
<code>shlex.quote</code> first.</p>
</div>
<div>{code_block("rules/python/os-command.yaml", RULE_YAML, "yaml")}</div>
</div></section>
<section><div class="wrap split">
<div>{code_block("rules/secrets/aws-access-key.yaml", SECRET_YAML, "yaml")}</div>
<div class="prose">
<h2>Secret rules {badge("ok")}</h2>
<p>A secret rule is a keyword list, a regex and allow rules. Keywords are checked with a plain string search before any
regex runs, which keeps scans fast on large repositories. Allow rules skip known example values and file types that are
almost always documentation.</p>
</div>
</div></section>
<section><div class="wrap prose">
<h2>Fields</h2>
<div class="table-wrap"><table>
<thead><tr><th scope="col">Field</th><th scope="col">Required</th><th scope="col">Meaning</th></tr></thead>
<tbody>
<tr><td><code>id</code></td><td>yes</td><td><code>&lt;language&gt;.&lt;category&gt;.&lt;name&gt;</code>, unique</td></tr>
<tr><td><code>title</code></td><td>yes</td><td>One line, plain words</td></tr>
<tr><td><code>severity</code></td><td>yes</td><td><code>critical</code>, <code>high</code>, <code>medium</code>, <code>low</code>, <code>info</code></td></tr>
<tr><td><code>confidence</code></td><td>yes</td><td><code>high</code>, <code>medium</code>, <code>low</code>: how often a hit is a real bug</td></tr>
<tr><td><code>languages</code></td><td>yes</td><td>For example <code>[python]</code>, or <code>[any]</code></td></tr>
<tr><td><code>cwe</code></td><td>yes</td><td>CWE numbers</td></tr>
<tr><td><code>match</code>, <code>taint</code>, <code>regex</code> or <code>secret</code></td><td>one of them</td><td>What to look for</td></tr>
<tr><td><code>paths</code></td><td>no</td><td><code>include</code> and <code>exclude</code> regexes on the file path</td></tr>
<tr><td><code>message</code></td><td>yes</td><td>Shown to the user; may use <code>$SOURCE</code>, <code>$SINK</code>, <code>$LOCATION</code> and bound placeholders</td></tr>
<tr><td><code>fix</code></td><td>yes</td><td>One line on how to fix it</td></tr>
<tr><td><code>tests</code></td><td>code rules</td><td><code>bad</code> and <code>good</code> example files</td></tr>
</tbody></table></div>
<h2>Pattern syntax</h2>
<ul>
<li><code>$X</code> binds an expression; the same name must bind the same code everywhere in one pattern.</li>
<li><code>...</code> matches any run of arguments, or nothing.</li>
<li><code>"..."</code> matches any string literal; <code>f"..."</code> any interpolated string.</li>
<li><code>"=~a|b"</code> matches a string literal that contains any of the words, ignoring case.</li>
<li><code>not</code>, <code>inside</code>, <code>not_inside</code>, <code>in_function</code> and
<code>not_in_function</code> narrow where a match counts.</li>
</ul>
<h2>Tests beside every rule</h2>
<p>Lines in a rule's bad test file marked with an <code>expect: &lt;rule id&gt;</code> comment must be flagged, and
nothing in its good file may be. <code>bloodfang test-rules</code> checks every rule, and a separate script checks every
secret rule against a generated sample.</p>
<h2>How a rule earns its place</h2>
<ol>
<li><b>Research the bug class:</b> the APIs that bring in user input, the dangerous APIs, the functions that make data
safe, and how false positives happen.</li>
<li><b>Write the rule</b> in BloodFang's own format, with its own ID, message, severity and confidence.</li>
<li><b>Write tests beside it:</b> vulnerable and safe example files, including known false-positive traps.</li>
<li><b>Measure it</b> with the evaluation runner on vulnerable and ordinary repositories.</li>
<li><b>Mine CVE fixes:</b> the code before and after a real CVE fix becomes a new rule and a new test case. {badge("plan")}</li>
</ol>
<p>Browse every rule in <a href="{START}/rules">rules/ on GitHub</a>.</p>
</div></section>
"""
page("rules/", "BloodFang rule language: write SAST rules in YAML with tests",
     "BloodFang's YAML rule format: taint rules with sources, sinks and sanitizers, structural patterns, regex and "
     "secret rules, and tests beside every rule.",
     "The BloodFang rule language", RULES, crumb="Rules", kicker="Rule language",
     lead="Short YAML rules in BloodFang's own format, with a vulnerable and a safe test file beside every code rule.")

# ---- exploit-aware
EXPLOIT = f"""
<section><div class="wrap"><div class="note"><b>Planned:</b> exploit-aware ranking is not in BloodFang 0.1. This page
describes how it is designed to work.</div></div></section>
<section><div class="wrap split">
<div class="prose">
<h2>Severity is a guess. Exploitation is a fact.</h2>
<p>Static analysis tools usually sort findings by a fixed severity per rule. That tells you how bad a bug could be, not
whether anyone is exploiting bugs like it. Teams end up fixing in file order, or not at all.</p>
<p>BloodFang is designed to add a second signal. Every finding already carries a CWE, and CWEs connect to the real
world: CVEs filed for that weakness, entries on the known-exploited vulnerabilities list, and public exploit code.
BloodFang will use that link to sort findings by real-world risk.</p>
</div>
<div>{code_block("Planned: what a ranked finding carries", '''<span class="k">finding</span>: os-command-injection
<span class="k">where</span>:   views.py:13
<span class="k">cwe</span>:     78
<span class="k">intel</span>:
  <span class="k">recent_cves</span>:      <span class="c"># CVEs of the same class</span>
  <span class="k">known_exploited</span>:  <span class="c"># any on the known-exploited list</span>
  <span class="k">public_exploit</span>:   <span class="c"># exploit code published</span>
<span class="k">rank</span>:    <span class="c"># severity x confidence x intel</span>''')}</div>
</div></section>
<section><div class="wrap">
<div class="sec-head"><span class="kicker">Four ways exploit data helps</span><h2>From a list of warnings to a list of priorities</h2></div>
<div class="grid g2">
{card("target", "Rank code findings", "Link each finding's CWE to recent CVEs of the same class, whether any are known-exploited, and whether exploit code exists, then sort by it.", status="plan")}
{card("box", "Check dependencies with reachability", "Match lockfile versions against CVE data, then use the call graph to check whether your code calls the vulnerable function at all.", status="plan")}
{card("git", "Grow rules from CVE fixes", "For CVEs with a public fix commit, compare the vulnerable and fixed code to draft a rule that would have caught it.", status="plan")}
{card("bot", "Scan AI-written code", "An MCP server lets coding agents check their own output against the same exploit-aware rules.", status="plan")}
</div>
</div></section>
<section><div class="wrap prose">
<h2>Where the data comes from</h2>
<p>Exploit intelligence is planned to come from cvefeed, a CVE feed that merges advisories from public sources and tracks
known-exploited entries and public exploit availability. BloodFang will look up weakness classes and package versions,
not your source code.</p>
<h2>When it arrives</h2>
<p>Exploit enrichment and dependency reachability come after deeper taint analysis on the <a href="__P__roadmap/">roadmap</a>.</p>
</div></section>
"""
page("exploit-aware/", "Exploit-aware SAST: rank findings by CVE and KEV data | BloodFang",
     "How BloodFang plans to rank static analysis findings by real-world risk, linking each CWE to CVEs, known-exploited "
     "vulnerabilities and public exploits. Planned, not in 0.1.",
     "Exploit-aware SAST", EXPLOIT, crumb="Exploit-aware", kicker="Exploit intelligence",
     lead="Fix the kinds of bugs attackers actually use first.")

# ---- terminal
TERMINAL = f"""
<section><div class="wrap split">
<div>{TUI}</div>
<div class="prose">
<h2>Security results in the terminal, in red {badge("ok")}</h2>
<p><code>bloodfang scan &lt;path&gt;</code> opens a full-screen interface when output goes to a terminal.
<code>--format text|json|sarif</code>, <code>--no-color</code> and <code>NO_COLOR</code> skip it, so scripts and CI get
clean output.</p>
<ul>
<li><b>Tabs</b> for code findings and secrets. {badge("ok")}</li>
<li><b>Findings list</b> with the selected row in solid red. {badge("ok")}</li>
<li><b>Detail pane</b> with the taint path from source to sink, the fix and the CWE. {badge("ok")}</li>
<li><b>Tabs for dependencies and scanner comparison, filters and in-place suppressions.</b> {badge("plan")}</li>
</ul>
</div>
</div></section>
<section><div class="wrap prose">
<h2>Keys</h2>
<div class="table-wrap"><table>
<thead><tr><th scope="col">Key</th><th scope="col">Action</th><th scope="col">Status</th></tr></thead>
<tbody>
<tr><td><kbd>j</kbd> / <kbd>k</kbd>, arrows</td><td>Move in the list</td><td>Available</td></tr>
<tr><td><kbd>1</kbd> / <kbd>2</kbd>, <kbd>tab</kbd></td><td>Switch between code and secrets</td><td>Available</td></tr>
<tr><td><kbd>g</kbd> / <kbd>G</kbd></td><td>Jump to the top or end</td><td>Available</td></tr>
<tr><td><kbd>q</kbd></td><td>Quit</td><td>Available</td></tr>
<tr><td><kbd>/</kbd></td><td>Filter by rule, file or text</td><td>Planned</td></tr>
<tr><td><kbd>i</kbd></td><td>Ignore the finding with a suppression file</td><td>Planned</td></tr>
<tr><td><kbd>e</kbd></td><td>Export the current view</td><td>Planned</td></tr>
</tbody></table></div>
<h2>Colour, and no colour</h2>
<p>Red only, in three strengths: solid red for the title bar, selected row and key caps; red text for critical and high;
dim text for medium, low and metadata. <code>NO_COLOR</code> is respected. The design is in
<a href="{BLOB}/docs/TUI.md">docs/TUI.md</a>.</p>
</div></section>
"""
page("terminal/", "BloodFang terminal UI: a red TUI for security scan results",
     "BloodFang's full-screen red terminal interface: code and secrets tabs, a findings list, taint paths and "
     "single-key navigation, with NO_COLOR support.",
     "The red terminal interface", TERMINAL, crumb="Terminal UI", kicker="Terminal UI",
     lead="Every finding, its taint path and its fix, without leaving the terminal.", priority="0.6")

# ---- secret scanning
SECRETS = f"""
<section><div class="wrap split">
<div class="prose">
<h2>Catch leaked keys before they reach a commit {badge("ok")}</h2>
<p>Secret scanning is part of every BloodFang scan. 151 secret rules run on every text file next to the code rules and
report hard-coded credentials under CWE-798.</p>
<ul>
<li><b>Known token shapes:</b> cloud, Git hosting, payment, chat, CI and AI provider tokens.</li>
<li><b>Vendor keys in context:</b> generic-looking keys found next to the vendor's name.</li>
<li><b>Keyword prefilter:</b> a plain string search for markers like <code>AKIA</code> runs before any regex, so large
repositories stay fast.</li>
<li><b>Placeholder filtering and allow rules:</b> documented example keys and placeholders are skipped.</li>
</ul>
</div>
<div>{code_block("rules/secrets/aws-access-key.yaml", SECRET_YAML, "yaml")}</div>
</div></section>
<section><div class="wrap prose">
<h2>What a secret finding asks you to do</h2>
<p>Deleting a key from the latest commit is not enough, because it stays in the history and may already be copied. Each
secret rule's fix line says what to do: remove it, rotate it with the provider, and load credentials from the environment
or a secret store.</p>
<h2>Known noise</h2>
<p>In the <a href="__P__benchmark/">benchmark</a>, BloodFang raised {WS['bloodfang']['verdicts'].get('fp', 0)} false alarms on WrongSecrets, an app built to teach
secret handling, against {WS['semgrep']['verdicts'].get('fp', 0)} for Semgrep. Placeholder filtering keeps improving with each rule.</p>
<p>Browse the rules in <a href="{START}/rules/secrets">rules/secrets</a>.</p>
</div></section>
"""
page("secret-scanning/", "Secret scanning in BloodFang: find hard-coded API keys and tokens",
     "BloodFang's 151 secret rules find hard-coded credentials such as cloud access keys and API tokens, using keyword "
     "prefilters, precise regexes and placeholder filtering.",
     "Secret scanning", SECRETS, crumb="Secret scanning", kicker="Secrets",
     lead="Hard-coded credentials, found in the same scan as your code bugs.", priority="0.7")

# ---- python
PY = f"""
<section><div class="wrap prose">
<h2>Python security scanning with taint tracking {badge("ok")}</h2>
<p>BloodFang's Python pack has 95 rules, and taint tracking follows request input from web frameworks into the places
where Python code most often goes wrong.</p>
<div class="table-wrap"><table class="stack">
<thead><tr><th scope="col">Bug class</th><th scope="col">CWE</th><th scope="col">Typical sink</th></tr></thead>
<tbody>
<tr><td>OS command injection</td><td>78</td><td><code>subprocess</code> with <code>shell=True</code>, <code>os.system</code>, <code>os.popen</code></td></tr>
<tr><td>SQL injection</td><td>89</td><td>Queries built with string formatting</td></tr>
<tr><td>Code injection</td><td>94/95</td><td><code>eval</code>, <code>exec</code> on request data</td></tr>
<tr><td>Unsafe deserialization</td><td>502</td><td><code>pickle.loads</code>, unsafe YAML loading</td></tr>
<tr><td>Path traversal</td><td>22</td><td>File paths built from user input</td></tr>
<tr><td>Server-side request forgery</td><td>918</td><td>HTTP clients called with user-controlled URLs</td></tr>
<tr><td>LDAP and XPath injection</td><td>90/643</td><td>Directory filters and XPath queries built from request data</td></tr>
<tr><td>Weak random values</td><td>330</td><td><code>random</code> module values used as session or cookie values</td></tr>
<tr><td>Trust boundary</td><td>501</td><td>Request data kept in the session</td></tr>
<tr><td>Debug mode in production</td><td>489</td><td>Framework debug flags left on</td></tr>
</tbody></table></div>
<h2>Frameworks</h2>
<p>Flask, Django, Pyramid, aiohttp and AWS Lambda handlers, plus templates such as Jinja and Django templates.</p>
<h2>How it did in the benchmark</h2>
<p>Documented bugs found in the Python apps of the <a href="__P__benchmark/">Semgrep comparison</a>:</p>
<ul>
{app_line("pygoat")}{app_line("dsvw")}{app_line("vulnerable-flask-app")}{app_line("dvga")}{app_line("dvpwa")}{app_line("vampi")}{app_line("fdemo")}
</ul>
<p>The Flask demo is BloodFang's own test app, so treat it as a sanity check.</p>
</div></section>
"""
page("python/", "Python SAST scanner: injection, pickle and secrets | BloodFang",
     "BloodFang scans Python for command injection, SQL injection, pickle deserialization, SSRF, path traversal and "
     "hard-coded secrets, with 95 rules for Flask, Django and more.",
     "Python security scanner", PY, crumb="Python", kicker="Python",
     lead="Taint tracking for Flask, Django and plain Python, with 95 rules.", priority="0.7")

# ---- js/ts
JS = f"""
<section><div class="wrap prose">
<h2>JavaScript and TypeScript security scanning {badge("ok")}</h2>
<p>BloodFang's JavaScript and TypeScript pack has 84 rules, covering Node.js servers, frameworks and browser code.</p>
<div class="table-wrap"><table class="stack">
<thead><tr><th scope="col">Bug class</th><th scope="col">CWE</th><th scope="col">Typical sink</th></tr></thead>
<tbody>
<tr><td>OS command injection</td><td>78</td><td><code>child_process.exec</code> with request data</td></tr>
<tr><td>Code injection</td><td>94/95</td><td><code>eval</code>, <code>new Function</code>, string timers</td></tr>
<tr><td>DOM cross-site scripting</td><td>79</td><td><code>innerHTML</code>, <code>document.write</code>, jQuery HTML APIs</td></tr>
<tr><td>SQL and NoSQL injection</td><td>89/943</td><td>Queries built from request input</td></tr>
<tr><td>Prototype pollution</td><td>1321</td><td>Merging user-controlled keys into objects</td></tr>
<tr><td>Open redirect</td><td>601</td><td><code>res.redirect</code> to request input</td></tr>
</tbody></table></div>
<h2>Frameworks</h2>
<p>Express, Koa, NestJS and Next.js on the server; React, Angular, Vue and the DOM in the browser; plus Node crypto, JWT,
sessions, CORS, headless browsers and AWS CDK.</p>
<h2>TypeScript today</h2>
<p>TypeScript is read by the same tokenizer as JavaScript. Parsing TypeScript-specific syntax is {badge("plan")}</p>
<h2>How it did in the benchmark</h2>
<p>Documented bugs found in the JavaScript and TypeScript apps of the <a href="__P__benchmark/">Semgrep comparison</a>:</p>
<ul>
{app_line("juice-shop")}{app_line("dvws-node")}{app_line("nodegoat")}{app_line("dvna")}{app_line("dvsa")}
</ul>
</div></section>
"""
page("javascript-typescript/", "JavaScript and TypeScript SAST for Node and Express | BloodFang",
     "BloodFang scans JavaScript and TypeScript for command injection, eval, DOM XSS, SQL and NoSQL injection, "
     "prototype pollution and open redirects, with 84 rules.",
     "JavaScript and TypeScript security scanner", JS, crumb="JavaScript & TypeScript", kicker="JavaScript · TypeScript",
     lead="Taint tracking for Node.js, Express and browser code, with 84 rules.", priority="0.7")

# ---- sarif / ci
SARIF = f"""
<section><div class="wrap split">
<div class="prose">
<h2>SARIF 2.1.0 output {badge("ok")}</h2>
<p>SARIF is the standard JSON format for static analysis results, and code-scanning dashboards read it directly.
BloodFang's SARIF includes the rule, severity, CWE tags, the exact location and, for taint findings, the code flow from
source to sink.</p>
<h2>Built for CI</h2>
<ul>
<li><b>Clean machine output:</b> <code>--format</code> and piped output skip the interface. {badge("ok")}</li>
<li><b>Exit codes:</b> <code>--fail-on critical</code> fails the build at a severity you choose. {badge("ok")}</li>
<li><b>Severity filter:</b> <code>--min-severity high</code> keeps reports short. {badge("ok")}</li>
<li><b>Stable fingerprints and suppression files.</b> {badge("plan")}</li>
<li><b>Ready-made GitHub and GitLab integrations.</b> {badge("plan")}</li>
</ul>
</div>
<div>{code_block("terminal", '''<span class="c"># build once (Blood 0.0.28)</span>
blood build -o bloodfang

<span class="c"># SARIF for a code-scanning dashboard</span>
./bloodfang scan . --format sarif -o bloodfang.sarif

<span class="c"># JSON, high and above, fail the build on critical</span>
./bloodfang scan . --format json --min-severity high --fail-on critical

<span class="c"># red full-screen interface</span>
./bloodfang scan path/to/repo''')}</div>
</div></section>
<section><div class="wrap prose">
<h2>Use it in any CI system</h2>
<p>Until ready-made integrations arrive, any CI system that can run a binary and upload a file works: build BloodFang,
run it with <code>--format sarif</code>, and upload the file to your code-scanning dashboard. Pin the Blood compiler
version, since Blood has no compatibility promise before 1.0.</p>
</div></section>
"""
page("sarif-ci/", "SARIF output and CI integration for BloodFang SAST",
     "BloodFang writes SARIF 2.1.0 with code flows, JSON and text, with --fail-on and --min-severity for CI gates. "
     "GitHub and GitLab integrations are planned.",
     "SARIF and CI", SARIF, crumb="SARIF & CI", kicker="Output",
     lead="Machine-readable results for dashboards, pipelines and pull requests.", priority="0.6")

# ---- evaluation runner
BENCH = f"""
<section><div class="wrap split">
<div class="prose">
<h2>The evaluation runner {badge("ok")}</h2>
<p><code>bloodfang_eval.py</code> scans one git repository with every installed SAST scanner, BloodFang included,
matches their findings and prints comparison tables in a red terminal view. It uses only the Python standard library
(3.9+). It produced the <a href="__P__benchmark/">Semgrep comparison on {BENCH_APPS} apps</a>.</p>
<ol>
<li><b>Get the code:</b> a git URL (shallow clone, optional <code>--ref</code>) or a local path. The commit is recorded.</li>
<li><b>Run what is installed:</b> each scanner runs only if present, and only on languages in the repo.</li>
<li><b>Normalize:</b> every result becomes tool, rule, file, line, CWE list and vulnerability class.</li>
<li><b>Match:</b> findings are the same issue when they share a file, sit within 3 lines (adjustable) and share a
vulnerability class.</li>
<li><b>Score and save:</b> Markdown tables, <code>summary.md</code>, <code>findings.csv</code>, <code>results.json</code>
and each tool's raw output.</li>
</ol>
</div>
<div>{code_block("terminal", '''git clone -b bloodfang-start https://github.com/d0gra/BloodFang
cd BloodFang

<span class="c"># compare installed scanners on any public repo</span>
python3 eval/bloodfang_eval.py https://github.com/OWASP/NodeGoat

<span class="c"># score against known bugs: precision, recall, F1</span>
python3 eval/bloodfang_eval.py eval/examples/flask-demo \\
  --truth eval/examples/flask-demo/truth.csv

<span class="c"># options</span>
--tools a,b  --tolerance N  --any-class  --ref REF
--timeout S  --out DIR      --plain''')}</div>
</div></section>
<section><div class="wrap prose">
<h2>Metrics</h2>
<div class="table-wrap"><table class="stack">
<thead><tr><th scope="col">Metric</th><th scope="col">Meaning</th><th scope="col">Needs a truth file</th></tr></thead>
<tbody>
<tr><td>Bugs found and missed</td><td>Known bugs a tool reported, and ones it did not</td><td>Yes</td></tr>
<tr><td>Precision</td><td>Share of a tool's findings that are real bugs</td><td>Yes</td></tr>
<tr><td>Recall</td><td>Share of known bugs the tool found</td><td>Yes</td></tr>
<tr><td>F1</td><td>One number that balances precision and recall</td><td>Yes</td></tr>
<tr><td>Distinct and only-this-tool issues</td><td>Issues after merging duplicates, and issues no other tool reported</td><td>No</td></tr>
<tr><td>Overlap</td><td>How many issues each pair of tools both report</td><td>No</td></tr>
<tr><td>Time</td><td>Wall-clock seconds per tool</td><td>No</td></tr>
</tbody></table></div>
<h2>Scanners the runner can drive</h2>
<p>Adapters exist for BloodFang and for these third-party tools, each used only if you have installed it: Semgrep,
Opengrep, CodeQL, Bandit, njsscan, gosec, Bearer and Trivy. Any scanner that writes SARIF 2.1.0 can be added in a few
lines. Product names belong to their owners; listing them here means only that the runner can call them, not any
affiliation or endorsement.</p>
</div></section>
"""
page("benchmarks/", "Compare SAST scanners on any git repo: BloodFang evaluation runner",
     "BloodFang's open evaluation runner scans a git repository with every installed SAST scanner and reports "
     "precision, recall, F1, overlap and timing.",
     "Evaluation runner", BENCH, crumb="Evaluation runner", kicker="Measure it yourself",
     lead="An open runner to compare static analysis tools on any repository.")

# ---- benchmark report (the approved page from the benchmark work, restyled for the site)


def load_report():
    import re
    raw = (ROOT / "_src" / "data" / "benchmark-report.html").read_text(encoding="utf-8")
    body = re.search(r"<main>(.*)</main>", raw, re.S).group(1)
    head = re.search(r"<header>(.*?)</header>", raw, re.S).group(1)
    text = lambda pat: re.sub(r"<[^>]+>", "", re.search(pat, head, re.S).group(1)).strip()
    h1, intro, meta = text(r"<h1>(.*?)</h1>"), text(r'<p class=intro>(.*?)</p>'), text(r"<div class=meta>(.*?)</div>")
    body = body.replace("<section>", '<div class="rsec">').replace("</section>", "</div>")
    # tables with a header row stack into labelled cards on phones
    body = re.sub(r"<div class=wrap><table>(\s*<thead>)", r'<div class="wrap"><table class="stack">\1', body)
    body = body.replace("<div class=wrap>", '<div class="wrap">')
    return h1, intro, meta, body


R_H1, R_INTRO, R_META, R_BODY = load_report()


def _ubar(label, cls, v, top=100):
    return (f'<span>{label}</span><div class="track"><div class="fill {cls}" style="width:{v / top * 100:.1f}%"></div></div>'
            f'<span class="v">{v}</span>')


def _urow(name, d, real, safe):
    return (f'<tr><td><b>{name}</b></td><td class="n">{d["found"]} of {real} ({round(d["found"] / real * 100)}%)</td>'
            f'<td class="n">{d["flagged"]} of {safe} ({round(d["flagged"] / safe * 100)}%)</td><td class="n">{d["score"]}</td></tr>')


UNSEEN_SEC = f"""
<div class="rsec" id="unseen"><h2>On code it was not tuned on</h2>
<p>The 22 apps above are also the apps most BloodFang fixes came from, so we ran a second test on
<a href="{UNSEEN['repo_url']}">OWASP Benchmark for Python</a> (commit {UNSEEN['commit']}), which was never used while
writing BloodFang's rules. It has {UNSEEN['cases']:,} small test cases with an answer key: {UNSEEN['real']} real
vulnerabilities and {UNSEEN['safe']} safe look-alikes in {UNSEEN['categories']} categories. The OWASP score is the share of
real cases found minus the share of safe cases flagged, averaged over the categories: 0 is no better than guessing and
100 is perfect. Bandit, a Python-only scanner, ran as well.</p>
<div class="tiles">
<div class="tile"><h3>First run, untuned</h3><p class="q">All {UNSEEN['cases']:,} cases, BloodFang {_U1['build']}. Higher is better.</p>
<div class="duo" title="OWASP score">{_ubar("BloodFang", "bfc", _U1['bloodfang']['score'])}{_ubar("Semgrep", "sgc", _U1['semgrep']['score'])}{_ubar("Bandit", "bdc", _U1['bandit']['score'])}</div>
<p class="win">A narrow lead. BloodFang took {_U1['bloodfang']['seconds']} s, Semgrep {_U1['semgrep']['seconds']} s and Bandit {_U1['bandit']['seconds']} s.</p></div>
<div class="tile"><h3>Held-back half, after tuning</h3><p class="q">{_UH['real']} real and {_UH['safe']} safe cases never looked at. Higher is better.</p>
<div class="duo" title="OWASP score">{_ubar("BloodFang", "bfc", _UH['bloodfang']['score'])}{_ubar("Semgrep", "sgc", _UH['semgrep']['score'])}{_ubar("Bandit", "bdc", _UH['bandit']['score'])}</div>
<p class="win">BloodFang {_UH['build']} went from {_UH['bloodfang_before']['score']} to {_UH['bloodfang']['score']}; the half it was tuned on scored {_UH['tuned_half_score']}.</p></div>
</div>
<div class="wrap"><table class="stack">
<thead><tr><th scope="col">Held-back half</th><th scope="col" class="n">Real cases found</th><th scope="col" class="n">Safe cases flagged</th><th scope="col" class="n">OWASP score</th></tr></thead>
<tbody>
{_urow("BloodFang " + _UH['build'], _UH['bloodfang'], _UH['real'], _UH['safe'])}
{_urow("BloodFang before tuning", _UH['bloodfang_before'], _UH['real'], _UH['safe'])}
{_urow("Semgrep", _UH['semgrep'], _UH['real'], _UH['safe'])}
{_urow("Bandit", _UH['bandit'], _UH['real'], _UH['safe'])}
</tbody></table></div>
<p>How the tuning was kept honest: changes were made while looking only at the odd-numbered test cases, and the
even-numbered half was scored once at the end. Those held-back cases come from the same generator and templates, so
this is a fair test within OWASP Benchmark, not proof on different real-world code. BloodFang still flags every safe
code-injection case and some XPath, XSS and XXE cases. Only BloodFang was rerun after tuning; Semgrep and Bandit are
unchanged.</p>
</div>
"""
REPORT = f"""
<section class="report-sec"><div class="wrap report">
<p class="caption" style="text-align:left;margin-top:0">{esc(R_META)}</p>
{R_BODY}
{UNSEEN_SEC}
<div class="rsec"><p class="s">Semgrep and Bandit are trademarks of their owners. This is our own measurement; it is not endorsed by or
affiliated with either.</p></div>
</div></section>
"""
page("benchmark/", f"BloodFang vs Semgrep: benchmark on {BENCH_APPS} vulnerable apps",
     f"BloodFang and Semgrep on {BENCH_APPS} deliberately vulnerable apps, every finding checked against documented bugs: "
     f"{BF_FOUND} vs {SG_FOUND} of {KB_DET} known bugs found, {pct(BF_NOW['prec'])} vs {pct(SG['prec'])} real findings, "
     "false alarms and scan time.",
     R_H1, REPORT, crumb="Benchmark", kicker=f"BloodFang vs Semgrep · {BENCH_APPS} vulnerable apps",
     lead=R_INTRO, priority="0.9", ld=["dataset"])

# ---- why blood
BLOOD = f"""
<section><div class="wrap prose">
<h2>What Blood brings to a scanner</h2>
<div class="table-wrap"><table class="stack">
<thead><tr><th scope="col">Scanner need</th><th scope="col">What Blood offers</th></tr></thead>
<tbody>
<tr><td>Rule files</td><td>A YAML 1.2.2 package written in pure Blood</td></tr>
<tr><td>Regex in rules</td><td>A pure-Blood regex package that scans without allocating</td></tr>
<tr><td>Walking a repository</td><td>A fast file-walking package</td></tr>
<tr><td>Parallel scanning</td><td>Structured concurrency (tasks, channels, shared state) checked by the compiler</td></tr>
<tr><td>Parsing source code</td><td>A tree-sitter runtime package, for the planned move to syntax trees</td></tr>
<tr><td>Distribution</td><td>A native binary and a WebAssembly module from one build</td></tr>
<tr><td>AI-agent integration</td><td>MCP and JSON-RPC packages, for the planned MCP server</td></tr>
<tr><td>Platforms</td><td>macOS on Apple Silicon, Linux x86-64 and arm64; Windows experimental</td></tr>
</tbody></table></div>
<h2>The trade-off, stated plainly</h2>
<p>Blood is pre-alpha, has no compatibility promise before 1.0, and its memory-safety checker is not yet complete.
BloodFang pins Blood 0.0.28 so builds stay repeatable, and the plan adds sandboxed parsing and fuzzing because a scanner
reads code written by strangers.</p>
<p>Learn more about the language at <a href="https://github.com/anomalyco/blood">github.com/anomalyco/blood</a>.</p>
</div></section>
"""
page("blood/", "Why BloodFang is written in Blood, the new systems language",
     "Why BloodFang is built in Blood: native and WebAssembly builds, compiler-checked concurrency, YAML, regex and "
     "parsing packages, and how pre-alpha risks are handled.",
     "Why Blood", BLOOD, crumb="Why Blood", kicker="The language",
     lead="A young language with the right parts for a fast, portable scanner, and a plan for its rough edges.",
     priority="0.6")

# ---- roadmap
ROAD = f"""
<section><div class="wrap">
<ol class="road">
<li class="now"><h3>Foundations {badge("ok")}</h3><p>Plan, terminal interface design, rule format and the evaluation
runner.</p></li>
<li class="now"><h3>Version 0.1 {badge("ok")}</h3><p>The Blood engine: a lexer for 18 languages, token-level structural
matching, taint inside and across functions, 807 rules with tests, 151 secret rules, text, JSON and SARIF output, CI exit codes
and the red interface. Benchmarked against Semgrep on {BENCH_APPS} vulnerable apps.</p></li>
<li class="now"><h3>Fewer false alarms {badge("ok")}</h3><p>Every benchmark finding mapped to each app's documented bugs,
then fixed: copied libraries and test code skipped by default, comments ignored, taint through callbacks and simple
calls across files, and dozens of rules tightened or added.</p></li>
<li><h3>Still noisy {badge("wip")}</h3><p>The apps where BloodFang still raises the most false alarms ({NOISY_APPS}), plus the
{KB_NONE} documented bugs neither tool finds yet.</p></li>
<li><h3>Deeper analysis {badge("plan")}</h3><p>Syntax trees instead of tokens, deeper taint across call chains,
framework models for Django, Express and FastAPI, and TypeScript-specific syntax.</p></li>
<li><h3>Exploit-aware {badge("plan")}</h3><p>Ranking findings with CVE, known-exploited and exploit data from cvefeed,
and dependency checks with reachability.</p></li>
<li><h3>Everywhere you work {badge("plan")}</h3><p>MCP server for coding agents, GitHub and GitLab integrations, signed
releases and rule packs, a WebAssembly playground and an IDE extension.</p></li>
</ol>
<p class="caption" style="text-align:left">No dates are promised.</p>
</div></section>
"""
page("roadmap/", "BloodFang roadmap: from 0.1 to exploit-aware SAST",
     "BloodFang's public roadmap: version 0.1 with 807 rules, fewer false alarms, syntax trees and cross-file taint, "
     "exploit-aware ranking, MCP server and CI integrations.",
     "Roadmap", ROAD, crumb="Roadmap", kicker="Roadmap",
     lead="Where BloodFang stands, and what comes next.", priority="0.7")

# ---- faq
page("faq/", "BloodFang FAQ: open-source SAST scanner questions answered",
     "Answers about BloodFang: what it is, how to run it, supported languages, the Semgrep benchmark, exploit-aware "
     "ranking, SARIF, licensing, privacy and how to contribute.",
     "Frequently asked questions", f'<section><div class="wrap">{faq_html(FAQ)}</div></section>',
     crumb="FAQ", kicker="FAQ", lead="Straight answers about BloodFang and where it stands.", ld=["faq"])


# ---------------------------------------------------------------- rendering

def rel_prefix(path):
    depth = path.count("/")
    return "../" * depth


def jsonld(p):
    blocks = []
    url = SITE + "/" + p["path"]
    if "home" in p["ld"]:
        blocks.append({
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": NAME,
            "url": SITE + "/",
            "description": p["description"],
            "inLanguage": "en",
        })
        blocks.append({
            "@context": "https://schema.org",
            "@type": "SoftwareSourceCode",
            "name": NAME,
            "description": "Open-source static application security testing (SAST) scanner written in the Blood "
                           "programming language, with 807 rules across 18 languages, taint tracking, secret scanning, "
                           "SARIF output and a red terminal interface. Early release 0.1.",
            "version": "0.1",
            "url": SITE + "/",
            "codeRepository": REPO,
            "programmingLanguage": "Blood",
            "license": "https://www.gnu.org/licenses/gpl-3.0.html",
            "keywords": "SAST, static analysis, application security, taint analysis, secret scanning, SARIF, "
                        "Python, JavaScript, TypeScript, CWE, CVE",
            "image": OG_IMAGE,
            "author": {"@type": "Person", "name": "d0gra", "url": "https://github.com/d0gra"},
            "dateModified": UPDATED,
        })
        blocks.append(faq_ld(FAQ[:6]))
    if "dataset" in p["ld"]:
        blocks.append({
            "@context": "https://schema.org",
            "@type": "Dataset",
            "name": p["h1"],
            "description": p["description"],
            "url": url,
            "creator": {"@type": "Person", "name": "d0gra", "url": "https://github.com/d0gra"},
            "datePublished": "2027-01-01",
            "license": "https://www.gnu.org/licenses/gpl-3.0.html",
            "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json",
                              "contentUrl": url + "benchmark.json"},
                             {"@type": "DataDownload", "encodingFormat": "text/csv",
                              "contentUrl": url + "known-bugs.csv"},
                             {"@type": "DataDownload", "encodingFormat": "text/csv",
                              "contentUrl": url + "all-findings.csv"}],
        })
    if "faq" in p["ld"]:
        blocks.append(faq_ld(FAQ))
    if p["path"]:
        blocks.append({
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": NAME, "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": p["crumb"], "item": url},
            ],
        })
        blocks.append({
            "@context": "https://schema.org",
            "@type": "WebPage",
            "name": p["title"],
            "description": p["description"],
            "url": url,
            "inLanguage": "en",
            "dateModified": UPDATED,
            "isPartOf": {"@type": "WebSite", "name": NAME, "url": SITE + "/"},
        })
    return "\n".join(f'<script type="application/ld+json">{json.dumps(b, ensure_ascii=False)}</script>'
                     for b in blocks)


def header(p, P):
    items = []
    for href, label in NAV:
        cur = ' aria-current="page"' if p["path"] == href else ""
        items.append(f'<li><a href="{P}{href}"{cur}>{label}</a></li>')
    return f"""<a class="skip" href="#main">Skip to content</a>
<div class="banner" role="note">BloodFang 0.1 is an early release on pre-alpha Blood. <a href="{P}benchmark/">See how it compares with Semgrep</a></div>
<header class="site-header"><div class="wrap nav">
<a class="brand" href="{P or './'}" aria-label="BloodFang home">{LOGO}<span>Blood<b>Fang</b></span></a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav-links">Menu</button>
<nav aria-label="Main"><ul class="nav-links" id="nav-links">{''.join(items)}</ul></nav>
<a class="btn btn-red btn-sm nav-cta" href="{REPO}" aria-label="BloodFang on GitHub">{GH_ICON}<span class="lbl">GitHub</span></a>
</div></header>"""


def footer(P):
    logo = LOGO.replace('id="lg"', 'id="lg2"').replace("url(#lg)", "url(#lg2)")
    return f"""<footer class="site-footer"><div class="wrap">
<div class="foot-grid">
<div><a class="brand" href="{P or './'}">{logo}<span>Blood<b>Fang</b></span></a>
<p style="margin-top:14px;max-width:30em">An open-source SAST scanner written in Blood: 807 rules, 18 languages, taint
tracking, secrets and SARIF.</p></div>
<div><h2>Product</h2><ul>
<li><a href="{P}features/">Features</a></li><li><a href="{P}how-it-works/">How it works</a></li>
<li><a href="{P}exploit-aware/">Exploit-aware</a></li><li><a href="{P}terminal/">Terminal UI</a></li>
<li><a href="{P}sarif-ci/">SARIF and CI</a></li></ul></div>
<div><h2>Scan</h2><ul>
<li><a href="{P}python/">Python</a></li><li><a href="{P}javascript-typescript/">JavaScript and TypeScript</a></li>
<li><a href="{P}secret-scanning/">Secret scanning</a></li><li><a href="{P}rules/">Rule language</a></li>
<li><a href="{P}benchmark/">Benchmark</a></li><li><a href="{P}benchmarks/">Evaluation runner</a></li></ul></div>
<div><h2>Project</h2><ul>
<li><a href="{REPO}">GitHub</a></li><li><a href="{P}roadmap/">Roadmap</a></li>
<li><a href="{P}blood/">Why Blood</a></li><li><a href="{P}faq/">FAQ</a></li>
<li><a href="{REPO}/blob/main/LICENSE">License (GPL-3.0)</a></li></ul></div>
</div>
<div class="fine"><span>© 2026 BloodFang contributors. Released under GPL-3.0.</span>
<span>Third-party names are trademarks of their owners.</span></div>
</div></footer>"""


def render(p):
    P = rel_prefix(p["path"])
    url = SITE + "/" + p["path"]
    body = (p["hero_html"] or "") + p["body"]
    if p["h1"]:
        hero = f"""<div class="page-hero"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="{P}">BloodFang</a></li><li aria-current="page">{esc(p['crumb'])}</li></ol></nav>
<span class="kicker">{esc(p['kicker'])}</span>
<h1>{esc(p['h1'])}</h1>
<p class="lead">{esc(p['lead'])}</p>
</div></div>"""
        body = hero + body
    cta = f"""<div class="cta"><div class="wrap">
<h2>Try BloodFang on your own code</h2>
<p>Build it from source, scan a project, and tell us what it got wrong. Star the repository to follow each release.</p>
<div class="actions"><a class="btn btn-red" href="{REPO}">{GH_ICON} Star on GitHub</a>
<a class="btn btn-ghost" href="{P}roadmap/">Read the roadmap</a></div>
</div></div>"""
    body = body.replace("__P__", P)
    kw = p["keywords"] or "BloodFang, SAST, static analysis, application security, " + (p["crumb"] or "")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(p['title'])}</title>
<meta name="description" content="{esc(p['description'])}">
<meta name="keywords" content="{esc(kw)}">
<meta name="author" content="BloodFang contributors">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#0a0607">
<meta property="og:type" content="{'website' if not p['path'] else 'article'}">
<meta property="og:site_name" content="BloodFang">
<meta property="og:title" content="{esc(p['title'])}">
<meta property="og:description" content="{esc(p['description'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{OG_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="BloodFang, the exploit-aware SAST scanner written in Blood">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(p['title'])}">
<meta name="twitter:description" content="{esc(p['description'])}">
<meta name="twitter:image" content="{OG_IMAGE}">
<meta name="twitter:image:alt" content="BloodFang, the exploit-aware SAST scanner written in Blood">
<link rel="icon" href="{P}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{P}favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="{P}assets/img/apple-touch-icon.png">
<link rel="manifest" href="{P}site.webmanifest">
<link rel="stylesheet" href="{P}assets/css/site.css">
<script src="{P}assets/js/site.js" defer></script>
{jsonld(p)}
</head>
<body>
{header(p, P)}
<main id="main">
{body}
{cta}
</main>
{footer(P)}
</body>
</html>
"""


def label_cells(text):
    """Give every table cell a data-l attribute with its column heading, for the stacked phone layout."""
    import re

    def one(m):
        t = m.group(0)
        heads = [re.sub("<[^>]+>", "", h) for h in re.findall(r"<th[^>]*>(.*?)</th>", t, re.S)]

        def row(r):
            i = iter(heads)
            return re.sub(r"<td(\s[^>]*)?>", lambda m: f'<td data-l="{esc(next(i, ""))}"{m.group(1) or ""}>', r.group(0))
        return re.sub(r"<tr>.*?</tr>", row, t, flags=re.S)
    return re.sub(r"<table.*?</table>", one, text, flags=re.S)


def write(rel, text):
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")


def main():
    for p in PAGES:
        write(p["path"] + "index.html", label_cells(render(p)))
    # 404 uses absolute paths because it is served at any depth
    nf = dict(path="404/", title="Page not found | BloodFang", description="This page does not exist on the BloodFang site.",
              h1="Page not found", crumb="Not found", kicker="404",
              lead="That page bled out. Try the home page or the links below.",
              body=f'<section><div class="wrap prose"><p><a class="btn btn-red" href="/BloodFang/">Go to the BloodFang home page</a></p></div></section>',
              ld=[], hero_html=None, keywords=None, priority="0")
    html404 = render(nf).replace('href="../', 'href="/BloodFang/').replace('src="../', 'src="/BloodFang/')
    html404 = html404.replace('<meta name="robots" content="index,follow,max-image-preview:large">',
                              '<meta name="robots" content="noindex">')
    html404 = html404.replace(f'<link rel="canonical" href="{SITE}/404/">\n', "")
    import re
    html404 = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", html404, flags=re.S)
    write("404.html", html404)

    urls = "\n".join(
        f"  <url><loc>{SITE}/{p['path']}</loc><lastmod>{UPDATED}</lastmod><priority>{p['priority']}</priority></url>"
        for p in PAGES)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n'
                         f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /BloodFang/_src/\n\nSitemap: {SITE}/sitemap.xml\n")
    write("site.webmanifest", json.dumps({
        "name": "BloodFang", "short_name": "BloodFang",
        "description": "Open-source, exploit-aware SAST scanner written in Blood.",
        "start_url": "/BloodFang/", "scope": "/BloodFang/", "display": "standalone",
        "background_color": "#0a0607", "theme_color": "#0a0607",
        "icons": [{"src": "assets/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "favicon.svg", "sizes": "any", "type": "image/svg+xml"}]}, indent=2) + "\n")
    write(".nojekyll", "")
    write("benchmark/benchmark.json", json.dumps(BENCH_JSON, indent=1, ensure_ascii=False) + "\n")
    for name in ("known-bugs.csv", "all-findings.csv"):
        write("benchmark/" + name, (ROOT / "_src" / "data" / name).read_text(encoding="utf-8"))
    print(f"built {len(PAGES)} pages + 404, sitemap, robots, manifest")


if __name__ == "__main__":
    main()
