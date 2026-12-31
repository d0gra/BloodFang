#!/usr/bin/env python3
"""Checks every secret rule against a sample it should catch.

Secret rules have no committed test files, so the repository holds no realistic keys.
Instead this script builds one sample per rule from the rule's own regex, at run time,
writes them to a temporary folder, scans it with BloodFang and checks each rule fired.

  python3 tools/test_secret_rules.py [path/to/bloodfang]
"""
import json
import os
import random
import re
import subprocess
import sys
import tempfile

try:
    import re._parser as sre_parse  # Python 3.11+
    import re._constants as C
except ImportError:  # pragma: no cover
    import sre_parse
    import sre_constants as C

import yaml

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
rng = random.Random(7)


def pick(chars):
    return rng.choice(chars)


def gen(parsed):
    out = []
    for op, av in parsed:
        if op == C.LITERAL:
            out.append(chr(av))
        elif op == C.NOT_LITERAL:
            out.append("a" if chr(av) != "a" else "b")
        elif op == C.ANY:
            out.append("a")
        elif op == C.IN:
            chars = []
            neg = False
            for o, a in av:
                if o == C.NEGATE:
                    neg = True
                elif o == C.LITERAL:
                    chars.append(chr(a))
                elif o == C.RANGE:
                    lo, hi = a
                    chars += [chr(c) for c in range(lo, hi + 1)]
                elif o == C.CATEGORY:
                    if a == C.CATEGORY_DIGIT:
                        chars += list("0123456789")
                    elif a == C.CATEGORY_SPACE:
                        chars.append(" ")
                    elif a == C.CATEGORY_WORD:
                        chars += list("abcdefghijklmnopqrstuvwxyz0123456789")
            if neg:
                chars = [c for c in "qwertzuiop1234" if c not in chars]
            good = [c for c in chars if c.isalnum()] or chars
            out.append(pick(good))
        elif op in (C.MAX_REPEAT, C.MIN_REPEAT):
            lo, hi, sub = av
            n = lo if lo > 0 else (1 if hi > 0 else 0)
            if hi == C.MAXREPEAT and lo == 0:
                n = 0
            for _ in range(n):
                out.append(gen(sub))
        elif op == C.SUBPATTERN:
            out.append(gen(av[-1]))
        elif op == C.BRANCH:
            out.append(gen(av[1][0]))
        elif op == C.AT:
            pass
        elif op == C.CATEGORY:
            out.append({C.CATEGORY_DIGIT: "5", C.CATEGORY_SPACE: " "}.get(av, "a"))
        elif op in (C.ASSERT, C.ASSERT_NOT, C.GROUPREF):
            pass
    return "".join(out)


def sample(rx):
    rx = re.sub(r"\(\?i\)", "", rx)
    s = gen(sre_parse.parse(rx, re.IGNORECASE))
    return s


def main():
    exe = sys.argv[1] if len(sys.argv) > 1 else "bloodfang"
    rules = []
    for dp, _, fs in os.walk(os.path.join(ROOT, "rules", "secrets")):
        for f in fs:
            if f.endswith(".yaml"):
                doc = yaml.safe_load(open(os.path.join(dp, f)))
                rules += doc.get("rules", [doc]) if isinstance(doc, dict) else []
    tmp = tempfile.mkdtemp(prefix="bf-secret-test-")
    want = {}
    for i, r in enumerate(rules):
        spec = r.get("secret") or {}
        rxs = spec.get("regexes") or ([spec["regex"]] if "regex" in spec else [])
        if not rxs:
            continue
        s = sample(rxs[0])
        path = os.path.join(tmp, f"s{i:03d}.txt")
        open(path, "w").write("x = 1\n" + s + "\n")
        want[os.path.basename(path)] = r["id"]
    res = subprocess.run([exe, "scan", tmp, "--rules", os.path.join(ROOT, "rules"), "--format", "json", "--no-color"],
                         capture_output=True, text=True)
    data = json.loads(res.stdout)
    got = {}
    for f in data["findings"]:
        got.setdefault(os.path.basename(f["file"]), set()).add(f["rule"])
    fail = 0
    for fn, rid in sorted(want.items()):
        if rid not in got.get(fn, set()):
            fail += 1
            print(f"FAIL  {rid}: its own sample was not caught ({open(os.path.join(tmp, fn)).read().splitlines()[1][:60]}...)")
    print(f"{len(want) - fail} passed, {fail} failed")
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
