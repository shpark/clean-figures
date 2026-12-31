"""Check scripts/finish.py: the date and the contents list of standalone pages. Usage: python3 tests/contents.py (no browser needed)"""
import datetime
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
KIT = Path(__file__).resolve().parent.parent / "skills" / "clean-figures"
sys.path.insert(0, str(KIT / "scripts"))
from finish import finish

WHEN = datetime.datetime(2026, 1, 31, 14, 0, tzinfo=datetime.timezone.utc)
CSS = f'<style>{(KIT / "assets" / "clean-figures.css").read_text(encoding="utf-8")}</style>'
problems = []


def check(ok, what):
    if not ok:
        problems.append(what)


def page(heads, head="", first="<p>First.</p>", after=""):
    return f'<!doctype html><html lang="en"><title>T</title>{head}\n<h1>T</h1>\n{first}\n' + "".join(f"{h}\n<p>Text.</p>\n" for h in heads) + after + "</html>\n"


def h2(*names):
    return [f"<h2>{name}</h2>" for name in names]


def body(html):
    return re.sub(r"<style>.*?</style>", "", html, flags=re.S)


def links(html):
    return re.findall(r'<li><a href="#([^"]+)">(.*?)</a>', body(html))


def same_without_parts(old, new):
    new = new.replace('\n<p class="updated">Last updated: 2026-01-31 14:00 UTC</p>', "")
    new = re.sub(r'\n<nav class="toc[^>]*><b>.*?</nav>', "", new)
    new = re.sub(r'<h2 id="s\d+"', "<h2", new)
    return re.sub(r"<script>\{ // The contents list.*?</script>\n", "", new, flags=re.S) == old


four = h2("A", "B", "C", "D")
WIDE = '<figure class="diagram wide" style="--min:900px"><svg></svg></figure>\n'
cases = {"plain": page(four), "stylesheet inside": page(four, CSS), "wide figure": page(four, after=WIDE), "wide figure, stylesheet inside": page(four, CSS, after=WIDE),
         "side by side": page(four, after='<div class="side-by-side"></div>'), "own rule": page(four, "<style>.x { width: 100vw }</style>")}
for name, old in cases.items():
    new = finish(old, WHEN)
    check(body(new).count('<p class="updated">') == 1 and len(links(new)) == 4, f"{name}: a part is missing")
    check(finish(new) == new, f"{name}: a second run changes the page")
    check(same_without_parts(old, new), f"{name}: something else changed")
    wide = name not in ("plain", "stylesheet inside")
    check(('<nav class="toc in-text"' in body(new)) == wide and ("// The contents list stands" in new) == wide, f"{name}: wide block {'not seen' if wide else 'seen where there is none'}")

new = finish(page(four), WHEN)
check(new.index("</h1>") < new.index('class="updated"') < new.index("First.") < new.index("<nav") < new.index("<h2"), "wrong order of the parts")
check("<nav" not in finish(page(h2("A", "B", "C"))), "three h2 give a list")

new = finish(page(['<h2 id="mine">A</h2>', "<h2>B</h2>", '<h2 data-id="x" class="y">C</h2>', "<h2>D</h2>"], after='<p id="s2"></p>'), WHEN)
ids = [name for name, _ in links(new)]
check(ids[0] == "mine" and '<h2 id="mine">A</h2>' in new, "an id was not kept")
check(ids[1] != "s2" and "x" not in ids and len(set(ids)) == 4, f"new ids are not unique: {ids}")
check(all(len(re.findall(rf'(?<![\w-])id="{i}"', new)) == 1 for i in ids), "a link does not lead to exactly one heading")

check('<ol class="own">' in finish(page(h2("1. A", "2. B", "3. C", "4. D"))), "headings with numbers are counted twice")
check('<ol class="own">' not in finish(page(four)), "headings without numbers are not counted")

hidden = "<script>'<h2>no</h2>'</script><!-- <h2>no</h2> <h1>no</h1> --><svg><h2>no</h2></svg>"
check([text for _, text in links(finish(page(four, hidden, after=hidden)))] == list("ABCD"), "a heading in a script, a comment or an SVG is listed")

new = finish(page(four, first='<p class="meta">Me</p>\n<p>First.</p>'), WHEN)
check('<p class="meta">Me · Last updated: 2026-01-31 14:00 UTC</p>' in new and 'class="updated"' not in new, "the date is not at the end of the meta line")
check(new.index("First.") < new.index("<nav"), "with a meta line, the list is not after the first paragraph")
check('aria-label="목차"' in finish(page(four).replace('lang="en"', 'lang="ko"')), "no Korean word")

TERMS = '<dl class="terms"><dt>A</dt><dd>One.</dd>\n<dt>B</dt><dd>Two.</dd></dl>'
new = finish(page(four, after=TERMS), WHEN)
check(f"<details><summary>2 terms</summary>\n{TERMS}\n</details>" in new, "a glossary is not in a closed box with the number of its terms")
check(finish(new) == new, "a second run changes the glossary")
check("<summary>용어 2개</summary>" in finish(page(four, after=TERMS).replace('lang="en"', 'lang="ko"')), "no Korean word on the glossary")
check(finish(page(four, after=TERMS + "<p>x</p>" + TERMS), WHEN).count("<summary>2 terms</summary>") == 2, "two glossaries do not get two boxes")
for same in (f"<details><summary>Mine</summary>{TERMS}</details>", TERMS.replace("terms", "cf-terms"), TERMS.replace("terms", "terms-x"), f"<!-- {TERMS} -->"):
    check(same in finish(page(four, after=same), WHEN), f"should stay as it is: {same}")

for bad in ("<p>No title.</p>", "<!-- <h1>T</h1> -->"):
    try:
        finish(bad)
        problems.append("a page without h1 is no error")
    except ValueError:
        pass

print(*problems, f"contents: {len(problems)} problems", sep="\n")
sys.exit(1 if problems else 0)
