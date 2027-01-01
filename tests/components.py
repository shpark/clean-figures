"""Check components.css and the page library.html in a real browser. Usage: python3 tests/components.py (needs Playwright, or CHROMIUM set to a browser)"""
import json
import os
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "skills" / "clean-figures"
problems = []


def check(ok, what):
    if not ok:
        problems.append(what)


# Without a browser: names, and no fixed colours
css = re.sub(r"/\*.*?\*/", "", (KIT / "assets" / "components.css").read_text(encoding="utf-8"), flags=re.S)
catalogue = json.loads((KIT / "components" / "components.json").read_text(encoding="utf-8"))
keys = "|".join(c["key"] for c in catalogue)
check(not re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(|https?:|@import|font-family", css), "components.css has a fixed colour, a font or an address")
flat = re.sub(r"@(?:media|supports)[^{]+\{", "", css)
for selectors in re.findall(r"(?:^|[{}])\s*([^{}]+?)\s*\{", flat):
    for one in re.split(r",(?![^(\[]*[)\]])", selectors):
        check(re.match(rf"\s*(?:(?:figure|div)?\.cf-(?:{keys})\b|:root$|\[class\^=\"cf-\"\])", one), f"a selector could change the page of a reader: {one.strip()}")
files = {p.stem for p in (KIT / "components").glob("*.html")}
check(files == {f"{c['key']}-{d['id']}" for c in catalogue for d in c["designs"]}, "components.json and the HTML files do not list the same designs")
for c in catalogue:
    for d in c["designs"]:
        check(f'cf-{c["key"]}-{d["id"]}' in (KIT / "components" / f"{c['key']}-{d['id']}.html").read_text(encoding="utf-8"), f"{c['key']} {d['id']}: its class is missing")

# Text whose contrast to what lies below it is less than 4.5, the level AA of WCAG. Links may have the blue of Catppuccin itself, which is 4.3 in Latte
CONTRAST = r"""() => {
const c = document.createElement("canvas").getContext("2d", {willReadFrequently: true}), bad = new Set();
const mix = (...all) => { c.clearRect(0, 0, 1, 1); for (const [colour, alpha] of all) { c.globalAlpha = alpha; c.fillStyle = colour; c.fillRect(0, 0, 1, 1); } c.globalAlpha = 1; return c.getImageData(0, 0, 1, 1).data; };
const light = d => [.2126, .7152, .0722].reduce((s, k, i) => { const v = d[i] / 255; return s + k * (v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); }, 0);
for (const e of document.querySelectorAll("body *")) {
  if (e.closest("svg, script, style") || ![...e.childNodes].some(n => n.nodeType === 3 && n.data.trim()) || !e.getClientRects().length) continue;
  let below = [], alpha = 1;
  for (let p = e; p; p = p.parentElement) { const s = getComputedStyle(p); below.unshift([s.backgroundColor, 1]); alpha *= s.opacity; }
  const a = light(mix(["#fff", 1], ...below)), b = light(mix(["#fff", 1], ...below, [getComputedStyle(e).color, alpha]));
  const ratio = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
  if (ratio < (e.tagName === "A" ? 4.3 : 4.5)) bad.add(ratio.toFixed(1) + " " + e.tagName.toLowerCase() + "." + e.className + ": " + e.textContent.trim().slice(0, 30));
}
return [...bad].slice(0, 5); }"""
# Parts that stand out of the page, but not those that scroll in a box
WIDE = """() => [...document.querySelectorAll("body *")].filter(e => { const r = e.getBoundingClientRect(); if (!r.width || (r.left >= -1 && r.right <= innerWidth + 1)) return false;
  for (let p = e.parentElement; p; p = p.parentElement) if (getComputedStyle(p).overflowX !== "visible") return false; return true; }).map(e => e.tagName + "." + e.className).slice(0, 5)"""
THEMES = ["", "catppuccin-latte", "catppuccin-frappe", "catppuccin-macchiato", "catppuccin-mocha"]
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
    for name in ("library.html", "index.html"):
        for width in (1500, 390):
            page = browser.new_page(viewport={"width": width, "height": 850}, color_scheme="light")
            page.set_default_timeout(5000)
            page.on("pageerror", lambda e: problems.append(f"{name}: {e}"))
            page.on("requestfailed", lambda r: problems.append(f"{name}: did not load {r.url}"))
            page.on("request", lambda r: r.url.startswith("http") and problems.append(f"{name}: asks another server for {r.url}"))
            page.goto((ROOT / name).as_uri())
            for theme in THEMES:
                page.check(f".flavour input[value='{theme}']")
                page.evaluate("document.fonts.ready.then(() => 0)")
                for found in page.evaluate(CONTRAST):
                    problems.append(f"{name} at {width} px, {theme or 'black and white'}: contrast {found}")
            for found in page.evaluate(WIDE):
                problems.append(f"{name} at {width} px: stands out of the page: {found}")
            page.close()
    page = browser.new_page(viewport={"width": 1000, "height": 850})
    page.set_default_timeout(5000)
    page.goto((ROOT / "library.html").as_uri())
    seen = "q => [...document.querySelectorAll(q + ' pre')].map(e => e.checkVisibility({visibilityProperty: true}))"
    texts = page.evaluate("""async () => { const out = []; Object.defineProperty(navigator, "clipboard", {value: {writeText: async t => out.push(t)}});
        for (const b of document.querySelectorAll(".cf-code-copy")) { b.click(); await 0; } return out; }""")
    check(len(texts) == 5 and texts[-1].startswith("[Service]\nType=notify\n") and "forking" not in texts[-1], f"copy buttons: wrong texts {texts}")
    for design in "abcde":
        tabs = f".cf-tabs-{design}"
        page.locator(f"{tabs} input").first.focus()
        page.keyboard.press("ArrowRight")
        check(page.evaluate(seen, tabs) == [False, True, False], f"tabs {design}: the arrow key does not open the second one")
    page.click("[popovertarget=cf-term-a-tlb]")
    check(page.is_visible("#cf-term-a-tlb"), "term a: a click does not open the meaning")
    page.keyboard.press("Escape")
    page.check(".flavour input[value='catppuccin-latte']")
    grey = page.evaluate("[...document.querySelectorAll('.cf-code pre, .cf-code pre code, .cf-tabs pre, .cf-tabs pre code, .cf-change pre')].filter(e => getComputedStyle(e).backgroundColor !== 'rgba(0, 0, 0, 0)').length")
    check(not grey, f"{grey} listings have the grey background of the theme")
    page.emulate_media(media="print")
    for design in "abcde":
        check(all(page.evaluate(seen, f".cf-tabs-{design}")), f"tabs {design}: not everything is on paper")
    check(page.is_visible("#cf-term-a-mmu"), "term a: the meaning is not on paper")
    above = "[...document.querySelectorAll('.cf-callout-b')].filter(c => c.firstElementChild.getBoundingClientRect().top < c.getBoundingClientRect().top).length"
    check(page.evaluate(above) == 0, "callout b: on paper its word is above the frame, so it can stay on the sheet before")
    page.goto((ROOT / "index.html").as_uri())
    height = "document.querySelector('details:has(> dl.terms)').offsetHeight"
    paper = page.evaluate(height)
    page.emulate_media(media="screen")
    check(page.evaluate(height) < 60 < paper, "the glossary is not closed on the screen, or not open on paper")
    browser.close()

print(*problems, f"components: {sum(len(c['designs']) for c in catalogue)} designs, {len(problems)} problems", sep="\n")
sys.exit(1 if problems else 0)
