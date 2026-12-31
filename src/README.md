# Engine (Blood)

| File | Namespace | What it does |
| --- | --- | --- |
| `lexer.blood` | `bloodfang.lex` | Tokenizer for Python and JavaScript |
| `pattern.blood` | `bloodfang.pat` | Compiles and matches structural patterns |
| `rules.blood` | `bloodfang.rules` | Rule and model loading from YAML |
| `engine.blood` | `bloodfang.engine` | Match, taint and secret checks; findings |
| `scan.blood` | `bloodfang.scan` | File walking |
| `output.blood` | `bloodfang.out` | Text, JSON and SARIF |
| `ui.blood` | `bloodfang.ui` | Red full-screen interface |
| `main.blood` | `bloodfang` | Command line |

Run `blood test src/<file>.blood` for a file's unit tests and `blood build -o bloodfang` for the binary.
