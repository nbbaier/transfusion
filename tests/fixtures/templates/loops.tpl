$for(keywords)$
- $keywords$
$endfor$
$for(keywords)$$it$$sep$, $endfor$
$for(author)$
$author.name$$if(author.affiliation)$ ($author.affiliation$)$endif$
$sep$
--
$endfor$
$for(author)$$it.name$$sep$; $endfor$
Brackets: $keywords[, ]$ and $author.name[ & ]$
Single: $for(single)$<$single$>$endfor$
Map: $for(publisher)$$publisher.name$, $it.city$$endfor$
None: [$for(missing)$x$endfor$] [$for(none)$x$endfor$]
$for(author)$
$for(keywords)$
$author.name$ likes $keywords$
$endfor$
$endfor$
${for(numbers)}${it}${sep} ${endfor}
