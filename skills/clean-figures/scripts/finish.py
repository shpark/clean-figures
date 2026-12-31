#!/usr/bin/env python3
"""Add "Last updated" and a contents list to a standalone HTML page, where it does not have them yet, fold its glossary, mark the words of its code, and add copy buttons.

    python3 finish.py PAGE.html ...      # changes the files
    page = finish(page)                  # in a script that builds a page, just before it writes the file

The date goes below the h1. The list goes after the first paragraph, if there are four or more h2.
A <dl class="terms"> gets a closed <details> around it, with the number of terms on it. In <code class="language-c">, highlight.py marks the words. Nothing else changes.
A page that a script builds gets a new date each time. In a page that you edit by hand, change the date yourself."""
import datetime
import re
import sys
from pathlib import Path

from highlight import blank, highlight

CONTENTS = {"en": "Contents", "ko": "목차"}      # by <html lang>; add a language here
TERMS = {"en": "{} terms", "ko": "용어 {}개"}
PARAGRAPH = r"\s*<p\b[^>]*>.*?</p>"
ID = r'(?<![\w-])id="?([^"\s>]+)'      # not data-id


def finish(page, updated=None):
    """updated: a datetime with a time zone, default now. An h2 keeps its id; one without gets s1, s2, ..."""
    seen = blank(page)
    if "</h1>" not in seen:
        raise ValueError("the page needs an <h1>: the date and the contents list stand below it")
    at = seen.index("</h1>") + 5
    if not re.search(r'class="updated"|Last updated:', seen):
        date = f"Last updated: {updated or datetime.datetime.now().astimezone():%Y-%m-%d %H:%M %Z}"
        about = re.compile(r'\s*<p class="meta">.*?(?=</p>)', re.S).match(seen, at)      # author, version, link to the source
        page = page[:about.end()] + f" · {date}" + page[about.end():] if about else page[:at] + f'\n<p class="updated">{date}</p>' + page[at:]
    page = glossary(page)
    if re.search(r'class="[^"]*\bcf-(?:code|tabs|change)-e\b', blank(page)) and "// Copy buttons" not in page:
        page = with_script(page, "copy.js")
    seen = blank(page)
    return highlight(page if re.search(r'<nav class="toc\b', seen) else contents(page))


def in_language(words, page):
    lang = re.search(r'<html\b[^>]*\blang="?(\w+)', page)
    return words.get(lang[1] if lang else "en", words["en"])


def glossary(page):
    """Who knows the terms reads on. A list that already stands in a <details> stays as it is."""
    seen = blank(page)
    for m in reversed(list(re.finditer(r'<dl\b[^>]*\bclass="(?:[^"]*\s)?terms(?:\s[^"]*)?".*?</dl>', seen, re.S))):
        before = seen[:m.start()]
        if len(re.findall(r"<details\b", before)) == before.count("</details>"):
            name = in_language(TERMS, page).format(len(re.findall(r"<dt\b", m[0])))
            page = f"{page[:m.start()]}<details><summary>{name}</summary>\n{page[m.start():m.end()]}\n</details>{page[m.end():]}"
    return page


def with_script(page, name):
    """Put a file of this folder at the end of the page."""
    seen = blank(page)
    end = next((seen.rindex(tag) for tag in ("</body>", "</html>") if tag in seen), len(page))
    return page[:end] + "<script>" + (Path(__file__).parent / name).read_text(encoding="utf-8") + "</script>\n" + page[end:]


def has_wide_block(page):
    """Does a block stand out of the text column? It would pass under a list beside the text."""
    if re.search(r'class="[^"]*(?<![\w-])(?:wide|side-by-side)(?![\w-])', blank(page)):
        return True
    # A page with the stylesheet in a <style> has the rule for these two classes, also when it does not use them.
    rest = re.sub(r"<svg\b.*?</svg>|\.diagram\.wide, \.side-by-side \{[^}]*\}", "", page, flags=re.S)
    return bool(re.search(r"100vw|margin-left: ?calc\(50%", rest))


def contents(page):
    seen = blank(page)
    heads = [(m, re.sub(r"<[^>]+>", "", m[2]).strip()) for m in re.finditer(r"<h2\b([^>]*)>(.*?)</h2>", seen, re.S)]
    if len(heads) < 4:
        return page
    used, items, edits = set(re.findall(ID, page)), [], []
    for n, (m, text) in enumerate(heads, 1):
        own = re.search(ID, m[1])
        name = own[1] if own else next(i for i in (f"s{n}", f"section-{n}", f"contents-section-{n}") if i not in used)
        if not own:
            edits.append((m.start() + 3, f' id="{name}"'))
        items.append(f'<li><a href="#{name}">{text}</a></li>')
    # Headings that bring their own numbers keep them; the list must not count a second time.
    kind = ' class="own"' if any(re.match(r"\d+\. ", text) for _, text in heads) else ""
    wide = " in-text" if has_wide_block(page) else ""
    word = in_language(CONTENTS, page)
    nav = f'\n<nav class="toc{wide}" aria-label="{word}"><b>{word}</b><ol{kind}>{"".join(items)}</ol></nav>'
    at = seen.index("</h1>") + 5
    for skip in (r'\s*<p class="(?:updated|meta)">.*?</p>', r'\s*<p class="(?:updated|meta)">.*?</p>', PARAGRAPH):
        found = re.compile(skip, re.S).match(seen, at)
        at = found.end() if found else at
    for where, new in sorted(edits + [(at, nav)], reverse=True):
        page = page[:where] + new + page[where:]
    if wide:      # beside the text after all, but away while the wide block passes
        page = with_script(page, "beside.js")
    return page


if __name__ == "__main__":
    if not sys.argv[1:]:
        sys.exit(__doc__)
    for name in sys.argv[1:]:
        path = Path(name)
        path.write_bytes(finish(path.read_bytes().decode("utf-8")).encode("utf-8"))      # bytes: the ends of the lines stay as they are
