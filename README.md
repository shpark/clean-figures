# Clean Figures

A small kit, and a skill for AI agents, to draw technical figures for software, firmware, hardware and systems in one clean style: that of a datasheet or a textbook. Thin black lines, one letter size, and grey only where it means something. Black and grey come first; colour is only for a real highlight, or when a figure is hard to read without it.

**[See all examples](https://shpark.github.io/clean-figures/)**, with the quizzes and [a figure with sliders](https://shpark.github.io/clean-figures/examples/interactive.html). Notes, steps, code blocks and other parts for pages are in **[the component library](https://shpark.github.io/clean-figures/library.html)**.

**[One book, six themes](https://shpark.github.io/clean-figures/book/)** shows a whole mdBook in this style: choose a theme, and the book opens in it.

Figures are short scripts with real numbers. The result is inline SVG that follows the text colour of the page, or an `.svg` file. The Python and JavaScript libraries have no dependencies.

## What it looks like

**Stacked parts:** a package with HBM (high-bandwidth memory), as a slanted line drawing.

![Slanted view of a package. A processor stands between four HBM stacks on an interposer, which lies on a package substrate.](examples/figures/hbm-package.svg)

One HBM stack, drawn apart to show the vertical connections (TSVs) between the dies. DRAM die 3 reads, and its data goes down to the base die.

![HBM stack drawn apart: four DRAM dies above a base die, joined by TSVs in the middle. DRAM die 3 is grey.](examples/figures/hbm-stack.svg)

**Swimlanes over time:** who runs, who waits, and why.

![Swimlanes. A device raises an interrupt at 10 µs. The handler runs from 12 to 16 µs and wakes the driver task, which runs from 20 to 34 µs. The logger task waits meanwhile.](examples/figures/interrupt-latency.svg)

A message that does not get through keeps its arrow, with an X and the reason:

![Swimlanes of two cores and a mailbox. Core 0 holds the lock from 4 to 18 µs. Core 1 tries at 10 µs and finds the lock taken, waits, and gets it at 22 µs.](examples/figures/mailbox-lock.svg)

**Processors:** the datapath of a pipelined CPU, with register file, ALU, multiplexers, forwarding unit and hazard unit. Solid lines carry data, dashed lines carry control signals, and grey bars are the pipeline registers.

![Datapath of a CPU with five stages: PC and instruction memory, control unit and register file, forwarding multiplexers and ALU, data memory, and the multiplexer for write back. A forwarding unit and a hazard unit stand below.](examples/figures/cpu-datapath.svg)

Instructions in such a pipeline: fetch (F), decode (D), execute (E), memory (M) and write back (W). The add needs the loaded value, so it waits for one cycle (grey).

![Four instructions in clock cycles 1 to 9. The add needs the value of the load before it, so it waits for one cycle, and so does the instruction behind it.](examples/figures/pipeline-cycles.svg)

A page-table walk. Each entry holds the address of the next table:

![Page-table walk. Entry 1 of the L0 table points to the L1 table, entry 5 there to the L2 table, entry 3 to the L3 table, and entry 26 to a 4 KB page.](examples/figures/page-walk.svg)

A cache and a DMA engine. A read that comes too early leaves a stale copy in the cache:

![The CPU invalidates a buffer and starts a DMA. A speculative read brings old data into the cache, so the CPU must invalidate again before it reads the new data.](examples/figures/dma-cache.svg)

**Headers and registers, 32 bits to a row:** the PCI configuration space of a device. The width of each field follows from its number of bits.

![The first 64 bytes of the PCI configuration space in 16 rows of 32 bits, from Device ID and Vendor ID at 0x00 to the interrupt fields at 0x3C.](examples/figures/pci-config.svg)

**Software and firmware:** layers, queues, trees, memory maps, registers, boot chains.

![Ring buffer with eight slots, drawn as a ring and as it lies in memory. Slots 6, 7, 0, 1 and 2 are full. Tail is 6 and head is 3.](examples/figures/ring-buffer.svg)

**Calculations with labelled numbers:** every number has its name, and the stronger block is the one to look at.

![Frame time at 60 frames per second. 16.7 ms minus 9.0 ms for game logic and 6.2 ms for drawing leaves 1.5 ms. With shadows, drawing takes 8.9 ms and 1.2 ms are missing.](examples/figures/frame-budget.svg)

**Plots:** calculated curves or measured data. `legend` says which line is which, once for both plots, and the script chooses its place: above, beside or inside the plot.

![Two plots of the voltage of a capacitor, charge and discharge, over 5 ms. One legend above both: solid is a time constant of 1 ms, dashed is 2 ms.](examples/figures/charge-discharge.svg)

**Tables of values:** the same lines and the same grey, for HTML pages that have no table style of their own. See [Tables](#tables).

![Table of the voltage lost in a copper cable, for 5, 10 and 20 m, two wires and currents from 1 to 10 A. The rows of the thicker wire are grey, and their values are half as large.](examples/figures/cable-loss.svg)

**State machines, waveforms and circuits:**

![State machine. IDLE goes to SEND on start, SEND goes to WAIT on sent. A timeout leads back to SEND, and an ack leads back to IDLE.](examples/figures/sender-states.svg)

![Timing diagram. REQ rises at 5 ns, ACK rises 9 ns later at 14 ns. REQ falls at 22 ns and ACK falls at 30 ns.](examples/figures/handshake.svg)

![Circuit of a CMOS inverter. A PMOS transistor from VDD to output Y, and an NMOS transistor from Y to ground. Input A drives both gates.](examples/figures/cmos-inverter.svg)

**Quizzes:** the reader answers inside the figure or in the list below it, and sees at once why a choice is right or wrong. A second click takes it back.

All values are illustrative, except those in the table, which are calculated. All 59 figures, the table and the quizzes are on [the examples page](https://shpark.github.io/clean-figures/). To have them on your computer, clone the repository and open `index.html`:

```sh
git clone https://github.com/shpark/clean-figures
cd clean-figures
```

## Quick start in Python

You need Python 3 (tested with 3.11 and 3.13). Save this as `quick.py` in the main folder of the repository:

```python
import sys
sys.path.insert(0, "skills/clean-figures/scripts")
from cleanfig import figure, main, waveform

@waveform("pulse", "Enable pulse", "EN is high from 10 to 30 ns.", "EN is high for 20 ns. Illustrative values, to scale.",
          scale=[(0, 0), (40, 620)], unit="ns", ticks=[0, 10, 30, 40])
def _(w):
    w.bit("EN", 0, [10, 30])
    w.span(10, 30, "20 ns")

@figure("path", "Data path", "A sensor sends data to a filter.", "The filter reads the sensor.")
def _(f):
    f.box(0, 0, 120, 50, "Sensor", name=True)
    f.box(200, 0, 120, 50, "Filter", name=True)
    f.line((120, 25), (200, 25), arrow="end")

main("out")
```

```sh
python3 quick.py
```

For each figure this writes two files:

- `out/pulse.svg`, black on white, for an image link as in this README. The caption is not in it.
- `out/pulse.html`, a `<figure>` with its caption. Paste it into a page that loads `skills/clean-figures/assets/clean-figures.css`. If the page has its own background colour, set the CSS variable `--figure-bg` to it. If the page can be dark, it must also say so with `color-scheme`: see [Dark pages](docs/DESIGN.md#dark-pages).

`symbols.py` in the same folder adds circuit symbols: capacitor, diode, transistors, gates and more.

## Quick start in JavaScript

Use `cleanfig.js` only for figures that change in the browser. It has the same methods as the Python library. Named arguments go into an object at the end. Save this as `quick.html` in the main folder:

```html
<!doctype html>
<meta charset="utf-8">
<title>Pulse</title>
<link rel="stylesheet" href="skills/clean-figures/assets/clean-figures.css">
<label>Pulse end <input type="range" id="end" min="15" max="35" value="30"></label>
<div id="place"></div>
<script type="module">
import { show, waveform } from "./skills/clean-figures/scripts/cleanfig.js";

const end = document.querySelector("#end");
const draw = () => {
  const t = end.valueAsNumber;
  show(document.querySelector("#place"), waveform("pulse", "Enable pulse",
    `EN is high from 10 to ${t} ns.`, `EN is high for ${t - 10} ns. Illustrative values, to scale.`,
    { scale: [[0, 0], [40, 620]], unit: "ns", ticks: [0, 10, 20, 30, 40] },
    w => { w.bit("EN", 0, [10, t]); w.span(10, t, `${t - 10} ns`); }));
};
end.addEventListener("input", draw);
draw();
</script>
```

Browsers load modules only from a web server. Start one, then open <http://127.0.0.1:8000/quick.html>:

```sh
python3 -m http.server --bind 127.0.0.1
```

`examples/interactive.html` is a larger example.

## Quizzes

`quiz.js` and `quiz.css` turn a question, a list of choices and a list of explanations into a quiz. With `data-at`, the choices are also places in the figure. They work in plain HTML and in mdBook, and need no web server. Without JavaScript, the choices and the answer stay readable.

[SKILL.md](skills/clean-figures/SKILL.md#quizzes) shows the format, and [examples/quizzes.py](examples/quizzes.py) has three examples that calculate the places from the numbers of the figure.

## Tables

A plain HTML page has no table style: browsers show the cells without lines and close together. `clean-figures.css` brings one that goes with the figures. It works only on a table with `class="data"`:

```html
<!doctype html>
<meta charset="utf-8">
<link rel="stylesheet" href="skills/clean-figures/assets/clean-figures.css">

<div class="scroll"><table class="data">
<caption>Voltage lost in the cable, in V, by current (A). Grey: the thicker wire.</caption>
<thead><tr><th>Cable</th><th class="text">Wire</th><th>1</th><th>10</th></tr></thead>
<tbody>
<tr class="group"><th rowspan="2">5 m</th><td class="text">0.75 mm²</td><td>0.23</td><td>2.29</td></tr>
<tr class="alt"><td class="text">1.5 mm²</td><td>0.11</td><td>1.15</td></tr>
<tr class="group"><th rowspan="2">10 m</th><td class="text">0.75 mm²</td><td>0.46</td><td>4.59</td></tr>
<tr class="alt"><td class="text">1.5 mm²</td><td>0.23</td><td>2.29</td></tr>
</tbody>
</table></div>
```

`group` starts a group of rows with a thin line, `alt` makes the second row of a pair grey, and `text` puts words on the left.

mdBook and GitHub have their own table style. Write a normal Markdown table there, so that it looks like the others.

[SKILL.md](skills/clean-figures/SKILL.md#tables) has the rules, and [examples/tables.py](examples/tables.py) builds the table shown above.

## Code

Give each listing its language. `finish.py`, or `highlight.py` alone, then marks the words when you build the page, so the reader needs no JavaScript:

```html
<pre tabindex="0"><code class="language-c">int n = 0;   // text</code></pre>
```

```sh
python3 skills/clean-figures/scripts/highlight.py page.html
```

Code stays black and grey: keywords are bold, comments and strings are in italics. The Catppuccin themes add their colours. [SKILL.md](skills/clean-figures/SKILL.md#code) lists the languages, and [the examples page](https://shpark.github.io/clean-figures/#listings) shows six of them. mdBook and GitHub mark code themselves.

## Components

`components.css` has parts for the pages around the figures: callouts, summaries, terms, code blocks, tabs, code changes, steps, changelogs, links to the previous and next page, key facts, comparisons and status labels. Each has four designs. They need no JavaScript, and work on a phone, on paper and in every colour theme.

**[See the component library](https://shpark.github.io/clean-figures/library.html)**, with the HTML to copy below each design. The same HTML is in [skills/clean-figures/components](skills/clean-figures/components), and [SKILL.md](skills/clean-figures/SKILL.md#components) says which one to choose.

```html
<link rel="stylesheet" href="skills/clean-figures/assets/clean-figures.css">
<link rel="stylesheet" href="skills/clean-figures/assets/components.css">

<aside role="note" class="cf-callout-e is-warning"><b>Warning</b><p>Do not reset the chip during an erase.</p></aside>
```

## Two languages

A page in two languages is two pages, with a switch at the top right of both. It is made of links, so it needs no JavaScript, and each language has its own address. `clean-figures.css` styles it:

```html
<nav class="languages" aria-label="Language"><a href="./" lang="en" hreflang="en" aria-current="page">EN</a><a href="ko/" lang="ko" hreflang="ko">KO</a></nav>
<h1>Title</h1>
```

[SKILL.md](skills/clean-figures/SKILL.md#two-languages) has the other page and the rules.

## Colour themes

`catppuccin.css` colours a page, with its figures, tables, code, components and quizzes, in one of the four [Catppuccin](https://catppuccin.com) flavours. Load it last, and choose the flavour on `<html>`:

```html
<!doctype html>
<html data-theme="catppuccin-latte">
<link rel="stylesheet" href="skills/clean-figures/assets/clean-figures.css">
<link rel="stylesheet" href="skills/clean-figures/assets/catppuccin-fonts.css">
<link rel="stylesheet" href="skills/clean-figures/assets/catppuccin.css">
```

`catppuccin-latte` is light. `catppuccin-frappe`, `catppuccin-macchiato` and `catppuccin-mocha` are dark. The themes also set the fonts: Funnel Display for headings, Atkinson Hyperlegible Next for text, Open Sans for figures, and Geist Mono for code. `catppuccin-fonts.css` contains them (Latin letters, and Greek for figures). Korean is in Pretendard, and in Sarasa Term K in code: load `catppuccin-fonts-ko.css` too, about 1 MB. Without `data-theme` nothing changes. SVG files and paper stay black on white. The [examples page](https://shpark.github.io/clean-figures/) shows them all: choose one at its top.

An agent that uses the skill gives Latte to every standalone HTML page, unless you ask for another look. [SKILL.md](skills/clean-figures/SKILL.md#colour-themes) has a command that puts everything into one file.

## Install the skill

The folder `skills/clean-figures` is complete in itself. Copy it into the skills folder of your agent. For Claude Code:

```sh
mkdir -p ~/.claude/skills
cp -r skills/clean-figures ~/.claude/skills/
```

Then ask for a figure, for example "draw how the interrupt wakes the task as a clean figure". The agent finds a table for choosing the kind of figure, the working order and the style rules in [SKILL.md](skills/clean-figures/SKILL.md). They are useful for people too.

## Build an mdBook

`book.py` builds a whole book in this style: figures, callouts, code with a copy button, tabs, quizzes, light and dark. The sources stay normal Markdown. It needs [mdBook 0.5](https://github.com/rust-lang/mdBook/releases) and Python 3.11:

```sh
python3 skills/clean-figures/scripts/book.py examples/book
```

The book has the colours of Catppuccin: Latte by day, Mocha by night, and all four flavours in its menu. `--theme ink` makes it black and grey, and `--theme FILE.css` gives it your own colours:

```sh
python3 skills/clean-figures/scripts/book.py examples/book --theme examples/themes/navy-gold.css
```

See them all on **[the theme page](https://shpark.github.io/clean-figures/book/)**. [examples/themes](examples/themes) has four such files to use or to start from: `deep-teal`, `lime-black`, `carbon-blue` and `navy-gold`. Each has a light and a dark side. They are unofficial samples, and the first lines of each file say where its colours come from. `carbon-blue` looks best with a second file, `--theme examples/themes/plex-fonts.css`.

Then open `examples/book/site/index.html`. The search needs a web server: `python3 -m http.server --directory examples/book/site`. To start your own book, copy [examples/book](examples/book). [SKILL.md](skills/clean-figures/SKILL.md#mdbook) lists what to write in a chapter. The build stops at missing figures, wrong quizzes and dead links, and it makes the search find Korean, Japanese and Chinese words, which mdBook alone does not.

## Use in an mdBook that keeps its own look

1. Copy `clean-figures.css` beside `book.toml` and add it there:

   ```toml
   [output.html]
   additional-css = ["clean-figures.css"]
   ```

2. Write the figures into a folder `figures` beside the chapter.
3. Put this on its own line in the chapter, with an empty line before and after:

   ```text
   {{#include figures/pulse.html}}
   ```

For quizzes, also copy `quiz.css` and `quiz.js`, and add them to `additional-css` and `additional-js`.

Use each figure name once in the whole book. The print page joins all chapters, and the ids come from the names.

## Examples, checker and test

Draw all examples again and build `index.html` and `library.html`, which are also [the examples page](https://shpark.github.io/clean-figures/) and [the component library](https://shpark.github.io/clean-figures/library.html). GitHub Pages publishes them after each push to `main`:

```sh
python3 examples/build.py
```

Find cut, crossed, overlapping or too wide labels. The checker needs a browser:

```sh
pip install playwright
playwright install chromium
python3 skills/clean-figures/scripts/check_figures.py index.html --shots shots
```

It also saves three pictures in `shots`: light, dark and phone. Look at them: the checker sees only labels, not wrong lines. For a page that loads `cleanfig.js`, start a web server and give the checker the `http://` address.

Compare the Python and the JavaScript library. This needs Node.js 18 or newer:

```sh
node tests/same.mjs
```

Click every choice of every quiz, with the mouse, with the keyboard and in the figure. This needs Playwright too:

```sh
python3 tests/quiz.py
```

Build the example book, use it in a browser, and give the builder wrong books. This needs Playwright and mdBook:

```sh
python3 tests/book.py
```

Check the components in every colour theme, on a phone and on paper. This needs Playwright too:

```sh
python3 tests/components.py
```

Check the marks in code. This needs no browser:

```sh
python3 tests/highlight.py
```

Check the date and the contents list of standalone pages (`scripts/finish.py`). The second one needs Playwright:

```sh
python3 tests/contents.py
python3 tests/beside.py
```

Check the language switch on a phone, a wide screen and paper. This needs Playwright too:

```sh
python3 tests/languages.py
```

[docs/DESIGN.md](docs/DESIGN.md) explains how the kit is built: what Python does, what JavaScript does, and how they stay the same.

## What it does not do

- No automatic layout. You give the positions or the times. Only waveforms and swimlanes place their rows themselves.
- No sequence diagrams or simple flowcharts. [Mermaid](https://mermaid.js.org) does them better, and GitHub shows them directly.
- No icons or animation, and no shaded or rotating 3D. Slanted line drawings of stacked parts are possible.
- No circuit simulation, and no check that a figure is correct.
- No import of netlists, waveform files or Mermaid, and no PNG or PDF files.
- No single figure wider than 1,200 px, and none wider than 760 px without `f.wide()`. Split them.

## Licence

[MIT](LICENSE). The fonts in `catppuccin-fonts.css` and `catppuccin-fonts-ko.css` are under the [SIL Open Font License](skills/clean-figures/assets/catppuccin-fonts-LICENSE.txt), and so is IBM Plex in `examples/themes/plex-fonts.css` ([licence](examples/themes/plex-fonts-LICENSE.txt)). Product and company names belong to their owners.
