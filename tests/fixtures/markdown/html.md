# Raw HTML

A paragraph with <em>inline</em> tags, a <br/> break, a <!-- comment -->
and a <kbd class="key" title='a "b" c'>key</kbd>. Text such as 1 < 2,
a<b and <3 is not a tag, and neither is <www.example.com> or <1>.

<section class=wide  id='intro' DATA-x="1&amp;2">

*Markdown* inside a block element is read.

- a list
- in a section

</section>

<p>One line with *emphasis*.</p>

<table>
<tr>
<td>*one*</td>
<td>[two](u)</td>
</tr>
</table>

<pre>
*not* emphasis

in <b>pre</b>
</pre>

<script type="text/javascript">
if (a < b && c > d) { *x* }
</script>

<style>
p > em { color: red }
</style>

<textarea>
*kept*
</textarea>

<!-- a comment

over lines -->

<hr>
<br />
A line after a break.

<details>
<summary>More</summary>

    code in details

> a quotation

</details>

<video controls src="a.mp4"></video>

Text with <iframe src="x"></iframe> inside a paragraph.

<div @click="go()" :class="x">
*not read*, because of the attribute names
</div>

An unclosed element:

<aside>

text after it

A tag in a [link <b>text</b>](u) and in *emphasis <i>here</i>*.

<ins>inserted</ins> and <del>deleted</del>.

<?php echo 1 ?>

<a href="x>y" title=unquoted&amp;more>odd attributes</a>
