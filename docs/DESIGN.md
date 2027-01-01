# Design of Clean Figures

This page explains how the kit is built and why: what Python does, what JavaScript does, and what keeps them the same. The [README](../README.md) shows how to use it. All figures here are drawn with the kit itself, by [examples/design.py](../examples/design.py).

## Two languages, two jobs

![Above: your script calls cleanfig.py, which writes an SVG file for a README and an HTML file for a web page. Below: a script in a web page calls cleanfig.js, which draws the figure again whenever the reader moves a slider. Both use clean-figures.css.](../examples/figures/design-paths.svg)

Solid lines are figures and calls. Dashed lines are the style.

**Python draws figures that do not change.** You run a script once, and it writes files. The reader needs no JavaScript, so the figures also work on GitHub, in print and in an mdBook. This is the normal case.

**JavaScript draws figures that the reader can change**, for example with a slider. It runs in the browser and draws the whole figure again after each change. It writes no files.

If a figure never changes, use Python, also when it stands on a page that has JavaScript.

## What each file does

| File | Language | Job |
|---|---|---|
| `scripts/cleanfig.py` | Python | The library: shapes, waveforms, swimlanes, plots, and writing the files |
| `scripts/cleanfig.js` | JavaScript | The same methods for the browser, and `show()`, which puts a figure into a page |
| `scripts/symbols.py` | Python | More circuit symbols. There is no JavaScript version |
| `scripts/check_figures.py` | Python | Opens a page in a real browser and looks for label problems |
| `scripts/quiz.js` | JavaScript | Turns a list of choices and explanations into a quiz, also inside a figure. Independent of the two libraries |
| `scripts/finish.py` | Python | Adds "Last updated" and a contents list to a standalone page, puts its glossary into a closed box, and calls `highlight.py` |
| `scripts/highlight.py` | Python | Marks keywords, comments, strings and so on in code |
| `scripts/book.py` | Python | Builds an mdBook with figures, components and quizzes, and checks its sources |
| `scripts/copy.js` | JavaScript | The copy button of the code boxes. `finish.py` and `book.py` put it into pages that need it |
| `scripts/search-cjk.js` | JavaScript | Lets the search of an mdBook find Korean, Japanese and Chinese words |
| `scripts/beside.js` | JavaScript | Hides the contents list beside the text while a wide block passes. `finish.py` puts it into pages that need it |
| `assets/quiz.css` | CSS | The look of the quizzes |
| `assets/clean-figures.css` | CSS | All line widths, letter sizes, greys and colours, the look of code, a table style for pages that have none, and a thin box around `<details>` |
| `assets/components.css` | CSS | Notes, summaries, code, tabs, steps and other parts for pages, each in four or five designs. Independent of the figures |
| `assets/book.css`, `assets/book-catppuccin.css` | CSS | An mdBook in the look of the figures, and its parts in the colours of Catppuccin |
| `components/` | HTML, JSON | The HTML of each design, and `components.json`, the list of them all |
| `assets/catppuccin.css`, `assets/catppuccin-fonts.css`, `assets/catppuccin-fonts-ko.css` | CSS | Four colour themes, and their fonts inside two files: Latin and Korean |
| `SKILL.md` | Text | Tells an AI agent which figure to choose, and the style rules |
| `examples/` | Python | The gallery. `build.py` draws it and writes `index.html` and `library.html` |
| `examples/books.py`, `book/` | Python, HTML | Builds the sample book in every theme, and the page to choose one. Run it again after a change of the book, a theme or the styles |
| `tests/same.mjs` | JavaScript | Compares the two libraries |
| `tests/quiz.py` | Python | Clicks every choice of every quiz |
| `tests/components.py` | Python | Opens the component library in all themes, on a phone and on paper |
| `tests/highlight.py` | Python | Checks which words of code get which mark |
| `tests/contents.py` | Python | Checks what `finish.py` writes |
| `tests/beside.py` | Python | Scrolls past wide blocks and checks the contents list |
| `tests/book.py` | Python | Builds `examples/book`, uses its pages in a browser, and gives `book.py` wrong books |
| `tests/books.py` | Python | Opens every book from the theme page, light and dark, and goes back |
| `tests/languages.py` | Python | Switches the language and checks the place of the switch |

