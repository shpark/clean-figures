---
name: clean-figures
description: Draw technical figures for software, firmware, hardware and systems as inline SVG in one clean datasheet style, black and grey first. Covers swimlanes over time (tasks, threads, CPUs, interrupts), state machines, architecture and data flow, memory maps, registers, packet formats, stacked parts, boot timelines, plots, waveforms, circuits and calculations with labelled numbers. Also quizzes that answer at once, where the reader can choose inside the figure, and one clean style for tables of values on HTML pages that have none, and page parts to match: notes and warnings, summaries, explained code, tabs, steps, changelogs, key facts, comparisons, status labels, and a switch between two languages (EN | KO) at the top right of a page. Use when a manual, book, README or web page needs an engineering figure, when ASCII art should become a drawing, or when existing figures should look alike.
---

# Clean figures

Figures look like the ones in a datasheet or a baseline textbook: thin black lines, one letter size, grey only where it means something. Colour is a rare exception. No decoration, icons or gradients, and no shaded or rendered 3D. A slanted line drawing is fine when the stacking or the position of parts is the point.

Everything needed is in this folder:
- `scripts/cleanfig.py`: the drawing library (Python standard library only). Read the comments of its methods before drawing.
- `scripts/symbols.py`: circuit symbols for `Fig`: capacitor, inductor, diode, switch, source, supply, transistors, gates, flip-flop. The connection points are listed at its top. End every wire exactly there.
- `scripts/cleanfig.js`: the same library for a figure that changes in the browser. Python keyword arguments go into an object at the end: `f.text(150, 50, "start", {cls: "small"})`. The page must come from a web server. Under node, `render(waveform(...))` returns `[html, svg]`. Use the Python one for all other figures.
- `assets/clean-figures.css`: the style of the figures, of tables (see "Tables" below), of code (see "Code" below) and of `<details>` (see "Text to open"). Load it once per page.
- `assets/components.css` and `components/`: notes, summaries, code, tabs, steps and other parts of a page, see "Components" below.
- `assets/catppuccin.css`: the four Catppuccin colour themes. Latte is the default for standalone HTML pages, see "Colour themes" below.
- `scripts/quiz.js` and `assets/quiz.css`: quizzes, see "Quizzes" below.
- `scripts/highlight.py`: marks keywords, comments, strings and so on in code, see "Code" below. `finish.py` calls it.
- `scripts/finish.py`: adds "Last updated" and a contents list to a standalone page, see "Contents and date" below, folds its glossary, and marks its code. It puts `scripts/beside.js` into a page with wide blocks.
- `scripts/book.py`: builds an mdBook in this look, see "mdBook" below. It brings `assets/book.css`, `scripts/copy.js` and `scripts/search-cjk.js` along.
- `scripts/check_figures.py`: finds label problems, and quizzes that were not built, in a browser.

## Choose the kind of figure

| The reader asks | Draw | With |
|---|---|---|
| Who runs or waits when? How long does it take? | Swimlanes on a real time axis | `@waveform`: `lane`, `message`, `blocked`, `event`, `span` |
| Which modes exist, and what changes them? | State machine | `@figure`: `state`, `line`, `bend`, `rim` |
| What are the parts, and what flows between them? | Block or layer diagram | `@figure`: `box`, `line`, `blocked` |
| Where is it in memory? What do the bits mean? | Memory map, stack, register, packet | `@figure`: `memory`, `fields` |
| How does one quantity depend on another? | Plot | `@figure`: `axes`, `line`, `smooth`, `lab`, `legend` |
| When do signals change? | Waveforms | `@waveform`: `bit`, `bus`, `guide`, `band`, `span` |
| How are parts stacked or placed? | Section, or slanted view | `@figure`: `rect`, `leader`; `view`, `slab`, `spot`, `leader` |
| Which number is what in this sum? | Calculation with labelled blocks | `@figure`: `sums` |
| How is it wired? | Circuit | `@figure`: `resistor`, `ground`, `buffer` and `symbols.py` |

Use Mermaid instead when only the order or the links matter and no exact position, size or time does: sequence diagrams (who calls whom) and simple flowcharts. It arranges them by itself, and GitHub shows them directly. Do not imitate it here.

Swimlanes need real or illustrative times. Rows of all `@waveform` kinds can share one figure, for example an interrupt signal above the tasks it wakes.

## Work order
1. Decide what one thing the reader should see. If a sentence or a table says it better, do not draw. Program output, logs and code stay text.
2. Write a script that draws the figure from real numbers. Never edit the SVG by hand.
3. Put the figures into a page and run `python3 scripts/check_figures.py PAGE.html --shots shots` (needs `pip install playwright` and `playwright install chromium`, or CHROMIUM set to an installed browser). It finds cut, crossed, overlapping and too wide labels.
4. Open the three pictures (light, dark, phone) and look. The checker does not see arrows that point the wrong way, lines that start nowhere, uneven spacing or a wrong statement.

