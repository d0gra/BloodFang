# BloodFang plan

Last updated Dec 31, 2026.

## Summary

Build a Blood-native scanner with its own rule language and engine, start with Python and JavaScript/TypeScript, and write every rule from scratch after studying how the main open-source scanners (Semgrep, CodeQL, Pysa, Sonar, Bandit and others) catch the same bugs. One runner script measures the Blood scanner against those tools on any git repo.

- **Product boundary:** the shipped scanner has its own rule IDs, messages, format and engine. No runtime dependency on, bundled copy of, or mention of any other scanner.
- **Rules come from study, not copying.** The scanner repos are read for vulnerability classes, sources and sinks, framework coverage and false-positive tricks, then rules are written and tested in your own format.
- **Differentiator:** exploit-aware findings. Each finding is ranked using CVE, known-exploited and exploit data from cvefeed, and new rules are mined from real CVE fix commits.
- **Biggest risk:** Blood is pre-alpha (v0.0.26, Dec 28, 2026) and its ownership checker is not yet sound. A scanner parses untrusted code, so parsing gets sandboxed and fuzzed from day one.

## Blood today

Blood already has most of the building blocks a scanner needs, but several key ones are unproven for this job. Anomaly released v0.0.19 on Dec 22, 2026 and v0.0.26 on Dec 28, 2026, under the MIT license.

| Need | What Blood offers | Fit |
| --- | --- | --- |
| Parsing source code | `pkg/tree_sitter` (incremental parser runtime), `pkg/grammar`, and a Python parser rewrite that ran about 1.5x faster than the original | Promising. Whether it loads the standard tree-sitter grammars is not yet confirmed |
| Rule files | `pkg/yaml` (YAML 1.2.2, no FFI), `pkg/toml` | Good |
| Regex in rules | `pkg/regex`, pure Blood, scans without allocating | Good |
| Parallel scanning | Structured concurrency: `Task`, `Channel`, `Shared`, all checked by the compiler | Good |
| Output (SARIF, JSON) | `std.json`; no SARIF package | Write a SARIF emitter (small job) |
| File walking | `pkg/walk`, the walker behind `bgrep` | Good |
| Native binary and WebAssembly | Both from one build; `wasm32` needs `wasm-ld` | Good, enables an in-browser and sandboxed mode |
| Calling C code | Allowed with `allow_ffi: true`; runs with full process rights; syntax not well documented | Workable for a C parser, but not a sandbox |
| AI-agent integration | `pkg/mcp`, `pkg/jsonrpc` | Good for an MCP server mode |
| Platforms | macOS 15+ on Apple Silicon, Linux x86-64 and arm64; Windows experimental | Windows CI users are a gap |

