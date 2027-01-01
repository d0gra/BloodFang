#!/usr/bin/env python3
"""BloodFang evaluation runner: run several SAST scanners on one git repo
and compare their findings.

Usage:
  python3 run_eval.py <git-url-or-path> [--truth truth.csv] [--tools a,b,c]
                      [--out results] [--tolerance 3] [--timeout 1800]

It runs every supported scanner that is installed, turns each one's output
into the same finding shape (tool, file, line, CWE, class), matches findings
across tools by file, nearby line and vulnerability class, then prints and
saves comparison tables (Markdown, CSV and JSON).

Standard library only. Python 3.9+.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

# --------------------------------------------------------------------------
# Vulnerability classes: CWE ids grouped so tools that tag the same bug with
# neighbouring CWEs (78 vs 77, 79 vs 80) still match.
# --------------------------------------------------------------------------
CWE_CLASSES = {
    "command-injection": {77, 78, 88},
    "sql-injection": {89, 564, 943},
    "code-injection": {94, 95, 96, 1336, 917},
    "xss": {79, 80, 83, 87},
    "path-traversal": {22, 23, 35, 36, 73},
    "deserialization": {502},
    "ssrf": {918},
    "open-redirect": {601},
    "xxe": {611, 776},
    "ldap-xpath-injection": {90, 643},
    "weak-crypto": {326, 327, 328, 329, 330, 338, 759, 760, 916},
    "hardcoded-secret": {259, 321, 798},
    "tls-validation": {295, 297},
    "csrf": {352},
    "auth-session": {287, 306, 384, 613, 614, 1004},
    "info-leak": {200, 209, 532},
    "log-injection": {117},
    "redos": {1333, 400},
    "insecure-temp-file": {377, 379, 108},
    "debug-enabled": {489, 215},
}
# Classes for findings that are not code bugs (set by adapters such as Trivy).
NON_CODE_CLASSES = ("vulnerable-dependency", "iac-misconfig", "hardcoded-secret")
CWE_TO_CLASS = {c: name for name, cwes in CWE_CLASSES.items() for c in cwes}
CWE_RE = re.compile(r"cwe[-_/ :]*0*(\d{1,4})", re.I)

LANG_EXT = {
    "python": {".py"},
    "javascript": {".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx"},
    "go": {".go"},
    "java": {".java"},
    "ruby": {".rb"},
    "php": {".php"},
}


@dataclass
class Finding:
    tool: str
    rule: str
    file: str
    line: int
    cwes: list[int] = field(default_factory=list)
    vclass: str = "unknown"
    severity: str = ""
    message: str = ""


@dataclass
class ToolRun:
    tool: str
    status: str = "not run"  # ok | failed | skipped | not installed
    seconds: float = 0.0
    note: str = ""
    findings: list[Finding] = field(default_factory=list)


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def sh(cmd, cwd=None, timeout=1800, env=None):
    """Run a command; return (returncode, combined output tail)."""
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                           timeout=timeout, env=env)
        out = (p.stdout or "") + (p.stderr or "")
        return p.returncode, out[-2000:]
    except subprocess.TimeoutExpired:
        return 124, "timed out"
    except FileNotFoundError as e:
        return 127, str(e)


def detect_languages(repo: Path) -> dict[str, int]:
    counts = {k: 0 for k in LANG_EXT}
    skip = {".git", "node_modules", "vendor", "venv", ".venv", "dist", "build"}
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in skip]
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            for lang, exts in LANG_EXT.items():
                if ext in exts:
                    counts[lang] += 1
    return {k: v for k, v in counts.items() if v}


def cwe_class(cwes: list[int]) -> str:
    for c in cwes:
        if c in CWE_TO_CLASS:
            return CWE_TO_CLASS[c]
    return f"cwe-{cwes[0]}" if cwes else "unknown"


def rel_path(uri: str, repo: Path) -> str:
    uri = uri or ""
    if uri.startswith("file://"):
        uri = uri[len("file://"):]
    p = Path(uri)
    if p.is_absolute():
        try:
            p = p.resolve().relative_to(repo.resolve())
        except ValueError:
            pass
    s = str(p).replace("\\", "/")
    return s[2:] if s.startswith("./") else s


def parse_sarif(path: Path, tool: str, repo: Path) -> list[Finding]:
    data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    out: list[Finding] = []
    for run in data.get("runs", []):
        rules = {}
        driver = (run.get("tool") or {}).get("driver") or {}
        for comp in [driver] + list((run.get("tool") or {}).get("extensions") or []):
            for r in comp.get("rules") or []:
                rules[r.get("id")] = r
        for res in run.get("results") or []:
            rid = res.get("ruleId") or (res.get("rule") or {}).get("id") or ""
            rule = rules.get(rid, {})
            meta = json.dumps([rule.get("properties", {}), rule.get("relationships", []),
                               res.get("properties", {}), res.get("taxa", []), rid])
            cwes = sorted({int(m) for m in CWE_RE.findall(meta)})
            locs = res.get("locations") or []
            if not locs:
                continue
            phys = locs[0].get("physicalLocation") or {}
            uri = (phys.get("artifactLocation") or {}).get("uri", "")
            line = (phys.get("region") or {}).get("startLine") or 0
            msg = (res.get("message") or {}).get("text", "")
            out.append(Finding(tool, rid, rel_path(uri, repo), int(line), cwes,
                               cwe_class(cwes), res.get("level", ""), msg[:200]))
    return out


# --------------------------------------------------------------------------
# Scanner adapters. Each returns a ToolRun. Add new ones to ADAPTERS.
# --------------------------------------------------------------------------
def run_semgrep(repo, work, langs, args, exe="semgrep", name="semgrep",
                cfg_env="SEMGREP_CONFIG", default_cfg="p/default"):
    t = ToolRun(name)
    if not shutil.which(exe):
        t.status = "not installed"
        return t
    cfg = os.environ.get(cfg_env, default_cfg)
    if not cfg:
        t.status, t.note = "skipped", f"set {cfg_env} to a rules path"
        return t
    out = work / f"{name}.sarif"
    cmd = [exe, "scan", "--config", cfg, "--sarif", "--output", str(out), str(repo)]
    if name == "semgrep":
        cmd[2:2] = ["--metrics=off", "--disable-version-check"]
    t0 = time.time()
    rc, log = sh(cmd, timeout=args.timeout)
    t.seconds = time.time() - t0
    if out.exists():
        t.status, t.findings = "ok", parse_sarif(out, name, repo)
    else:
        t.status, t.note = "failed", log.strip().splitlines()[-1:] and log.strip().splitlines()[-1]
    return t


def run_opengrep(repo, work, langs, args):
    return run_semgrep(repo, work, langs, args, exe="opengrep", name="opengrep",
                       cfg_env="OPENGREP_CONFIG", default_cfg="")


def run_bandit(repo, work, langs, args):
    t = ToolRun("bandit")
    if "python" not in langs:
        t.status, t.note = "skipped", "no Python files"
        return t
    if not shutil.which("bandit"):
        t.status = "not installed"
        return t
    out = work / "bandit.json"
    t0 = time.time()
    rc, log = sh(["bandit", "-r", str(repo), "-f", "json", "-o", str(out), "-q",
                  "-x", ",".join(f"{repo}/{d}" for d in ("node_modules", ".venv", "venv"))],
                 timeout=args.timeout)
    t.seconds = time.time() - t0
    if not out.exists():
        t.status, t.note = "failed", log.strip()[-200:]
        return t
    data = json.loads(out.read_text())
    for r in data.get("results", []):
        cwe = (r.get("issue_cwe") or {}).get("id")
        cwes = [int(cwe)] if cwe else []
        t.findings.append(Finding("bandit", r.get("test_id", ""), rel_path(r.get("filename", ""), repo),
                                  int(r.get("line_number") or 0), cwes, cwe_class(cwes),
                                  r.get("issue_severity", ""), r.get("issue_text", "")[:200]))
    t.status = "ok"
    return t


def _simple_sarif_tool(name, exe, cmd_fn, need_lang=None, cwd_repo=False):
    def runner(repo, work, langs, args):
        t = ToolRun(name)
        if need_lang and not (set(need_lang) & set(langs)):
            t.status, t.note = "skipped", f"no {'/'.join(need_lang)} files"
            return t
        if not shutil.which(exe):
            t.status = "not installed"
            return t
        out = work / f"{name}.sarif"
        t0 = time.time()
        rc, log = sh(cmd_fn(repo, out), cwd=str(repo) if cwd_repo else None, timeout=args.timeout)
        t.seconds = time.time() - t0
        if out.exists() and out.stat().st_size:
            t.status, t.findings = "ok", parse_sarif(out, name, repo)
        else:
            t.status, t.note = "failed", log.strip()[-200:]
        return t
    return runner


def run_trivy(repo, work, langs, args):
    """Trivy: dependency vulnerabilities, secrets and IaC misconfigurations.
    TRIVY_SCANNERS picks the scanners (default vuln,secret,misconfig). If the
    vulnerability database can't be downloaded it retries without vuln."""
    t = ToolRun("trivy")
    if not shutil.which("trivy"):
        t.status = "not installed"
        return t
    out = work / "trivy.sarif"
    scanners = os.environ.get("TRIVY_SCANNERS", "vuln,secret,misconfig")
    base = ["trivy", "fs", "--quiet", "--format", "sarif", "--output", str(out), "--exit-code", "0",
            "--skip-dirs", "node_modules,.git"]
    t0 = time.time()
    rc, log = sh(base + ["--scanners", scanners, str(repo)], timeout=args.timeout)
    if (rc != 0 or not out.exists()) and "vuln" in scanners:
        fallback = ",".join(x for x in scanners.split(",") if x != "vuln")
        if fallback:
            t.note = "vulnerability database unavailable; ran " + fallback
            rc, log = sh(base + ["--scanners", fallback, str(repo)], timeout=args.timeout)
    t.seconds = time.time() - t0
    if not out.exists():
        t.status, t.note = "failed", log.strip()[-200:]
        return t
    t.findings = parse_sarif(out, "trivy", repo)
    # Give Trivy's findings a class from the rule's tags, since most carry no CWE.
    tags = {}
    for run in json.loads(out.read_text()).get("runs", []):
        for r in ((run.get("tool") or {}).get("driver") or {}).get("rules") or []:
            tags[r.get("id")] = " ".join((r.get("properties") or {}).get("tags") or []).lower()
    for f in t.findings:
        tg = tags.get(f.rule, "")
        if f.rule.startswith(("CVE-", "GHSA-")) or "vulnerability" in tg:
            f.vclass = "vulnerable-dependency"
        elif "secret" in tg:
            f.vclass = "hardcoded-secret"
        elif "misconfiguration" in tg or f.rule.startswith(("AVD-", "DS", "KSV", "AWS-")):
            f.vclass = "iac-misconfig"
    t.status = "ok"
    return t


