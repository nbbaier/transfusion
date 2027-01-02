# Divisions and spans

<div class="note important" id="first" data-level="2" title="A &amp; B">

A `<div>` holds *Markdown*.

1. one
2. two

</div>

<div>
Text right after the tag.
</div>

<div class="outer">
<div class="inner">
nested
</div>
after
</div>

<DIV ID=upper>upper case</DIV> and text after it.

A paragraph ends
<div>before a division</div>
and goes on.

::: warning
A fenced division with a class.
:::

::: {#id .a .b key=value}
Attributes in braces.

::::: inner
Nested, with more colons.
:::::

- a list
- in a division
:::

:::::::: Spanish ::::::::
Colons after the name.
::::::::

::: unclosed
Without an end.

Text with a <span class="a b" id="s" lang="fr">*span*</span>, with
<span class="smallcaps">small caps</span>, <span class="underline">an
underline</span>, <span style="font-variant: small-caps;">a style</span>
and <span>an unclosed one.

<span>Nested <span class="x">spans</span> here</span>.
