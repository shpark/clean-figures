#!/usr/bin/env python3
"""Build the sample book once in each theme, and the page to choose one: book/index.html and book/THEME/. Run: python3 examples/books.py

GitHub Pages shows them at https://shpark.github.io/clean-figures/book/. Needs mdBook, like book.py. Commit changes of examples/book first:
each chapter shows the date of its last commit."""
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL, THEMES, OUT = ROOT / "skills/clean-figures", ROOT / "examples/themes", ROOT / "book"
# folder, name, what it looks like, files for --theme (none: a theme that book.py knows)
BUILT_IN = [("catppuccin", "Catppuccin", "Soft pastels. The default, with two more dark flavours in its menu.", []),
            ("ink", "Ink", "Black and grey only, like a printed datasheet.", [])]
SAMPLES = [("deep-teal", "Deep teal", "Pale mint by day, green-black by night.", ["deep-teal.css"]),
           ("lime-black", "Lime and black", "Greys, and one bright green for what matters.", ["lime-black.css"]),
           ("carbon-blue", "Carbon blue", "Cool greys, one blue, and IBM Plex for the text.", ["carbon-blue.css", "plex-fonts.css"]),
           ("navy-gold", "Navy and gold", "Deep blue, with gold lines and marks.", ["navy-gold.css"])]
BACK = '<a class="all-themes" href="../">All themes</a>'
BACK_STYLE = "<style>.all-themes { padding: 0 10px; font-size: 1.4rem; line-height: var(--menu-bar-height); white-space: nowrap; } #mdbook-menu-bar a.all-themes:is(:link, :visited) { color: inherit; text-decoration: underline; text-underline-offset: 4px; }</style>"

# All books of one address share the choice of light or dark. A dark choice that this book does not have becomes its own dark one
KEEP_DARK = """<script>try { const theme = localStorage.getItem("mdbook-theme"); if (theme && !%s.includes(theme)) localStorage.setItem("mdbook-theme", "%s"); } catch {}</script>"""
DARK = {"catppuccin": ["coal", "navy", "ayu"], "ink": ["navy"]}      # the others have only ayu


def options(folder, files):
    return [part for f in files for part in ("--theme", f"examples/themes/{f}")] or (["--theme", folder] if folder != "catppuccin" else [])


def build(theme):
    folder, _, _, files = theme
    run = subprocess.run([sys.executable, str(SKILL / "scripts/book.py"), "examples/book", "--out", str(OUT / folder), *options(folder, files)], cwd=ROOT, capture_output=True, text=True)
    if run.returncode:
        return f"{folder}: {run.stdout}{run.stderr}"
    (OUT / folder / "404.html").unlink(missing_ok=True)      # GitHub shows only the one at the top
    dark = DARK.get(folder, ["ayu"])
    keep = KEEP_DARK % (json.dumps(["light", *dark]), dark[-1])
    for page in (OUT / folder).glob("*.html"):
        text = page.read_text(encoding="utf-8")
        if '<div class="right-buttons">' in text:
            page.write_text(text.replace('<div class="right-buttons">', f'<div class="right-buttons">{BACK}', 1).replace("</head>", f"{BACK_STYLE}\n{keep}\n</head>", 1), encoding="utf-8")
    return None


def colours(folder, side):
    """The variables of one side of a theme, and the look of its top bar, out of its CSS."""
    found = {"--figure-bg": "#fff", "--ink": "#111"} if side == "light" else {"--figure-bg": "#161923", "--ink": "#ccd"}
    if folder != "ink":
        css = (SKILL / "assets/catppuccin.css" if folder == "catppuccin" else THEMES / f"{folder}.css").read_text(encoding="utf-8")
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S).partition("@media print")[0]
        mine = {"light": ("catppuccin-latte", "html.light"), "ayu": ("catppuccin-mocha", "html.ayu")}[side] + ('data-theme^=', "html:is(.light, .ayu)")
        for selector, rules in re.findall(r"([^{};]+)\{([^{}]*)\}", css):
            selector = selector.strip()
            if not any(m in selector for m in mine):
                continue
            if selector.endswith("#mdbook-menu-bar"):
                bar = dict(re.findall(r"(?:^|[;\s])(background|color|border-bottom): ([^;]+)", rules))
                found |= {"--bar": bar["background"], "--bar-ink": bar["color"]} | ({"--bar-line": bar["border-bottom"].split()[-1]} if "border-bottom" in bar else {})
            elif selector.endswith((mine[0] + '"]', mine[1], mine[3], '"]')):
                found |= {k: v for k, v in re.findall(r"(--[\w-]+): ([^;]+)", rules)}
    used = ("--figure-bg", "--ink", "--panel", "--edge", "--figure-red", "--code-keyword", "--code-function", "--code-number", "--code-comment", "--cf-accent", "--cf-line-tint", "--bar", "--bar-ink", "--bar-line")
    return "; ".join(f"{k}: {found[k]}" for k in used if k in found)


