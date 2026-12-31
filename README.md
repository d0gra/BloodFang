# BloodFang

A SAST scanner written in [Blood](https://github.com/anomalyco/blood), with its own rule
language, a taint engine for Python and JavaScript, a secrets scanner, SARIF output and a red
terminal interface.

> Status: 0.1, early. Blood itself is pre-alpha (v0.0.28), so expect rough edges.

## Build

```
curl -fsSL https://raw.githubusercontent.com/anomalyco/blood/main/tools/install/install.sh | sh -s -- --version 0.0.28
export PATH="$HOME/.blood/bin:$PATH"
blood build -o bloodfang
blood test src/*.blood          # unit tests
./bloodfang test-rules           # every rule against its bad and good test files
```

## Use

```
./bloodfang scan path/to/repo                       # red full-screen interface on a terminal
./bloodfang scan path/to/repo --format text         # red text report
./bloodfang scan . --format sarif -o bloodfang.sarif
./bloodfang scan . --format json --min-severity high --fail-on critical
./bloodfang rules                                   # list the loaded rules
```

Rules load from `--rules DIR`, then `$BLOODFANG_RULES`, then `./rules`.

In the interface: `j`/`k` or the arrow keys move, `1`/`2` (or Tab) switch between code and
secrets, `g`/`G` jump to the top or end, `q` quits. The detail pane shows the taint path from
source to sink, the fix and the CWE.

## What it finds (30 rules)

| Pack | Rules |
| --- | --- |
| Python (13) | OS command injection, SQL injection, SQL built from formatted text, eval/exec, pickle and friends, unsafe YAML load, path traversal, SSRF, open redirect, Flask debug on, weak hashes, TLS verification off, `mktemp` |
| JavaScript (10) | command injection, eval/Function, SQL injection, DOM XSS, reflected XSS, path traversal, open redirect, SSRF, weak hashes, TLS verification off |
| Secrets (7) | AWS access keys, GitHub tokens, Slack tokens, private keys, Stripe keys, Google API keys, hard-coded passwords |

## How it works

| Part | File | What it does |
| --- | --- | --- |
| Lexer | `src/lexer.blood` | Tokens for Python and JavaScript, with statements split at newlines, `;` and JS blocks |
| Patterns | `src/pattern.blood` | Token-level structural matching: `$X` placeholders, `...`, `"..."`, `f"..."` |
| Rules | `src/rules.blood` | Loads YAML rules and shared source models |
| Engine | `src/engine.blood` | Match rules, taint inside each function (sources, sanitizers, sinks, assignments, f-strings), secrets |
| Scan | `src/scan.blood` | Walks the tree, skips vendored and binary files |
| Output | `src/output.blood` | Text, JSON and SARIF 2.1.0 with code flows |
| Interface | `src/ui.blood` | The red full-screen interface |
| CLI | `src/main.blood` | Commands and options |

Limits today: matching works on tokens, not a full syntax tree, and taint stays inside one
function. Cross-function taint, more languages and framework models are on the roadmap.

## Compare scanners on any repo

```
python3 eval/bloodfang_eval.py https://github.com/OWASP/NodeGoat
python3 eval/bloodfang_eval.py eval/examples/flask-demo --truth eval/examples/flask-demo/truth.csv
```

It runs whichever of BloodFang, Semgrep, Opengrep, CodeQL, Bandit, njsscan, gosec, Bearer and
Trivy are installed, matches findings by file, line and vulnerability class, and prints
comparison tables in red. On the bundled Flask demo BloodFang scores precision 0.83 and
recall 0.80 against the truth file. See `eval/README.md`.

## Docs

- `docs/PLAN.md`: architecture, rule pipeline, what each open-source scanner teaches, evaluation, roadmap
- `docs/TUI.md`: the interface's layout and keys
- `rules/README.md`: how to write a rule

## Roadmap

1. Cross-function taint and framework models (Django, Express, FastAPI).
2. Java and Go packs; TypeScript-specific syntax.
3. Exploit-aware ranking from cvefeed, dependency reachability.
4. MCP server, CI integrations, IaC pack, IDE extension.

## License

GPL-3.0, see `LICENSE`.
