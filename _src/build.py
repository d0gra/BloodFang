#!/usr/bin/env python3
"""Builds the BloodFang GitHub Pages site from the page content below.

Run from anywhere:  python3 _src/build.py
Output goes to the branch root (index.html, <page>/index.html, sitemap.xml, ...).
Only the Python standard library is used.
"""
import html
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://d0gra.github.io/BloodFang"
REPO = "https://github.com/d0gra/BloodFang"
START = REPO + "/tree/bloodfang-start"
BLOB = REPO + "/blob/bloodfang-start"
UPDATED = "2026-12-31"
NAME = "BloodFang"
OG_IMAGE = SITE + "/assets/img/og.png"

NAV = [
    ("features/", "Features"),
    ("how-it-works/", "How it works"),
    ("rules/", "Rules"),
    ("exploit-aware/", "Exploit-aware"),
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
<p class="caption">Design preview of the terminal interface, from <a href="__P__terminal/">the TUI design</a>. Not a screenshot of a released build.</p>"""

RULE_YAML = """<span class="k">id</span>: <span class="s">py.injection.os-command</span>
<span class="k">title</span>: <span class="s">User input reaches a shell command</span>
<span class="k">severity</span>: <span class="n">critical</span>
<span class="k">confidence</span>: <span class="n">high</span>
<span class="k">languages</span>: [<span class="s">python</span>]
<span class="k">cwe</span>: [<span class="n">78</span>]
<span class="k">owasp</span>: [<span class="s">A03</span>]
<span class="k">taint</span>:
  <span class="k">sources</span>:
    - <span class="k">model</span>: <span class="s">python.web.request-input</span>
  <span class="k">sinks</span>:
    - <span class="k">pattern</span>: <span class="s">subprocess.$FN(..., shell=True, ...)</span>
    - <span class="k">pattern</span>: <span class="s">os.system($CMD)</span>
    - <span class="k">pattern</span>: <span class="s">os.popen($CMD, ...)</span>
  <span class="k">sanitizers</span>:
    - <span class="k">pattern</span>: <span class="s">shlex.quote($X)</span>
<span class="k">message</span>: <span class="s">Input from $SOURCE reaches a shell at $SINK.</span>
<span class="k">fix</span>: <span class="s">Pass the command as a list of arguments and drop shell=True.</span>
<span class="k">tests</span>:
  <span class="k">bad</span>: <span class="s">tests/os-command/bad.py</span>
  <span class="k">good</span>: <span class="s">tests/os-command/good.py</span>"""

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
<li><b>Parse</b><span>Tree-sitter grammars, run inside a WebAssembly sandbox so hostile input stays contained.</span></li>
<li><b>Normalize</b><span>One shared node set for calls, assignments, literals and imports, with exact source positions.</span></li>
<li><b>Match</b><span>Structural patterns with <code>$X</code> placeholders and <code>...</code>, compiled once and run in parallel.</span></li>
<li><b>Trace taint</b><span>A control-flow IR that follows untrusted input from sources to sinks, past sanitizers.</span></li>
<li><b>Enrich</b><span>Deduplicate, fingerprint, tag CWE and OWASP, and attach exploit intelligence.</span></li>
<li><b>Report</b><span>Red TUI, SARIF 2.1.0, JSON, CI annotations and an MCP server for coding agents.</span></li>
</ol>"""

STATUS_NOTE = ('<div class="note"><b>Honest status:</b> BloodFang is in early development. The plan, the rule format, the '
               'first rules with tests and the evaluation runner are published. The Blood engine is being written now, so '
               'there is no release to download yet. Anything marked Planned is a goal, not a feature you can use today.</div>')

# ---------------------------------------------------------------- FAQ (used on home and /faq/)

FAQ = [
    ("What is BloodFang?",
     "BloodFang is an open-source static application security testing (SAST) scanner written in the Blood programming "
     "language. It reads source code without running it and reports security bugs such as command injection, SQL "
     "injection, unsafe deserialization and hard-coded secrets. It has its own rule language, a taint engine and a red "
     "terminal interface, and it is designed to rank findings by how often attackers exploit that kind of bug."),
    ("Can I download and run BloodFang today?",
     "Not yet. BloodFang is in early development and the Blood engine is being written now. What you can use today is the "
     "rule format, the first rules with their test files, and the evaluation runner, a Python script that compares SAST "
     "scanners on any git repository. Watch the GitHub repository to hear when the first build lands."),
    ("Which languages will BloodFang scan?",
     "The first version targets Python, JavaScript and TypeScript, plus secret scanning in any text file. Java and Go are "
     "planned next, with more languages and an infrastructure-as-code pack after that."),
    ("What does exploit-aware mean?",
     "Every finding carries a CWE, the standard ID for a kind of weakness. BloodFang is designed to link that CWE to real "
     "CVE data, including whether bugs of that kind are on the known-exploited list and whether public exploit code "
     "exists, and to sort findings so the ones attackers actually use come first. This enrichment is planned, using CVE "
     "data from cvefeed."),
    ("Is BloodFang free and open source?",
     "Yes. The code is released under the GNU General Public License v3.0 (GPL-3.0). You can read, run, change and share "
     "it under the terms of that license."),
    ("Does BloodFang output SARIF?",
     "Yes, that is the plan. SARIF 2.1.0 is the planned main machine-readable output, so findings can be uploaded to "
     "code-scanning dashboards. JSON and plain text output are planned too, and the evaluation runner already reads SARIF "
     "from any scanner."),
    ("Why is it written in Blood?",
     "Blood compiles to a single native binary and to WebAssembly from one build, has structured concurrency checked by "
     "the compiler, and ships packages for tree-sitter parsing, YAML, regex and file walking. That fits a fast, portable "
     "scanner. Blood is pre-alpha, so the plan treats parsing hostile code with extra care: sandboxing and fuzzing from "
     "day one."),
    ("How is BloodFang different from a linter?",
     "A linter mostly checks one line or one expression at a time. BloodFang's taint engine follows data from where it "
     "enters a program, such as a web request, to where it becomes dangerous, such as a shell call or SQL query, and "
     "stays quiet when the data passes through a sanitizer on the way."),
    ("How will BloodFang keep false positives down?",
     "Each rule has a severity and a separate confidence rating, rules can say where a pattern must and must not appear, "
     "sanitizers break taint paths, and every rule ships with vulnerable and safe test files that run in CI. Rules are "
     "also measured on benchmark repositories with the evaluation runner before they ship."),
    ("Does BloodFang upload my code anywhere?",
     "No. BloodFang is designed to run locally or in your own CI and to read only the files you point it at. The planned "
     "exploit enrichment looks up CWE and package data, not your source code."),
    ("Can AI coding agents use BloodFang?",
     "That is planned. An MCP server mode will let coding agents scan the code they write before it lands, using the same "
     "rules and engine as the command line."),
    ("How can I help?",
     "Star or watch the repository, try the evaluation runner on your own projects, and open issues or pull requests with "
     "rule ideas, false-positive reports and test cases. Each rule needs a vulnerable and a safe example file, which makes "
     "good first contributions."),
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
<p class="lead">Static application security testing for Python, JavaScript and TypeScript, with its own rule language,
a taint engine, built-in secret scanning and a red terminal interface. One small binary, designed to tell you which
findings attackers actually exploit.</p>
<div class="actions">
<a class="btn btn-red" href="{REPO}">{GH_ICON} Star on GitHub</a>
<a class="btn btn-ghost" href="__P__how-it-works/">See how it works</a>
</div>
<ul class="meta-row"><li>GPL-3.0</li><li>Python · JS · TS first</li><li>SARIF output planned</li><li>Engine in progress</li></ul>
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
{card("target", "Ranked by real-world risk", "Each finding carries a CWE. BloodFang is designed to link it to CVE, known-exploited and public-exploit data, and put the bugs attackers use at the top.", "__P__exploit-aware/", "plan")}
{card("flow", "Taint you can follow", "Findings show the path from where untrusted input enters to the dangerous call, step by step, so you can see why it fired and where to fix it.", "__P__how-it-works/", "plan")}
{card("file", "Rules you can read", "Rules are short YAML files in BloodFang's own format, with a vulnerable and a safe test file beside every rule. The format and the first rules are published.", "__P__rules/", "ok")}
</div>
</div>
</section>

<section class="tight">
<div class="wrap">
<div class="stats" role="list">
<div role="listitem"><b>6</b><span>engine stages, parse to report</span></div>
<div role="listitem"><b>3</b><span>languages in the first version</span></div>
<div role="listitem"><b>2.1.0</b><span>SARIF version planned for output</span></div>
<div role="listitem"><b>GPL-3.0</b><span>open-source license</span></div>
</div>
</div>
</section>

<section>
<div class="wrap">
<div class="sec-head"><span class="kicker">Features</span>
<h2>Everything a code scanner needs, in one binary</h2>
<p>BloodFang combines a structural pattern matcher, a taint engine, secret detection and exploit intelligence. Each card
shows where that feature stands today.</p></div>
<div class="grid g4">
{card("flow", "Taint analysis", "Follows untrusted input from sources to sinks, and respects sanitizers.", "__P__how-it-works/", "plan")}
{card("file", "Own rule language", "YAML rules with placeholders, filters and tests beside each rule.", "__P__rules/", "ok")}
{card("key", "Secret scanning", "Keyword-prefiltered regex rules with allow lists for API keys and tokens.", "__P__secret-scanning/", "plan")}
{card("target", "Exploit-aware ranking", "CWE to CVE, KEV and exploit data, so real risk sorts first.", "__P__exploit-aware/", "plan")}
{card("term", "Red terminal UI", "Tabs, severity bars, a findings list and the taint path, all in the terminal.", "__P__terminal/", "plan")}
{card("box", "SARIF and CI", "SARIF 2.1.0, JSON and CI annotations for code-scanning dashboards.", "__P__sarif-ci/", "plan")}
{card("bot", "MCP server for agents", "Let AI coding agents scan their own output before it lands.", "__P__features/#agents", "plan")}
{card("chart", "Evaluation runner", "Compare SAST scanners on any git repo, with precision and recall.", "__P__benchmarks/", "ok")}
</div>
</div>
</section>

<section>
<div class="wrap">
<div class="sec-head"><span class="kicker">How it works</span>
<h2>Six stages, in a straight line</h2>
<p>Every rule reaches the engine in BloodFang's own format, and every finding leaves it with a fingerprint, a CWE and a
reason.</p></div>
{PIPELINE}
<p style="margin-top:24px"><a href="__P__how-it-works/">Read the full architecture →</a></p>
</div>
</section>

<section>
<div class="wrap split">
<div>
<span class="kicker">Rule language</span>
<h2>A rule is a page you can read in a minute</h2>
<p class="lead">This is a real BloodFang rule from the repository. It says what is dangerous, where untrusted input comes
from, what makes it safe, and how to fix it.</p>
<ul class="checks">
<li><b>Two kinds of rule:</b> single structural patterns, or taint rules with sources, sinks and sanitizers.</li>
<li><b>Shared framework models:</b> add Flask or Express knowledge once and every rule benefits.</li>
<li><b>Tests beside every rule:</b> a rule must flag its bad file and stay silent on its good file.</li>
<li><b>Severity and confidence:</b> two separate ratings, so you can filter out noisy rules.</li>
</ul>
<p style="margin-top:22px"><a class="btn btn-ghost btn-sm" href="__P__rules/">Explore the rule format</a></p>
</div>
<div>{code_block("rules/python/injection/os-command.yaml", RULE_YAML, "yaml")}</div>
</div>
</section>

<section>
<div class="wrap split">
<div>{code_block("Planned: findings ranked by exploit data", '''<span class="c"># planned output, not a released build</span>
<span class="k">CRIT</span> os-command-injection   views.py:13  CWE-78
     <span class="c">intel: CWE-78 has known-exploited CVEs</span>
<span class="k">HIGH</span> sql-string-format      views.py:21  CWE-89
     <span class="c">intel: public exploit code exists for CWE-89</span>
<span class="k">MED </span> flask-debug-enabled    app.py:4     CWE-489''')}</div>
<div>
<span class="kicker">Exploit-aware</span>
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
<h2>Starting where most web code lives</h2>
<p>The first version focuses on two ecosystems, done properly, instead of twenty done thinly.</p></div>
<div class="grid g3">
{card("drop", "Python", "Flask and Django request input, shell calls, SQL strings, pickle, path traversal and more.", "__P__python/", "plan")}
{card("drop", "JavaScript and TypeScript", "Express and Node request input, child processes, eval, DOM XSS sinks and more.", "__P__javascript-typescript/", "plan")}
{card("key", "Secrets in any file", "Cloud keys, tokens and private keys, in source, config and scripts.", "__P__secret-scanning/", "plan")}
</div>
</div>
</section>

<section>
<div class="wrap split">
<div>
<span class="kicker">Measured, not claimed</span>
<h2>Compare scanners on any git repository, today</h2>
<p class="lead">BloodFang ships with an evaluation runner that scans a repository with every installed SAST scanner,
matches their findings and prints precision, recall and overlap tables. It is how BloodFang's rules will be measured
before they ship, and you can use it now.</p>
<p><a class="btn btn-ghost btn-sm" href="__P__benchmarks/">See the evaluation runner</a></p>
</div>
<div>{code_block("terminal", '''<span class="c"># Python 3.9+, standard library only</span>
python3 eval/bloodfang_eval.py https://github.com/OWASP/NodeGoat

python3 eval/bloodfang_eval.py eval/examples/flask-demo \\
  --truth eval/examples/flask-demo/truth.csv''')}</div>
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

page("", "BloodFang: open-source, exploit-aware SAST scanner written in Blood",
     "Open-source SAST scanner for Python, JavaScript and TypeScript, written in Blood: taint analysis, secret "
     "scanning, YAML rules, SARIF and a red terminal UI. In development.",
     None, HOME, hero_html=HOME_HERO, priority="1.0",
     ld=["home"], keywords="SAST scanner, static application security testing, open source SAST, taint analysis, secret scanning, Python security scanner, JavaScript security scanner, TypeScript, SARIF, Blood language")

# ---- features
FEATURES = f"""
<section><div class="wrap">{STATUS_NOTE}</div></section>
<section><div class="wrap prose">
<h2 id="engine">The scanning engine {badge("wip")}</h2>
<p>BloodFang's engine is written in <a href="https://github.com/anomalyco/blood">Blood</a> and works in six stages: parse,
normalize, match, trace taint, enrich and report. Rules mostly work across languages because every language's syntax tree
is mapped onto one shared set of nodes, while the original node and exact source position are kept for accurate
reporting.</p>
<ul>
<li><b>Structural pattern matching:</b> write patterns as code. <code>$X</code> binds any expression, <code>...</code> skips
any sequence, and <code>not</code>, <code>inside</code> and regex filters narrow the match.</li>
<li><b>Compiled once, run in parallel:</b> patterns compile into match plans indexed by node kind, and files are scanned in
parallel tasks using Blood's structured concurrency.</li>
<li><b>Sandboxed parsing:</b> parsers run inside the WebAssembly build, with time and memory limits per file, because a
scanner reads code it should not trust.</li>
</ul>

<h2 id="taint">Taint analysis {badge("plan")}</h2>
<p>Taint analysis answers the question a pattern alone cannot: can attacker-controlled data actually reach this dangerous
call? BloodFang lowers each function to a control-flow graph and follows values from <b>sources</b> (request parameters,
headers, files) to <b>sinks</b> (shell calls, SQL queries, deserializers), and drops the path when the value passes a
<b>sanitizer</b>.</p>
<ul>
<li>Phase 1: taint inside a single function.</li>
<li>Phase 2: function summaries for taint across functions and files.</li>
<li>Framework knowledge (Flask, Django, Express) lives in model files, so adding a framework improves every rule at once.</li>
</ul>

<h2 id="rules">Own rule language {badge("ok")}</h2>
<p>Rules are YAML files with an ID, title, severity, confidence, CWE and OWASP tags, a pattern or taint spec, a message,
a fix and paths to test files. The format and the first rules are in the repository now. <a href="__P__rules/">Read the rule
format</a>.</p>

<h2 id="secrets">Secret scanning {badge("plan")}</h2>
<p>Secret rules pair a fast keyword check with a regex, and allow lists for known example values and file paths, so a
leaked cloud key is caught without flagging every README. Matched values are masked in the interface. <a href="__P__secret-scanning/">More on secret scanning</a>.</p>

<h2 id="exploit">Exploit-aware ranking {badge("plan")}</h2>
<p>Findings are designed to be ranked using CVE, known-exploited and public-exploit data from cvefeed, so you fix the kinds
of bugs attackers actually use first. <a href="__P__exploit-aware/">How it works</a>.</p>

<h2 id="deps">Dependency checks with reachability {badge("plan")}</h2>
<p>Read lockfiles, check package versions against CVE data, then use BloodFang's own call graph to tell whether the
vulnerable function is actually called. "Vulnerable, reachable and exploited in the wild" goes to the top of the list.</p>

<h2 id="tui">Red terminal interface {badge("plan")}</h2>
<p>Run <code>bloodfang scan</code> in a terminal and get a full-screen interface: tabs for code, secrets, dependencies and
scanner comparison, severity bars, a findings list, the taint path for the selected finding, and single-key actions.
<a href="__P__terminal/">See the design</a>.</p>

<h2 id="output">SARIF, JSON and CI {badge("plan")}</h2>
<p>SARIF 2.1.0 for code-scanning dashboards, JSON for your own tooling, readable text for logs, and CI annotations. Stable
finding fingerprints make baselines and suppressions survive refactors. <a href="__P__sarif-ci/">Output and CI</a>.</p>

<h2 id="agents">MCP server for AI coding agents {badge("plan")}</h2>
<p>An MCP server mode exposes the same engine to coding agents, so code an AI writes can be scanned before a human ever
reviews it.</p>

<h2 id="wasm">Native binary and WebAssembly {badge("plan")}</h2>
<p>Blood builds a native binary and a WebAssembly module from one codebase. That makes a single small download for Linux
and macOS possible, plus an in-browser playground and a sandboxed mode.</p>

<h2 id="eval">Evaluation runner {badge("ok")}</h2>
<p>A standard-library Python script that scans any git repository with every installed scanner and reports precision,
recall, F1, overlap and timing. <a href="__P__benchmarks/">Use it today</a>.</p>
</div></section>
"""
page("features/", "BloodFang features: taint analysis, secret scanning, SARIF",
     "Every BloodFang feature and its status: pattern matching, taint analysis, secret scanning, exploit-aware ranking, "
     "SARIF, a red TUI and an MCP server.",
     "Features", FEATURES, crumb="Features", kicker="Features",
     lead="What BloodFang does, how each part works, and where each part stands today.")

# ---- how it works
HOW = f"""
<section><div class="wrap">
<div class="sec-head"><span class="kicker">Architecture</span><h2>From source file to ranked finding</h2>
<p>The engine is six stages in a straight line. Rules and framework models feed the matcher and the taint engine; exploit
data feeds the enrichment stage.</p></div>
{PIPELINE}
</div></section>
<section><div class="wrap prose">
<h2>1. Parser layer</h2>
<p>BloodFang uses tree-sitter grammars for breadth of language support. Parsing runs inside BloodFang's WebAssembly build so
that a crash or memory bug triggered by a hostile file stays contained, and every parser is fuzzed continuously.
Hand-written Blood parsers are the long-term path for the most important languages.</p>
<h2>2. Normalized syntax tree</h2>
<p>Each language's syntax tree is mapped onto one shared node set: call, assignment, member access, literal, function,
import and return. The original node and its exact source position are kept, so findings point at the right line and
column while most rules work across languages.</p>
<h2>3. Pattern matcher</h2>
<p>Patterns are written as code with placeholders. <code>$X</code> binds any expression and must bind the same code
everywhere it appears in a rule. <code>...</code> matches any sequence of arguments or statements. <code>not</code>
removes matches, <code>inside</code> keeps matches only inside another pattern, and <code>where</code> filters what a
placeholder bound with a regex. Patterns compile once into match plans indexed by the root node kind.</p>
<h2>4. IR and taint engine</h2>
<p>Each function is lowered to a control-flow graph in a simple three-address form. The taint engine tracks values from
sources to sinks, through propagators, and stops at sanitizers. Taint starts inside one function and grows to function
summaries that carry results across functions and files.</p>
<h2>5. Findings and enrichment</h2>
<p>Duplicate findings are merged. Each finding gets a stable fingerprint for baselines and suppressions, CWE and OWASP
tags, and, as planned, exploit intelligence linked through its CWE.</p>
<h2>6. Output</h2>
<p>The red terminal interface for people, SARIF 2.1.0 and JSON for machines, CI annotations for pull requests, and an MCP
server for coding agents.</p>
<h2>Built to scan code it does not trust</h2>
<p>A security scanner runs inside CI, often next to secrets, and reads files written by anyone. BloodFang's plan treats
that seriously:</p>
<ul>
<li>Parsing runs in a WebAssembly sandbox with per-file time and memory limits.</li>
<li>Parsers are fuzzed from the first day of development.</li>
<li>Maps keyed by names from scanned code use a seeded hash, so crafted identifiers cannot slow a scan to a crawl.</li>
<li>Releases are planned to be signed and immutable, with pinned versions recommended in CI.</li>
</ul>
<p>Read the full plan in <a href="{BLOB}/docs/PLAN.md">docs/PLAN.md</a> on GitHub.</p>
</div></section>
"""
page("how-it-works/", "How BloodFang works: parser, pattern matcher and taint engine",
     "Inside BloodFang's six-stage SAST engine: sandboxed tree-sitter parsing, structural pattern matching, a "
     "control-flow taint engine and SARIF output.",
     "How BloodFang works", HOW, crumb="How it works", kicker="Architecture",
     lead="A SAST engine in six stages, written in Blood and built to read hostile code safely.")

# ---- rules
RULES = f"""
<section><div class="wrap split">
<div class="prose">
<h2>Taint rules {badge("ok")}</h2>
<p>A taint rule names where untrusted data comes from, where it becomes dangerous and what makes it safe. Sources usually
point at a shared <b>model</b> such as <code>python.web.request-input</code>, which lists every way a web framework hands
user input to your code.</p>
<p>This rule flags user input reaching a shell, through <code>subprocess</code> with <code>shell=True</code>,
<code>os.system</code> or <code>os.popen</code>, unless it passes through <code>shlex.quote</code> first.</p>
</div>
<div>{code_block("rules/python/injection/os-command.yaml", RULE_YAML, "yaml")}</div>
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
<div class="table-wrap"><table class="stack">
<thead><tr><th scope="col">Field</th><th scope="col">Required</th><th scope="col">Meaning</th></tr></thead>
<tbody>
<tr><td><code>id</code></td><td>yes</td><td><code>&lt;language&gt;.&lt;category&gt;.&lt;name&gt;</code>, unique</td></tr>
<tr><td><code>title</code></td><td>yes</td><td>One line, plain words</td></tr>
<tr><td><code>severity</code></td><td>yes</td><td><code>critical</code>, <code>high</code>, <code>medium</code>, <code>low</code>, <code>info</code></td></tr>
<tr><td><code>confidence</code></td><td>yes</td><td><code>high</code>, <code>medium</code>, <code>low</code>: how often a hit is a real bug</td></tr>
<tr><td><code>languages</code></td><td>yes</td><td>For example <code>[python]</code></td></tr>
<tr><td><code>cwe</code></td><td>yes</td><td>CWE numbers</td></tr>
<tr><td><code>match</code> or <code>taint</code></td><td>one of them</td><td>A structural pattern with filters, or sources, sinks, sanitizers and propagators</td></tr>
<tr><td><code>message</code></td><td>yes</td><td>Shown to the user; may use bound names like <code>$SINK</code></td></tr>
<tr><td><code>fix</code></td><td>yes</td><td>One line on how to fix it</td></tr>
<tr><td><code>tests</code></td><td>yes</td><td>Paths to <code>bad</code> and <code>good</code> example files</td></tr>
</tbody></table></div>
<h2>Pattern syntax</h2>
<ul>
<li><code>$X</code> binds any expression; the same name must bind the same code everywhere in a rule.</li>
<li><code>...</code> matches any sequence of arguments or statements.</li>
<li><code>not:</code> drops matches that also match another pattern.</li>
<li><code>inside:</code> keeps matches only inside another pattern, for example a request handler.</li>
<li><code>where: {{ $X: {{ regex: "..." }} }}</code> filters what a placeholder bound.</li>
</ul>
<h2>How a rule earns its place</h2>
<ol>
<li><b>Research the bug class:</b> the APIs that bring in user input, the dangerous APIs, the functions that make data safe,
and how false positives happen.</li>
<li><b>Write the rule</b> in BloodFang's own format, with its own ID, message, severity and confidence.</li>
<li><b>Write tests beside it:</b> vulnerable and safe example files, including known false-positive traps.</li>
<li><b>Measure it</b> with the evaluation runner on benchmark repositories. A rule that misses its own test bugs or adds
noise goes back to step 2.</li>
<li><b>Mine CVE fixes:</b> the code before and after a real CVE fix becomes a new rule and a new test case.</li>
</ol>
<h2>Packs</h2>
<p>Rules ship in versioned packs: a folder of rules, models and tests with a manifest. Packs are planned to be signed so
they can be verified offline. Browse the current rules in <a href="{START}/rules">rules/ on GitHub</a>.</p>
</div></section>
"""
page("rules/", "BloodFang rule language: write SAST rules in YAML with tests",
     "BloodFang's YAML rule format: taint rules with sources, sinks and sanitizers, structural patterns, secret rules, "
     "and tests beside every rule.",
     "The BloodFang rule language", RULES, crumb="Rules", kicker="Rule language",
     lead="Short YAML rules in BloodFang's own format, with a vulnerable and a safe test file beside every rule.")

# ---- exploit-aware
EXPLOIT = f"""
<section><div class="wrap">{STATUS_NOTE}</div></section>
<section><div class="wrap split">
<div class="prose">
<h2>Severity is a guess. Exploitation is a fact.</h2>
<p>Static analysis tools usually sort findings by a fixed severity per rule. That tells you how bad a bug could be, not
whether anyone is exploiting bugs like it. Teams end up fixing in file order, or not at all.</p>
<p>BloodFang is designed to add a second signal. Every finding carries a CWE, and CWEs connect to the real world: CVEs
filed for that weakness, entries on the known-exploited vulnerabilities list, and public exploit code. BloodFang uses that
link to sort findings by real-world risk.</p>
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
known-exploited entries and public exploit availability. BloodFang looks up weakness classes and package versions, not
your source code.</p>
<h2>When it arrives</h2>
<p>Exploit enrichment and dependency reachability are planned for Phase 3 of the <a href="__P__roadmap/">roadmap</a>, after
the core engine and the Python and JavaScript/TypeScript rules.</p>
</div></section>
"""
page("exploit-aware/", "Exploit-aware SAST: rank findings by CVE and KEV data | BloodFang",
     "How BloodFang plans to rank static analysis findings by real-world risk, linking each CWE to CVEs, known-exploited "
     "vulnerabilities and public exploits, with reachable dependency checks.",
     "Exploit-aware SAST", EXPLOIT, crumb="Exploit-aware", kicker="Exploit intelligence",
     lead="Fix the kinds of bugs attackers actually use first.")

# ---- terminal
TERMINAL = f"""
<section><div class="wrap split">
<div>{TUI}</div>
<div class="prose">
<h2>Security results in the terminal, in red {badge("plan")}</h2>
<p><code>bloodfang scan &lt;path&gt;</code> is designed to open a full-screen interface when output goes to a terminal.
Piped output, <code>--format sarif|json|text</code> and <code>NO_COLOR</code> skip it, so scripts and CI get clean
machine output.</p>
<ul>
<li><b>Title bar</b> with the project and commit.</li>
<li><b>Tabs</b> for code findings, secrets, dependencies and scanner comparison.</li>
<li><b>Severity bars</b> and a one-line scan summary.</li>
<li><b>Findings list</b> with the selected row in solid red.</li>
<li><b>Detail pane</b> with the taint path from source to sink, the fix and exploit intel.</li>
<li><b>Key bar</b> with every action one key away.</li>
</ul>
</div>
</div></section>
<section><div class="wrap prose">
<h2>Keys</h2>
<div class="table-wrap"><table class="stack">
<thead><tr><th scope="col">Key</th><th scope="col">Action</th></tr></thead>
<tbody>
<tr><td><kbd>j</kbd> / <kbd>k</kbd>, arrows</td><td>Move in the list</td></tr>
<tr><td><kbd>1</kbd>–<kbd>4</kbd>, <kbd>tab</kbd></td><td>Switch tab</td></tr>
<tr><td><kbd>⏎</kbd></td><td>Open the full code view around the finding</td></tr>
<tr><td><kbd>/</kbd></td><td>Filter by rule, file or text</td></tr>
<tr><td><kbd>s</kbd></td><td>Cycle the severity filter</td></tr>
<tr><td><kbd>i</kbd></td><td>Ignore the finding (writes a suppression to <code>.bloodfang/ignore.yaml</code>)</td></tr>
<tr><td><kbd>e</kbd></td><td>Export the current view to SARIF or JSON</td></tr>
<tr><td><kbd>?</kbd></td><td>Help</td></tr>
<tr><td><kbd>q</kbd></td><td>Quit</td></tr>
</tbody></table></div>
<h2>Tabs</h2>
<ol>
<li><b>code:</b> rule findings from the pattern matcher and taint engine.</li>
<li><b>secrets:</b> secret-rule hits, with the value masked except the first four characters.</li>
<li><b>deps:</b> vulnerable dependencies, reachable first, then exploited.</li>
<li><b>compare:</b> the evaluation runner's tables when other scanners' results are loaded.</li>
</ol>
<h2>Colour, and no colour</h2>
<p>Red only, in three strengths: solid red for the title bar, selected row and key caps; red text for critical and high;
dim text for medium, low and metadata. <code>NO_COLOR</code> is respected, with bold and underline on terminals without
colour. The design is in <a href="{BLOB}/docs/TUI.md">docs/TUI.md</a>.</p>
</div></section>
"""
page("terminal/", "BloodFang terminal UI: a red TUI for security scan results",
     "The design of BloodFang's full-screen terminal interface: tabs for code, secrets and dependencies, severity bars, "
     "taint paths, single-key actions, and NO_COLOR support.",
     "The red terminal interface", TERMINAL, crumb="Terminal UI", kicker="Terminal UI",
     lead="Every finding, its taint path and its fix, without leaving the terminal.", priority="0.6")

# ---- secret scanning
SECRETS = f"""
<section><div class="wrap">{STATUS_NOTE}</div></section>
<section><div class="wrap split">
<div class="prose">
<h2>Catch leaked keys before they reach a commit {badge("plan")}</h2>
<p>Secret scanning is part of BloodFang's first version, not an add-on. It runs on every text file in the scan, next to
the code rules, and reports hard-coded credentials under CWE-798.</p>
<ul>
<li><b>Keyword prefilter:</b> a plain string search for markers like <code>AKIA</code> runs before any regex, so large
repositories stay fast.</li>
<li><b>Precise regex:</b> each rule's pattern describes the exact shape of one credential type.</li>
<li><b>Allow rules:</b> skip documented example keys and file types that are almost always documentation.</li>
<li><b>Masked output:</b> the terminal shows only the first four characters of a matched value.</li>
</ul>
</div>
<div>{code_block("rules/secrets/aws-access-key.yaml", SECRET_YAML, "yaml")}</div>
</div></section>
<section><div class="wrap prose">
<h2>What a secret finding asks you to do</h2>
<p>Deleting a key from the latest commit is not enough, because it stays in the history and may already be copied. Each
secret rule's fix line says what to do: remove it, rotate it with the provider, and load credentials from the environment
or a secret store.</p>
<h2>Coverage</h2>
<p>The first published rule detects AWS access key IDs. More credential types are being added as rules, each with its own
test files. Follow progress in <a href="{START}/rules/secrets">rules/secrets</a>.</p>
</div></section>
"""
page("secret-scanning/", "Secret scanning in BloodFang: find hard-coded API keys and tokens",
     "BloodFang's secret scanning finds hard-coded credentials such as cloud access keys using keyword prefilters, "
     "precise regex rules and allow lists, alongside its SAST rules.",
     "Secret scanning", SECRETS, crumb="Secret scanning", kicker="Secrets",
     lead="Hard-coded credentials, found in the same scan as your code bugs.", priority="0.7")

# ---- python
PY = f"""
<section><div class="wrap">{STATUS_NOTE}</div></section>
<section><div class="wrap prose">
<h2>Python security scanning with taint analysis {badge("plan")}</h2>
<p>Python is one of BloodFang's two first languages. Rules follow input from web frameworks such as Flask and Django into
the places where Python code most often goes wrong.</p>
<div class="table-wrap"><table class="stack">
<thead><tr><th scope="col">Bug class</th><th scope="col">CWE</th><th scope="col">Typical sink</th></tr></thead>
<tbody>
<tr><td>OS command injection</td><td>78</td><td><code>subprocess</code> with <code>shell=True</code>, <code>os.system</code>, <code>os.popen</code></td></tr>
<tr><td>SQL injection</td><td>89</td><td>Queries built with string formatting</td></tr>
<tr><td>Unsafe deserialization</td><td>502</td><td><code>pickle.loads</code> on request data</td></tr>
<tr><td>Path traversal</td><td>22</td><td>File paths built from user input</td></tr>
<tr><td>Debug mode in production</td><td>489</td><td>Framework debug flags left on</td></tr>
<tr><td>Hard-coded secrets</td><td>798</td><td>Keys and tokens in source</td></tr>
</tbody></table></div>
<p>The first Python rule, <code>py.injection.os-command</code>, is in the repository with its
<a href="{START}/rules/python/injection">vulnerable and safe test files</a>. The demo app used to test the evaluation runner
plants bugs from this list.</p>
<h2>What makes Python rules accurate</h2>
<ul>
<li>Shared models of how Flask and Django hand request data to your code.</li>
<li>Sanitizers such as <code>shlex.quote</code> that end a taint path.</li>
<li>Patterns that see through aliases and keyword arguments, such as <code>shell=True</code> anywhere in the call.</li>
</ul>
</div></section>
"""
page("python/", "Python SAST scanner: injection, pickle and secrets | BloodFang",
     "BloodFang scans Python code for command injection, SQL injection, pickle deserialization, path traversal and "
     "hard-coded secrets, with Flask and Django taint models. In development.",
     "Python security scanner", PY, crumb="Python", kicker="Python",
     lead="Taint analysis for Flask, Django and plain Python, in BloodFang's first version.", priority="0.7")

# ---- js/ts
JS = f"""
<section><div class="wrap">{STATUS_NOTE}</div></section>
<section><div class="wrap prose">
<h2>JavaScript and TypeScript security scanning {badge("plan")}</h2>
<p>JavaScript and TypeScript are BloodFang's other first-version languages, covering Node.js servers and browser code.</p>
<div class="table-wrap"><table class="stack">
<thead><tr><th scope="col">Bug class</th><th scope="col">CWE</th><th scope="col">Typical sink</th></tr></thead>
<tbody>
<tr><td>OS command injection</td><td>78</td><td><code>child_process.exec</code> with request data</td></tr>
<tr><td>Code injection</td><td>94/95</td><td><code>eval</code>, <code>new Function</code>, string timers</td></tr>
<tr><td>DOM cross-site scripting</td><td>79</td><td><code>innerHTML</code>, <code>document.write</code></td></tr>
<tr><td>SQL and NoSQL injection</td><td>89/943</td><td>Queries built from request input</td></tr>
<tr><td>Path traversal</td><td>22</td><td><code>fs</code> calls with user-controlled paths</td></tr>
<tr><td>Open redirect</td><td>601</td><td><code>res.redirect</code> to request input</td></tr>
</tbody></table></div>
<h2>Built for Express and Node</h2>
<ul>
<li>Models of how Express hands request parameters, bodies, headers and cookies to handlers.</li>
<li>Risky Node APIs and DOM sinks collected into shared models.</li>
<li>TypeScript parsed with its own grammar, so type annotations do not hide a sink.</li>
</ul>
<p>Planned benchmark targets include intentionally vulnerable Node.js applications, measured with the
<a href="__P__benchmarks/">evaluation runner</a>.</p>
</div></section>
"""
page("javascript-typescript/", "JavaScript and TypeScript SAST for Node and Express | BloodFang",
     "BloodFang scans JavaScript and TypeScript for command injection, eval, DOM XSS, SQL and NoSQL injection, path "
     "traversal and open redirects, with Express and Node models. In development.",
     "JavaScript and TypeScript security scanner", JS, crumb="JavaScript & TypeScript", kicker="JavaScript · TypeScript",
     lead="Taint analysis for Node.js, Express and browser code, in BloodFang's first version.", priority="0.7")

# ---- sarif / ci
SARIF = f"""
<section><div class="wrap">{STATUS_NOTE}</div></section>
<section><div class="wrap split">
<div class="prose">
<h2>SARIF 2.1.0 output {badge("plan")}</h2>
<p>SARIF is the standard JSON format for static analysis results. Code-scanning dashboards, including GitHub code
scanning, read it directly. BloodFang's SARIF output is planned to include the rule, severity, CWE tags, the exact
location and the taint path for each finding.</p>
<h2>Built for CI</h2>
<ul>
<li><b>Clean machine output:</b> piped output and <code>--format</code> skip the TUI.</li>
<li><b>Stable fingerprints:</b> baselines and suppressions survive refactors and line moves.</li>
<li><b>Suppressions in the repo:</b> ignored findings live in <code>.bloodfang/ignore.yaml</code>, reviewed like code.</li>
<li><b>One binary to pin:</b> signed, immutable releases are planned, and pinning a version in CI is recommended.</li>
</ul>
</div>
<div>{code_block("Planned CLI (design, not released)", '''<span class="c"># scan and write SARIF for a code-scanning dashboard</span>
bloodfang scan --format sarif --out results.sarif .

<span class="c"># JSON for your own tooling</span>
bloodfang scan --format json .

<span class="c"># full-screen red TUI when run in a terminal</span>
bloodfang scan .''')}</div>
</div></section>
<section><div class="wrap prose">
<h2>CI integrations</h2>
<p>Ready-made integrations for GitHub and GitLab pipelines are planned for Phase 3 of the <a href="__P__roadmap/">roadmap</a>.
Until then, the planned SARIF output works with any CI system that can upload a file.</p>
<p>The evaluation runner already uses SARIF as its contract: any scanner that writes SARIF 2.1.0 can be compared, and
BloodFang's slot in the runner reads SARIF from the command set in <code>BLOOD_SAST_CMD</code>.</p>
</div></section>
"""
page("sarif-ci/", "SARIF output and CI integration for BloodFang SAST",
     "BloodFang plans SARIF 2.1.0 and JSON output, stable finding fingerprints, in-repo suppressions and GitHub and "
     "GitLab CI integrations for its open-source SAST scanner.",
     "SARIF and CI", SARIF, crumb="SARIF & CI", kicker="Output",
     lead="Machine-readable results for dashboards, pipelines and pull requests.", priority="0.6")

# ---- benchmarks / eval
BENCH = f"""
<section><div class="wrap split">
<div class="prose">
<h2>The evaluation runner {badge("ok")}</h2>
<p><code>bloodfang_eval.py</code> scans one git repository with every installed SAST scanner, BloodFang included once its
engine exists, matches their findings and prints comparison tables in a red terminal view. It uses only the Python
standard library (3.9+).</p>
<ol>
<li><b>Get the code:</b> a git URL (shallow clone, optional <code>--ref</code>) or a local path. The commit is recorded.</li>
<li><b>Run what is installed:</b> each scanner runs only if present, and only on languages in the repo.</li>
<li><b>Normalize:</b> every result becomes tool, rule, file, line, CWE list and vulnerability class.</li>
<li><b>Match:</b> findings are the same bug when they share a file, sit within 3 lines (adjustable) and share a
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
<tr><td>Distinct and only-this-tool bugs</td><td>Bugs after merging duplicates, and bugs no other tool reported</td><td>No</td></tr>
<tr><td>Overlap</td><td>How many bugs each pair of tools both report</td><td>No</td></tr>
<tr><td>Time</td><td>Wall-clock seconds per tool</td><td>No</td></tr>
</tbody></table></div>
<h2>Scanners the runner can drive</h2>
<p>Adapters exist for BloodFang and for these third-party tools, each used only if you have installed it: Semgrep,
Opengrep, CodeQL, Bandit, njsscan, gosec, Bearer and Trivy. Any scanner that writes SARIF 2.1.0 can be added in a few lines.
Product names belong to their owners; listing them here means only that the runner can call them, not any affiliation or
endorsement.</p>
<h2>Published results</h2>
<p>None yet. BloodFang's engine is still being written, so there are no BloodFang detection numbers, and this site makes no
claims about precision, recall or speed. Results on the benchmark set will be published with the method and raw output
once there is a build to measure.</p>
<h2>Planned benchmark set</h2>
<ul>
<li><b>Python:</b> OWASP PyGoat and a small Flask app with planted bugs (already in the repository).</li>
<li><b>JavaScript and TypeScript:</b> OWASP Juice Shop and OWASP NodeGoat.</li>
<li><b>Java, later:</b> the OWASP Benchmark project.</li>
<li><b>CVE replay:</b> code from just before real CVE fixes, with the fixed lines as ground truth.</li>
<li><b>Noise check:</b> popular, well-maintained projects, where most findings are likely false positives.</li>
</ul>
</div></section>
"""
page("benchmarks/", "Compare SAST scanners on any git repo: BloodFang evaluation runner",
     "BloodFang's open evaluation runner scans a git repository with every installed SAST scanner and reports "
     "precision, recall, F1, overlap and timing. How BloodFang will be measured.",
     "Benchmarks and evaluation", BENCH, crumb="Benchmarks", kicker="Measured, not claimed",
     lead="An open runner to compare static analysis tools on any repository, and the method BloodFang will be measured by.")

# ---- why blood
BLOOD = f"""
<section><div class="wrap prose">
<h2>What Blood brings to a scanner</h2>
<div class="table-wrap"><table class="stack">
<thead><tr><th scope="col">Scanner need</th><th scope="col">What Blood offers</th></tr></thead>
<tbody>
<tr><td>Parsing source code</td><td>A tree-sitter runtime package and a grammar package</td></tr>
<tr><td>Rule files</td><td>A YAML 1.2.2 package written in pure Blood</td></tr>
<tr><td>Regex in rules</td><td>A pure-Blood regex package that scans without allocating</td></tr>
<tr><td>Parallel scanning</td><td>Structured concurrency (tasks, channels, shared state) checked by the compiler</td></tr>
<tr><td>Walking a repository</td><td>A fast file-walking package</td></tr>
<tr><td>Distribution</td><td>A native binary and a WebAssembly module from one build</td></tr>
<tr><td>AI-agent integration</td><td>MCP and JSON-RPC packages</td></tr>
<tr><td>Platforms</td><td>macOS on Apple Silicon, Linux x86-64 and arm64; Windows experimental</td></tr>
</tbody></table></div>
<h2>The trade-off, stated plainly</h2>
<p>Blood is pre-alpha and its memory-safety checker is not yet complete. A scanner reads code written by strangers, so
BloodFang's plan contains the risk instead of ignoring it: parsing runs inside the WebAssembly build, parsers are fuzzed
continuously, each file gets time and memory limits, and the compiler version is pinned per release. A two-week spike that
parses thousands of real files without a crash is the gate before the first version is built.</p>
<p>Learn more about the language at <a href="https://github.com/anomalyco/blood">github.com/anomalyco/blood</a>.</p>
</div></section>
"""
page("blood/", "Why BloodFang is written in Blood, the new systems language",
     "Why BloodFang is built in Blood: native and WebAssembly builds, compiler-checked concurrency, parsing packages, "
     "and how pre-alpha risks are handled.",
     "Why Blood", BLOOD, crumb="Why Blood", kicker="The language",
     lead="A young language with the right parts for a fast, portable scanner, and a plan for its rough edges.",
     priority="0.6")

# ---- roadmap
ROAD = f"""
<section><div class="wrap">
<ol class="road">
<li class="now"><h3>Foundations {badge("ok")}</h3><p>Plan, terminal interface design, rule format, the first rules with
tests, and the evaluation runner. Published on the <a href="{START}">bloodfang-start</a> branch.</p></li>
<li class="now"><h3>Phase 0: spike {badge("wip")}</h3><p>Parse Python and JavaScript in Blood, build a small matcher for one
rule end to end, and fuzz the parser. Gate: 10,000 real files parse with no crash, at an acceptable speed.</p></li>
<li><h3>Phase 1: first version {badge("plan")}</h3><p>Python and JavaScript/TypeScript. Normalized syntax tree, structural
matcher, taint inside a function, about 60 to 100 rules, secret scanning, SARIF and JSON output, the CLI, the red TUI and a
rule test runner. Gate: finds the planted bugs in known-vulnerable demo apps with a false-positive rate worth showing.</p></li>
<li><h3>Phase 2: depth {badge("plan")}</h3><p>Taint across functions and files, Flask, Django and Express models, Java and
Go, baselines and suppressions.</p></li>
<li><h3>Phase 3: product {badge("plan")}</h3><p>Exploit-aware enrichment, dependency checks with reachability, MCP server,
WebAssembly playground, GitHub and GitLab CI integrations, signed rule packs.</p></li>
<li><h3>Phase 4: breadth {badge("plan")}</h3><p>More languages, an infrastructure-as-code pack, an IDE extension,
incremental scans of changed files, suggested fixes and rules mined from CVE fixes.</p></li>
</ol>
<p class="caption" style="text-align:left">Each phase starts once the previous gate is met. No dates are promised.</p>
</div></section>
"""
page("roadmap/", "BloodFang roadmap: from Blood engine spike to exploit-aware SAST",
     "BloodFang's public roadmap: the Blood parser spike, a Python and JS/TS first version with taint and secrets, then "
     "exploit-aware ranking and CI.",
     "Roadmap", ROAD, crumb="Roadmap", kicker="Roadmap",
     lead="Where BloodFang stands, and what each phase has to prove before the next one starts.", priority="0.7")

# ---- faq
page("faq/", "BloodFang FAQ: open-source SAST scanner questions answered",
     "Answers about BloodFang: what it is, release status, supported languages, exploit-aware ranking, SARIF, licensing, "
     "privacy, false positives, AI agents and how to contribute.",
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
                           "programming language, with taint analysis, secret scanning, its own rule language and a "
                           "red terminal interface. In early development.",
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
<div class="banner" role="note">BloodFang is in early development. The engine is being written now. <a href="{P}roadmap/">See the roadmap</a></div>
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
<p style="margin-top:14px;max-width:30em">An open-source, exploit-aware SAST scanner written in Blood. Python, JavaScript
and TypeScript first.</p></div>
<div><h2>Product</h2><ul>
<li><a href="{P}features/">Features</a></li><li><a href="{P}how-it-works/">How it works</a></li>
<li><a href="{P}exploit-aware/">Exploit-aware</a></li><li><a href="{P}terminal/">Terminal UI</a></li>
<li><a href="{P}sarif-ci/">SARIF and CI</a></li></ul></div>
<div><h2>Scan</h2><ul>
<li><a href="{P}python/">Python</a></li><li><a href="{P}javascript-typescript/">JavaScript and TypeScript</a></li>
<li><a href="{P}secret-scanning/">Secret scanning</a></li><li><a href="{P}rules/">Rule language</a></li>
<li><a href="{P}benchmarks/">Benchmarks</a></li></ul></div>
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
<h2>Follow BloodFang from the first commit</h2>
<p>Star the repository to follow the engine as it is built, try the evaluation runner on your own code, and send rule ideas
and test cases.</p>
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
            return re.sub(r"<td>", lambda _: f'<td data-l="{esc(next(i, ""))}">', r.group(0))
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
    print(f"built {len(PAGES)} pages + 404, sitemap, robots, manifest")


if __name__ == "__main__":
    main()
