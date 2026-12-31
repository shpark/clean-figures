"""Check the language switch in a browser, with the HTML from SKILL.md. Usage: python3 tests/languages.py

Needs Playwright like check_figures.py. Set CHROMIUM to use an installed browser.
"""
import functools
import http.server
import os
import re
import sys
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.dont_write_bytecode = True
KIT = Path(__file__).resolve().parent.parent / "skills" / "clean-figures"
sys.path.insert(0, str(KIT / "scripts"))
from finish import finish

CSS = "".join((KIT / "assets" / name).read_text(encoding="utf-8") for name in ("clean-figures.css", "catppuccin.css"))
SWITCHES = re.findall(r'^<nav class="languages".*</nav>$', (KIT / "SKILL.md").read_text(encoding="utf-8"), re.M)
STATE = """() => { const box = s => document.querySelector(s).getBoundingClientRect(), n = box('.languages'), h = box('h1'), t = box('.toc'), links = [...document.querySelectorAll('.languages a')];
  const last = links.at(-1).getBoundingClientRect(), hit = (a, b) => a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
  return {right: Math.abs(last.right - h.right) < 1, above: n.bottom <= h.top, toc: hit(n, t), high: Math.min(...links.map(a => a.getBoundingClientRect().height)),
    wide: document.documentElement.scrollWidth > innerWidth, colour: links.every(a => getComputedStyle(a).color === getComputedStyle(document.body).color)}; }"""
problems = []


def check(ok, what):
    if not ok:
        problems.append(what)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def page(lang, switch, theme):
    parts = "".join(f'<h2 id="part{i}">Part {i}</h2><p>Text.</p>' for i in range(5))
    return finish(f'<!doctype html><html lang="{lang}"{theme}><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{lang}</title>'
                  f'<style>{CSS} body {{ max-width: 760px; margin: 20px auto; padding: 0 12px }}</style><body>{switch}<h1>A title that is long enough for two lines on a phone</h1><p>First.</p>{parts}</body></html>')


check(len(SWITCHES) == 2, "SKILL.md does not show two switches")
with sync_playwright() as p, tempfile.TemporaryDirectory() as folder:
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=folder))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    home = f"http://127.0.0.1:{server.server_port}/"
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
    (Path(folder) / "ko").mkdir()
    for theme in ("", ' data-theme="catppuccin-latte"', ' data-theme="catppuccin-mocha"'):
        for lang, path, switch in zip(("en", "ko"), ("index.html", "ko/index.html"), SWITCHES):
            (Path(folder) / path).write_text(page(lang, switch, theme), encoding="utf-8")
        for width in (390, 1200, 1500):
            tab = browser.new_page(viewport={"width": width, "height": 800})
            tab.goto(home)
            for lang, other in (("en", "ko"), ("ko", "en")):
                where = f"{lang}, {width} px,{theme or ' no theme'}"
                s = tab.evaluate(STATE)
                check(tab.evaluate("document.documentElement.lang") == lang, f"{where}: wrong page")
                check(s["right"] and s["above"], f"{where}: not at the top right, above the title")
                check(not s["toc"] and not s["wide"], f"{where}: on the contents list, or the page is too wide")
                check(s["high"] >= 24, f"{where}: too small for a finger")
                check(s["colour"], f"{where}: the links have another colour than the text")
                check(tab.locator(".languages [aria-current]").get_attribute("lang") == lang, f"{where}: wrong language marked")
                tab.click(f".languages a[lang={other}]")
            check(tab.url == home, f"{width} px: two clicks do not lead back")
            tab.emulate_media(media="print")
            check(not tab.locator(".languages").is_visible(), f"{width} px: the switch is on paper")
            tab.close()
    browser.close()
    server.shutdown()

print(*problems, f"languages: {len(problems)} problems", sep="\n")
sys.exit(1 if problems else 0)
