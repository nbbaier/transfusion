$if(title)$
Has a title.
$endif$
$if(missing)$
Not shown.
$else$
No such field.
$endif$
$if(empty)$empty is set$elseif(final)$final$elseif(draft)$draft$else$none$endif$.
$if(nothing)$nothing$else$nothing is empty$endif$, $if(none)$none$else$none is empty$endif$.
$if(publisher.open)$open$endif$ $if(publisher.closed)$closed$else$not closed$endif$
$if(keywords)$
  $if(draft)$
  Draft with keywords.
  $endif$
$elseif(title)$
Title only.
$endif$
Inline $if(draft)$yes$else$no$endif$ and ${if(final)}yes${else}no${endif}.
$if(title)$one line$endif$
after