PAGE = """<span class="bar"><i></i><i></i><b>Mailbox 101</b></span>
<span class="text"><b class="h">When a write is blocked</b>
<svg viewBox="0 0 200 62" aria-hidden="true"><path class="lane" d="M2 20H198M2 56H198"/><path class="box" d="M30 6H112V20H30ZM136 42H186V56H136Z"/><path class="arrow" d="M78 56V26M136 42V24"/><path class="x" d="M74 33L82 41M82 33L74 41"/></svg>
<span class="code"><span class="tabs"><b>C</b> <span>Rust</span> <span>Python</span></span>
<span><k>while</k> (!<f>try_lock</f>(m)) {</span>
<span class="on">  <k>return</k> -<n>ETIMEDOUT</n>;</span>
<span>}  <c>/* never freed */</c></span></span></span>"""


def entry(theme):
    folder, name, look, files = theme
    parts = options(folder, files)
    command = " ".join(f"<code>{escape(' '.join(parts[i:i + 2]))}</code>" for i in range(0, len(parts), 2)) or "No option needed."
    sides = "\n".join(f'<span class="page {side}" style="{escape(colours(folder, side))}">\n{PAGE}\n</span>' for side in ("light", "ayu"))
    return f"""<li>
<div class="spread" aria-hidden="true">
{sides}
</div>
<h3>{name}</h3>
<p>{look}</p>
<p class="how">{command}</p>
<a class="open" href="{folder}/">Open in {name}</a>
</li>"""


