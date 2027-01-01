A command \foo in a line, \foo{with}{arguments}, \foo[an option]{and more},
and one with a length \hspace{1cm} here.

Known commands take what they need: \textbf{bold}{not this}, \emph x y,
\cite[p. 3]{key} and \ref{label}. \LaTeX{} takes empty braces.

A backslash alone \ or before a digit \1 is text, and \\ is too.

\begin{center}
Centered *text*, kept as it is.
\end{center}

\begin{tabular}{ll}
a & b \\
\begin{tabular}{l} nested \end{tabular} & c
\end{tabular}

Math environments stay in a paragraph: \begin{equation} a = b \end{equation} and on.

\begin{align*}
a &= b
\end{align*}

\section{A heading}\label{sec:a}

\newpage

\unknown

\unknown{alone}{here}

\unknown then text.

A paragraph ends
\item at a block command
and goes on.

\startitemize
\item ConTeXt
\stopitemize

\begin{unclosed}

- \foo{in a list}
- > \begin{quote}
  > in a quote
  > \end{quote}

\input{file}

\usepackage[utf8]{inputenc}