run_gosec = _simple_sarif_tool(
    "gosec", "gosec", lambda repo, out: ["gosec", "-no-fail", "-fmt", "sarif", "-out", str(out), "./..."],
    need_lang=["go"], cwd_repo=True)
run_njsscan = _simple_sarif_tool(
    "njsscan", "njsscan", lambda repo, out: ["njsscan", "--sarif", "-o", str(out), str(repo)],
    need_lang=["javascript"])
run_bearer = _simple_sarif_tool(
    "bearer", "bearer", lambda repo, out: ["bearer", "scan", str(repo), "--format", "sarif",
                                           "--output", str(out), "--quiet", "--exit-code", "0"])


def run_codeql(repo, work, langs, args):
    t = ToolRun("codeql")
    if not shutil.which("codeql"):
        t.status = "not installed"
        return t
    # Languages CodeQL can analyse without a build step.
    ql_langs = {"python": "python", "javascript": "javascript", "go": "go", "ruby": "ruby"}
    todo = [ql_langs[l] for l in langs if l in ql_langs]
    if not todo:
        t.status, t.note = "skipped", "no language it can scan without a build"
        return t
    t0 = time.time()
    notes = []
    for lang in todo:
        db, out = work / f"codeql-db-{lang}", work / f"codeql-{lang}.sarif"
        rc, log = sh(["codeql", "database", "create", str(db), f"--language={lang}",
                      f"--source-root={repo}", "--overwrite"], timeout=args.timeout)
        if rc != 0:
            notes.append(f"{lang}: database failed")
            continue
        sh(["codeql", "database", "analyze", str(db), "--format=sarif-latest", f"--output={out}",
            "--download", f"codeql/{lang}-queries"], timeout=args.timeout)
        if out.exists():
            t.findings += parse_sarif(out, "codeql", repo)
        else:
            notes.append(f"{lang}: analysis failed")
    t.seconds = time.time() - t0
    t.status = "ok" if t.findings or not notes else "failed"
    t.note = "; ".join(notes)
    return t


