# Transfusion

Transfusion is a project to port the core of [Pandoc](https://pandoc.org/) to
[Blood](https://github.com/anomalyco/blood). The first goal is a library and
JSON filter that can transform a document between any reader and writer
provided by Pandoc.

**Status** — Planning. No executable is available yet.

A first use case is changing heading levels across a document. Pandoc can
read the source and write the result. Transfusion only needs to visit the
headings, change their levels, and preserve everything else, including
identifiers, formatting, footnotes, and metadata.

<!-- Project planning documents in docs/ -->
- [Roadmap](docs/roadmap.md) outlines the path to standalone conversion.
- [Compatibility plan](docs/compatibility.md) describes how to test the first release against Pandoc.
