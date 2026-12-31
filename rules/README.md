# BloodFang rules

Rules are YAML files with tests beside them. Every rule must flag its `bad` file and stay
silent on its `good` file before it ships.

## Fields

| Field | Required | Meaning |
| --- | --- | --- |
| `id` | yes | `<language>.<category>.<name>`, unique |
| `title` | yes | One line, plain words |
| `severity` | yes | `critical`, `high`, `medium`, `low`, `info` |
| `confidence` | yes | `high`, `medium`, `low`: how often a hit is a real bug |
| `languages` | yes | e.g. `[python]` |
| `cwe` | yes | CWE numbers |
| `match` or `taint` | one of them | A structural pattern with filters, or sources, sinks, sanitizers and propagators |
| `message` | yes | Shown to the user; may use bound names like `$SINK` |
| `fix` | yes | One line on how to fix it |
| `tests` | yes | Paths to `bad` and `good` example files |

## Pattern syntax

- `$X` binds any expression; the same name must bind the same code everywhere in a rule.
- `...` matches any sequence of arguments or statements.
- `not:` drops matches that also match another pattern.
- `inside:` keeps matches only inside another pattern (for example a request handler).
- `where: { $X: { regex: "..." } }` filters what a placeholder bound.

## Models

Sources such as `python.web.request-input` live in `models/` (coming with the engine) so many
rules share one list of framework APIs.