def run_bloodfang(repo, work, langs, args):
    """BloodFang. Uses BLOOD_SAST_CMD if set (a template with {repo}, {out}
    and {rules}), otherwise `bloodfang` on PATH. Rules come from
    BLOODFANG_RULES, or the rules/ folder next to this script's repo."""
    t = ToolRun("bloodfang")
    rules = os.environ.get("BLOODFANG_RULES") or str(Path(__file__).resolve().parent.parent / "rules")
    tmpl = os.environ.get("BLOOD_SAST_CMD")
    if not tmpl and shutil.which("bloodfang"):
        tmpl = "bloodfang scan {repo} --rules {rules} --format sarif -o {out}"
    if not tmpl:
        t.status, t.note = "not installed", "build it with `blood build -o bloodfang` and put it on PATH"
        return t
    out = work / "bloodfang.sarif"
    cmd = [part.format(repo=str(repo), out=str(out), rules=rules) for part in shlex.split(tmpl)]
    t0 = time.time()
    rc, log = sh(cmd, timeout=args.timeout)
    t.seconds = time.time() - t0
    if out.exists():
        t.status, t.findings = "ok", parse_sarif(out, "bloodfang", repo)
    else:
        t.status, t.note = "failed", log.strip()[-200:]
    return t


ADAPTERS = {
    "bloodfang": run_bloodfang,
    "semgrep": run_semgrep,
    "opengrep": run_opengrep,
    "codeql": run_codeql,
    "bandit": run_bandit,
    "njsscan": run_njsscan,
    "gosec": run_gosec,
    "bearer": run_bearer,
    "trivy": run_trivy,
}