The first eighteen rows are in `skills/clean-figures`. That folder is complete in itself, so you can copy it alone. Both libraries use only what their language brings along. Only the checker, `tests/quiz.py`, `tests/components.py`, `tests/beside.py`, `tests/languages.py` and `tests/book.py` need something extra: Playwright and a browser. `book.py` and its test also need mdBook.

## From a function to a file

![A function under @waveform gets a Wave, and one under @figure gets a Fig. svg() joins the elements. render() adds the caption and gives the HTML file. standalone() adds the style and gives the SVG file.](../examples/figures/design-steps.svg)

A figure is a small function that calls drawing methods. Each method adds SVG elements to a list, and `svg()` joins them. There are two kinds of canvas:

- **`Wave` takes times.** It is for waveforms and swimlanes. You give the time of each change, and `Wave` finds the position. It also places the rows, one below the other.
- **`Fig` takes pixels.** It is for everything else. You choose the positions, and `Fig` cuts the picture to its contents, so that all margins are equal.

There is no automatic layout for `Fig`. A figure in a book must look the same after every build, and a person or an agent can move one box without moving the others.

The two files contain the same drawing, but differ in what they bring along:

| | `NAME.html` | `NAME.svg` |
|---|---|---|
| Use | inside a web page | as an image |
| Colours | follow the page, also a dark one | black on white |
| Style | the page loads the CSS file | copied into the file |
| Caption | included | not included: write it as text |
| Narrow screen | scrolls sideways | the page makes it smaller |

## Time becomes position

![Position over time. The knots are 0 ns at 0 px, 20 ns at 250 px, 80 ns at 370 px and 100 ns at 620 px.](../examples/figures/design-scale.svg)

`Wave` gets a list of knots, each a time and its position. Between two knots the line is straight. With two knots, the figure is to scale. With more, a long quiet time can be made short, as here from 20 to 80 ns, and the caption must then say "not to scale".

The positions come from numbers and not from the eye, so an edge at 12 ns stands at 12 ns.

## One style file

The libraries write only class names, such as `wave` for a line or `bar` for a grey area. How these look is decided in `clean-figures.css` alone. A change there changes every figure, in both languages. SVG files hold a copy, so build them again after a change.

Lines and letters take the text colour of the page, and grey is that colour made partly transparent. This is why a figure fits a light and a dark page without a second version.

### Dark pages

A few colours need a second value on a dark page: the blue, orange and red highlights are brighter there, and the light grey is a little stronger. The CSS function `light-dark()` chooses between the two by the `color-scheme` of the page. So a page that can be dark must set it:

| The page | What to write |
|---|---|
| follows the system of the reader | `:root { color-scheme: light dark; }` |
| has its own switch | `color-scheme: dark` or `light`, set by the switch |
| is an mdBook | nothing, its themes do it |
| uses `catppuccin.css` | nothing, each flavour does it |

`color-scheme` is used instead of `@media (prefers-color-scheme)` because the media query knows only the system of the reader, not a switch in the page. If a dark page does not set it, the lines and letters are still right, because they take the text colour of the page. Only the greys and highlights are then the ones for a light page.

SVG files contain only the light values, and paper gets them too.

### Colour themes

A theme is a second CSS file that sets variables and never touches a class of the figures: `--figure-bg`, the text colour, `color-scheme`, `--figure-font`, and `--figure-blue`, `--figure-orange` and `--figure-red`. The greys follow by themselves, because they are the text colour made partly transparent. `catppuccin.css` does this for four flavours. It is a separate file, so pages without a theme, mdBooks that `book.py` does not build and SVG files do not change.

