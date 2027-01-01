"""Check book/, which examples/books.py builds: every button opens the right book, dark stays dark, and the way back works. Usage: python3 tests/books.py

Needs Playwright like check_figures.py. Set CHROMIUM to use an installed browser."""
import functools
import http.server
import os
import re
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "examples"))
import books

CONTRAST = re.search(r'CONTRAST = r"""(.*?)"""', (ROOT / "tests/components.py").read_text(encoding="utf-8"), re.S)[1]
WIDE = "document.documentElement.scrollWidth > innerWidth"
problems = []


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def rgb(colour):
    digits = colour[1:] if len(colour) == 7 else "".join(c * 2 for c in colour[1:])
    return "rgb({}, {}, {})".format(*bytes.fromhex(digits))


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/book/"
themes = books.BUILT_IN + books.SAMPLES
if (ROOT / "book/index.html").read_text(encoding="utf-8") != books.selector():
    problems.append("book/index.html is old: run examples/books.py")
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
    for width, scheme, side in ((1300, "light", "light"), (1300, "dark", "ayu"), (390, "light", "light")):
        page = browser.new_context(viewport={"width": width, "height": 900}, color_scheme=scheme).new_page()
        page.set_default_timeout(5000)
        page.on("pageerror", lambda e: problems.append(f"script error: {e}"))
        page.on("response", lambda r: r.status >= 400 and problems.append(f"{r.status}: {r.url}"))
        page.goto(base)
        problems += [f"theme page, {width} px, {scheme}: contrast {bad}" for bad in page.evaluate(CONTRAST)]
        for folder, name, _, _ in themes:
            where = f"{name}, {width} px, {scheme}"
            page.get_by_role("link", name=f"Open in {name}", exact=True).click()
            page.wait_for_url(f"{base}{folder}/")
            want = rgb(re.match(r"--figure-bg: (#\w+)", books.colours(folder, side))[1])
            if (got := page.evaluate("getComputedStyle(document.documentElement).backgroundColor")) != want:
                problems.append(f"{where}: the page is {got}, not {want}")
            if page.evaluate(WIDE):
                problems.append(f"{where}: the page scrolls sideways")
            page.get_by_role("link", name="All themes").click()
            page.wait_for_url(base)
            if page.evaluate(WIDE):
                problems.append(f"theme page, {width} px: scrolls sideways")
    # a dark choice in one book is still dark in the next one, although the system of the reader is light
    page = browser.new_context(color_scheme="light").new_page()
    for stored in ("coal", "navy", "ayu", "light"):
        for folder, name, _, _ in themes:
            page.goto(f"{base}catppuccin/")
            page.evaluate("t => localStorage.setItem('mdbook-theme', t)", stored)
            page.goto(f"{base}{folder}/")
            if (page.evaluate("getComputedStyle(document.documentElement).colorScheme") == "dark") != (stored != "light"):
                problems.append(f"{name}: wrong side after {stored}")
    browser.close()
print(*problems, f"books: {len(themes)} themes, {len(problems)} problems", sep="\n")
sys.exit(1 if problems else 0)