# --------------------------------------------------------------------------
# Matching and scoring
# --------------------------------------------------------------------------
ANY_CLASS = False  # set by --any-class


def class_ok(a, b):
    return ANY_CLASS or a == b or "unknown" in (a, b)


def same_spot(a_file, a_line, a_class, b_file, b_line, b_class, tol, a_rule="", b_rule=""):
    if a_file != b_file or abs(a_line - b_line) > tol:
        return False
    if "vulnerable-dependency" in (a_class, b_class):
        # Several packages sit on neighbouring lockfile lines: same advisory only.
        return a_class == b_class and a_rule == b_rule
    return class_ok(a_class, b_class)


def cluster(findings: list[Finding], tol: int) -> list[list[Finding]]:
    """Group findings from all tools that point at the same bug."""
    clusters: list[list[Finding]] = []
    for f in sorted(findings, key=lambda x: (x.file, x.line)):
        for c in clusters[-50:]:
            head = c[0]
            if same_spot(f.file, f.line, f.vclass, head.file, head.line, head.vclass, tol, f.rule, head.rule):
                c.append(f)
                break
        else:
            clusters.append([f])
    return clusters


def load_truth(path: Path) -> list[dict]:
    rows = []
    with path.open(newline="") as fh:
        for r in csv.DictReader(fh):
            cwes = [int(x) for x in CWE_RE.findall(r.get("cwe", "") or "")]
            if not cwes and (r.get("cwe") or "").strip().isdigit():
                cwes = [int(r["cwe"])]
            rows.append({"file": rel_path(r["file"].strip(), Path(".")),
                         "line": int(r["line"]), "end_line": int(r.get("end_line") or r["line"]),
                         "vclass": cwe_class(cwes), "note": r.get("note", "")})
    return rows


