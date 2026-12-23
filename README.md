# Transfusion

Transfusion is a project to port the core of [Pandoc](https://pandoc.org/) to
[Blood](https://github.com/anomalyco/blood). The first goal is a library and
JSON filter that can transform a document between any reader and writer
provided by Pandoc.

<!-- Supported document variants and public functions in lib/document.blood -->
The first working filter reads Pandoc JSON and writes the same document
back. It supports paragraphs, text, spaces, emphasis, strong text and nested
notes. Metadata passes through as raw JSON. Other block and inline types
are unsupported.

The Blood library exposes `transfusion.decode` and `transfusion.encode`.
Between calls you can inspect or edit the typed blocks and inlines in a
`Document`.

## Build and run

<!-- Workspace entry point in cli/package.blood and integration test in tests/test_filter.py -->
Tested with Blood 0.0.20, Clang 17, Pandoc 3.15 (JSON API 1.24) and Python 3.
Run these commands from the repository root.

```sh
blood build filter.main -o ./transfusion
printf 'A *word*.^[A **note**.]\n' | pandoc -f markdown --filter ./transfusion -t html
```

## Verify

After building, run the Blood checks and the Python integration test.
The latter compares parsed JSON directly, after Pandoc rereads the output,
and with Pandoc invoking the filter itself.

```sh
blood check
blood lint
blood test
python3 tests/test_filter.py
```

## Project plans

<!-- Project planning documents in docs/ -->
- [Roadmap](docs/roadmap.md) outlines the path to standalone conversion.
- [Compatibility plan](docs/compatibility.md) describes how to test the first release against Pandoc.