Sources: [Blood repository](https://github.com/anomalyco/blood), [v0.0.26 release notes](https://ai-tldr.dev/releases/anomalyco-blood-0-0-26/), [package collection](https://graphify.com/playground/anomalyco/blood/Blood_Package_Collection.md) (third-party mirror), [deep dive](https://essamamdani.com/blog/blood-programming-language-deep-dive-2026).

## Architecture

The engine is six stages in a straight line, and every rule reaches it in the scanner’s own format after research, writing and testing.

```
 rule side (offline)                     engine (shipped)
 ───────────────────                     ────────────────
 open-source scanner repos               1 parser layer      (tree-sitter, WASM sandbox)
   │                                      │
   ▼                                     2 normalized syntax tree
 research notes, own rules, tests         │
   │                                     3 pattern matcher  ◄──┐
   ▼                                      │                    │
 rule packs (own format) ─────────────────┼────────────────────┘
                                         4 IR + taint engine ◄─ rule packs
                                          │
 cvefeed data (CVEs, KEV, exploits) ───► 5 findings + enrichment
                                          │
                                         6 output: TUI, SARIF, JSON, MCP
```

1. **Parser layer.** Use tree-sitter grammars (mostly MIT) for breadth. First check whether `pkg/tree_sitter` loads standard grammars; if not, call the C runtime through a thin FFI shim. Run parsing inside the WebAssembly build so a crash or memory bug on hostile input stays contained. Keep hand-written Blood parsers as the long-term path for the top languages.
2. **Normalized syntax tree.** Map each language’s tree onto one shared node set (call, assignment, member access, literal, function, import, return) while keeping the original node and its exact source position. Rules then mostly work across languages.
3. **Pattern matcher.** Structural patterns written as code with placeholders: `$X` binds any expression, `...` skips any sequence, plus `not`, `inside` and regex filters on bound values. Patterns compile once into match plans indexed by root node kind, and files are scanned in parallel tasks.
4. **IR and taint engine.** Lower each function to a control flow graph in a simple three-address form. Start with taint inside one function (sources, sinks, sanitizers, propagators), then add function summaries for calls across functions and files. Framework knowledge (Flask, Django, Express) lives in model files, not in the engine.
5. **Findings and enrichment.** Remove duplicates, give each finding a stable fingerprint for baselines and suppressions, attach CWE and OWASP tags, then link them to CVE and exploit data from cvefeed.
6. **Output.** SARIF 2.1.0 for code-scanning dashboards, JSON, readable terminal output, CI annotations, and an MCP server mode so coding agents can scan their own output.

## Rule format

Rules are YAML files in the scanner’s own schema, with tests living beside each rule so every rule proves itself in CI. YAML is a proven choice for rule authors, and Blood’s `pkg/yaml` parses it with no C code.

```yaml
id: py.injection.os-command
title: User input reaches a shell command
severity: high          # critical, high, medium, low, info
confidence: medium      # how often a hit is a real bug
languages: [python]
cwe: [78]
owasp: [A03]
taint:
  sources: { model: python.web.request-input }
  sinks:
    - pattern: subprocess.$FN(..., shell=True, ...)
    - pattern: os.system($CMD)
  sanitizers:
    - pattern: shlex.quote($X)
message: Input from $SOURCE reaches a shell at $SINK.
fix: Pass the command as a list and drop shell=True.
tests:
  bad:  tests/os-command/bad.py
  good: tests/os-command/good.py
```

- **Two kinds of rule.** `match` rules are a single structural pattern with filters. `taint` rules name sources, sinks, sanitizers and propagators, each written as patterns.
- **Models are separate from rules.** A model such as `python.web.request-input` lists every way a framework hands user input to code. Many rules share one model, so adding a framework fixes many rules at once.
- **Rule IDs use your own namespace** (language, category, name). They never reuse an ID from another tool.
- **Packs are versioned and signed.** A pack is a folder of rules, models and tests with a manifest. Signing lets a paid pack be checked offline.
- **The schema stays small.** Anything a rule can’t say in this format goes into the engine as a named, tested check, not into an ever-growing rule syntax.

## Rule pipeline

Every shipped rule is written in the scanner’s own format after studying how the existing open-source scanners handle the same bug, and no rule ships until it passes its own tests and the evaluation runner.

1. **Read the scanner repos.** Go through each repo in the next section and write one research note per vulnerability class: CWE, languages, the APIs that bring in user input, the dangerous APIs, the functions that make data safe, the frameworks covered, and how each tool keeps false positives down.
2. **Merge into a coverage map.** One table of vulnerability class by language, showing which scanners catch it and where none do. Gaps that no scanner covers well are the first places to stand out.
3. **Write the rule.** Write it in your schema with your own ID, title, message, severity and confidence. An AI agent can draft rules from the research notes, with a person reviewing.
4. **Write tests next to it.** Vulnerable and safe example files for every rule, including the false-positive cases from the research note.
5. **Measure before shipping.** Run the evaluation runner on the benchmark repos. A rule that misses its own test bugs, or adds noise on real projects, goes back to step 3.
6. **Mine CVE fixes.** For CVEs in cvefeed with a public fix commit, compare the vulnerable and fixed code to draft a rule that would have caught it. The same before-and-after pairs become evaluation data.

Licenses: the plan takes ideas and facts from these repos, not their rule files or code, so no rule set is off limits for study. One practical limit applies to running some tools in evaluation, covered there.

## What the scanner repos teach

Semgrep’s rules, CodeQL’s queries and Pysa’s models teach the most for a Python and JavaScript/TypeScript start, and the rest each add one strong idea. The table is in reading order for the MVP.

| # | Repo | Languages | Rule format | What to take from it |
| --- | --- | --- | --- | --- |
| 1 | Semgrep rules | 30+ | YAML patterns with placeholders, plus a taint mode | The widest catalog of rules per framework; how `pattern-inside` and `pattern-not` cut false positives; a rule format close to yours |
| 2 | CodeQL queries | Python, JS/TS, Java, Go, C/C++, C#, Ruby, Swift | QL queries on a dataflow library, plus library models as YAML data | Framework models of sources, sinks and sanitizers; how dataflow crosses functions; help pages with good and bad examples |
| 3 | Pysa | Python | Model stub files plus a taint config | A matrix of which input kinds may reach which sink kinds; models for Django, Flask and the standard library; filtering findings by features |
| 4 | Sonar analyzers | Python, JS/TS, Java and more | Checks written in Java, plus rule metadata | The split between real vulnerabilities and “hotspots” that need a human look; rule pages that explain why, with compliant and noncompliant code |
| 5 | Bandit | Python | Python plugins on the syntax tree | A compact list of risky Python APIs; rating each finding on both severity and confidence; inline suppression comments |
| 6 | Globstar | Python, JS/TS | YAML with tree-sitter queries, or Go | The design closest to your engine: tree-sitter queries as rules |
| 7 | ESLint security plugins and tsec | JS/TS | Lint rules in JavaScript or TypeScript | DOM XSS sinks, risky Node APIs, and checks that use TypeScript types to avoid false alarms |
| 8 | njsscan | Node.js | Semgrep-style patterns plus regex | Express- and Node-specific rules |
| 9 | Bearer | Go, Java, JS/TS, PHP, Python, Ruby | YAML pattern rules | Rules that follow personal data, such as emails and health data, into logs and third parties |
| 10 | Joern | C/C++, Java, JS, Python | Scala queries on a code property graph | One graph that joins syntax, control flow and data flow, which is a model for your IR |
| 11 | Trail of Bits rules | Go, Python, Rust and more | Semgrep-style YAML | Narrow, low-noise rules drawn from real security audits |
| 12 | Later languages: gosec, Find Security Bugs, SpotBugs, PMD, Brakeman, Psalm, Infer | Go, Java, Ruby, PHP, C/C++ | Mixed | Brakeman’s Rails models, Psalm’s taint annotations, Find Security Bugs’ Java sink lists, Infer’s scanning of only what changed |

The research notes, not this table, carry the detail. Phase 1 covers the top 8 for Python and JS/TS; later languages wait for Phase 2.

### Trivy, and how far the scope should grow

Trivy covers three things a code scanner usually doesn’t: secrets, vulnerable dependencies and infrastructure-as-code misconfigurations. Each teaches a different lesson.

- **Secrets.** Each rule is an ID, category, title, severity and regex, plus optional keywords, a file-path filter and allow rules. Keywords are checked with a quick string search before any regex runs, which keeps scans fast. Allow rules (for example, skip Markdown files or known example keys) are its main tool against false positives.
- **Dependencies.** It reads lockfiles and installed OS packages, then matches each package and version against its own vulnerability database, built from sources such as NVD, GitHub advisories and Linux distribution advisories. Version comparison follows each ecosystem’s own rules.
- **IaC misconfigurations.** Checks are written in Rego and live in a separate checks repo, grouped by cloud provider and service, Docker and Kubernetes. Terraform, CloudFormation and ARM templates are first converted into one shared cloud model, so a single check (“storage bucket is public”) covers all three formats. Dockerfiles, Kubernetes manifests and Helm charts are scanned too.
- **A warning as well as a lesson.** In March 2026, attackers published a malicious Trivy v0.69.4 and hijacked its GitHub Action tags to steal CI secrets. A scanner runs inside CI next to secrets, so signed, immutable releases and pinned versions matter for the Blood scanner from its first release.

| Area | Add to the Blood scanner? | When | Why |
| --- | --- | --- | --- |
| Secrets | Yes | MVP | Cheap to build with keyword prefilters and regex, runs on every file, and every buyer expects it |
| Dependencies | Yes, using cvefeed rather than a new database | Phase 3 | cvefeed already matches packages through OSV. Your edge is reachability: whether code actually calls the vulnerable function |
| IaC misconfigurations | Later, as a separate pack | Phase 4 | Needs new parsers (HCL, YAML, Dockerfile) and a shared cloud model, which would slow the code-scanning MVP |

Sources: [Trivy security advisory](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23), [Aqua’s account of the attack](https://www.aquasec.com/blog/trivy-supply-chain-attack/), [misconfiguration docs](https://trivy.dev/docs/dev/scanner/misconfiguration/), [secret scanning docs](https://trivy.dev/docs/dev/scanner/secret/), [checks repo](https://github.com/aquasecurity/trivy-checks).

## Evaluation

One runner script scans any git repo with every installed scanner, the Blood scanner included once it exists, and prints a comparison table. A first working version is at `blood-sast/eval/run_eval.py` in the project files, with a README.

### How the runner works

1. **Get the code.** Takes a git URL (shallow clone, optional `--ref`) or a local path, and records the commit.
2. **Run what’s installed.** Adapters for Blood, Semgrep, Opengrep, CodeQL, Bandit, njsscan, gosec, Bearer and Trivy. Trivy’s findings are labelled as dependency, secret or IaC findings so they aren’t mixed up with code bugs. Each runs only if installed and only on languages present. The Blood slot reads a command from `BLOOD_SAST_CMD`, and its only contract is to write SARIF 2.1.0.
3. **Normalize.** Every tool’s output becomes one shape: tool, rule, file path relative to the repo, line, CWE list and vulnerability class. SARIF is read directly; Bandit’s JSON is converted.
4. **Match across tools.** Findings are the same bug when they are in the same file, within 3 lines (adjustable), and in the same vulnerability class. Classes group neighbouring CWEs, so CWE-77 and CWE-78 both count as command injection. The any-class option matches on file and line alone.
5. **Score and save.** Prints Markdown tables and saves `summary.md`, `findings.csv`, `results.json` and each tool’s raw output.

### Metrics

| Metric | Meaning | Needs ground truth |
| --- | --- | --- |
| Bugs found and missed | Known bugs a tool reported, and ones it didn’t | Yes |
| Precision | Share of a tool’s findings that are real bugs | Yes |
| Recall | Share of known bugs the tool found | Yes |
| F1 | One number that balances precision and recall | Yes |
| Distinct bugs and only-this-tool | Bugs after merging duplicates, and bugs no other tool reported | No |
| Overlap | How many bugs each pair of tools both report | No |
| By vulnerability class | Distinct bugs per class per tool | No |
| Time | Wall-clock seconds per tool | No |

Ground truth is a CSV with `file,line,cwe` per known bug (optional `end_line` and `note`). Precision only means something when the truth file lists every real bug in the repo, so the scored set is kept small and fully reviewed.

### Benchmark set

- **Python:** OWASP PyGoat (Django) and a small Flask app with planted bugs.
- **JavaScript/TypeScript:** OWASP Juice Shop and OWASP NodeGoat.
- **Java, for Phase 2:** OWASP Benchmark, which ships an expected-results file that maps straight to the truth CSV.
- **CVE replay:** commits from just before real CVE fixes, taken from cvefeed. The fixed lines become the truth file, so this set grows with the feed and shows recall on bugs that actually happened.
- **Noise check:** a few popular, well-maintained projects with no known open bugs. Every finding there is likely a false positive, which shows how noisy each tool is.

### First test run

On a 39-line Flask file with 5 planted bugs, Bandit found the shell command, SQL string and pickle bugs, and missed the path traversal. It did flag Flask debug mode, but under CWE-94 rather than CWE-489, so strict matching counted it as a miss plus a false alarm. Two more warnings sat on import lines. Strict scoring gave precision 0.50 and recall 0.60; with `--any-class`, which matches on file and line only, it rose to 0.67 and 0.80. Semgrep was installed but couldn’t download its rules from the test machine, and the report showed that cleanly. The Blood row reads “not installed” until the scanner exists.

The lesson for the runner: tools often tag the same bug with different CWEs, so reports should show both strict and file-and-line scores.

Running limits: CodeQL’s CLI is free only on open-source code, so the benchmark repos are fine but private customer code needs a paid GitHub license. Sonar needs a running SonarQube server, so it has no adapter yet.

## Phased roadmap

Start with a two-week spike that proves Blood can parse real code safely, then an MVP for Python and JavaScript/TypeScript. Each phase ends at a gate, and the next phase starts only once the gate is met. Durations are rough estimates for one or two engineers working with AI help.

| Phase | Scope | Gate to move on |
| --- | --- | --- |
| 0. Spike (about 2 weeks) | Parse Python and JavaScript in Blood, through `pkg/tree_sitter` or a C shim. Build a tiny matcher for one rule. Fuzz the parser. | 10,000 real files parse with no crash, at a speed you accept. Decide the parser path. |
| 1. MVP (about 6 to 8 weeks) | Python and JS/TS. Normalized tree, structural matcher, taint inside a function, about 60 to 100 rules written from the scanner-repo research, secret scanning, SARIF and JSON output, CLI, rule test runner. | Finds the planted bugs in a set of known-vulnerable demo apps, with a false-positive rate you’d show a customer. |
| 2. Depth (about 8 to 12 weeks) | Taint across functions and files, Flask, Django and Express models, Java and Go, research notes covering the top CWE classes per language, baselines and suppressions. | Results on standard benchmark suites published internally; scan time on a large repo within target. |
| 3. Product (about 6 weeks) | cvefeed enrichment, dependency check with reachability, MCP server, WebAssembly playground, GitHub and GitLab CI integrations, signed paid packs. | First design partners using it in CI. |
| 4. Breadth (ongoing) | More languages, an IaC misconfiguration pack, IDE extension, incremental scans of changed files, suggested fixes, rules mined from CVE fixes. | Driven by customer demand. |

## Blood-specific risks

The biggest risk is that a security scanner reads hostile code, and Blood’s memory checker still accepts some unsafe programs. Every other risk is about an immature toolchain and can be managed.

| Risk | Effect on the scanner | Mitigation |
| --- | --- | --- |
| Ownership checker accepts some unsafe programs | A crafted source file could crash the scanner or worse, inside a customer’s CI | Parse inside the WebAssembly build, fuzz every parser continuously, set time and memory limits per file |
| C code via FFI runs with full process rights | A bug in the C tree-sitter runtime or a grammar is not contained | Prefer pure-Blood parsing; keep any C behind the WebAssembly sandbox |
| `std.Map` uses an unseeded hash | Code full of colliding identifiers could slow scans to a crawl | Use `std.SecureMap` for anything keyed by names from scanned code |
| No backward compatibility before 1.0 | Upgrades break code; one release already did | Pin the compiler version per project; budget time each release; use `blood rewrite` |
| Windows support is experimental | Windows CI and developer machines are a gap | Ship Linux and macOS first; offer a WebAssembly or container build for Windows |
| Young ecosystem, few Blood engineers | Hiring is hard and libraries may be missing | Keep the rule format and conversion tool language-neutral; keep a fallback plan to port the engine core if Blood stalls |
| Unproven at this workload | Speed and memory for large repositories are unknown | Measure in the Phase 0 spike before committing |

## CVE tie-in and positioning

The cvefeed data turns this from one more pattern scanner into an exploit-aware one, which is the clearest reason for a buyer to pick it.

- **Rank findings by real-world risk.** Each finding carries a CWE. Link it to recent CVEs of the same class, whether any are on the known-exploited list, and whether public exploit code exists, and use that to sort the list.
- **Check dependencies with reachability.** Read lockfiles, check versions against cvefeed’s dependency check, then use the scanner’s own call graph to tell whether the vulnerable function is actually called. “Vulnerable, reachable and exploited in the wild” goes to the top.
- **Grow rules from CVE fixes.** As described in the conversion pipeline, each fix commit can become a rule, so coverage grows with the feed.
- **Scan AI-written code.** An MCP server mode lets coding agents check their own output before it lands, which fits both Blood’s pitch and your AI-stack coverage in cvefeed.

Positioning, in one line: a single small binary, also runnable in the browser, that tells you which code findings attackers are actually exploiting. Pricing could follow an open engine with free basic rules and paid packs, or a fully closed product; that choice is an open question below.

## Open questions

1. Are Python and JavaScript/TypeScript the right first two languages, or do your customers need Java or Go first?
2. Should an AI agent write the research notes from the scanner repos, with you reviewing, or do you want to read the top repos yourself first?
3. Which benchmark repos matter most to you? Adding a customer-style codebase would make the comparison more convincing.
4. Should the runner also track memory use and scan time on a large repo, for speed claims against other tools?
5. Will the engine be open source with paid rule packs, or a fully closed product?
6. What will the scanner be called? Its rule ID namespace and branding depend on it.
7. Should cvefeed enrichment be in the MVP, or wait for Phase 3?
8. Who is the first buyer: developers adding it to CI, or security teams at larger companies?
9. How committed are you to Blood if the Phase 0 spike shows parsing problems? A fallback language for the engine core would change the plan.