```python
import sys
sys.path.insert(0, "PATH/TO/clean-figures/scripts")
from cleanfig import figure, main, waveform

@waveform("wake-up", "An interrupt wakes a task", "The handler runs from 5 to 9 µs. The task waits until 12 µs and runs until 30 µs.",
          "The task starts 7 µs after the interrupt. Grey: running. Empty box: ready. Illustrative values, to scale.",
          scale=[(0, 0), (40, 620)], unit="µs", ticks=[0, 5, 12, 30, 40])
def _(w):
    w.lane("Handler", [(5, 9, "run", "ISR")])
    w.lane("Task", [(9, 12, "wait", ""), (12, 30, "run", "read data")])
    w.message("Handler", 9, "Task", 9, "wake")
    w.span(5, 12, "7 µs")

@figure("ready-states", "Ready states", "Two states. start moves IDLE to BUSY, and done moves BUSY to IDLE.", "The block is busy from start until done.")
def _(f):
    f.state(60, 60, "IDLE")
    f.state(240, 60, "BUSY")
    f.bend(f.rim(60, 60, -30), (120, 22), (180, 22), f.rim(240, 60, -150))
    f.bend(f.rim(240, 60, 150), (180, 98), (120, 98), f.rim(60, 60, 30))
    f.text(150, 20, "start")
    f.text(150, 110, "done")

main("figures")
```

This writes `figures/NAME.html` (a `<figure>` to put into a page) and `figures/NAME.svg` (a file for an image link, black on white).
- Standalone HTML page, one that you write yourself: use Catppuccin Latte, unless the user asks for another look. See "Colour themes" below for the page to start from.
- HTML page that already has a look: load the CSS, paste the fragment, and set `--figure-bg` to the page background. Do not add a theme. A page that can be dark must set `color-scheme`, also when it has its own dark switch: the figures choose their dark greys and highlight colours by it.
- mdBook: for a new book, or one that may take this look, use `scripts/book.py`, see "mdBook" below. For a book that keeps its look, list the CSS in `additional-css`. In both, write `{{#include figures/NAME.html}}` on its own line with an empty line before and after. Dark themes work without further settings.
- GitHub README: `![what it shows](figures/NAME.svg)`, with the caption as text below it, because the file does not contain it. An image cannot scroll on a phone: keep it below about 500 px wide if you can.

## Side notes
A side note holds what helps some readers at one place, but would interrupt the text: what a term means, where a number comes from, a small exception. Write one to three short sentences, and name the word it belongs to in bold at the start.

```html
<div class="with-note"><p>The text of the paragraph.</p><aside><b>Term</b>: what it means here.</aside></div>
```

- In a window of 1400 px or more, the note stands to the right of the text column, level with the first line of the block. In a narrow window it follows the block. So the text must not say "see right".
- Several paragraphs or a table with one note: put them into one `<div>` before the `<aside>`. A note that is longer than its text leaves a gap below the text: shorten it, or wrap more of the text.
- What every reader needs stays in the text. What is long goes into `<details>`.
- At most one note for each block, and only a few on a page. The page needs one centred column of at most 820 px.

## Style rules
- Units are pixels. Start with at most 760 wide: that fits a text column of about 780 px.
- Use the width of the column. The page centres a figure, and enlarges it by up to 1/7 when there is room: then its letters are as large as the text. So a figure drawn 600 to 690 wide fills the column. One below about 450 looks small and lost on a desktop: put its parts side by side instead of below each other, or give them more room. Do not draw a figure narrow only because of phones: there it scrolls. Put what matters most at the left.
- A block with figures may be wider than the text column when it needs the room: for two or more columns of figures, or for a figure that is too complex for 760 px, so that labels would be cut, broken over lines or left out. The text keeps its width.
  - One large figure: call `f.wide()` first (`width=` of a `@waveform`), then draw up to 1200 px.
  - Columns: put the figures into `<div class="side-by-side">`. `style="--column:440px"` sets the smallest width of a column (700 px without it), and `--max` the width of the block (1560 px).
  - The CSS centres the block on the text column and lets it stand out on both sides. In a narrow window the columns go below each other, and a large figure scrolls.
  - Use the room for content, not for longer lines and bigger empty boxes.
  - This needs a page with one centred column. In a README, and in an mdBook that `book.py` does not build, stay at 760 px.
