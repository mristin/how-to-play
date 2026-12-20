# Authoring guide for the Catan slide decks

Audience: an adult who knows the rules of base Catan (3-4 players) but keeps
losing to their rival, a strong and experienced player. Ten lectures
teach them to win. Tone: friendly, direct, second person ("you"), concrete,
occasionally humorous. The decks are also downloaded for self-study, so the
slides must stand on their own (short but complete statements, not keywords
only).

## File layout and build

Each lecture is a Beamer deck in `settlers-of-catan/lecture-NN-slug/main.tex`:

```latex
\documentclass[aspectratio=169,11pt,xcolor={dvipsnames,table}]{beamer}
\input{../common/catan-slides}
\lecturesetup{N}{Title}{Subtitle}
\begin{document}
\makelecturetitle
\begin{frame}{Frame title}{Optional subtitle} ... \end{frame}
...
\end{document}
```

Build (LaTeX is installed locally):
`cd settlers-of-catan/lecture-NN-slug && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`
Handout (no animation steps):
`latexmk -pdf -jobname=handout -usepretex='\PassOptionsToClass{handout}{beamer}' main.tex`
Structural check: `python3 scripts/check_lecture.py <file>` (must print OK).
Visual check: `pdftoppm -r 45 -png main.pdf /some/scratch/dir/p` and look at the images.

## Required structure of every deck

1. `\makelecturetitle`; a "last lecture / this lecture" frame; an `objectives` frame.
2. Content: roughly 35-55 frames grouped with `\section{...}` (no TOC needed,
   but you may add `\partslide{Part title}{subtitle}` dividers between parts).
   - One idea per frame. At most ~6 bullets or ~70 words of running text.
   - LOTS of TikZ: boards, arrows, callouts, charts, flowcharts, timelines.
     Aim for 15+ frames with a TikZ diagram, and 8+ frames that are
     *animated* (built up click by click with overlays).
   - Boxes: `objectives`, `keyidea[title]`, `workedexample[title]`,
     `pitfall[title]`, `rulebox[title]`, `versusrival[title]`,
     `practice[title]`, `summarybox[title]`. One or two per frame, never nested.
   - Tables with booktabs, small enough for the slide (`\small`/`\footnotesize`).
   - Use `columns` for diagram-left / text-right layouts.