def score(tool_findings: list[Finding], truth: list[dict], tol: int):
    """Dependency, secret and IaC findings only count when the truth file
    lists bugs of that class; otherwise a code-bug truth file would mark
    them all as false positives."""
    truth_classes = {t["vclass"] for t in truth}
    tool_findings = [f for f in tool_findings
                     if f.vclass not in NON_CODE_CLASSES or f.vclass in truth_classes]
    hit = set()
    tp = fp = 0
    for f in tool_findings:
        match = None
        for i, t in enumerate(truth):
            if f.file == t["file"] and t["line"] - tol <= f.line <= t["end_line"] + tol and \
                    class_ok(f.vclass, t["vclass"]):
                match = i
                break
        if match is None:
            fp += 1
        else:
            tp += 1
            hit.add(match)
    fn = len(truth) - len(hit)
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = len(hit) / len(truth) if truth else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "bugs_found": len(hit),
            "precision": prec, "recall": rec, "f1": f1}



# --------------------------------------------------------------------------
# Red terminal interface. Falls back to plain Markdown when output is not a
# terminal, when NO_COLOR is set, or with --plain.
# --------------------------------------------------------------------------
import threading
import unicodedata

BANNER = r"""
 ____  _                 _ _____
| __ )| | ___   ___   __| |  ___|_ _ _ __   __ _
|  _ \| |/ _ \ / _ \ / _` | |_ / _` | '_ \ / _` |
| |_) | | (_) | (_) | (_| |  _| (_| | | | | (_| |
|____/|_|\___/ \___/ \__,_|_|  \__,_|_| |_|\__, |
                                           |___/"""


class TUI:
    RED, BRED, DIM, BOLD, RESET = "\033[31m", "\033[1;31m", "\033[2m", "\033[1m", "\033[0m"
    SPIN = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"

    def __init__(self, enabled: bool):
        self.on = enabled

    def c(self, code, text):
        return f"{code}{text}{self.RESET}" if self.on else str(text)

    def banner(self, target, commit, langs):
        print(self.c(self.BRED, BANNER), file=sys.stderr)
        print(self.c(self.DIM, "  sast evaluation runner") + "\n", file=sys.stderr)
        print(f"  {self.c(self.RED, 'target')}  {target} @ {commit}", file=sys.stderr)
        print(f"  {self.c(self.RED, 'langs ')}  {langs}\n", file=sys.stderr)

    def run_tool(self, name, fn):
        """Run fn() with a red spinner, then print one result line."""
        done = threading.Event()
        t0 = time.time()

        def spin():
            i = 0
            while not done.wait(0.1):
                frame = self.SPIN[i % len(self.SPIN)]
                sys.stderr.write(f"\r  {self.c(self.RED, frame)} {name:<10} {self.c(self.DIM, f'{time.time() - t0:5.1f}s')}")
                sys.stderr.flush()
                i += 1

        th = None
        if self.on:
            th = threading.Thread(target=spin, daemon=True)
            th.start()
        try:
            r = fn()
        finally:
            done.set()
            if th:
                th.join()
        mark = {"ok": self.c(self.BRED, "✔"), "failed": self.c(self.BRED, "✘")}.get(r.status, self.c(self.DIM, "·"))
        status = self.c(self.BOLD, r.status) if r.status == "ok" else self.c(self.DIM, r.status)
        found = f"{len(r.findings)} findings" if r.status == "ok" else (r.note or "")[:60]
        line = f"  {mark} {name:<10} {status:<10} {found}  {self.c(self.DIM, f'{r.seconds:.1f}s')}"
        sys.stderr.write(("\r\033[K" if self.on else "") + line + "\n")
        return r

    @staticmethod
    def _w(s):
        s = re.sub(r"\033\[[0-9;]*m", "", str(s))
        return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in s)

    def table(self, title, headers, rows):
        widths = [max(self._w(h), *(self._w(r[i]) for r in rows)) if rows else self._w(h)
                  for i, h in enumerate(headers)]
        b = lambda s: self.c(self.RED, s)
        pad = lambda s, w: str(s) + " " * (w - self._w(s))
        print("\n " + self.c(self.BRED, title))
        print(" " + b("┌" + "┬".join("─" * (w + 2) for w in widths) + "┐"))
        print(" " + b("│") + b("│").join(" " + self.c(self.BRED, pad(h, w)) + " " for h, w in zip(headers, widths)) + b("│"))
        print(" " + b("├" + "┼".join("─" * (w + 2) for w in widths) + "┤"))
        for r in rows:
            print(" " + b("│") + b("│").join(" " + pad(v, w) + " " for v, w in zip(r, widths)) + b("│"))
        print(" " + b("└" + "┴".join("─" * (w + 2) for w in widths) + "┘"))