- Text is 14 px, about 7.4 px per letter: make boxes wide enough. `{V_DD}` gives a subscript in labels inside the picture only.
- Lines are 1.6 px; axes, dimension lines and guides 1 px. One kind of arrowhead.
- Black and grey first; see "Colour" below. The second curve is dashed (`cls="wave second"`), the third dotted (`cls="wave third"`). A label, the legend of a plot or the caption explains every grey area and every dashed line.
- Bold only for names of blocks and states.
- One direction of reading: left to right or top to bottom. Lines run straight or with right angles, and cross as little as possible. Curves are for state machines.
- An arrow means one thing in one figure (a call, data, or control). If there are two, make one dashed and explain it.
- Lanes: grey is running, an empty box is waiting, only the line is idle. Sort lanes so that messages go to a neighbour lane. To mark a phase of all lanes, such as a stop of all threads, put a `guide` at both ends after the last lane and a named `span` below. A `guide` also helps where a change in one lane causes a change in another; `start="Handler"` lets it begin below that lane, so that it misses a label.
- A time chart that you draw with `@figure`, for example with a logarithmic axis, follows the same rule as lanes: one horizontal line for each participant, with its name at the left and its marks on the line, and thin vertical guides at the times that matter. A dot in an empty area belongs to nobody. Two that wait for different things are two lines.
- Bars start at zero: `f.rect(x, y, w, h, "bar")` after `f.axes(...)`, with the value written beside them.
- Resistors are zigzags. Rectangles are blocks or physical parts, never resistors. A dot joins wires; crossing wires without a dot are not joined. A small open circle is a terminal: end the wire at its edge.
- Signal edges are sloped, never vertical. The labelled time is the middle of the edge. Two edges need at least 8 px between them, so at most about 38 clock periods fit into one figure. Draw a shorter example instead of a longer clock.
- `bus` draws an X wherever one part follows another, also before and after grey: that is where the value changes. The row stays open at both ends of the picture, because the signal goes on. Use it for signal values only. Tasks and other activities are lanes, with straight ends.
- Grey in a bus means "may be changing". The stronger grey means "undecided"; write that word inside.
- Stacked parts: a flat section shows layers and connections best, a slanted view shows how parts stand side by side or line up. In a slanted view draw outlines only, from the back to the front and from the bottom to the top. Grey marks one kind of part, never light or shadow. To show what is between layers, draw them apart and say so.
- Plots use calculated points or measured data. Keep the formula or the data in the script. Axis titles look like "Clock frequency (GHz)".
- Write numbers as 1,000 and 63.2%. Say "not to scale" when it is not, and "illustrative" when values are invented.

## Blocked transfers
When a send, a write or a call does not get through (lock taken, queue full, access refused), draw the arrow that was tried and put an X on it. A box that says "failed" shows neither what was tried nor where it stopped.
- `w.blocked("Core 1", 10, "Mailbox", "already taken")` in a `@waveform`, after both rows. `f.blocked((200, 180), (360, 180), "no access")` in a `@figure`.
- The words beside the X give the reason, not "failed". The caption explains the X once.
- The X is red. Mark nothing else about the failure in red.
- If a later try gets through, draw it as a normal `message` to the same row. In a pair of figures, before and after, the same arrow stands at the same place without the X.

## Figures with steps
Animate, or let the reader step through a figure, only when the order or a movement is the point. Use `cleanfig.js`, and give play, pause and step buttons. The page must make sense without them.
- Nothing on the page may move when the reader presses a button. `Fig` cuts its picture to its contents, so a frame with one more label gets another size. Start every frame with the same `f.rect(x, y, w, h, "blank")`, large enough for all frames. In a `Wave`, draw all rows and spans in every frame.
- Check it under node: `new Set(frames.map(f => render(f)[0].match(/viewBox="[^"]+"/)[0])).size === 1`.
- Text that changes with the step stands below the figure. Put the texts of all steps into one grid cell and show one of them, so that the space is always as high as the longest text.
- A button whose word changes (Play, Pause) gets a `min-width`.
- At most one thing is highlighted in each step: what works now, or what moves.

## Legends of plots
- If a label fits directly on each curve, that is the best choice. One curve needs no legend.
- Any other plot with two or more kinds of line gets a `legend`, with the default `place="top"` unless there is a reason for another one. The caption then does not explain the lines. It stays when it says what to see, what a grey area means, or that values are illustrative or not to scale. Otherwise make it `""`.
- Two plots side by side with the same lines share one legend: give the frame around both, with their names. For `"inside"`, give the frame of the one plot that holds the box, without its name.

```python
f.legend((60, 560, 20, 230), [("{t_RC} = 1 ms", "wave"), ("{t_RC} = 2 ms", "wave second"), ("gained in this ms", "bar")])      # frame: left, right, top, bottom
```

