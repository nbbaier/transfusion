# Roadmap

Each release takes over one more part of the conversion pipeline from Pandoc.
These are proposed milestones. Track individual tasks in
[GitHub Issues](https://github.com/nbbaier/transfusion/issues).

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

## Later — More formats

7. Prioritize additional readers, writers, and Pandoc Markdown extensions
   from real documents that users want to convert.
