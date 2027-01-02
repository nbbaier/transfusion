# Third-party notices

Transfusion is licensed under the GNU General Public License, version 2 or
later. See [LICENSE](LICENSE). It includes work from the projects below.
Each keeps its own copyright and license.

## Pandoc

Transfusion's readers and writers are ports of parts of
[Pandoc](https://github.com/jgm/pandoc) 3.15 to Blood. The stored test
output under `tests/fixtures` was written by Pandoc.
`data/abstract-titles.tsv` is taken from Pandoc's translation files.
`tests/fixtures/markdown/pandoc-citations.md` is Pandoc's
`test/markdown-citations.txt`. The documents under
`tests/fixtures/pandoc-markdown` are copied unchanged from Pandoc's
`test` folder, and the inputs in its `commands.json` are taken from
the files in `test/command`.

Copyright (C) 2006-2025 John MacFarlane

Released under the GNU General Public License, version 2 or later, the
license Transfusion uses.

## Pandoc's templates

The files in [data/templates](data/templates) are copied unchanged from
`data/templates` in Pandoc 3.15. They are dual-licensed under the GNU
General Public License, version 2 or later, or the BSD 3-clause license.
Transfusion ships them under the GPL.

Copyright (c) 2014--2024, John MacFarlane

## pandoc-types

The document model in `lib` follows the types and the JSON form of
[pandoc-types](https://github.com/jgm/pandoc-types) 1.24.

Copyright (c) 2006-2024, John MacFarlane

Licensed under the BSD 3-clause license, with the same terms as the
doctemplates license below.

## doctemplates

`lib/template.blood` and `lib/template_render.blood` are ports of parts of
[doctemplates](https://github.com/jgm/doctemplates) 0.12.

```text
Copyright John MacFarlane (c) 2009-2019

All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

    * Redistributions of source code must retain the above copyright
      notice, this list of conditions and the following disclaimer.

    * Redistributions in binary form must reproduce the above
      copyright notice, this list of conditions and the following
      disclaimer in the documentation and/or other materials provided
      with the distribution.

    * Neither the name of Author name here nor the names of other
      contributors may be used to endorse or promote products derived
      from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
"AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

## doclayout

`lib/layout.blood` is a port of part of
[doclayout](https://github.com/jgm/doclayout) 0.6.1.
`lib/unicode_width.blood` is generated from its table of character widths.

```text
Copyright John MacFarlane (c) 2016-2019

All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

    * Redistributions of source code must retain the above copyright
      notice, this list of conditions and the following disclaimer.

    * Redistributions in binary form must reproduce the above
      copyright notice, this list of conditions and the following
      disclaimer in the documentation and/or other materials provided
      with the distribution.

    * Neither the name of Author name here nor the names of other
      contributors may be used to endorse or promote products derived
      from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
"AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

## emojis

`lib/unicode_width.blood` also uses the list of emoji in
[emojis](https://github.com/jgm/emojis) 0.1.6.1.

```text
Copyright John MacFarlane (c) 2019

All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

    * Redistributions of source code must retain the above copyright
      notice, this list of conditions and the following disclaimer.

    * Redistributions in binary form must reproduce the above
      copyright notice, this list of conditions and the following
      disclaimer in the documentation and/or other materials provided
      with the distribution.

    * Neither the name of Author name here nor the names of other
      contributors may be used to endorse or promote products derived
      from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
"AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

----------------------------------------------------------------------

The file emoji.json is derived from https://github.com/github/gemoji.

Copyright (c) 2019 GitHub, Inc.

Permission is hereby granted, free of charge, to any person
obtaining a copy of this software and associated documentation
files (the "Software"), to deal in the Software without
restriction, including without limitation the rights to use,
copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the
Software is furnished to do so, subject to the following
conditions:

The above copyright notice and this permission notice shall be
included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES
OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT
HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
OTHER DEALINGS IN THE SOFTWARE.
```

## gridtables

The way `lib/markdown_grid.blood` finds the cells of a grid table follows
[gridtables](https://github.com/tarleb/gridtables), the library Pandoc
uses for it.

Copyright © 2022-2023 Posit Software, PBC

Licensed under the MIT license:

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## CommonMark and GFM specifications

The examples in `tests/fixtures/spec` come from the CommonMark 0.31.2
specification, by John MacFarlane, and from GitHub Flavored Markdown 0.29,
GitHub's version of it. Both are licensed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). See the
[fixture notes](tests/fixtures/spec/README.md).

## html5lib-tests

[html5/tests/html5lib](html5/tests/html5lib) holds test data copied from
[html5lib-tests](https://github.com/html5lib/html5lib-tests). It is used
for testing only and is not part of the built program.

Copyright (c) 2006-2013 James Graham, Geoffrey Sneddon, and other
contributors

Licensed under the MIT license. See
[html5/tests/html5lib/LICENSE](html5/tests/html5lib/LICENSE).

## web-platform-tests

[html5/tests/wpt](html5/tests/wpt) holds the HTML tree-construction tests
copied from [web-platform-tests](https://github.com/web-platform-tests/wpt).
They are used for testing only and are not part of the built program.

Copyright © web-platform-tests contributors

Licensed under the 3-Clause BSD License. See
[html5/tests/wpt/LICENSE.md](html5/tests/wpt/LICENSE.md).

## WHATWG HTML Standard

`html5/entities.blood` is generated from the named character reference
list of the [HTML Standard](https://html.spec.whatwg.org/entities.json).
The tokenizer and the tree builder in `html5` implement the standard's
parsing rules, and `html5/quirks.blood` holds its list of doctypes that
select quirks mode.

Copyright © WHATWG (Apple, Google, Mozilla, Microsoft)

Licensed under the
[Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/).