| `place` | Where | Good for | Weak point |
|---|---|---|---|
| `"top"` | centred row above the plot | most plots, also two that share it | cut on a phone |
| `"top-left"` | row from the left edge | a figure with a left-aligned title | a long row is cut on a phone |
| `"stacked"` | column above the left edge | phones, long names | takes 24 px of height for each item |
| `"right"` | column beside the plot | many items, a narrow plot | needs about 75 px and the longest name beside the plot, off the screen on a phone |
| `"inside"` | box in the lower right corner, `"inside top-left"` for another one | a plot with an empty corner | hides what is behind it: draw it last and look at the picture |

- A wide figure scrolls sideways on a phone, and then only `"stacked"`, or a box in a left corner, is visible at once. Use `"stacked"` when phones matter.
- In one document use one place where possible.
- Do not ask the user for the place. Only when they want to choose it, draw the figure once for each place with `candidates("NAME", "Title", "Description.", draw)`, where `draw(f, place)` is the drawing function. The caption names the place, and a place that makes the figure too wide is left out with a message. Leave out yourself a place that cannot work, such as `"inside"` without an empty corner: `places=("top", "stacked")`. Ask for one, keep it with `@figure`, and delete the other figures and their files.

## Calculations
- Labelled blocks are for sums whose numbers need names: budgets, delays, margins, sizes. If the units already say what each number is, or there is only one step, write a simple formula. For the same sum in several cases, use a table with one row for each case.
- `"key"` marks at most one term in each line, the one that the text is about. The result is bold and has its unit.
- A calculation ends with its number. "Passes", "too late" or "OK" is a conclusion: write it in the caption or the text, never behind the result.
- Names have one to three short words. Split a line that is wider than the page.

```python
f.sums(110, 0, [("time left", "=", ("16.7 ms", "one frame"), "− (", ("9.0", "game logic"), "+", ("6.2", "drawing", "key"), ") =", ("1.5 ms", "", "result"))])
```

## Tables
First ask if the target already gives tables a look:
- **It does:** mdBook, GitHub, other documentation generators, or a page with its own table CSS. Write a normal table there (Markdown where you can), without `class="data"`. It then looks like the other tables of that book or site.
- **It does not:** a plain HTML page, such as one that you write yourself. Browsers show a bare table without lines and with little space. Use `<div class="scroll"><table class="data">`, which `clean-figures.css` styles like the figures. Do not write table CSS in the page.

```html
<div class="scroll"><table class="data">
<caption>Time to read a file, in ms, by size. Grey: with the cache on. Illustrative values.</caption>
<thead><tr><th>Disk</th><th class="text">Cache</th><th>1 MB</th><th>8 MB</th></tr></thead>
<tbody>
<tr class="group"><th rowspan="2">SSD<small>SATA</small></th><td class="text">off</td><td>2.1</td><td>16.4</td></tr>
<tr class="alt"><td class="text">on</td><td>0.2</td><td>1.3</td></tr>
<tr class="group"><th rowspan="2">Hard disk<small>7,200 rpm</small></th><td class="text">off</td><td>17.0</td><td>61.0</td></tr>
<tr class="alt"><td class="text">on</td><td>0.2</td><td>1.3</td></tr>
</tbody>
</table></div>
```

- Only horizontal lines: a strong one below the head, and a thin one above each `<tr class="group">`, the first row of a case or a part. A name that covers the group gets `rowspan`, and `<small>` below it for details.
- Numbers stand on the right. Row names (`th` in the body) stand on the left. Give the other cells of words, and their head cell, `class="text"`.
- When rows come in pairs to compare (off and on, before and after), give the second one `class="alt"`: it becomes grey. Grey then means only that. Do not stripe rows for looks.
- The caption above the table names the unit, and says what grey, an empty cell and each mark mean.
- A wide table scrolls sideways on a phone, and the row names then leave the screen. On paper, columns that do not fit are lost. Keep tables narrow.
- `check_figures.py` looks at figures, not at tables, and stops at a page without figures. Look at a table yourself: light, dark and on a phone.

## Code
Put every listing into the box `code-e` of `assets/components.css`, with the file or the kind of output as its name, and where it is from beside it. Write the language on it. Do not mark words by hand, and load no highlighter from the web.

```html
<figure class="cf-code cf-code-e">
<figcaption><b>ring.c</b> <span>release 2.4</span></figcaption>
<pre tabindex="0"><code class="language-c">int n = 0;   // text</code></pre>
</figure>
```

