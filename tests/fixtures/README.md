# Pandoc JSON fixtures

The reference for all JSON files here is Pandoc 3.15, document API
`[1,24]`. The corpus includes Pandoc output and hand-built cases for
values that Markdown alone cannot express, such as distinct citation
hashes, empty short captions and complex table sections.

<!-- Fixture discovery and assertions in tests/test_filter.py -->
The [identity test](../test_filter.py) runs every JSON file through the
compiled filter, rereads the result with Pandoc and runs Pandoc with
the filter attached. See the [compatibility plan](../../docs/compatibility.md)
for the comparison rules.