# --------------------------------------------------------------------------
# Reporting
# --------------------------------------------------------------------------
def md_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(lines)


def report_tables(runs, clusters, truth_scores):
    """Return [(title, headers, rows)] for every table in the report."""
    tables = [("Tool runs",
               ["Tool", "Status", "Seconds", "Findings", "Distinct bugs", "Only this tool", "Note"],
               [[r.tool, r.status, f"{r.seconds:.1f}", len(r.findings),
                 sum(1 for c in clusters if any(f.tool == r.tool for f in c)),
                 sum(1 for c in clusters if {f.tool for f in c} == {r.tool}),
                 (r.note or "")[:60]] for r in runs])]
    if truth_scores:
        tables.append(("Against ground truth",
                       ["Tool", "Bugs found", "Missed", "True pos.", "False pos.", "Precision", "Recall", "F1"],
                       [[t, s["bugs_found"], s["fn"], s["tp"], s["fp"], f"{s['precision']:.2f}",
                         f"{s['recall']:.2f}", f"{s['f1']:.2f}"] for t, s in truth_scores.items()]))
    ran = [r.tool for r in runs if r.status == "ok"]
    if len(ran) > 1:
        tables.append(("Overlap (distinct bugs both tools report)", ["Tool"] + ran,
                       [[a] + [sum(1 for c in clusters if {a, b} <= {f.tool for f in c}) for b in ran] for a in ran]))
        classes = sorted({f.vclass for c in clusters for f in c})
        tables.append(("Distinct bugs by vulnerability class", ["Class"] + ran,
                       [[vc] + [sum(1 for c in clusters if any(f.tool == n and f.vclass == vc for f in c)) for n in ran]
                        for vc in classes]))
    return tables


def build_report(meta, runs, clusters, truth_scores):
    out = [f"# BloodFang SAST comparison: {meta['repo']}", "",
           f"Commit `{meta['commit']}` · scanned {meta['when']} · languages: {meta['languages']}",
           f" · line tolerance ±{meta['tolerance']}" + (" · class ignored" if meta.get("any_class") else ""), ""]
    for title, headers, rows in report_tables(runs, clusters, truth_scores):
        out += [f"## {title}", "", md_table(headers, rows), ""]
    return "\n".join(out)


