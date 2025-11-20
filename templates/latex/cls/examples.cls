\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{examples}[2024/11/19 v1.0 Educational Examples Class]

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
\RequirePackage{mdframed}

% Page geometry
\geometry{
    left=2.5cm,
    right=2.5cm,
    top=3cm,
    bottom=3cm,
    headheight=14pt
}

% Colors for examples
\definecolor{examplecolor}{RGB}{103, 58, 183}
\definecolor{stepcolor}{RGB}{63, 81, 181}
\definecolor{resultcolor}{RGB}{76, 175, 80}
\definecolor{notecolor}{RGB}{255, 193, 7}
\definecolor{lightpurple}{RGB}{237, 231, 246}
\definecolor{lightindigo}{RGB}{232, 234, 246}

% Header and footer
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\textcolor{examplecolor}{\textbf{Examples: \@subject}}}
\fancyhead[C]{\textcolor{stepcolor}{\@title}}
\fancyhead[R]{\textcolor{examplecolor}{\@grade}}
\fancyfoot[C]{\textcolor{stepcolor}{\thepage}}

% Title formatting
\titleformat{\section}
  {\Large\bfseries\color{examplecolor}}
  {Example \thesection:}{0.5em}{}

\titleformat{\subsection}
  {\large\bfseries\color{stepcolor}}
  {\thesubsection}{0.5em}{}

% Custom commands
\newcommand{\subject}[1]{\def\@subject{#1}}
\newcommand{\grade}[1]{\def\@grade{#1}}
\newcommand{\topic}[1]{\def\@topic{#1}}
\newcommand{\level}[1]{\def\@level{#1}}

% Default values
\def\@subject{Mathematics}
\def\@grade{Grade 10}
\def\@topic{General Topic}
\def\@level{Intermediate}

% Custom title page
\renewcommand{\maketitle}{%
  \begin{titlepage}
    \centering
    \vspace*{2cm}
    
    {\Huge\bfseries\color{examplecolor}Worked Examples\par}
    \vspace{1cm}
    
    {\Large\bfseries\color{stepcolor}\@title\par}
    \vspace{0.8cm}
    
    {\large\color{examplecolor}\@subject\par}
    \vspace{0.3cm}
    
    {\large\color{examplecolor}\@grade\par}
    \vspace{0.3cm}
    
    {\large\color{stepcolor}\@topic\par}
    \vspace{1cm}
    
    \begin{tcolorbox}[colback=lightpurple,colframe=examplecolor,width=0.8\textwidth]
      \centering
      \textbf{Example Set Information}\\[0.5cm]
      \textbf{Topic:} \@topic\\
      \textbf{Level:} \@level\\
      \textbf{Date:} \@date
    \end{tcolorbox}
    
    \vfill
  \end{titlepage}
}

% Example environments
\newtcolorbox{example}[1][]{
  colback=lightpurple,
  colframe=examplecolor,
  title=Example,
  fonttitle=\bfseries,
  boxrule=2pt,
  breakable,
  #1
}

\newtcolorbox{solution}[1][]{
  colback=lightindigo,
  colframe=stepcolor,
  title=Solution,
  fonttitle=\bfseries,
  boxrule=1.5pt,
  breakable,
  #1
}

\newtcolorbox{step}[1][]{
  colback=blue!5,
  colframe=stepcolor,
  title=Step,
  fonttitle=\bfseries,
  boxrule=1pt,
  #1
}

\newtcolorbox{result}[1][]{
  colback=green!10,
  colframe=resultcolor,
  title=Final Answer,
  fonttitle=\bfseries,
  boxrule=2pt,
  #1
}

\newtcolorbox{explanation}[1][]{
  colback=yellow!10,
  colframe=notecolor,
  title=Explanation,
  fonttitle=\bfseries,
  boxrule=1pt,
  #1
}

% Numbered example environment
\newcounter{examplenum}
\newenvironment{workexample}[1][]
  {\stepcounter{examplenum}
   \begin{example}[title=Example \theexamplenum, #1]}
  {\end{example}}

% Step-by-step solution environment
\newcounter{stepnum}[examplenum]
\newenvironment{stepbystep}
  {\setcounter{stepnum}{0}}
  {}

\newenvironment{solutionstep}[1][]
  {\stepcounter{stepnum}
   \begin{step}[title=Step \thestepnum, #1]}
  {\end{step}}

% Quick reference box
\newtcolorbox{quickref}{
  colback=gray!10,
  colframe=gray!70,
  title=Quick Reference,
  fonttitle=\bfseries,
  boxrule=1pt
}

% Try it yourself box
\newtcolorbox{tryit}{
  colback=orange!10,
  colframe=orange,
  title=Try It Yourself,
  fonttitle=\bfseries,
  boxrule=2pt
}

% Custom math environments
\newenvironment{calculation}
  {\begin{align}}
  {\end{align}}

\newenvironment{workingout}
  {\begin{align*}}
  {\end{align*}}

% Custom list styles
\setlist[enumerate]{label=\textcolor{stepcolor}{\arabic*.}}
\setlist[itemize]{label=\textcolor{examplecolor}{\textbullet}}

% Hyperlink setup
\hypersetup{
    colorlinks=true,
    linkcolor=stepcolor,
    urlcolor=stepcolor,
    citecolor=stepcolor
}
