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
python3 tools/test_secret_rules.py ./bloodfang   # every secret rule against a generated sample
```

## Use

```
./bloodfang scan path/to/repo                       # red full-screen interface on a terminal
./bloodfang scan path/to/repo --format text         # red text report
./bloodfang scan . --format sarif -o bloodfang.sarif
./bloodfang scan . --format json --min-severity high --fail-on critical
./bloodfang scan . --include-tests --include-vendored # also scan test code and copied libraries
./bloodfang rules                                   # list the loaded rules
```

Rules load from `--rules DIR`, then `$BLOODFANG_RULES`, then `./rules`.

By default a scan leaves out test code (`test/`, `spec/`, `*_test.go`, `*.spec.ts`, `FooTest.java`
and the like), copied third-party libraries (`vendor/`, `jquery*.js`, `bootstrap*.js` and other
well-known files) and minified bundles. Findings there are rarely the project's own problem.

In the interface: `j`/`k` or the arrow keys move, `1`/`2` (or Tab) switch between code and
secrets, `g`/`G` jump to the top or end, `q` quits. The detail pane shows the taint path from
source to sink, the fix and the CWE.

## What it finds (807 rules)

| Pack | Rules | Covers |
| --- | --- | --- |
| Python | 95 | Injection (SQL, NoSQL, shell, code, templates, XML, XPath, LDAP, CSV, email), XSS including strings a route returns, header injection, stack traces in responses, request data kept in the session, random-module values used as session or cookie values, SSRF, path traversal, open redirect, deserialization, weak crypto and TLS, cleartext protocols, JWT, Flask, Django, Pyramid and aiohttp settings, the standard library's http.server, files, logging, processes |
| JavaScript and TypeScript | 84 | The same injection families (plus LDAP filters, `$where` queries and libxml entity expansion) for Express, Koa, NestJS, Next.js, GraphQL resolvers, RPC handlers, Lambda and the browser (DOM and jQuery XSS, postMessage, prototype pollution including recursive merges), zip slip, React, Angular, Vue, headless browsers, Node crypto, JWT and sessions, session and signing secrets, cookie flags, JWT options that accept `none`, tokens derived from public data, substring allow-lists for redirects, log injection, X-Powered-By, missing CSRF middleware, files served from variable paths, templates compiled from variables, CORS, AWS CDK |
| PHP | 49 | Plain PHP, Laravel, Symfony, Doctrine and WordPress: injection (SQL including escaped values left unquoted, shell, code, file inclusion, object creation, extract, XPath, Twig templates, CSV formulas), XSS including stored values printed from the database, SSRF, path traversal, redirects, unrestricted uploads, unserialize, predictable session ids, ECB mode and fixed keys, weak crypto, cURL TLS, CORS, Blade CSRF, Laravel session cookies and debug mode |
| Java | 57 | Servlets, Spring, JAX-RS and Lambda: injection (SQL, shell, SpEL/EL/OGNL/scripts, LDAP, XPath, NoSQL, regex, reflection), XSS, SSRF, redirects, header and log splitting, XXE, deserialization, weak ciphers, hashes, keys and IVs, trust-all TLS, cookies, CORS, CSRF, Actuator, JSP, web.xml, Android manifest, JWT, CSRF turned off in chained Spring config, secrets in log lines, fast hashes used for passwords |
| Go | 33 | net/http, gin, echo, chi, gorilla, gorm and Lambda: injection (SQL, shell, templates), XSS, SSRF, path traversal, zip slip, redirects, weak crypto and TLS, gRPC without TLS, cookies, WebSocket origin, pprof, unsafe, JWT, decompression bombs |
| Ruby | 32 | Rails, Sinatra and Lambda: injection (SQL including find options, shell, eval/send/constantize, regex), regex denial of service, XSS and ERB templates, SSRF, path traversal, redirects, deserialization, mass assignment, unscoped finds, CSRF, settings, secrets, routes, JWT, weak crypto and TLS |
| C# | 43 | ASP.NET Core, MVC and Web Forms (text boxes, lists and uploads as input): injection (SQL, process, LDAP, XPath, Razor templates, regex), SSRF, path traversal, redirects, unsafe deserializers, weak crypto, XXE, token and lockout settings, antiforgery, authorization, error pages, web.config, header injection, Trace turned on, fixed salts, unchecked uploads, writes through fixed pointers |
| Kotlin, Scala, Swift, C | 19 | Kotlin and Scala reuse the JVM checks and add Gradle passwords, Play, Slick, Twirl, sys.process and sbt checks; Swift SQLite, random, UserDefaults and WebView; C unsafe string functions, format strings and secret wiping |
| Terraform | 86 | AWS, Google Cloud, Azure and Oracle Cloud: public exposure (security groups, firewalls, buckets, databases, clusters), missing encryption and customer-managed keys, old TLS, logging, IAM wildcards and privilege-escalation actions, metadata service v1, static credentials |
| Config files | 57 | CloudFormation and SAM (broad managed policies, any principal, any CORS origin, public S3 access), Kubernetes (including cluster-admin bindings), docker-compose, Dockerfiles, GitHub Actions, Argo, OpenAPI, nginx, Visualforce pages, Bicep, Gradle, HTML pages, shell scripts (eval of variables, reverse shells), package.json and package manager release-age settings |
| Solidity | 25 | Re-entrancy through call.value, unchecked send and call, overflow on old compilers, unprotected selfdestruct and admin functions, delegatecall and low-level calls to caller-chosen addresses, transferFrom from any owner, spot-price oracles, receiver-hook reentrancy, weak randomness, swaps without slippage limits, signature replay, proxy storage collisions, unchecked swap and flash-loan callbacks, allowance and self-transfer bugs, old-style constructors whose name does not match the contract, loops over whole storage arrays |
| Rust, OCaml, Clojure, Apex | 24 | Rust TLS checks off, weak hashes, unsafe blocks; OCaml commands, Marshal, Digest, temp files, hash tables; Clojure shell, read-string, XML entities, weak hashes; Apex SOQL injection, sharing, DML in constructors and without access checks, fixed IVs, plain HTTP and Authorization headers in code |
| AI apps and agents | 28 | Request data in system prompts, model output run as code, code-running agent tools, MCP tools that reach shells or fetch any URL, poisoned or look-alike MCP tools, secrets in MCP configs and responses, LLM keys in code, provider safety filters off, risky agent settings and hooks, malicious skill files, invisible characters in instruction files |
| Cleartext transport | 9 | Plain HTTP, FTP and telnet clients in Java, Go, Ruby and JavaScript, and unsafe TLS renegotiation |
| Templates | 13 | Jinja, Django, EJS, Handlebars, Mustache, Pug and Vue: autoescape off, unescaped output, values in scripts and links, forms without CSRF tokens |
| Secrets | 151 | Tokens with a known shape (cloud, Git hosting, payment, chat, CI and AI providers), vendor keys found next to the vendor's name (including names like `API_SECRET` and `apiKey`), 64-character hex keys, passwords in .properties, .env, .ini, JSON and YAML config files, secrets hidden in base64 text, and files named as passwords or keys, with placeholder filtering |
| Any file | 1 | Hidden text-direction characters (Trojan Source) |

The tokenizer reads 18 languages (Python, JavaScript/TypeScript, PHP, Java, Go, Ruby, C#,
Kotlin, Scala, Swift, C/C++, Rust, Solidity, Apex, OCaml, Elixir, Clojure, Bash); every
language has a rule pack. Terraform rules check each resource block on its own, for a bad setting or a missing one. PHP files are read
as HTML outside `<?php ... ?>`, and PHP, Ruby and shell heredocs and multi-line strings are read as strings.
Inline `<script>` blocks in HTML, PHP, JSP, ASP.NET, ERB and other template files are also checked with the JavaScript rules.

`docs/coverage/semgrep-*.csv` maps every rule in Semgrep's open rules repository to the
BloodFang rule that covers the same bug type, or says why it is left out.
`python3 tools/semgrep_testcases.py <semgrep-rules> ./bloodfang` scores BloodFang on Semgrep's
own example files. Generated packs (Terraform, Ruby and C# taint, AI) are rebuilt with the scripts in
`tools/generators/`.

## How it works

| Part | File | What it does |
| --- | --- | --- |
| Lexer | `src/lexer.blood` | Tokens for 18 languages, with statements split at newlines, `;` and `{` blocks |
| Patterns | `src/pattern.blood` | Token-level structural matching: `$X` placeholders, `...`, `"..."`, `f"..."`, `"=~words"` |
| Rules | `src/rules.blood` | Loads YAML rules and shared source models |
| Engine | `src/engine.blood` | Match rules with statement, function and file filters; taint inside each function (sources, route and annotated parameters, sanitizers, sinks, assignments, loops, interpolated strings, calls whose callback spans lines) and across functions and files through summaries, reported both where the input enters the call and at the sink inside it; closures keep the taint of the function around them; a safeguard that only runs when a flag is set does not count; regular expressions' `exec` and `test` are not shells; results of sinks, counts, hashes and database reads do not carry taint on; regex and secret rules with path filters (language regex rules read code with comments blanked); base64 text is decoded and checked for secrets |
| Scan | `src/scan.blood` | Walks the tree, including hidden files (.env, .github) and files a .gitignore lists but the repository holds; skips binary files, minified bundles, build folders, copied libraries and tests; scans in two passes, first learning what each function does with tainted data |
| Output | `src/output.blood` | Text, JSON and SARIF 2.1.0 with code flows |
| Interface | `src/ui.blood` | The red full-screen interface |
| CLI | `src/main.blood` | Commands and options |

Limits today: matching works on tokens, not a full syntax tree. Taint crosses functions and
files through calls to named functions, and to methods with longer names (`dao.findByUser(...)`),
when each definition of the name agrees; only high-confidence rules, and rules that opt in with
`follow_calls`, are followed into calls. Data that reaches a function through a framework callback
with no request object (some GraphQL and API handlers), values stored in the session and read on
a later request, and functions passed around under another name are not followed. Deeper call chains, more
languages and framework models are on the roadmap.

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
