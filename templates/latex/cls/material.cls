\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{material}[2024/11/19 v1.0 Educational Material Class]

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

% Page geometry
\geometry{
    left=2.5cm,
    right=2.5cm,
    top=3cm,
    bottom=3cm,
    headheight=14pt
}

% Colors
\definecolor{primarycolor}{RGB}{41, 128, 185}
\definecolor{secondarycolor}{RGB}{52, 73, 94}
\definecolor{accentcolor}{RGB}{231, 76, 60}
\definecolor{lightgray}{RGB}{236, 240, 241}

% Header and footer
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\textcolor{primarycolor}{\textbf{\@subject}}}
\fancyhead[C]{\textcolor{secondarycolor}{\@title}}
\fancyhead[R]{\textcolor{primarycolor}{\@grade}}
\fancyfoot[C]{\textcolor{secondarycolor}{\thepage}}

% Title formatting
\titleformat{\section}
  {\Large\bfseries\color{primarycolor}}
  {\thesection}{1em}{}

\titleformat{\subsection}
  {\large\bfseries\color{secondarycolor}}
  {\thesubsection}{1em}{}

\titleformat{\subsubsection}
  {\normalsize\bfseries\color{secondarycolor}}
  {\thesubsubsection}{1em}{}

% Custom commands
\newcommand{\subject}[1]{\def\@subject{#1}}
\newcommand{\grade}[1]{\def\@grade{#1}}
\newcommand{\chapter}[1]{\def\@chapter{#1}}

% Default values
\def\@subject{Educational Material}
\def\@grade{General}
\def\@chapter{Chapter}

% Custom title page
\renewcommand{\maketitle}{%
  \begin{titlepage}
    \centering
    \vspace*{2cm}
    
    {\Huge\bfseries\color{primarycolor}\@title\par}
    \vspace{1cm}
    
    {\Large\color{secondarycolor}\@subject\par}
    \vspace{0.5cm}
    
    {\large\color{secondarycolor}\@grade\par}
    \vspace{0.5cm}
    
    {\large\color{secondarycolor}\@chapter\par}
    \vspace{2cm}
    
    {\large\@author\par}
    \vspace{0.5cm}
    
    {\large\@date\par}
    
    \vfill
  \end{titlepage}
}

% Custom environments
\newtcolorbox{definition}{
  colback=lightgray,
  colframe=primarycolor,
  title=Definition,
  fonttitle=\bfseries,
  boxrule=2pt
}

\newtcolorbox{example}{
  colback=blue!5,
  colframe=blue!50,
  title=Example,
  fonttitle=\bfseries,
  boxrule=1pt
}

\newtcolorbox{note}{
  colback=yellow!10,
  colframe=orange,
  title=Note,
  fonttitle=\bfseries,
  boxrule=1pt
}

\newtcolorbox{warning}{
  colback=red!5,
  colframe=red,
  title=Important,
  fonttitle=\bfseries,
  boxrule=2pt
}

% Custom list styles
\setlist[itemize]{label=\textcolor{primarycolor}{\textbullet}}
\setlist[enumerate]{label=\textcolor{primarycolor}{\arabic*.}}

% Hyperlink setup
\hypersetup{
    colorlinks=true,
    linkcolor=primarycolor,
    urlcolor=primarycolor,
    citecolor=primarycolor
}
