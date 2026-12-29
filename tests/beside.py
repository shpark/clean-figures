"""Check in a browser that the contents list and wide blocks never overlap. Usage: python3 tests/beside.py

Needs Playwright like check_figures.py. Set CHROMIUM to use an installed browser.
"""
import os
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.dont_write_bytecode = True
KIT = Path(__file__).resolve().parent.parent / "skills" / "clean-figures"
sys.path.insert(0, str(KIT / "scripts"))
from finish import finish

CSS = (KIT / "assets" / "clean-figures.css").read_text(encoding="utf-8")
WIDE = '<div class="side-by-side" id="wide" style="height:500px;background:#ddd">Wide</div>'
TABLE = '<div class="scroll" id="table"><table class="data"><tr>' + "<td>a wide cell of a table</td>" * 20 + "</tr></table></div>"
STATE = """() => { const t = document.querySelector('.toc'), s = getComputedStyle(t), r = t.getBoundingClientRect(), w = document.querySelector('#wide');
  const b = w && w.getBoundingClientRect(), over = !!b && b.left < r.right && b.right > r.left && b.top < r.bottom && b.bottom > r.top;
  return {beside: s.position === 'fixed', seen: s.visibility === 'visible', over, wideOnScreen: !!b && b.top < innerHeight && b.bottom > 0}; }"""
problems = []


def check(ok, what):
    if not ok:
        problems.append(what)


def build(block, column=760, box=""):
    text = '<p style="height:900px">Text.</p>'
    parts = "".join(f"<h2>Part {i}</h2>{text}{block if i == 2 else ''}" for i in range(12))
    inside = f"<h1>T</h1><p>First.</p>{parts}"
    inside = f'<main style="{box}">{inside}</main>' if box else inside
    return finish(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>T</title><style>{CSS} body {{ max-width: {column}px; margin: 20px auto; padding: 0 12px }}</style><body>{inside}</body></html>')


with sync_playwright() as p, tempfile.TemporaryDirectory() as folder:
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))

    def load(html, width=1600, **more):
        file = Path(folder) / "page.html"
        file.write_text(html, encoding="utf-8")
        page = browser.new_page(viewport={"width": width, "height": 900}, **more)
        page.on("pageerror", lambda e: problems.append(f"script error: {e}"))
        page.goto(file.as_uri())
        return page

    def scroll(page, y):
        page.evaluate("y => new Promise(done => { scrollTo(0, y); requestAnimationFrame(() => requestAnimationFrame(done)); })", y)
        return page.evaluate(STATE)

    for name, html in (("wide block", build(WIDE)), ("wide block, page in a box", build(WIDE, 1600, "padding: 0 420px"))):
        page = load(html)
        for way, places in (("down", range(0, 9000, 150)), ("up", range(9000, -1, -150))):
            states = [scroll(page, y) for y in places]
            check(all(s["beside"] for s in states), f"{name}, {way}: the list is not beside the text")
            check(not any(s["over"] and s["seen"] for s in states), f"{name}, {way}: the block passes under the list")
            check(states[0]["seen"] and states[-1]["seen"] and not all(s["seen"] for s in states), f"{name}, {way}: the list does not go away and come back")
        page.close()

    page = load(build(WIDE))
    middle = page.evaluate("document.querySelector('#wide').getBoundingClientRect().top")
    for width in (1000, 1600, 1000):
        page.set_viewport_size({"width": width, "height": 900})
        page.wait_for_timeout(100)
        s = scroll(page, 0)
        check(s["beside"] == (width == 1600) and s["seen"], f"window changed to {width} px: wrong place")
    check(scroll(page, page.evaluate("document.querySelector('#wide').offsetTop - 200"))["seen"], "1000 px: hidden while a wide block is on the screen")
    page.set_viewport_size({"width": 1600, "height": 900})
    page.wait_for_timeout(100)
    scroll(page, middle - 100)
    page.emulate_media(media="print")
    s = page.evaluate(STATE)
    check(s["seen"] and not s["beside"], "on paper the list is not in the text, or hidden")
    page.close()

    page = load(build(WIDE), java_script_enabled=False)
    check(page.locator(".toc").evaluate("t => getComputedStyle(t).position + getComputedStyle(t).visibility") == "staticvisible", "without JavaScript the list is not in the text")
    page.close()

    page = load(build(TABLE + "<style>.own { width: 100vw }</style>"))      # the rule brings the script, but no block is wide
    page.evaluate("document.querySelector('#table').scrollLeft = 900")
    page.set_viewport_size({"width": 1601, "height": 900})
    page.wait_for_timeout(100)
    check(all(s["beside"] and s["seen"] for s in (scroll(page, y) for y in range(0, 6000, 150))), "a table that scrolls in its box hides the list")
    page.close()

    page = load(build(WIDE, 1200))
    check(not page.evaluate(STATE)["beside"], "a column of 1200 px: the list is not in the text")
    page.close()
    browser.close()
print(*problems, f"beside: {len(problems)} problems", sep="\n")
sys.exit(1 if problems else 0)