3. A `practice` frame (homework for this lecture's games) and a `summarybox` frame.
4. `\partslide{Quiz}{20 questions -- answers at the end}` then quiz frames:
   2-4 questions per frame, all 20 questions in total, numbered
   continuously with `\begin{quiz}{<first number on this frame>}`.
   About 12 multiple choice (use `choices`), the rest short answer/calculation/board.
5. `\partslide{Solutions}{}` then solution frames: 3-5 answers per frame,
   `\begin{solutions}{<first number>}`, each `\answer{...}` + 1-2 sentence why.

## Animation and annotation helpers (catan-slides.tex)

- Bullets one by one: `\begin{itemize}\item<1-> ... \item<2-> ...\end{itemize}`
  or `\begin{itemize}[<+->]`.
- Inside TikZ: `\only<2->{\settlementat{0}{0}{1}{catanblue}}`,
  `\node[visible on=<3->] ...`, `\draw[alt=<2>{catanred}{gray}] ...`,
  `\only<4>{\robberat{1}{0}}`.
- `\highlighthex{q}{r}{colour}`: thick outline around a hex.
- Coordinates: `(\hexcenter{q}{r})`, `(\cornerpt{q}{r}{k})`.
- `\draw[catanarrow] (a) -- (b);` thick accent arrow; `catanarrowthin`.
- `\node[callout] (x) at (3,1) {12 pips!};` annotation label.
- Reveal a whole box later:
  `\begin{uncoverenv}<3->\begin{keyidea} ... \end{keyidea}\end{uncoverenv}`
  (do NOT write `\begin{keyidea}<3->`).
- Text: `\alert{...}`, `\pause`, `\only<2>{...}`, `\uncover<2->{...}`.
- Keep the layout stable across clicks: prefer `\uncover`/`visible on`
  (reserves space) over `\only` for text blocks.

## Board and inline macros (catan-board.tex)

Pip colours (use them for every number/pip-based chart; tokens use them
automatically): 6/8 `pipfive` (red), 5/9 `pipfour` (blue), 4/10 `pipthree`
(green), 3/11 `piptwo` (orange), 2/12 `pipone` (plum), 7 black.
`\catansettokcol{n}` sets `\catantokcol` for a number,
`\catansetpipcol{p}` sets `\catanpipcol` for a pip count.

Inline: `\wood \brick \sheep \wheat \ore`, `2\VP`, `\tok{6}` (2-12, not 7),
`\pipcount{6}`.

Board (pointy-top hexes, circumradius 1, axial coordinates (q,r); +q = right,
+r = one row down and half a hex right; resources: wood, brick, sheep, wheat,
ore, desert, sea):

- `\catanhex{q}{r}{resource}{number}`, `\catanhexplain{q}{r}{resource}`,
  `\catanlabel{q}{r}{text}`
- corners k=0..5 counter-clockwise from upper-right: 1=top, 0=upper-right,
  5=lower-right, 4=bottom, 3=lower-left, 2=upper-left. Edge k joins corner k and k+1.
- `\settlementat{q}{r}{k}{colour}`, `\cityat{q}{r}{k}{colour}`,
  `\roadat{q}{r}{k}{colour}`, `\spotat{q}{r}{k}{A}`, `\robberat{q}{r}`,
  `\roadnum{q}{r}{k}{n}` (number a road segment).
- player colours: `catanred`, `catanblue`, `catanorange`, `catanwhite`.
  Convention: the reader is **blue**, the rival is **red**.
- Draw hexes first, then roads, then pieces, then arrows/callouts.
- A 7-hex flower at scale 0.8-0.9 fits nicely in half a slide; a full
  19-hex board needs scale ~0.5 and a whole frame.
- Respect the official rule: no 6 next to an 8 (red numbers never adjacent).

Shared corners: every inner corner belongs to three hexes and can be
addressed from any of them (verified identities):

| corner of (q,r) | same as                              |
|-----------------|--------------------------------------|
| 0 upper-right   | 2 of (q+1,r), 4 of (q+1,r-1)         |
| 1 top           | 3 of (q+1,r-1), 5 of (q,r-1)         |
| 2 upper-left    | 0 of (q-1,r), 4 of (q,r-1)           |
| 3 lower-left    | 5 of (q-1,r), 1 of (q-1,r+1)         |
| 4 bottom        | 0 of (q-1,r+1), 2 of (q,r+1)         |
| 5 lower-right   | 3 of (q+1,r), 1 of (q,r+1)           |

Neighbours of (q,r): right (q+1,r), left (q-1,r), down-right (q,r+1),
down-left (q-1,r+1), up-right (q+1,r-1), up-left (q,r-1).

So a settlement touching three hexes A=(0,0), B=(1,0), C=(0,1) is at
corner 5 of (0,0).

## LaTeX safety rules

- Only packages loaded by catan-slides.tex. No `\usepackage` in decks.
  Do NOT use enumitem (it breaks beamer lists).
- ASCII only: ``` ``quotes'' ```, `--`, `\ldots`, `$\times$`, `\%`.
- Escape `% & # _ $` in prose.
- No `\tok`/TikZ in frame titles, section titles or box titles.
- Frames with verbatim need `[fragile]` (avoid verbatim).
- The log must have no errors, no `Overfull \vbox` and no `Overfull \hbox`
  above ~3pt. Beamer can silently push content off the bottom of a slide:
  always render the PDF and look at it.

## Rules facts (base game, use these exact numbers)

- Terrain: 19 hexes: 4 forest (wood), 4 pasture (sheep), 4 fields (wheat),
  3 hills (brick), 3 mountains (ore), 1 desert. 9 harbours: 4 generic 3:1,
  5 specific 2:1 (one per resource).
- Number tokens: 18: one each of 2 and 12, two each of 3,4,5,6,8,9,10,11.
  Pips: 2/12=1, 3/11=2, 4/10=3, 5/9=4, 6/8=5. Total pips on the board = 58.
  P(roll n) = pips/36. P(7) = 6/36 = 1/6.
- Each roll of the dice, a hex with p pips produces with probability p/36.
  In a 4-player game one round = 4 rolls, so a settlement on a p-pip hex yields
  about 4p/36 = p/9 cards per round; a city doubles that.
- Costs: road = wood+brick; settlement = wood+brick+wheat+sheep;
  city = 3 ore + 2 wheat; development card = ore+wheat+sheep.
- Pieces per player: 15 roads, 5 settlements, 4 cities.
  Bank: 19 cards of each resource.
- Distance rule: no settlement adjacent to another settlement/city.
- Setup: snake order 1-2-3-4-4-3-2-1; second settlement gives one card of
  each adjacent terrain.
- Rolling 7: every player with more than 7 cards (8 or more) discards half,
  rounded down; mover moves the robber to a new hex and steals one random card
  from a player with a building on that hex. Robber blocks production of its hex.
- Development cards: 25 total: 14 knights, 5 victory point, 2 road building,
  2 year of plenty, 2 monopoly. At most one dev card played per turn (any time
  in your turn, including before rolling); not one bought this turn
  (except a VP card that wins the game). VP cards stay hidden until you win.
- Longest Road: at least 5 continuous road segments, 2\VP; ties keep the holder;
  an opponent settlement can break a road.
- Largest Army: at least 3 played knights, 2\VP; must exceed holder to take it.
- Win: 10\VP during your own turn.
- Trading: only the active player trades with others; bank 4:1, harbours 3:1
  or 2:1. No giving cards away for free in standard rules.
