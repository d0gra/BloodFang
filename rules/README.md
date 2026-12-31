# BloodFang rules

Rules are YAML files. Each code rule has tests: lines in `tests/bad.*` marked with an
`expect: <rule id>` comment must be flagged (the comment applies to the next line that is not a
comment), and nothing in `tests/good.*` may be flagged. `bloodfang test-rules` checks them all.

## Fields

| Field | Required | Meaning |
| --- | --- | --- |
| `id` | yes | `<language>.<category>.<name>`, unique |
| `title` | yes | One line, plain words |
| `severity` | yes | `critical`, `high`, `medium`, `low`, `info` |
| `confidence` | yes | `high`, `medium`, `low` |
| `languages` | yes | `[python]`, `[javascript]` or `[any]` |
| `cwe` | yes | CWE numbers |
| `match`, `taint` or `secret` | one of them | What to look for (below) |
| `message` | yes | May use `$SOURCE`, `$SINK`, `$LOCATION` and bound placeholders |
| `fix` | yes | One line on how to fix it |
| `tests` | code rules | `bad` and `good` files |

## Pattern syntax

- `$X` binds an expression; the same name must bind the same code everywhere in one pattern.
- `...` matches any run of arguments (or nothing, with the comma before it).
- `"..."` matches any string literal; `f"..."` any f-string or template literal.

## match

```yaml
match:
  pattern: $APP.run(..., debug=True, ...)   # or patterns: [...]
  not: [...]                                # drop matches that also match these
  inside: [...]                             # keep only matches in a statement with these
```

## taint

```yaml
taint:
  sources:
    - model: python.web.request-input   # shared list in models/
    - pattern: input(...)
  sinks:
    - pattern: $C.execute($Q, ...)
      focus: $Q                         # only tainted data inside $Q counts
  sanitizers:
    - pattern: int($X)
```

Taint follows assignments inside one function and through f-strings and template literals.

## secret

```yaml
secret:
  keywords: [AKIA]            # cheap prefilter
  regex: '...'
  allow:
    - regex: '(?i)example'    # skip matches like this
    - path: 'tests?/'         # skip files like this
```

Secret rules have no committed test files so the repo holds no realistic keys.

## Models

`models/*.yaml` list sources shared by many rules, such as `python.web.request-input` and
`js.web.request-input`.
