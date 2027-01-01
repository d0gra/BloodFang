# BloodFang terminal interface

`bloodfang scan <path>` opens a full-screen red TUI when the output is a terminal. Piped output,
`--format sarif|json|text`, or `NO_COLOR` skip it.

## Layout (top to bottom)

```
┌ ☠ bloodfang 0.1 ─────────────────────────── flask-demo · 83e8837 ┐  title bar, solid red
│ 1 code 7 │ 2 secrets 2 │ 3 deps 12 │ 4 compare                    │  tabs, active tab red
│ crit ███████░░░░░░░░░ 2                                            │  severity bars
│ high ███████████░░░░░ 3                                            │
│ med  ███████░░░░░░░░░ 2                                            │
│ 12 files · 64 rules · 0.8s · ● 2 with known-exploited CWEs        │  scan summary
├────────────────────────────────────────────────────────────────────┤
│▸ CRIT os-command-injection                         views.py:13    │  findings list,
│  CRIT pickle-from-request                          views.py:28    │  selected row
│  HIGH sql-string-format                            views.py:21    │  inverted red
├────────────────────────────────────────────────────────────────────┤
│ os-command-injection                       CWE-78 · conf high     │  detail pane
│ taint path                                                         │
│ ◉ source views.py:12  host = request.args.get("host")             │
│ │                                                                  │
│ ▶ sink   views.py:13  check_output("ping " + host, shell=True)    │  sink line on red
│ fix      pass args as a list, drop shell=True                     │
│ intel    CWE-78 has known-exploited CVEs (cvefeed)                │
├────────────────────────────────────────────────────────────────────┤
│ j k move  ⏎ code  / filter  i ignore  e export  ? help  q quit    │  key bar
└────────────────────────────────────────────────────────────────────┘
```

## Tabs

Built in 0.1:

1. **code**: rule findings from the pattern matcher and taint engine.
2. **secrets**: secret-rule hits, with the value masked.

Planned:

3. **deps**: vulnerable dependencies from cvefeed, sorted by reachable first, then exploited.
4. **compare**: the evaluation runner's tables when other scanners' results are loaded.

## Keys

Built in 0.1:

| Key | Action |
| --- | --- |
| `j` / `k`, arrows | Move in the list |
| `1` / `2`, `tab` | Switch tab |
| `g` / `G` | Jump to the first or last finding |
| `q`, `esc` | Quit |

Planned: `⏎` full code view, `/` filter, `s` severity filter, `i` ignore (writes
`.bloodfang/ignore.yaml`), `e` export, `?` help.

## Colours

Red only, in three strengths: solid red for the title bar, selected row and key caps; red text for
critical and high; dim text for medium, low and metadata. Respect `NO_COLOR` and fall back to
bold and underline on terminals without colour.