STYLE = """
:root { color-scheme: light dark; --paper: light-dark(#fff, #161923); --text: light-dark(#111, #ccd); --quiet: light-dark(#5a5a5a, #a3a5b8); --line: light-dark(#bbb, #454b5e); }
* { box-sizing: border-box; }
body { max-width: 1120px; margin: 0 auto; padding: 3rem 1.25rem 4rem; background: var(--paper); color: var(--text); font: 16px/1.55 "Open Sans", system-ui, sans-serif; }
h1, h2, h3, .open { font-family: "Funnel Display", "Open Sans", system-ui, sans-serif; font-weight: 600; }
h1 { margin: 0 0 .3em; font-size: clamp(2rem, 1.4rem + 2.6vw, 3.1rem); line-height: 1.1; }
h2 { margin: 3.2rem 0 1.2rem; padding-top: .7rem; border-top: 1.6px solid; font-size: 1.35rem; }
h3 { margin: 1rem 0 .1rem; font-size: 1.3rem; }
p { max-width: 62ch; margin: 0 0 .5rem; }
a { color: inherit; text-underline-offset: 3px; }
code { font: .84em/1.5 "Geist Mono", ui-monospace, monospace; display: inline-block; }
.how { color: var(--quiet); font-size: .95rem; }
ul { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 420px), 1fr)); gap: 3rem 2.5rem; }
li { position: relative; display: grid; grid-template-rows: auto auto auto 1fr auto; justify-items: start; }
.open { margin-top: .6rem; padding: .5rem 1.1rem; border: 1.6px solid; background: var(--text); color: var(--paper); border-color: var(--text); text-decoration: none; }
.open::after { content: ""; position: absolute; inset: 0; }      /* the picture opens the book, too */
li:hover .open { background: var(--paper); color: var(--text); }
.open:focus-visible, a:focus-visible { outline: 3px solid; outline-color: var(--text); outline-offset: 3px; }
/* An open book: day on the left page, night on the right. All sizes follow the width of the picture. */
.spread { width: 100%; container-type: inline-size; display: grid; grid-template-columns: 1fr 1fr; border: 1px solid var(--line); }
.page { display: block; min-width: 0; background: var(--figure-bg); color: var(--ink); font-size: 2.15cqw; line-height: 1.5; }
.page.light { box-shadow: inset -2.5cqw 0 2.5cqw -2.5cqw rgb(0 0 0 / .35); }
.page.ayu { box-shadow: inset 2.5cqw 0 2.5cqw -2.5cqw rgb(0 0 0 / .8); }
.bar { display: flex; align-items: center; gap: 1em; padding: .6em 1.6em; background: var(--bar, transparent); color: var(--bar-ink, inherit); border-bottom: max(1px, .15em) solid var(--bar-line, transparent); }
.bar i { width: 1em; height: .7em; border-block: max(1px, .12em) solid; opacity: .7; }
.bar i + i { width: .8em; height: .8em; border: max(1px, .12em) solid; border-radius: 50%; }
.bar b { margin: auto; transform: translateX(-1.4em); font-family: "Funnel Display", sans-serif; }
.text { display: block; padding: 1em 1.8em 2em; }
.h { display: block; padding-bottom: .25em; border-bottom: max(1px, .1em) solid var(--cf-accent, currentColor); font: 600 1.55em/1.3 "Funnel Display", sans-serif; }
.page svg { display: block; width: 100%; margin: 1.2em 0 1.4em; fill: none; stroke: currentColor; stroke-width: 1.2; }
.page .box { fill: color-mix(in srgb, currentColor 14%, transparent); }
.page .x { stroke: var(--figure-red, light-dark(#d0402b, #f0705a)); stroke-width: 2.4; }
.page.light { color-scheme: light; } .page.ayu { color-scheme: dark; }
.code { display: block; border: 1px solid color-mix(in srgb, var(--ink) 40%, transparent); background: var(--panel, transparent); font-family: "Geist Mono", ui-monospace, monospace; }
.code > span { display: block; padding: 0 1em; white-space: pre; overflow: hidden; }
.code > span:last-child { padding-bottom: .5em; }
.code > .tabs { display: flex; justify-content: flex-end; gap: 1.2em; margin-bottom: .4em; border-bottom: 1px solid color-mix(in srgb, var(--ink) 40%, transparent); font-family: "Open Sans", sans-serif; }
.tabs b { font-weight: 400; border-bottom: max(1.5px, .2em) solid var(--cf-accent, currentColor); }
.code > .on { background: color-mix(in srgb, var(--cf-accent, currentColor) var(--cf-line-tint, 12%), transparent); box-shadow: inset .3em 0 var(--cf-accent, currentColor); }
k { font-weight: 600; color: var(--code-keyword, inherit); } f { color: var(--code-function, inherit); } n { color: var(--code-number, inherit); } c { font-style: italic; color: var(--code-comment, inherit); }
@media print { :root { color-scheme: light; } .page { print-color-adjust: exact; } li { break-inside: avoid; } }
"""


def selector():
    lists = [f"<h2>{title}</h2>\n<ul>\n" + "\n".join(map(entry, themes)) + "\n</ul>" for title, themes in (("Built in", BUILT_IN), ("Samples to use or change", SAMPLES))]
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>Clean Figures: one book, six themes</title>
<meta name="description" content="The same sample mdBook in six themes, each light and dark. Choose one to open it.">
<link rel="stylesheet" href="../skills/clean-figures/assets/catppuccin-fonts.css">
<style>{STYLE}</style>
<h1>One book, six themes</h1>
<p>This is the same short mdBook six times, with figures, code, tabs, tables and quizzes. Choose a theme to open it. Each one has a light and a dark side, and the brush at the top of the book switches between them.</p>
<p>The grey line under a theme is the option for <a href="https://github.com/shpark/clean-figures#build-an-mdbook">book.py</a> that gives your own book this look.</p>
{lists[0]}
{lists[1]}
</html>
"""


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        bad = [message for message in pool.map(build, BUILT_IN + SAMPLES) if message]
    (OUT / "index.html").write_text(selector(), encoding="utf-8")
    print(*bad, f"{len(BUILT_IN + SAMPLES) - len(bad)} books in {OUT}", sep="\n")
    sys.exit(1 if bad else 0)
