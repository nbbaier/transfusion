title=$title$
date=$date$
draft=$if(draft)$yes$else$no$endif$ ($draft$)
keywords=$keywords[, ]$
tags=$for(tags)$<$it$>$endfor$
flag=$flag$ plain=$plain$ colon=$colon$ note=$body-note$
source=$sourcefile$ output=$outputfile$
body=$if(body)$set$endif$
$meta-json$
