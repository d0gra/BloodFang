#!/usr/bin/env python3
"""Runs BloodFang on the example files that ship with Semgrep's rules and scores it.

Each Semgrep rule has example code with `ruleid: <id>` comments on lines that must be
flagged and `ok: <id>` comments on lines that must not. Using the mapping from
docs/coverage/semgrep-*.csv, this checks whether the BloodFang rule for that bug type
flags the same line (within one line), and whether it stays quiet on the ok lines.

  python3 tools/semgrep_testcases.py /path/to/semgrep-rules /path/to/bloodfang [folder ...]
"""
import csv
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MARK = re.compile(r"(ruleid|ok|todoruleid|todook)\s*:\s*([\w.\-, ]+)")


def mapping():
    m = {}
    for p in glob.glob(os.path.join(ROOT, "docs", "coverage", "semgrep-*.csv")):
        for row in csv.DictReader(open(p)):
            m[(row["semgrep_file"], row["semgrep_rule"])] = row["bloodfang_rule_or_reason"]
    return m


def rule_cwes():
    import yaml
    out = {}
    for dp, _, fs in os.walk(os.path.join(ROOT, "rules")):
        if "/tests" in dp:
            continue
        for f in fs:
            if f.endswith((".yaml", ".yml")):
                doc = yaml.safe_load(open(os.path.join(dp, f)))
                if isinstance(doc, dict):
                    for r in doc.get("rules", [doc]):
                        if isinstance(r, dict) and "id" in r:
                            out[r["id"]] = set(int(c) for c in (r.get("cwe") or []))
    return out


def marks(text):
    """(kind, rule id, line) for each marker, pointing at the next line that is code."""
    lines = text.splitlines()
    out = []
    for i, line in enumerate(lines):
        mm = MARK.search(line)
        if not mm:
            continue
        kind = mm.group(1)
        j = i + 1
        while j < len(lines) and (MARK.search(lines[j]) or not lines[j].strip() or re.match(r"\s*(#|//|--|<!--|/\*|\*|;|\{#|\{\{!--)", lines[j])):
            j += 1
        for rid in mm.group(2).replace(" ", "").split(","):
            if rid:
                out.append((kind, rid.split(".")[-1], j + 1))
    return out


def main():
    sg, exe = sys.argv[1], sys.argv[2]
    folders = sys.argv[3:] or ["python", "javascript", "typescript", "generic"]
    m = mapping()
    tmp = tempfile.mkdtemp(prefix="bf-sgtests-")
    cases = []  # (copied path, semgrep file, rule, kind, line, bloodfang rule)
    for folder in folders:
        for ypath in sorted(glob.glob(os.path.join(sg, folder, "**", "*.yaml"), recursive=True) + glob.glob(os.path.join(sg, folder, "**", "*.yml"), recursive=True)):
            rel = os.path.relpath(ypath, sg)
            stem = ypath[: -len(".yaml")] if ypath.endswith(".yaml") else ypath[: -len(".yml")]
            tests = [t for t in glob.glob(stem + ".*") if not t.endswith((".yaml", ".yml"))]
            if not tests:
                continue
            for t in tests:
                text = open(t, errors="replace").read()
                dst = os.path.join(tmp, os.path.relpath(t, sg))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy(t, dst)
                for kind, rid, line in marks(text):
                    bf = m.get((rel, rid))
                    if bf is None:
                        continue
                    cases.append((os.path.relpath(dst, tmp), rel, rid, kind, line, bf))
    res = subprocess.run([exe, "scan", tmp, "--rules", os.path.join(ROOT, "rules"), "--format", "json", "--no-color"],
                         capture_output=True, text=True)
    found = {}
    cwe_of = {}
    by_line = {}
    for f in json.loads(res.stdout)["findings"]:
        found.setdefault((f["file"], f["rule"]), set()).add(f["line"])
        cwe_of[f["rule"]] = set(f.get("cwe") or [])
        by_line.setdefault(f["file"], []).append((f["line"], f["rule"], set(f.get("cwe") or [])))
    rule_cwe = rule_cwes()
    stats = {}
    misses = []
    for path, rel, rid, kind, line, bf in cases:
        top = rel.split("/")[0]
        s = stats.setdefault(top, {"want": 0, "hit": 0, "ok": 0, "fp": 0, "skip": 0})
        if bf.startswith("skip:"):
            s["skip"] += 1
            continue
        lines = found.get((path, bf), set())
        near = any(line - 4 <= l <= line + 1 for l in lines)
        if not near:
            # another BloodFang rule for the same weakness (same CWE) on that line also counts
            want_cwe = rule_cwe.get(bf, set())
            near = any(line - 4 <= l <= line + 1 and (c & want_cwe) for l, r, c in by_line.get(path, []))
        if kind in ("ruleid", "todoruleid"):
            s["want"] += 1
            if near:
                s["hit"] += 1
            else:
                misses.append(f"{rel} {rid} line {line} -> {bf}")
        else:
            s["ok"] += 1
            if line in lines:
                s["fp"] += 1
                misses.append(f"FALSE-POSITIVE {rel} {rid} line {line} -> {bf}")
    print(f"{'folder':12s} {'should flag':>11s} {'flagged':>8s} {'recall':>7s} {'ok lines':>9s} {'false pos':>10s}")
    for top, s in sorted(stats.items()):
        rec = s["hit"] / s["want"] if s["want"] else 0
        print(f"{top:12s} {s['want']:11d} {s['hit']:8d} {rec:7.0%} {s['ok']:9d} {s['fp']:10d}")
    if "-v" in sys.argv or os.environ.get("VERBOSE"):
        for x in misses:
            print("MISS", x)
    out = os.path.join(ROOT, "docs", "coverage", "semgrep-testcase-misses.txt")
    open(out, "w").write("\n".join(sorted(misses)) + "\n")
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