- `python3 scripts/finish.py page.html` marks the words. For a page that `finish.py` is not for, run `python3 scripts/highlight.py page.html`, or call `highlight(page)` in the script that builds it. After a change of the code, run it again.
- Without a theme, code stays black and grey: keywords bold, comments and strings in italics, comments a little grey. A Catppuccin theme adds its colours. Paper is always black and grey.
- Languages: `c`, `cpp`, `rust`, `go`, `python`, `js`, `ts`, `sh`, `asm`, `verilog`, `systemverilog`, `dts`, `ini` (also systemd), `toml`, `yaml`, `json`, `html`, `xml`, `css`. For another one, add its rules to `scripts/highlight.py` and a case to the test, or leave the code plain. Other program output gets `language-text`.
- `language-console`: a line that starts with `$ ` is a command and becomes bold, the output stays plain. `language-log`: the time at the start of a line is grey, and long lines wrap.
- In both, put `<span class="bad">` around the words that show the error, and only those: they become bold and red. Cut a log to the lines that matter, with `...` on a line of its own where lines are missing. The full log goes into `<details>`.
- Say where output comes from: the host or board, the version, the date. Say "illustrative" when it is invented.
- `<mark>`, `<ins>`, `<del>` and `<span>` inside the code stay as they are, so this works in all components with code. In `code-d`, only the marked lines get bold words and colours.
- It knows words, not grammar. Look at the listing: a rare word may get the wrong kind.
- GitHub and mdBook mark code themselves: write a normal Markdown code block there. `book.py` replaces the marks of mdBook by these.

## Components
Parts of a page around the figures. Each has four designs, a to d, in ink and grey and without a script. Callout, code, tabs and change have a fifth, e. These four look like one family, are the usual choice, and look the same in a book of `book.py`. `components/KEY-DESIGN.html` has the HTML of each, for example `components/steps-a.html`: copy it and put your text in. Load `assets/components.css` after `clean-figures.css`. All of them can be seen at https://shpark.github.io/clean-figures/library.html

| The page needs | KEY | Usual | Designs |
|---|---|---|---|
| A note, a warning or a danger that must not be missed | `callout` | e | a: side line, heavier with each level; b: frame with the word on its edge; c: label with its own field for the word; d: rule in large text, reason below; e: grey area with a sign, no frame |
| What a reader in a hurry needs, at the top | `summary` | c | a: main message in large text; b: box of points, each with its section; c: fixed rows: problem, solution, result, limit; d: result as large numbers, old values below |
| The meaning of a term or an abbreviation | `term` | d | a: meaning opens with a click on the word; b: dictionary entry: large word, full name, meaning; c: glossary in two columns, at the end; d: small notes below the paragraph |
| A listing, a log or console output | `code` | e | a: frame with line numbers, one line marked; b: numbered places, explained below; c: each part explained beside it; d: title at the left, other lines in grey; e: thin box with name and source, one line marked, copy button. Also for logs and console output |
| The same thing for several languages or systems | `tabs` | e | a: names on a line, the open one underlined; b: names at the left of the content; c: radio buttons, content opens below the name; d: folder: the open name joins the frame; e: the box of code e with the names in its head, always as high as the longest content |
| Code or settings before and after a change | `change` | e | a: one listing with plus and minus signs; b: before and after side by side; c: table with only the values that changed; d: new version with bars and words; e: the box of code e, the button copies only the new version |
| A procedure in a fixed order | `steps` | a | a: numbered blocks, joined like a flow chart; b: large numbers, as high as the text; c: strip from left to right, for few steps; d: check list, to tick off while working |
| What changed in each version | `changelog` | a | a: heading for each version, kind of change beside; b: revision history table, as in a datasheet; c: time line, dates at the left; d: newest version open, older ones folded |
| Links to the pages before and after | `pager` | a | a: dimension line with the page position inside; b: one frame in two halves; c: next page large, previous one small; d: three rows from the contents list |
| Four to six values, too few for a table | `facts` | a | a: rating plate: one frame, divided into cells; b: dotted lines from name to value; c: first value large, the others beside it; d: small line of text, for below a title |
| Two or more ways, one of them chosen | `compare` | d | a: question in the middle, answers on both sides; b: for and against, frame around the chosen one; c: decision first and large, rejected way below; d: table with a grey column for the choice |
| The state of an item: stable, draft, removed | `status` | a | a: frame: solid, dashed, or none for removed; b: circle before the item: full, half, crossed; c: block on a line, from draft to removed; d: state as a side heading, said once |

