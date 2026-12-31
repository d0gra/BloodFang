# BloodFang

A fast SAST scanner written in [Blood](https://github.com/anomalyco/blood), with its own rule
language, a taint engine, exploit-aware ranking from cvefeed, and a red terminal interface.

> Status: early. The plan, rule format, first rules, TUI design and the evaluation runner are
> here. The Blood engine is the next step (Phase 0 spike in `docs/PLAN.md`).

## What's here

| Path | What it is |
| --- | --- |
| `docs/PLAN.md` | Architecture, rule pipeline, what each open-source scanner teaches, evaluation, roadmap, risks |
| `docs/TUI.md` | Design of the red terminal interface: layout, panes, keys |
| `rules/` | Rule format and the first rules, each with vulnerable and safe test files |
| `eval/` | `bloodfang_eval.py`: runs BloodFang and other scanners on any git repo and compares them |
| `src/` | The Blood engine (coming next) |

## Compare scanners on any repo

```
python3 eval/bloodfang_eval.py https://github.com/OWASP/NodeGoat
python3 eval/bloodfang_eval.py eval/examples/flask-demo --truth eval/examples/flask-demo/truth.csv
```

It runs whichever of BloodFang, Semgrep, Opengrep, CodeQL, Bandit, njsscan, gosec, Bearer and
Trivy are installed, matches findings by file, line and vulnerability class, and prints
comparison tables in red. See `eval/README.md`.

## Roadmap

1. Phase 0: parse Python and JavaScript in Blood, fuzz the parser, one rule end to end.
2. Phase 1: Python and JS/TS, structural matcher, taint inside functions, secrets, ~60-100 rules, SARIF, TUI.
3. Phase 2: cross-function taint, framework models, Java and Go.
4. Phase 3: cvefeed enrichment, dependency reachability, MCP server, CI integrations.
5. Phase 4: more languages, IaC pack, IDE extension.

## License

GPL-3.0, see `LICENSE`.
