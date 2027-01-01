# A Heading

## Another *heading* here

A [full reference][one], a [collapsed reference][], a [shortcut reference],
and one with [odd   Spacing and CASE][ONE].

[Undefined] [undefined][] [undefined][nope] stay as they are, also
[with *emphasis*][nope] and ![an image][nope].

Headings can be named: [A Heading], [another *heading* here][], and
[this one][a heading]. Defined keys win: [Defined].

# Defined

[with attributes] gets them, and [own attributes]{.mine key=own} are joined.

[one]: /one
[collapsed reference]: </two words> "Title two"
[shortcut reference]: /three
    'Title three'
   [with attributes]: /four (Title four) {#four .k width=1}
[own attributes]: /five {.theirs key=theirs other=x}
[defined]: /defined
[empty]:

[later wins]: /first
[later wins]: /second

[later wins] [empty]

[not a definition]: /u "title" trailing text

[not one]: /u
"title" trailing

[a] [b]: not a definition

![image reference][pic] and ![pic] and ![pic][]

[pic]: pic.png "Picture"

[link in a reference]: /outer

[A [link in a reference] here][one] and [*a* [nested] b]

[nested]: /nested
