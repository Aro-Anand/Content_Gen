# LaTeX Templates

This folder contains LaTeX class files and templates for generating educational content.

## Class Files (cls/)

### 1. notes.cls
- **Purpose**: For creating educational notes and presentation slides
- **Base**: Beamer class
- **Features**: 
  - Multiple aspect ratios support (16:9, 4:3, etc.)
  - Customizable themes and colors
  - Section/subsection navigation
  - Q&A pages
  - Multiple language support (English, Chinese)
  - University branding support

### 2. material.cls
- **Purpose**: For creating comprehensive educational materials and handouts
- **Base**: Article class
- **Features**:
  - Professional layout with headers/footers
  - Custom environments (definition, example, note, warning)
  - Color-coded sections
  - Hyperlinked table of contents
  - Custom title page

### 3. exercise.cls
- **Purpose**: For creating exercise sets and problem sheets
- **Base**: Article class  
- **Features**:
  - Problem numbering system
  - Solution environments
  - Multiple choice questions
  - Hint boxes
  - Score tracking
  - Instructions sections

### 4. examples.cls
- **Purpose**: For creating worked examples and step-by-step solutions
- **Base**: Article class
- **Features**:
  - Step-by-step solution tracking
  - Result highlighting
  - Quick reference boxes
  - "Try it yourself" sections
  - Mathematical calculation environments

## Usage

### In LaTeX Documents

```latex
\documentclass{notes}  % or material, exercise, examples
\subject{Mathematics}
\grade{Grade 10}
\title{Introduction to Real Numbers}
\author{Content Generation System}
\date{\today}

\begin{document}
\maketitle

% Your content here

\end{document}
```

### Custom Commands Available

All classes provide these custom commands:
- `\subject{Subject Name}` - Set the subject
- `\grade{Grade Level}` - Set the grade level
- `\title{Title}` - Set the document title

### Class-Specific Environments

#### Notes Class (Beamer-based)
- Standard Beamer environments (frame, itemize, etc.)
- `\QApage` - Q&A slide
- `\themecolor{colorbg|white}` - Switch themes

#### Material Class
- `\begin{definition}...\end{definition}`
- `\begin{example}...\end{example}`
- `\begin{note}...\end{note}`
- `\begin{warning}...\end{warning}`

#### Exercise Class
- `\begin{problem}...\end{problem}`
- `\begin{solution}...\end{solution}`
- `\begin{hint}...\end{hint}`
- `\begin{answer}...\end{answer}`
- `\begin{multichoice}...\end{multichoice}`
- `\answerline[width]` - Answer line
- `\scorebox[width]` - Score tracking box

#### Examples Class
- `\begin{example}...\end{example}`
- `\begin{solution}...\end{solution}`
- `\begin{step}...\end{step}`
- `\begin{result}...\end{result}`
- `\begin{explanation}...\end{explanation}`
- `\begin{tryit}...\end{tryit}`

## Color Schemes

Each class uses a distinct color scheme:
- **Notes**: Purple/blue academic theme
- **Material**: Blue professional theme  
- **Exercise**: Green exercise theme
- **Examples**: Purple/indigo example theme

## Compilation

All classes require:
- pdfLaTeX, XeLaTeX, or LuaLaTeX
- Standard LaTeX packages (automatically loaded)
- For notes.cls: Beamer-compatible compiler

## Customization

Each class can be customized by:
1. Modifying color definitions
2. Adjusting geometry settings
3. Adding custom environments
4. Changing font settings

## Integration with Content Generation System

These classes are automatically used by the Content Generation System based on the content type requested:
- `content_type: "Notes"` → uses notes.cls
- `content_type: "Material"` → uses material.cls  
- `content_type: "Exercise"` → uses exercise.cls
- `content_type: "Examples"` → uses examples.cls
