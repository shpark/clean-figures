"""Check scripts/book.py: build examples/book, use its pages in a browser, and give it wrong books. Usage: python3 tests/book.py

Needs mdBook 0.5 in the PATH or in MDBOOK, and Playwright like check_figures.py. Set CHROMIUM to use an installed browser.
"""
import functools
import http.server
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "clean-figures" / "scripts"))
import book

problems = []


def check(ok, what):
    if not ok:
        problems.append(what)


# ---- the Markdown, without mdBook
convert = lambda text: book.convert(text, "a.md", book.WORDS["en"])
html, bad = convert('```c title="a<b" mark=2\nint a;\n\nint b;\n```\n')
check(not bad and "a&lt;b" in html and "\n\n" not in html.strip() and html.count("<mark>") == 1, "a code block with an empty line would end the HTML block")
check(convert("```mermaid\na\n```\n")[0] == "```mermaid\na\n```\n", "a block in an unknown language was changed")
check(convert("````text\n> [!NOTE]\n> x\n```c\n````\n")[0].count("<aside") == 0, "a callout inside a code block was changed")
html = convert("> [!WARNING]\n> One.\n>\n> ```c\n> int a;\n> ```\n\nAfter.\n")[0]
check('is-warning"><b>Warning</b>\n\nOne.' in html and "cf-code-e" in html and html.rstrip().endswith("After."), "a callout with code inside is wrong")
tab = '```c tab="A"\na\n```\n'
check(convert(f"{tab}\n{tab}\nText.\n\n{tab}")[0].count('role="radiogroup"') == 2, "text between tabs does not start a new group")
for wrong in ("mark=9", 'bad="zz"', "colour=red", 'title="open'):
    check(convert(f"```c {wrong}\nint a;\n```\n")[1], f"no message for ```c {wrong}")


def broken(folder, change, expected):
    copy = Path(folder) / "broken"
    shutil.rmtree(copy, ignore_errors=True)
    shutil.copytree(ROOT / "examples/book", copy, ignore=shutil.ignore_patterns("site"))
    change(copy)
    _, found, written = book.build(copy, copy / "site")
    check(not written and any(expected in line for line in found), f"expected '{expected}', found {found}")


def edit(name, old, new):
    def change(copy):
        text = (copy / name).read_text(encoding="utf-8")
        assert old in text, old
        (copy / name).write_text(text.replace(old, new, 1), encoding="utf-8")
    return change


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


WIDE = """() => [...document.querySelectorAll("main *")].filter(e => { const r = e.getBoundingClientRect(); if (!r.width || (r.left >= -1 && r.right <= innerWidth + 1)) return false;
  for (let p = e.parentElement; p && p.tagName !== "MAIN"; p = p.parentElement) if (getComputedStyle(p).overflowX !== "visible") return false; return true; }).map(e => e.tagName + "." + e.className).slice(0, 3)"""

