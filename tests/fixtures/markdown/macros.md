\newcommand{\R}{\mathbb{R}}
\newcommand{\pair}[2]{\langle #1, #2 \rangle}
\newcommand{\opt}[2][x]{#1_{#2}}

Let $x \in \R$ and $\pair{a}{b} \in \R^2$, with $\opt{1}$ and $\opt[y]{2}$.

\renewcommand{\R}{\mathbf{R}}

Now $\R$ has changed, and \R{} in text has too.

\providecommand{\R}{never}
\def\swap#1#2{#2#1}
\DeclareMathOperator{\tr}{tr}

Kept: $\R$. Swapped: $\swap{a}{b}$. An operator: $\tr A$.

\let\reals\R

With let: $\reals$.

\newenvironment{boxed}[1]{[#1:}{]}

Environment: $\begin{boxed}{t} a \end{boxed}$.

Not defined yet: $\later$.

\newcommand{\later}{now}

Defined: $\later$ and \later{}.
