# Roadmap

Each release takes over one more part of the conversion pipeline from Pandoc.
v0.1 to v0.7 are released. Later milestones are proposals. Track individual
tasks in [GitHub Issues](https://github.com/nbbaier/transfusion/issues).

The goal is a 1.0 that other people can adopt in place of Pandoc for four
formats: Markdown, HTML, LaTeX and Typst. Each is read and written as a
complete document, from a command line that accepts Pandoc's options, with
a published measure of how closely the output matches Pandoc.

Full parity with Pandoc is not the goal. Pandoc has about 45 readers and 65
writers. See [after 1.0](#after-10) for what is left out.

Blood's `md` package parses CommonMark and GFM. Pandoc's own Markdown
syntax is parsed here where `md` lacks it, and moves to `md` when a Blood
release includes it.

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

## v0.6 — Standalone documents and a drop-in command line

13. Read input files and write with `-o`. Infer formats from extensions.
14. Port Pandoc's template language, so existing templates work unchanged.
15. Write complete HTML, LaTeX and Typst documents with `-s`, from Pandoc's
    default templates. A LaTeX document compiles without a hand-written
    preamble.
16. Add a table of contents, section numbers and heading shifts.
17. Wrap lines as Pandoc does by default. This changes existing output.
18. Answer `--help`, `--version` and errors as `pandoc` does, with its
    exit codes.

Shipping Pandoc's templates needs a license for this repository first. See
[issue #48](https://github.com/nbbaier/transfusion/issues/48).

## v0.7 — Pandoc Markdown

19. Read Pandoc's Markdown with `-f markdown`: footnotes, math, attributes,
    YAML metadata, definition lists, fenced divisions, bracketed spans,
    citation syntax, and the smaller extensions that are on by default.
20. Accept extension switches such as `markdown+hard_line_breaks` and
    `gfm-footnotes`.

This is the largest gap for real documents. `.md` files select `markdown`
from this release on, as in Pandoc, and `-f gfm` and `-f commonmark`
stay for text written in those grammars. See
[Pandoc Markdown support](markdown.md).

Item 23 was planned for v0.9. It landed early and shipped in v0.7.0.

23. Read HTML into the document tree. Blood's `html` package builds and
    escapes HTML but does not parse it, so this needs a tokenizer and tree
    builder. Offer them to Blood if they are useful on their own.
    `-f html` does this: HTML is a supported input. See [HTML input](html-reader.md).
    The tokenizer and tree builder are the [html5 package](../html5/README.md#offer-the-package-to-blood).

## v0.8 — Math

21. Translate TeX math to Typst math, which settles
    [issue #35](https://github.com/nbbaier/transfusion/issues/35).
22. Translate TeX math to MathML for HTML, with `--mathml`.

## v0.9 — Markdown output

24. Write Markdown, CommonMark and GFM. HTML and LaTeX can then become
    Markdown, and a Markdown file can be normalized.

## v0.10 — Citations and bibliographies

25. Read bibliographies in BibTeX, BibLaTeX and CSL JSON.
26. Process citations with a CSL style, as `--citeproc` does: in-text
    citations, notes and a formatted bibliography.

This is a CSL processor, one of the largest single pieces of work on the
road to 1.0. Until it lands, documents with a bibliography still need
Pandoc.

## v0.11 — LaTeX input

27. Read a documented subset of LaTeX: sections, lists, formatting, math,
    tables, figures, citations and the common packages. Simple `\newcommand`
    definitions expand. Arbitrary TeX programming does not.

## v1.0 — A tool others can adopt

28. Publish a conformance report: how each reader and writer compares with
    Pandoc on a public corpus, with every known difference listed.
29. Freeze the Blood API and the command line, and document both.
30. Publish release binaries for Linux, macOS and Windows.
31. Fuzz every reader. No input may crash or hang the program.

## After 1.0

- Syntax highlighting for code.
- Typst input. Typst is a programming language, so reading it needs an
  interpreter.
- Word, OpenDocument and EPUB, which are zip archives of XML.
- PDF output through an external engine.
- Lua filters. Filters are written in Blood, or run through Pandoc's JSON
  filter interface.
- Other formats, chosen from real documents that users want to convert.
