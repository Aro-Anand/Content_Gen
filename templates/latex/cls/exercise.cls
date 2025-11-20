\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{exercise}[2024/11/19 v1.0 Educational Exercise Class]

% Load base article class
\LoadClass[11pt,a4paper]{article}

% Required packages
\RequirePackage[utf8]{inputenc}
\RequirePackage[T1]{fontenc}
\RequirePackage{geometry}
\RequirePackage{amsmath,amsfonts,amssymb}
\RequirePackage{graphicx}
\RequirePackage{xcolor}
\RequirePackage{fancyhdr}
\RequirePackage{titlesec}
\RequirePackage{enumitem}
\RequirePackage{tcolorbox}
\RequirePackage{hyperref}
\RequirePackage{multicol}

% Page geometry
\geometry{
    left=2cm,
    right=2cm,
    top=2.5cm,
    bottom=2.5cm,
    headheight=14pt
}

% Colors for exercises
\definecolor{exercisecolor}{RGB}{46, 125, 50}
\definecolor{problemcolor}{RGB}{33, 150, 243}
\definecolor{solutioncolor}{RGB}{76, 175, 80}
\definecolor{hintcolor}{RGB}{255, 152, 0}
\definecolor{lightgreen}{RGB}{232, 245, 233}
\definecolor{lightblue}{RGB}{227, 242, 253}

% Header and footer
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\textcolor{exercisecolor}{\textbf{Exercises: \@subject}}}
\fancyhead[C]{\textcolor{problemcolor}{\@title}}
\fancyhead[R]{\textcolor{exercisecolor}{\@grade}}
\fancyfoot[C]{\textcolor{problemcolor}{\thepage}}

% Title formatting
\titleformat{\section}
  {\Large\bfseries\color{exercisecolor}}
  {Exercise \thesection:}{0.5em}{}

\titleformat{\subsection}
  {\large\bfseries\color{problemcolor}}
  {Problem \thesubsection:}{0.5em}{}

% Custom commands
\newcommand{\subject}[1]{\def\@subject{#1}}
\newcommand{\grade}[1]{\def\@grade{#1}}
\newcommand{\difficulty}[1]{\def\@difficulty{#1}}
\newcommand{\duration}[1]{\def\@duration{#1}}

% Default values
\def\@subject{Mathematics}
\def\@grade{Grade 10}
\def\@difficulty{Medium}
\def\@duration{45 minutes}

% Custom title page
\renewcommand{\maketitle}{%
  \begin{titlepage}
    \centering
    \vspace*{2cm}
    
    {\Huge\bfseries\color{exercisecolor}Exercise Set\par}
    \vspace{1cm}
    
    {\Large\bfseries\color{problemcolor}\@title\par}
    \vspace{0.8cm}
    
    {\large\color{exercisecolor}\@subject\par}
    \vspace{0.3cm}
    
    {\large\color{exercisecolor}\@grade\par}
    \vspace{1cm}
    
    \begin{tcolorbox}[colback=lightgreen,colframe=exercisecolor,width=0.8\textwidth]
      \centering
      \textbf{Exercise Information}\\[0.5cm]
      \textbf{Difficulty:} \@difficulty\\
      \textbf{Estimated Time:} \@duration\\
      \textbf{Date:} \@date
    \end{tcolorbox}
    
    \vfill
  \end{titlepage}
}

% Exercise environments
\newtcolorbox{problem}[1][]{
  colback=lightblue,
  colframe=problemcolor,
  title=Problem,
  fonttitle=\bfseries,
  boxrule=2pt,
  #1
}

\newtcolorbox{solution}[1][]{
  colback=lightgreen,
  colframe=solutioncolor,
  title=Solution,
  fonttitle=\bfseries,
  boxrule=1pt,
  breakable,
  #1
}

\newtcolorbox{hint}[1][]{
  colback=orange!10,
  colframe=hintcolor,
  title=Hint,
  fonttitle=\bfseries,
  boxrule=1pt,
  #1
}

\newtcolorbox{answer}[1][]{
  colback=gray!10,
  colframe=gray!70,
  title=Answer,
  fonttitle=\bfseries,
  boxrule=1pt,
  #1
}

% Numbered problem environment
\newcounter{problemnum}
\newenvironment{exercise}[1][]
  {\stepcounter{problemnum}
   \begin{problem}[title=Problem \theproblemnum, #1]}
  {\end{problem}}

% Multiple choice environment
\newenvironment{multichoice}
  {\begin{enumerate}[label=(\Alph*)]}
  {\end{enumerate}}

% Short answer lines
\newcommand{\answerline}[1][3cm]{%
  \rule{#1}{0.4pt}
}

% Score box
\newcommand{\scorebox}[1][2cm]{%
  \begin{tcolorbox}[colback=white,colframe=black,width=#1,height=1cm,valign=center]
    \centering Score: \rule{1cm}{0.4pt} / \rule{1cm}{0.4pt}
  \end{tcolorbox}
}

% Instructions box
\newtcolorbox{instructions}{
  colback=yellow!10,
  colframe=orange,
  title=Instructions,
  fonttitle=\bfseries,
  boxrule=2pt
}

% Custom list styles for exercises
\setlist[enumerate]{label=\textcolor{problemcolor}{\arabic*.}}
\setlist[itemize]{label=\textcolor{exercisecolor}{\textbullet}}

% Hyperlink setup
\hypersetup{
    colorlinks=true,
    linkcolor=problemcolor,
    urlcolor=problemcolor,
    citecolor=problemcolor
}