- Take the usual design when the user names none. In one document, stay with one design of each component.
- Use a component only where plain text or a list is not enough. A page full of frames has no emphasis left: at most one or two callouts in a chapter. Two callouts never follow each other directly: join them, or put one into the text. A warning says what goes wrong and what to do instead.
- Callouts: `is-warning` and `is-danger` stand beside the class of the design. Danger is for harm that cannot be undone. Keep the word (Note, Warning, Danger) in the text.
- Every group of tabs needs its own `name` for its radio buttons. Every `id` occurs once on a page: change those of `term-a`, `term-c` and `summary-b`. Paper shows all tabs and all meanings.
- `callout-e` has one more level, `is-key` (Key point), for a result or a decision: at most one on a page.
- The e designs get their copy button from `finish.py` or `book.py`. In a console it copies only the commands. Without a script they only lack the button. In `code-e`, plain code needs no other tags. To mark a line, or to number the lines with `is-numbered`, put every line into a `<span>` or a `<mark>`, with its line end inside.
- To explain places in a listing one by one, `code-b` or `code-c` is better than `code-e`.
- `code-b`: at most one `<mark>` in a line, and one list item for each. `steps-c`: up to five steps. `compare-a`: exactly two ways.
- Give a `<pre>` `tabindex="0"`, so that the keyboard can scroll it, and its `<code>` the language, see "Code" above.
- GitHub has its own notes, code blocks and page links: use them there. In an mdBook, write Markdown and let `book.py` make the e designs, see "mdBook" below.

## Text to open
Put what only some readers need (how to repeat a test, a list of serial numbers, raw logs) in `<details><summary>What is inside</summary>...</details>`. The stylesheet draws a thin box around it, so that it is not missed. Do not write CSS for `details` or `summary` in the page. The summary names the content ("Boards measured"), not the action ("Click here"). What every reader needs stays outside.

```html
<details><summary>Boards measured</summary>
<p>Board A, board B and board C, one run each.</p>
</details>
```

## Glossary
When a standalone page uses three or more names that some of its readers do not know, explain them once, before the first section:

```html
<dl class="terms"><dt>Doorbell</dt><dd>A register. A write to it tells the device that new descriptors are ready.</dd><dt>...</dt><dd>...</dd></dl>
```

- `finish.py` puts the list into a closed box that says "9 terms", so who knows the names reads on. Do not write the `<details>` or CSS for it. Paper shows the list open.
- Only names that the page uses, in the order in which the reader meets them. One or two short sentences each. With more than about twelve, leave out what the text explains anyway.
- One or two names: explain them in the text or in a side note. The four designs of `term` under "Components" are for a meaning beside the text, or for a glossary at the end that stays open.

## Contents and date
A standalone HTML page says when it was last changed, and a long one has a contents list. `python3 scripts/finish.py page.html` adds what is missing. It also marks the words of code, see "Code" above. A script that builds the page can call `finish(page)` before it writes the file. Do not write either by hand, and no CSS for them in the page. In mdBook and on GitHub use neither: they have their own.

- The date stands right below the title. If the title already has a line below it, draw no second one above the date. A paragraph `<p class="meta">` below the title (author, version, link to the source) gets the date at its end.
- The list appears with four or more `h2`, and names only those. A shorter page needs none. Shorten a heading that needs more than two lines in the list, on the page too.
- In a window of 1,400 px or more the list stands to the left of the text and stays there. In a narrow window it stays in the text, after the first paragraph.
- This needs one centred column of at most 820 px. A block may stand out of the column: the list is then away while the block passes. `finish()` adds the script for it when the page has a `wide` figure or a `side-by-side` block, or `100vw` or `margin-left: calc(50% ...)` of its own. If the block is made wide in another way, or comes into the page later, write `<nav class="toc in-text">` yourself and load `scripts/beside.js` at the end of the page.

## Two languages
For a standalone page in two languages, write one page for each language, and put a switch at the top right of both. `clean-figures.css` has its look. It needs no script.

```
index.html       the default language, <html lang="en">
ko/index.html    the other one, <html lang="ko">
```

The switch is the first thing in the body, before the `h1`. On `index.html`:

```html
<nav class="languages" aria-label="Language"><a href="./" lang="en" hreflang="en" aria-current="page">EN</a><a href="ko/" lang="ko" hreflang="ko">KO</a></nav>
```

On `ko/index.html`:

```html
<nav class="languages" aria-label="언어"><a href="../" lang="en" hreflang="en">EN</a><a href="./" lang="ko" hreflang="ko" aria-current="page">KO</a></nav>
```