The components have variables of the same kind, from `--cf-note` to `--cf-danger`, and `--cf-accent`, `--cf-panel` and `--cf-frame`. Without a theme they are not set, and each rule falls back to ink and grey. For a book, `book.py` takes the colours from `catppuccin.css` and gives each flavour to one of the themes that mdBook already has. So there is one list of colours for pages and books. `--theme FILE.css` takes the colours from a file instead, with the same variables for `html.light` and `html.ayu`, the dark theme of mdBook. The file goes inside `@media screen`, so paper stays black on white. `examples/themes` has four.

### Code

`highlight.py` puts a `<span class="hl-keyword">` and so on around the words when the page is built. The reader needs no JavaScript, and the page asks no other server. There are only six kinds of word, so that the code stays calm.

`clean-figures.css` gives them weight and slant, and a theme gives them colours through variables, from `--code-keyword` to `--code-comment`. So bold and italics are the same everywhere, and the code still works on paper, where the colours go away. The colours follow the [style guide of Catppuccin](https://github.com/catppuccin/catppuccin/blob/main/docs/style-guide.md). Those of Latte are too pale for letters (its yellow has a contrast of 2.3 to the page), so there each is darker with the same hue, until its contrast is 4.5 also in a marked line. Frappé has three colours that are a little lighter for the same reason.

A language is a short list of expressions, and the first one that fits wins. This is not a parser: it keeps the kit free of dependencies, and is good enough for the short listings of a manual.

Console output and logs are no languages, but use the same marks: commands stand out like keywords, and times step back like comments. The words that show an error are the one place with red letters. A person marks them, because a word such as "error" is often harmless. They are bold too, for paper and for readers who do not see red.

### Books

`book.py` works on a copy of the book and never changes the sources. They stay normal Markdown: callouts are those of GitHub, and the options of a code block stand behind its language, where other programs ignore them. The script turns both into HTML before mdBook sees them, so the code has the same marks as on a single page and needs no highlighter in the browser.

Its settings go to mdBook as variables of the environment. They win over `book.toml`, and everything else in that file stays.

With the side bar open, the window is wider than the room for the text. So `book.css` measures the text area (`cqw`), where `clean-figures.css` measures the window (`vw`).

## Keeping both languages the same

![One list of drawing calls goes to cleanfig.py and to cleanfig.js. The test compares the two SVG texts line by line.](../examples/figures/design-test.svg)

`cleanfig.js` is a port of `cleanfig.py`. Two copies of the same code drift apart, so `tests/same.mjs` draws the same calls with both and compares every character. It also reports a method of `Fig` or `Wave` that exists only in Python, or that the test does not draw.

That is why `cleanfig.js` contains its own rounding: Python and JavaScript round and print some numbers differently.

To change a method:

1. Change `cleanfig.py` and `cleanfig.js` together.
2. Add a case to `tests/same.mjs`, and run `node tests/same.mjs`.
3. Run `python3 examples/build.py`, then the checker on `index.html`.
4. Look at the figures.

## What finds which mistake

| Mistake | Found by |
|---|---|
| A figure is too wide, a time is outside the scale, or a text does not fit into its lane | The library: it stops with an error |
| The two languages draw different things | `tests/same.mjs` |
| A label is cut, crossed by a line, on top of another one, or wider than its box | `check_figures.py` |
| A quiz was not built, or its places do not fit its choices | `check_figures.py` |
| A choice does not react, or cannot be taken back | `tests/quiz.py` |
| A component has text that is hard to read, is too wide for a phone, or loses something on paper | `tests/components.py` |
| A word of code gets the wrong mark, or the code itself changes | `tests/highlight.py`, for the cases in it |
| The contents list differs from the headings, or lies on a wide block | `tests/contents.py`, `tests/beside.py` |
| A book has a missing figure, a wrong quiz or a dead link | `book.py`: it writes nothing |
| The language switch covers the title or the contents list, or leads to the wrong page | `tests/languages.py` |
| An arrow points the wrong way, or a statement is wrong | Only a person or an agent who looks at the figure |

The checker uses a real browser because only a browser knows how wide a text really is. The libraries only estimate it from the number of letters. The checker sees only figures inside a page (`NAME.html`), not images.
