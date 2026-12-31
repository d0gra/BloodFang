import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))

"""Small builder for BloodFang Terraform rules and their test files.

Each check names the resource types it applies to and either a bad setting (a regex
that is a finding inside the block) or a required setting (a regex that must be in
the block). Tests are generated from a sample bad line and a sample good line.
"""
import os
import yaml


class NoAlias(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


RULES = []
MAP = []  # (semgrep id regex, bloodfang id)


def res(*types, kind="resource"):
    return [f'{kind}\\s+"{t}"' for t in types]


def check(rid, title, sev, cwe, headers, msg, fix, bad=None, missing=None, unless=None,
          bad_line="", good_line="", semgrep=(), conf="medium", sample_type=None, kind="resource"):
    hs = headers if any("\\" in h for h in headers) else res(*headers, kind=kind)
    spec = {"blocks": hs, "report": "block"}
    if bad:
        spec["regexes"] = bad if isinstance(bad, list) else [bad]
    if missing:
        spec["missing"] = missing if isinstance(missing, list) else [missing]
    if unless:
        spec["unless_file"] = unless if isinstance(unless, list) else [unless]
    first = sample_type or (headers[0] if "\\" not in headers[0] else None)
    RULES.append({
        "id": rid, "title": title, "severity": sev, "confidence": conf, "cwe": cwe,
        "paths": {"include": ["\\.tf$"]}, "regex": spec, "message": msg, "fix": fix,
        "tests": {"bad": f"tests/bad/{rid}.tf", "good": f"tests/good/{rid}.tf"},
        "_sample": (kind, first, bad_line, good_line, bool(missing), bool(bad)),
    })
    for s in semgrep:
        MAP.append((s, rid))


def plain(rid, title, sev, cwe, regexes, msg, fix, bad_text, good_text, semgrep=(), conf="medium"):
    RULES.append({
        "id": rid, "title": title, "severity": sev, "confidence": conf, "cwe": cwe,
        "paths": {"include": ["\\.tf$", "\\.tf\\.json$", "\\.json$"]},
        "regex": {"regexes": regexes if isinstance(regexes, list) else [regexes]},
        "message": msg, "fix": fix,
        "tests": {"bad": f"tests/bad/{rid}.tf", "good": f"tests/good/{rid}.tf"},
        "_plain": (bad_text, good_text),
    })
    for s in semgrep:
        MAP.append((s, rid))


def write(out_dir, name, header):
    os.makedirs(os.path.join(out_dir, "tests", "bad"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "tests", "good"), exist_ok=True)
    clean = []
    for r in RULES:
        r = dict(r)
        rid = r["id"]
        if "_plain" in r:
            bad_text, good_text = r.pop("_plain")
            bad = "".join(f"# expect: {rid}\n{l}\n" if i == 0 else f"{l}\n" for i, l in enumerate(bad_text.split("\n")))
            open(os.path.join(out_dir, "tests", "bad", f"{rid}.tf"), "w").write(bad)
            open(os.path.join(out_dir, "tests", "good", f"{rid}.tf"), "w").write(good_text + "\n")
        else:
            kind, typ, bad_line, good_line, has_missing, has_bad = r.pop("_sample")
            head = f'{kind} "{typ}" "example" {{'
            nested = not r["regex"]["blocks"][0].startswith(("resource", "data", "provider"))
            if has_bad and bad_line and nested:
                bad = f'{head}\n  name = "example"\n  # expect: {rid}\n  {bad_line}\n}}\n'
            elif has_bad and bad_line:
                bad = f'# expect: {rid}\n{head}\n  name = "example"\n  {bad_line}\n}}\n'
            else:
                bad = f'# expect: {rid}\n{head}\n  name = "example"\n}}\n'
            good = f'{head}\n  name = "example"\n  {good_line}\n}}\n' if good_line else f'{head}\n  name = "example"\n}}\n'
            open(os.path.join(out_dir, "tests", "bad", f"{rid}.tf"), "w").write(bad)
            open(os.path.join(out_dir, "tests", "good", f"{rid}.tf"), "w").write(good)
        clean.append(r)
    with open(os.path.join(out_dir, name), "w") as fh:
        fh.write(header)
        fh.write(yaml.dump({"rules": clean}, Dumper=NoAlias, sort_keys=False, width=220))