- `aria-current="page"` marks the language of this page. Both pages have the same order. The default language is English, unless the user names another one.
- Do not put both languages into one file and hide one with a script: ids would occur twice, the contents list would name every heading twice, and nobody could send a link to one language.
- Do not send readers to a language by the setting of their browser. A link opens the language that was sent.
- Build both pages with one script, from the same numbers and one dictionary of words for each language. Then a value cannot differ between them. Translate also the title, description and caption of the figures, the head of the tables and `<title>`.
- Give both pages the same `id` on the same `h2`, so that `#limits` works in both.
- In the `<head>` of both: `<link rel="alternate" hreflang="en" href="ADDRESS">` and the same for `ko`, with full addresses, when the address is known.
- Only the Korean page needs `catppuccin-fonts-ko.css`, about 1 MB.
- `ko/` opens `ko/index.html` only on a web server. For files that are opened from a disk, write `ko/index.html` and `../index.html` in the links.
- Run `finish.py` and `check_figures.py` on both pages, and look at both: Korean labels have another width.
- mdBook and GitHub: leave the switch out. Link to the other language in the first line.

## Colour
Always draw the figure in black and grey first, and look at it. Consider colour only in two cases:
- One thing in the figure deserves a real highlight: the reader should see it before anything else.
- Black and grey starts to hurt readability, for example four curves that cross, or several kinds of area that dashes, greys and labels no longer keep apart.

Before you add colour, try the plain repairs: a label on the thing itself, fewer things, or two figures. If they are enough, stay in black and grey.

When colour is justified:
- Use as little as possible. A highlight is one colour in one place. If everything is coloured, nothing is highlighted.
- Add `blue`, `orange` or `red` to the class of an area, a curve or a point: `cls="bar red"`, `cls="wave second blue"`, or `"wait red"` as the kind of a lane part. Red is for a problem. Use no other colours. All other lines, all arrows and all text stay black.
- One colour has one meaning in the whole document.
- Colour never carries the meaning alone. A label, a dash or the caption says the same, so the figure still works in black-and-white print and for colour-blind readers.

## Colour themes
`assets/catppuccin.css` colours a whole page: background, text, links, code, figures, tables and quizzes. It also sets the fonts: Funnel Display for headings, Atkinson Hyperlegible Next for text, Open Sans for figures, Geist Mono for code. Korean is in Pretendard, and in Sarasa Term K in code. `assets/catppuccin-fonts.css` brings the Latin fonts inside the file; load it too. For a page with Korean, also load `assets/catppuccin-fonts-ko.css` (about 1 MB). Choose the flavour with `data-theme` on `<html>`:

| `data-theme` | Look |
|---|---|
| `catppuccin-latte` | light, **the default for every standalone HTML page** |
| `catppuccin-frappe` | dark, the softest |
| `catppuccin-macchiato` | dark, in between |
| `catppuccin-mocha` | dark, the deepest |

- Use another flavour, or no theme, only when the user asks. "Dark" without a name means `catppuccin-mocha`.
- GitHub and pages with their own look keep their own colours. An mdBook of `book.py` has these colours and these fonts for headings and code too, but keeps its own font for text. `NAME.svg` files and paper stay black on white.
- A theme only changes what ink, paper and the three highlights look like. The rules under "Colour" stay: a figure is still drawn in ink and grey first, with `blue`, `orange` and `red` as rare exceptions. Do not use other Catppuccin colours in figures. Only code and the components have more. Code: mauve, green, peach, yellow and blue. Components: a blue note, a yellow warning, a red danger, a green key point, mauve for the marked line and the open tab, and red and green lines in a change. The theme does this alone: write no colours in the page. The sign, the word and the plus or minus say the same.
- The flavour is fixed, so the light and dark pictures of the checker look the same.

This makes one file that needs nothing beside it. It is also the page for the checker:

```sh
A=PATH/TO/clean-figures/assets
{ echo '<!doctype html><html lang="en" data-theme="catppuccin-latte"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>TITLE</title><style>'
  cat $A/clean-figures.css $A/components.css $A/catppuccin-fonts.css $A/catppuccin.css
  echo 'body{font-size:16px;line-height:1.5;max-width:760px;margin:20px auto;padding:0 12px}</style><h1>TITLE</h1>'
  cat figures/*.html; } > page.html
python3 PATH/TO/clean-figures/scripts/finish.py page.html
```

With Korean, write `lang="ko"` and add `$A/catppuccin-fonts-ko.css` before `$A/catppuccin.css`. With quizzes, add `$A/quiz.css` before `$A/catppuccin.css`, and at the end of the page the text of `scripts/quiz.js` inside `<script>`.

## mdBook
`python3 scripts/book.py BOOK` builds a book of several chapters with these figures, components and quizzes, in the colours of Catppuccin: Latte by day, Mocha by night, and all four flavours in its menu. It needs mdBook 0.5 in the PATH (or its place in `MDBOOK`) and Python 3.11. Start from `examples/book` of the repository, or with these files:

