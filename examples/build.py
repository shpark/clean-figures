#!/usr/bin/env python3
"""Draw all examples into examples/figures/ and make the pages index.html and library.html. Run: python3 examples/build.py"""
import datetime
import importlib
import subprocess
import sys
from html import escape
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "skills" / "clean-figures" / "scripts")]
import cleanfig
import library
from finish import finish

CHAPTERS = [("swimlanes", "Swimlanes over time"), ("software", "Software"), ("firmware", "Firmware"),
            ("waveforms", "Waveforms"), ("processor", "Processors, caches and address translation"), ("headers", "Headers"), ("circuits", "Circuits"), ("plots", "Plots"), ("calculations", "Calculations with labelled numbers"), ("tables", "Tables"), ("listings", "Code"), ("notes", "Side notes and terms"), ("stacks", "Stacked parts"), ("blocks", "Blocks, states and sketches"), ("quizzes", "Quizzes: answer inside the figure"), ("design", "How Clean Figures works")]
body = []
for module, heading in CHAPTERS:
    if not (HERE / f"{module}.py").exists():
        continue
    start = len(cleanfig.FIGURES)
    source = importlib.import_module(module)
    around = getattr(source, "around", lambda name, html: html)   # quizzes.py puts a question around its figures
    body.append(f'<h2 id="{module}">{heading}</h2>\n<p>Source: <a href="https://github.com/shpark/clean-figures/blob/main/examples/{module}.py">examples/{module}.py</a></p>')
    for entry in cleanfig.FIGURES[start:]:
        html = cleanfig.render(entry)[0]
        body.append(f"<h3>{escape(entry[1])}</h3>\n{around(entry[0], html)}")
    for name, title, _, html, _ in getattr(source, "TABLES", []):
        body.append(f"<h3>{escape(title)}</h3>\n{html}")
    for title, html in getattr(source, "NOTES", []) + getattr(source, "LISTINGS", []):
        body.append(f"<h3>{escape(title)}</h3>\n{html}")
cleanfig.main(HERE / "figures")
importlib.import_module("tables").write(HERE / "figures")
A = "skills/clean-figures/assets"


def page(title, intro, content, css=("components.css", "quiz.css"), style="", end=""):
    """A whole page. The choice of colours is the same on every page."""
    links = "\n".join(f'<link rel="stylesheet" href="{A}/{name}">' for name in ("clean-figures.css", *css))
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>{title}</title>
{links}
<style>
:root {{ color-scheme: light dark; --figure-bg: light-dark(#fff, #161923); --ink: light-dark(#111, #ccd); }}
@media print {{ :root {{ color-scheme: light; }} h2, h3, h2 + p {{ break-after: avoid; }} }}
body {{ max-width: 760px; margin: 2rem auto; padding: 0 1rem; background: var(--figure-bg); color: var(--ink); font: 16px/1.5 "Open Sans", Pretendard, system-ui, sans-serif; }}
:is(pre, code, kbd, samp) {{ font-family: "Geist Mono", ui-monospace, monospace; }}
a {{ color: inherit; }}
.flavour {{ border: 0; margin: 1em 0; padding: 0; display: flex; flex-wrap: wrap; gap: 4px 20px; }}
.flavour legend {{ padding: 0; margin-bottom: 4px; }}
.flavour label {{ cursor: pointer; }}
.flavour input {{ margin: 0 7px 0 0; accent-color: currentColor; }}
@media print {{ .flavour {{ display: none; }} }}
{style}</style>
<link rel="stylesheet" href="{A}/catppuccin-fonts.css">
<link rel="stylesheet" href="{A}/catppuccin.css">
<h1>{title}</h1>
{intro}
<fieldset class="flavour" onchange="event.target.value ? document.documentElement.dataset.theme = event.target.value : delete document.documentElement.dataset.theme">
<legend>Colours of this page</legend>
<label><input type="radio" name="flavour" value="" autocomplete="off" checked>Black and white</label>
<label><input type="radio" name="flavour" value="catppuccin-latte" autocomplete="off">Catppuccin Latte</label>
<label><input type="radio" name="flavour" value="catppuccin-frappe" autocomplete="off">Frappé</label>
<label><input type="radio" name="flavour" value="catppuccin-macchiato" autocomplete="off">Macchiato</label>
<label><input type="radio" name="flavour" value="catppuccin-mocha" autocomplete="off">Mocha</label>
</fieldset>
{content}
{end}</html>
"""


def write(name, text, *sources):
    """The date is that of the last commit of the sources, so that a build that changes nothing leaves the page as it was."""
    when = subprocess.run(["git", "log", "-1", "--format=%cI", "--", *sources], cwd=HERE.parent, capture_output=True, text=True).stdout.strip()
    (HERE.parent / name).write_text(finish(text, datetime.datetime.fromisoformat(when) if when else None), encoding="utf-8")


intro = """<p>Technical figures as inline SVG, each drawn by a short script. How to use the kit, and the skill for AI agents: <a href="https://github.com/shpark/clean-figures">github.com/shpark/clean-figures</a>.</p>
<p>One more, redrawn in the browser: <a href="examples/interactive.html">setup slack with two sliders</a> (in a copy on your computer it needs a web server). Notes, steps, code and other parts for pages are in <a href="library.html">the component library</a>. A whole mdBook in this style, in six themes: <a href="book/">one book, six themes</a>.</p>"""
write("index.html", page("Clean Figures: examples", intro, "\n".join(body), end='<script src="skills/clean-figures/scripts/quiz.js"></script>\n'), "examples/*.py")
write("library.html", page("Clean Figures: component library", library.INTRO, library.body(), css=("components.css",), style=library.STYLE + "\n"),
      "examples/library.py", "skills/clean-figures/components", "skills/clean-figures/assets/components.css")
