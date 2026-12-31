"""The page library.html: every component of components.css in all its designs, with the HTML to copy."""
import json
from html import escape
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent / "skills" / "clean-figures" / "components"
CATALOGUE = json.loads((FOLDER / "components.json").read_text(encoding="utf-8"))

STYLE = """.design { margin: 2.6em 0 1.2em; padding-top: 7px; border-top: 1px solid var(--cf-line); font-size: 14px; font-weight: 400; }
.design b { margin-right: 6px; }
details.html.html { margin: 14px 0 0; border: 0; padding: 0; font-size: 14px; }
details.html.html > summary { width: fit-content; margin: 0; padding: 2px 0; }
.html pre { overflow-x: auto; padding: 10px 12px; font-size: 13px; line-height: 1.5; }
@media print { .html:not([open]) { display: none; } }"""

INTRO = """<p>Parts for technical pages: notes, summaries, code, steps, facts and so on. Each has four designs, and code, tabs, changes and callouts have a fifth, <b>E</b>: these four look like one family. All values are illustrative.</p>
<p>To use one, load <code>components.css</code> after <code>clean-figures.css</code> and copy the HTML below the design. In one document, stay with one design of each component. Figures, tables, side notes and quizzes are on <a href="index.html">the examples page</a>.</p>"""


def html(key, design):
    return (FOLDER / f"{key}-{design}.html").read_text(encoding="utf-8")


def body():
    out = []
    for c in CATALOGUE:
        out.append(f'<h2 id="{c["key"]}">{escape(c["title"])}</h2>\n<p>{escape(c["purpose"])}</p>')
        for d in c["designs"]:
            code, usual = html(c["key"], d["id"]), " (the usual choice)" if d["id"] == c["default"] else ""
            out.append(f'<h3 class="design" id="{c["key"]}-{d["id"]}"><b>{d["id"].upper()}</b> {escape(d["name"])}{usual}</h3>\n{code}'
                       f'<details class="html"><summary>HTML</summary>\n<pre tabindex="0"><code class="language-html">{escape(code)}</code></pre>\n</details>')
    return "\n".join(out)