| File | Content |
|---|---|
| `book.toml` | `[book]` with title, description, authors and language. Settings under `[output.html]`, such as `git-repository-url`, stay |
| `src/SUMMARY.md`, `src/*.md` | Normal mdBook sources. They still read well on GitHub, except for the figures |
| `figs/*.py` | Figures with `@figure` and `@waveform`, without `main()`. Each name once in the whole book, each figure in a chapter |

What to write in a chapter:
- Figure: `{{#include figures/NAME.html}}`, with an empty line before and after. Nothing else to do: the build draws it.
- Callout: `> [!NOTE]`, `[!TIP]`, `[!WARNING]`, `[!CAUTION]` (Danger) or `[!IMPORTANT]` (Key point), as on GitHub.
- Code: the language, then options, for example ```` ```c title="ring.c" note="release 2.4" mark=3 ````. `mark=2,5` marks lines, counted from the first line of the block. `bad="error -5"` shows the words of the error in red (`|` between two). `first=120` shows line numbers.
- Tabs: give blocks that follow each other a `tab="Text"`, `tab="JSON"`, and the same `title`.
- Change: a ```` ```diff ```` block, with `lang="c"` for the words. Logs are `log`, consoles `console`.
- Glossary, side note, `side-by-side`, `table.data` and `<details>`: HTML as in the sections above. Quizzes: Markdown as below.

What the build does:
- It writes `BOOK/site` only when nothing is wrong: no missing or unused figure, no quiz whose choices and explanations differ, no dead link, no chapter outside `SUMMARY.md`. `--draft` writes anyway, `--theme ink` makes the book black and grey and `--theme FILE.css` gives it other colours, both only when the user asks for it, `--out DIR` writes into another folder. It replaces only a folder that it wrote itself.
- Each chapter gets the date of its last commit, or of its file when it has changes that are not committed.
- The search of mdBook finds no Korean, Japanese or Chinese words. The build repairs this.
- Then run `check_figures.py` on the pages with figures and look at them: light, dark and on a phone.

A book for learning: the first paragraph of a chapter is its answer, then the figure, then the text. Use only words from earlier chapters. End a chapter about a concept with a quiz that asks for a new case. A last chapter says what was checked, what is calculated and what is assumed.

## Quizzes
For exercises in a book or a manual. The reader chooses, sees at once if it is right and why, and takes the choice back with a second click. The right answer opens all explanations. The best ones let the reader choose *in the figure*: a clock edge, a block, a field in memory.

Load `assets/quiz.css` in the head and `<script src="PATH/TO/quiz.js"></script>` at the end of the page (mdBook: `additional-css` and `additional-js`). No web server is needed. In Markdown with HTML and task lists, such as mdBook:

```markdown
<div class="quiz" data-at="262 455 616">

At which clock edge is D captured wrongly?

{{#include figures/edges.html}}

- [ ] The first
- [ ] The second
- [ ] The third

<details><summary>Answer</summary>

- [ ] D is stable long before this edge.
- [x] D changes inside the setup time.
- [ ] D changes only after the hold time.

</details>

</div>
```

- The explanations stand in the order of the choices, and `[x]` marks what is true. A longer solution may follow them. If it starts with a list, put `<!-- -->` in between.
- `class="quiz all"`: several choices may be true. End the question with "Select all that are true."
- `data-at` makes the choices places in the figure too, in the units of its `viewBox`: one x for each choice (an upright strip), or one `x,y,width,height`. Print them from the script that draws the figure, for example with `w.x(5)`, and do not measure them by eye. Where the frame would lie on a line of the figure, make it 4 px smaller or larger. Leave `data-at` out for a quiz without a figure.
- The list below the figure always stays. It serves the keyboard, screen readers, and a phone where the figure scrolls.
- In plain HTML, write the same as `<ul>` with `<li><input type="checkbox" disabled> The first</li>`, and `checked` instead of `[x]`.
- Every wrong choice is a mistake that a reader could really make, and its explanation names the mistake. The right one must not stand out by its length or its place.
- Keep a question open when the choices would give the idea away, or when the reader should explain something in their own words.

A solid frame is right, a dashed frame is wrong, and words say the same. Only a theme adds green and red to them. For another language, add its line at the top of `quiz.js`; English and Korean are there.

## Words
- The title names the figure. The description gives a blind reader all values. The caption tells everybody what to see; if there is nothing to add, `""` leaves it out.
- Captions must be true in a dark theme too: write "grey", "shaded", "stronger" or "thick", not "black", "white", "dark", "darker" or "light".
- Every figure name is unique on its page, and in an mdBook in the whole book, because the ids come from it. Use only letters, digits, - and _.