with tempfile.TemporaryDirectory() as folder, sync_playwright() as p:
    site = Path(folder) / "site"
    _, found, written = book.build(ROOT / "examples/book", site)
    check(written and not found, f"examples/book does not build: {found}")
    broken(folder, edit("src/02-blocked.md", "figures/mailbox-blocked", "figures/nothing"), "no figure nothing")
    broken(folder, edit("src/02-blocked.md", "- [x] Nobody", "- Nobody"), "explanations")
    broken(folder, edit("src/README.md", "(sources.md)" if "(sources.md)" in (ROOT / "examples/book/src/README.md").read_text() else "(04-elements.md)", "(04-elements.md#no-such-place)"), "no place #no-such-place")
    broken(folder, edit("src/SUMMARY.md", "[Sources](sources.md)", ""), "not in SUMMARY.md")
    (Path(folder) / "mine").mkdir()
    (Path(folder) / "mine/file").write_text("x")
    try:
        book.build(ROOT / "examples/book", Path(folder) / "mine")
        problems.append("a folder with other files was replaced")
    except SystemExit:
        check((Path(folder) / "mine/file").is_file(), "a file of the user is gone")

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=site))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/"
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
    names = sorted(f.name for f in site.glob("*.html") if f.name not in ("404.html", "toc.html", "print.html"))
    for width, scheme in ((1700, "light"), (1100, "dark"), (390, "light")):
        context = browser.new_context(viewport={"width": width, "height": 900}, color_scheme=scheme)
        page = context.new_page()
        page.set_default_timeout(5000)
        page.on("pageerror", lambda e: problems.append(f"script error: {e}"))
        page.on("response", lambda r: r.status >= 400 and problems.append(f"{r.status}: {r.url}"))
        page.on("request", lambda r: r.url.startswith(base) or r.url.startswith("data:") or problems.append(f"asks another server: {r.url}"))
        for name in names:
            page.goto(base + name)
            check(page.locator("main .updated").count() == 1, f"{name}: no date")
            for wide in page.evaluate(WIDE):
                problems.append(f"{name} at {width} px: stands out of the page: {wide}")
            check(page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), f"{name} at {width} px: the page scrolls sideways")
            check(page.locator("main .buttons").count() == 0, f"{name}: mdBook adds a second copy button")
        dark = page.evaluate("getComputedStyle(document.documentElement).colorScheme") == "dark"
        check(dark == (scheme == "dark"), f"{scheme}: wrong colours")
        context.close()

    page = browser.new_page(viewport={"width": 1700, "height": 900})
    page.set_default_timeout(5000)
    page.goto(base + "04-elements.html")
    check(page.locator(".cf-callout-e").count() == 4 and page.locator(".cf-code-copy").count() == page.locator("main pre").count(), "elements: a callout or a copy button is missing")
    check(page.locator(".cf-code-e .hl-keyword").count() > 3 and page.locator("main [class^=hljs-]").count() == 0, "elements: the marks of the code are gone")
    page.locator(".cf-tabs-e label", has_text="Rust").click()
    check([pre.is_visible() for pre in page.locator(".cf-tabs-e pre").all()] == [False, True, False], "tabs: a click does not open the second one")
    copied = """i => { const out = []; Object.defineProperty(navigator, "clipboard", {configurable: true, value: {writeText: async t => out.push(t)}}); document.querySelectorAll("figure:has(.is-console) .cf-code-copy")[i].click(); return out[0]; }"""
    check(page.evaluate(copied, 0) == "flash-tool erase --from 0x10000 \\\n    --size 64K\nflash-tool verify", "console: the button does not copy exactly the commands")
    page.goto(base + "02-blocked.html")
    check(page.locator(".quiz-choice").count() == 3, "a quiz was not built")
    page.goto(base + "index.html")
    for name, family in (("index.html", "Funnel Display"), ("04-elements.html", "Geist Mono")):
        page.goto(base + name)
        check(page.evaluate("family => document.fonts.ready.then(f => [...f].some(x => x.family.includes(family) && x.status === 'loaded'))", family), f"{name}: {family} is not loaded")
    check(page.evaluate("[...document.querySelectorAll('main code')].every(e => getComputedStyle(e).fontFamily.startsWith('\"Geist Mono\"'))"), "code is not in Geist Mono")
    page.goto(base + "index.html")
    check(not page.locator("dl.terms").is_visible() and "3 terms" in page.locator("summary").first.inner_text(), "the glossary is not closed")
    check(page.locator("button.theme").count() == 5, "the menu does not have five themes")
    for word, expected in (("잠금", "한국어"), ("우편함", "한국어"), ("doorbell", "One mailbox")):
        page.goto(base + "index.html")
        page.click("#mdbook-search-toggle")
        page.fill("#mdbook-searchbar", word)
        page.keyboard.press("End")
        try:
            page.wait_for_function("t => document.querySelector('#mdbook-searchresults')?.innerText.includes(t)", arg=expected)
        except Exception:
            problems.append(f"the search does not find {word}")
    browser.close()

    # paper shows the answers; the switch between languages is no blue link; Korean captions, quizzes and scroll hint; long first cells
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
    page = browser.new_page(viewport={"width": 390, "height": 900})
    page.goto((site / "04-elements.html").as_uri())
    explained = "[...document.querySelectorAll('.quiz details li')].filter(e => e.checkVisibility()).length"
    check(page.evaluate(explained) == 0, "the answers are open before a click")
    page.emulate_media(media="print")
    check(page.evaluate(explained) == 9, f"paper shows {page.evaluate(explained)} of 9 explanations")
    page.emulate_media(media="screen")
    page.evaluate("""() => { document.documentElement.lang = "ko"; document.querySelector("main h1").insertAdjacentHTML("beforebegin", '<nav class="languages"><a href="./" aria-current="page">EN</a><a href="ko/">KO</a></nav>'); }""")
    colours = page.evaluate("[...document.querySelectorAll('nav.languages a, main p')].map(e => getComputedStyle(e).color)")
    check(len(set(colours)) == 1, f"the language switch has a colour of its own: {set(colours)}")
    check("옆으로" in page.evaluate("getComputedStyle(document.querySelector('.diagram'), '::before').content"), "the scroll hint is not in Korean")
    check(set(page.evaluate("[...document.querySelectorAll('figcaption, .quiz-choice, .quiz')].map(e => getComputedStyle(e).wordBreak)")) == {"keep-all"}, "a caption or a quiz breaks Korean words")
    browser.close()
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
    table = """n => { const cells = t => `<tr>${`<${t}>cell</${t}>`.repeat(n)}</tr>`; document.querySelector("main").innerHTML = `<div class="table-wrapper"><table><thead>${cells("th")}</thead><tbody>${cells("td")}</tbody></table></div>`;
        const e = document.querySelector(".table-wrapper"), hint = getComputedStyle(e, "::before"); return [e.scrollWidth > e.clientWidth + 1, hint.content.includes("Scroll") && hint.display != "none"]; }"""
    for width, columns, scrolls in ((390, 3, False), (390, 4, True), (1200, 4, False)):
        page = browser.new_page(viewport={"width": width, "height": 900})
        page.goto((site / "index.html").as_uri())
        found = page.evaluate(table, columns)
        check(found == [scrolls, scrolls], f"table with {columns} columns at {width} px: [scrolls, has a hint] is {found}")
        page.close()
    browser.close()
    row = "<tr><td>{}</td><td>x</td></tr>"
    for cell, long in (("BAR0", False), ("a" * 40, False), ("a" * 41, True), ("<code>" + "a" * 30 + "</code>", False), ("가" * 21, True)):
        check(("long" in book.long_cells(row.format(cell))) == long, f"table: the first cell {cell[:20]} is {'not ' if long else ''}marked as long")

    # every choice of every quiz, in the list and in the figure
    for name, count in (("01-mailbox", 1), ("02-blocked", 1), ("04-elements", 3)):
        run = subprocess.run([sys.executable, ROOT / "tests/quiz.py", site / f"{name}.html"], capture_output=True, text=True)
        check(f"{count} quizzes, 0 problems" in run.stdout, f"{name}: {run.stdout or run.stderr}")

    # the default is Catppuccin with four themes in the menu, --theme ink has two: readable text in all of them
    ink = Path(folder) / "ink"
    _, found, written = book.build(ROOT / "examples/book", ink, theme="ink")
    check(written and not found, f"--theme ink does not build: {found}")
    contrast = re.search(r'CONTRAST = r"""(.*?)"""', (ROOT / "tests/components.py").read_text(encoding="utf-8"), re.S)[1]
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
    # themes from files: light and dark in the menu, and every colour of code readable, also on the marked and changed lines
    own = []
    for file, day, night in (("deep-teal", "#f1f8f8", "#092221"), ("lime-black", "#ffffff", "#111111"), ("carbon-blue", "#ffffff", "#161616"), ("navy-gold", "#ffffff", "#011e41")):
        files = [ROOT / f"examples/themes/{file}.css"] + ([ROOT / "examples/themes/plex-fonts.css"] if file == "carbon-blue" else [])
        _, found, written = book.build(ROOT / "examples/book", Path(folder) / file, theme=files)
        check(written and not found, f"{file} does not build: {found}")
        own.append((Path(folder) / file, {"light": day, "ayu": night}))
    (Path(folder) / "half.css").write_text("html.light { --ink: #000; }")
    for wrong in ("nothing.css", "half.css"):
        try:
            book.build(ROOT / "examples/book", Path(folder) / "wrong", theme=[Path(folder) / wrong])
            problems.append(f"no message for the theme {wrong}")
        except SystemExit:
            pass
    for folder_, themes in (*own, (ink, {"light": "#ffffff", "navy": "#161923"}), (site, {"light": "#eff1f5", "coal": "#303446", "navy": "#24273a", "ayu": "#1e1e2e"})):
        for theme, colour in themes.items():
            page = browser.new_page(viewport={"width": 1300, "height": 900})
            page.add_init_script(f"localStorage.setItem('mdbook-theme', '{theme}')")
            for name in ("02-blocked.html", "04-elements.html", "index.html"):
                page.goto((folder_ / name).as_uri())
                if name == "02-blocked.html":
                    for choice in page.locator(".quiz-choice input").all():
                        choice.click()
                for tab in page.locator(".cf-tabs-e label").all():
                    tab.click()
                    for bad in page.evaluate(contrast):
                        problems.append(f"{folder_.name}, {theme}, {name}: contrast {bad}")
                for bad in page.evaluate(contrast):
                    problems.append(f"{folder_.name}, {theme}, {name}: contrast {bad}")
            background = page.evaluate("getComputedStyle(document.body.parentElement).backgroundColor")
            check(background == "rgb({}, {}, {})".format(*bytes.fromhex(colour[1:])), f"{folder_.name}, {theme}: the page is {background}, not {colour}")
            check(page.locator("button.theme").count() == len(themes) + 1, f"{folder_.name}: wrong menu of themes")
            page.close()
    browser.close()

    page_files = [str(site / name) for name in names if 'class="diagram' in (site / name).read_text(encoding="utf-8")]
    run = subprocess.run([sys.executable, str(ROOT / "skills/clean-figures/scripts/check_figures.py"), *page_files], capture_output=True, text=True)
    check(run.returncode == 0, f"check_figures.py:\n{run.stdout}{run.stderr}")

print(*problems, f"book: {len(names)} pages, {len(problems)} problems", sep="\n")
sys.exit(1 if problems else 0)
