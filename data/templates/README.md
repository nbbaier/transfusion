# Pandoc's default templates

These files are copied unchanged from `data/templates` in
[Pandoc 3.15](https://github.com/jgm/pandoc/tree/3.15/data/templates).
They are the default templates for HTML, LaTeX and Typst and the partials
those templates include.

| Format | Template | Partials |
| --- | --- | --- |
| HTML | `default.html5` | `styles.html`, `styles.citations.html` |
| LaTeX | `default.latex` | `passoptions.latex`, `fonts.latex`, `font-settings.latex`, `common.latex`, `after-header-includes.latex`, `hypersetup.latex`, `document-metadata.latex` |
| Typst | `default.typst` | `template.typst` |

Copyright (c) 2014--2024, John MacFarlane. The templates are dual-licensed
under the GNU General Public License, version 2 or later, or the BSD
3-clause license. See [Third-party notices](../../THIRD-PARTY-NOTICES.md).

`tools/embed_templates.py` copies them into `lib/default_templates.blood`,
because Blood cannot read a file into a program when it is built. Run it
after changing a file here. The copy of `default.html5` names Transfusion
as the page's generator.

`-s -t html` uses the HTML template. The LaTeX and Typst templates are
printed by `-D` and are not used by `-s` yet.
