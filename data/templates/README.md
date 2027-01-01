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

Transfusion does not use them yet. `--template` can fill them, but the
writers do not set the variables they rely on, such as `pagetitle`,
`documentclass` and the page styles, so the result is incomplete. The
standalone documents planned for v0.6 will use them. See the
[roadmap](../../docs/roadmap.md).
