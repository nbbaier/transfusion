#heading(level: 1, numbering: none)[Head #emph[em] `code` #link(<x>)[link] #footnote[note in head]]
<h1>
#heading(level: 2, outlined: false, numbering: none)[Unlisted]
<unlisted>
====== Deep six
<deep-six>
Text with special chars: \\ { } \$ & \# % \_ ^ \~ \< \> | \[ \] ' ” `-- --- ... a--b a---b ?` !``x\` 'q' "dq" 'a "b" c' "'x'" “” ‘' …

Nbsp here, soft­hyphen, zero​width, narrow nbsp.

#sub[tilde] H#sub[2]O x#super[2] #strike[strike `code` #raw(lang: "latex", "x") #link("http://x.y")[l]] #underline[underline `c` #link("http://a.b")] #highlight[mark `c`] #smallcaps[sc]

#link("http://example.com/a_b#c%20d") #link("mailto:me@example.com")[me\@example.com] #link("http://x.y/a%20b%7Bc%7D%7Cd%5Ee%60f%5Bg%5D\\h")[text] #link(label("sec:one two"))[internal] #link("u")[#box(image("a b.png", alt: "img"))]

#box(image("pic.png", height: 2in, width: 50.0%, alt: "alt text")) #box(image("a.svg", width: 1.04167in)) #box(image("b.png", height: 3cm, alt: "x")) #box(image("c.png", height: 0.20833in, width: 0.10417in, alt: "custom alt")) #box(image("http://e.com/a b.png", alt: "z"))

Math #raw(lang: "latex", "a_b%$ and $$x = y % c
")\$ and #raw(block: true, lang: "latex", "\\begin{align} a &= b \\end{align}") and #raw(lang: "latex", "\\cancel{x}")

Line \ break and \ another. \ nbsp-start

\ leading break

#raw(lang:"haskell", "code with spaces  and ~ ^ \\ { } $ & # % _ ' \" - -- | < >") #raw("`")

Raw and and .

Note#footnote[Simple note.] and another#footnote[Para one.

Para two with nested note#footnote[nested!].

```
code in note
```] and inline#footnote[inline #emph[note] with `code`] and #emph[emph with note#footnote[Big

note.] inside] #strong[strong#footnote[small]].

​Span #emph[x]<sp> #text(lang: "fr")[fr] #text(lang: "de")[de-AT] rtl #text(lang: "en")[ltr] #text(lang: "zh")[zh] #text(lang: "xx")[bad]
