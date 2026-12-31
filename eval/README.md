# BloodFang evaluation runner

`bloodfang_eval.py` scans one git repo with every installed SAST scanner, BloodFang
included, matches their findings and prints a comparison table in a red terminal
interface (plain Markdown when piped, with `NO_COLOR`, or with `--plain`).
It uses only the Python standard library (3.9+).

## Run it

```
python3 bloodfang_eval.py https://github.com/OWASP/NodeGoat
python3 bloodfang_eval.py ./some/local/repo --truth truth.csv
python3 bloodfang_eval.py <git-url> --tools bloodfang,semgrep,bandit --ref v1.2.0
```

Options:

| Option | What it does |
| --- | --- |
| `--truth FILE` | CSV of known bugs (`file,line,cwe`, optional `end_line`, `note`). Adds precision, recall and F1. |
| `--tools a,b` | Only these scanners. Default: all, skipping any not installed. |
| `--tolerance N` | Lines apart that still count as the same bug (default 3). |
| `--any-class` | Match on file and line only. Use when tools tag one bug with different CWEs. |
| `--ref REF` | Branch, tag or commit to check out after cloning. |
| `--timeout S` | Seconds allowed per scanner (default 1800). |
| `--out DIR` | Where results go (default `results/`). |
| `--plain` | Plain Markdown output, no colours. |

Each run writes `results/<repo>-<commit>-<time>/` with `summary.md` (the
tables), `findings.csv` (every finding with a shared bug id), `results.json`
and `raw/` (each scanner's own output).

## Scanners it knows

| Name | Needs | Notes |
| --- | --- | --- |
| `bloodfang` | `BLOOD_SAST_CMD`, or `bloodfang` on PATH | Rules come from `BLOODFANG_RULES` or the repo's `rules/`. A custom template may use `{repo}`, `{out}` and `{rules}`, e.g. `bloodfang scan {repo} --rules {rules} --format sarif -o {out}` |
| `semgrep` | `semgrep` | Rules from `SEMGREP_CONFIG` (default `p/default`, downloaded from the registry). |
| `opengrep` | `opengrep` | Set `OPENGREP_CONFIG` to a rules path. |
| `codeql` | `codeql` CLI | Python, JS/TS, Go and Ruby (no build step). Free only for open-source code. |
| `bandit` | `bandit` | Python. |
| `njsscan` | `njsscan` | Node.js. |
| `gosec` | `gosec` | Go. |
| `bearer` | `bearer` | Several languages. |
| `trivy` | `trivy` | Dependencies, secrets and IaC. `TRIVY_SCANNERS` picks which (default `vuln,secret,misconfig`); if its vulnerability database can't be downloaded it reruns without `vuln`. Findings are classed `vulnerable-dependency`, `hardcoded-secret` or `iac-misconfig`. Install a version newer than 0.69.4 (that release was malicious). |

To add a scanner, write a function that returns a `ToolRun` and add it to
`ADAPTERS`. If the scanner writes SARIF, `_simple_sarif_tool` does most of it.

## How matching works

Every finding is reduced to tool, rule, file (relative to the repo), line,
CWE list and a vulnerability class. Classes group neighbouring CWEs (77 and
78 are both command injection). Two findings are the same bug when they are
in the same file, within `--tolerance` lines, and in the same class (or
either has no CWE). Edit `CWE_CLASSES` to change the grouping.

## Try it

```
python3 bloodfang_eval.py examples/flask-demo --truth examples/flask-demo/truth.csv
```

(`examples/flask-demo` is a plain folder, so no commit is shown.)