# --------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="git URL or local path")
    ap.add_argument("--truth", type=Path, help="CSV with file,line[,end_line],cwe[,note]")
    ap.add_argument("--tools", help="comma list; default: all installed (" + ",".join(ADAPTERS) + ")")
    ap.add_argument("--out", type=Path, default=Path("results"))
    ap.add_argument("--tolerance", type=int, default=3, help="lines apart that still count as one bug")
    ap.add_argument("--timeout", type=int, default=1800, help="seconds per tool")
    ap.add_argument("--ref", help="branch, tag or commit to check out after cloning")
    ap.add_argument("--plain", action="store_true", help="plain Markdown output, no colours")
    ap.add_argument("--any-class", action="store_true",
                    help="match on file and line only, ignoring CWE class (tools often tag one bug with different CWEs)")
    args = ap.parse_args()
    global ANY_CLASS
    ANY_CLASS = args.any_class

    tmp = None
    if Path(args.target).exists():
        repo = Path(args.target).resolve()
    else:
        tmp = Path(tempfile.mkdtemp(prefix="sast-eval-"))
        repo = tmp / "repo"
        clone = ["git", "clone", "--quiet"] + ([] if args.ref else ["--depth", "1"]) + [args.target, str(repo)]
        rc, log = sh(clone, timeout=900)
        if rc != 0:
            sys.exit(f"clone failed: {log}")
        if args.ref:
            sh(["git", "-C", str(repo), "checkout", "--quiet", args.ref])
    rc, commit = sh(["git", "-C", str(repo), "rev-parse", "--short", "HEAD"])
    commit = commit.strip() if rc == 0 else "not a git repo"

    langs = detect_languages(repo)
    ui = TUI(sys.stdout.isatty() and not args.plain and not os.environ.get("NO_COLOR"))
    ui.banner(args.target, commit, ", ".join(f"{k} ({v})" for k, v in langs.items()) or "none found")
    name = re.sub(r"[^A-Za-z0-9._-]+", "-", Path(args.target.rstrip("/")).name.removesuffix(".git")) or "repo"
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    safe_commit = re.sub(r"[^A-Za-z0-9]", "", commit) or "nogit"
    out_dir = (args.out / f"{name}-{safe_commit}-{stamp}").resolve()
    raw = out_dir / "raw"
    raw.mkdir(parents=True, exist_ok=True)

    wanted = [t.strip() for t in args.tools.split(",")] if args.tools else list(ADAPTERS)
    runs = []
    for tool in wanted:
        fn = ADAPTERS.get(tool)
        if not fn:
            runs.append(ToolRun(tool, "skipped", note="unknown tool"))
            continue
        runs.append(ui.run_tool(tool, lambda fn=fn: fn(repo, raw, langs, args)))

    all_findings = [f for r in runs for f in r.findings]
    clusters = cluster(all_findings, args.tolerance)

    truth_scores = {}
    if args.truth:
        truth = load_truth(args.truth)
        for r in runs:
            if r.status == "ok":
                truth_scores[r.tool] = score(r.findings, truth, args.tolerance)

    meta = {"repo": args.target, "commit": commit, "when": stamp,
            "languages": ", ".join(f"{k} ({v})" for k, v in langs.items()) or "none found",
            "tolerance": args.tolerance, "any_class": args.any_class}
    report = build_report(meta, runs, clusters, truth_scores)
    (out_dir / "summary.md").write_text(report + "\n")
    with (out_dir / "findings.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["bug_id", "tool", "rule", "file", "line", "class", "cwes", "severity", "message"])
        for i, c in enumerate(clusters, 1):
            for f in c:
                w.writerow([i, f.tool, f.rule, f.file, f.line, f.vclass,
                            " ".join(map(str, f.cwes)), f.severity, f.message])
    (out_dir / "results.json").write_text(json.dumps({
        "meta": meta, "runs": [{**asdict(r), "findings": len(r.findings)} for r in runs],
        "truth_scores": truth_scores}, indent=2))
    if ui.on:
        for title, headers, rows in report_tables(runs, clusters, truth_scores):
            ui.table(title, headers, rows)
        print("\n " + ui.c(ui.DIM, f"saved to {out_dir}"))
    else:
        print(report)
        print(f"\nSaved to {out_dir}", file=sys.stderr)
    if tmp:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
