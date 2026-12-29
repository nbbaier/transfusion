# Roadmap

Each release takes over one more part of the conversion pipeline from Pandoc.
v0.1 to v0.4 are released and v0.5 is implemented. Later milestones are
proposals. Track individual
tasks in [GitHub Issues](https://github.com/nbbaier/transfusion/issues).

Writers come before readers. Markdown is the main input, and LaTeX, HTML
and Typst are the outputs wanted first. Blood's `md` package stays the only
Markdown parser. Syntax it lacks is contributed to Blood, not parsed here.

## v0.1 — Document model and JSON filters

1. Model the complete [Pandoc document tree](https://github.com/jgm/pandoc-types/blob/master/src/Text/Pandoc/Definition.hs)
   for the target API version. Include metadata, attributes, citations, notes,
   figures, and tables from the start.
2. Decode and encode Pandoc JSON. Prove that an identity filter preserves
   the document using the [compatibility plan](compatibility.md).
3. Expose traversal and transformation functions in Blood. Test a heading
   rewrite through Pandoc's external filter interface.

Start with a paragraph containing emphasis and a note. It exercises both
directions of the recursion between blocks and inlines before we implement
the entire model.

## v0.2 — HTML output

4. Render the document tree as HTML fragments. Compare output with Pandoc's
   HTML5 writer on shared fixtures and document intentional differences.
   A user should be able to pipe Pandoc JSON directly into Transfusion.

## v0.3 — Standalone conversion

5. Read a documented subset of Markdown, starting with CommonMark examples.
   Compare the resulting tree with Pandoc using the same input dialect.
6. Connect the Markdown reader to the HTML writer. Run the end-to-end suite
   without a Pandoc executable on the runtime path.

## v0.4 — GitHub Flavored Markdown

7. Run the Blood checks and the Pandoc comparison suite in CI.
8. Select formats with `-f` and `-t` like Pandoc. Keep the bare target
   argument that Pandoc passes to a JSON filter.
9. Read GitHub Flavored Markdown through the `md` package's GFM dialect.
   This adds pipe tables, strikethrough, task lists and extended autolinks.
   Compare with `pandoc -f gfm`.
10. Run the CommonMark and GFM specification examples through Transfusion
    and Pandoc. Record every difference.

## v0.5 — LaTeX and Typst output

11. Write [LaTeX fragments](latex.md). Compare with Pandoc's LaTeX writer on
    the shared JSON fixtures.
12. Write [Typst fragments](typst.md) the same way. Math stays TeX source
    until [issue #35](https://github.com/nbbaier/transfusion/issues/35)
    is decided.

## v0.6 — HTML input

13. Read HTML into the document tree. Blood's `html` package builds and
    escapes HTML but does not parse it, so this needs a tokenizer and tree
    builder. Offer them to Blood if they are useful on their own.

## Alongside — Pandoc Markdown through `md`

The `md` package in Blood 0.0.22 has no footnotes, math, attributes or
YAML metadata. The document model and all writers already handle them.
Contribute footnotes and math to Blood first because LaTeX output depends
on them most. Read each one here after a Blood release includes it. Until
then, such documents reach Transfusion as JSON from Pandoc's reader.

## Later

- Standalone pages with a title and metadata, once a reader supplies metadata.
- LaTeX and Typst readers. Both need macro or script evaluation, so they
  wait until the formats above are solid.
- Other formats, chosen from real documents that users want to convert.
