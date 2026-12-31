$title/uppercase$ | $title/lowercase$
$keywords/length$ $title/length$ $publisher/length$ $missing/length$ $draft/length$
$keywords/first$ $keywords/last$ [$keywords/rest$] [$keywords/allbutlast$]
$keywords/reverse$ $single/reverse$
$for(publisher/pairs)$$it.key$=$it.value$$sep$; $endfor$
$for(keywords/pairs)$$it.key$:$it.value$$sep$ $endfor$
$for(numbers)$$it/alpha$$sep$ $endfor$
$for(numbers)$$it/roman$$sep$ $endfor$
$count/roman/uppercase$ $keywords/first/uppercase/reverse$
$for(author/first)$$it.name$$endfor$ $author/last/pairs/length$
[$abstract/chomp$]
[$title/nowrap$]
$for(keywords/rest/reverse)$$it$$sep$+$endfor$
