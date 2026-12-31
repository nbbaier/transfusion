$-- A comment that starts a line takes the whole line.
Kept. $-- A comment after text leaves the line ending.
$if(draft)$
$-- Inside a block.
Draft.
$endif$
$~$This   text may
break   anywhere $title$.$~$
This   text keeps   its spaces.
$for(keywords)$
  $it$
$endfor$
  $for(keywords)$
  [$it$]
  $endfor$
$if(title)$   
trailing spaces after the directive
$endif$
$if(final)$
$else$
else on its own line
$endif$
last line
