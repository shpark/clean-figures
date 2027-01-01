#!/usr/bin/env python3
"""Build an mdBook in the look of the figures, in the colours of Catppuccin: Latte by day, Mocha by night, Frappé and Macchiato in the menu. Needs mdBook 0.5 in the PATH, or its place in MDBOOK, and Python 3.11.

    python3 book.py BOOK                 # writes BOOK/site, only if nothing is wrong
    python3 book.py BOOK --out DIR       # writes into another folder
    python3 book.py BOOK --theme ink     # black and grey, light and dark
    python3 book.py BOOK --theme MY.css  # your own colours, see examples/themes of the repository. Once for each file
    python3 book.py BOOK --draft         # writes also with problems, to look at the pages

BOOK has a normal book.toml and src/, and figs/*.py with the figures (@figure and @waveform of cleanfig.py, without main()).
The sources never change: all work happens in a copy. What this adds to mdbook build:
- draws the figures: write {{#include figures/NAME.html}} in a chapter
- > [!NOTE], [!TIP], [!IMPORTANT], [!WARNING] and [!CAUTION] become callouts
- a code block becomes a box: ```c title="ring.c" note="release 2.4" mark=3 bad="error -5" first=120 tab="C"
  Blocks with tab="..." that follow each other become one box with tabs. ```diff shows a change; lang="c" names its language
- <dl class="terms"> becomes a closed box, and every chapter gets the date of its last change
- the search also finds Korean, Japanese and Chinese words
- looks for missing and unused figures, wrong quizzes, dead links, and chapters that are not in SUMMARY.md"""
import argparse
import datetime
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import tomllib
import traceback
from html import escape, unescape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
sys.path.insert(0, str(HERE))
import cleanfig
from finish import glossary, in_language
from highlight import LANGUAGES, PLAIN, mark

CSS = ["clean-figures.css", "components.css", "quiz.css", "book.css"]
JS = ["quiz.js", "copy.js"]
FLAVOURS = {"light": ("latte", "Latte"), "coal": ("frappe", "Frappé"), "navy": ("macchiato", "Macchiato"), "ayu": ("mocha", "Mocha")}      # theme of mdBook: flavour of Catppuccin
INK = {"light": "Light", "navy": "Dark"}      # without colours, all themes of mdBook look alike, light or dark: two are enough
OWN = {"light": "Light", "ayu": "Dark"}      # a theme from a file has rules for html.light and html.ayu
MARK = ".clean-figures-book"      # in a folder that this script wrote: only such a folder is replaced
CALLOUTS = {"NOTE": "", "TIP": "", "IMPORTANT": " is-key", "WARNING": " is-warning", "CAUTION": " is-danger"}
WORDS = {"en": {"NOTE": "Note", "TIP": "Tip", "IMPORTANT": "Key point", "WARNING": "Warning", "CAUTION": "Danger"},
         "ko": {"NOTE": "참고", "TIP": "도움말", "IMPORTANT": "핵심", "WARNING": "주의", "CAUTION": "위험"}}
UPDATED = {"en": "Last updated: {}", "ko": "마지막 수정: {}"}
FENCE = re.compile(r"^(?P<fence>`{3,}|~{3,})(?P<info>[^\n`]*)\n(?P<code>.*?)^(?P=fence)[`~]*[ \t]*(?:\n|\Z)", re.M | re.S)
INCLUDE = re.compile(r"\{\{#include (?:\.\./)*figures/([\w-]+)\.html\}\}")
OPTIONS = {"title", "note", "mark", "bad", "first", "tab", "lang"}
HANGUL = re.compile("[\u1100-\u11ff\u3130-\u318f\uac00-\ud7a3]")


def load_figures(folder):
    """Import figs/*.py; each registers its figures with @figure or @waveform. Returns ({name: html}, problems)."""
    out, bad = {}, []
    sys.path.insert(0, str(folder))
    for f in sorted(folder.glob("*.py")):
        cleanfig.FIGURES.clear()
        try:
            spec = importlib.util.spec_from_file_location(f"figs_{f.stem}", f)
            spec.loader.exec_module(importlib.util.module_from_spec(spec))
        except Exception:
            bad.append(f"figs/{f.name}: {traceback.format_exc(limit=-1).strip()}")
            continue
        for entry in list(cleanfig.FIGURES):
            if entry[0] in out:
                bad.append(f"figs/{f.name}: the name {entry[0]} is used twice")
            try:
                out[entry[0]] = cleanfig.render(entry)[0]
            except Exception:
                bad.append(f"figs/{f.name}: {entry[0]}: {traceback.format_exc(limit=-1).strip()}")
    return out, bad


# ---------- Markdown ----------

def code_box(info, code):
    """(name of the tab, title, HTML) of a code block, or None for a block that mdBook should write itself."""
    try:
        language, *rest = shlex.split(info) or [""]
        options = dict(part.split("=", 1) for part in rest)
    except ValueError:
        raise ValueError(f"cannot read the line ```{info.strip()}") from None
    if "=" in language:
        raise ValueError(f"```{info.strip()}: the language comes first")
    language = language.lower() or "text"
    if wrong := set(options) - OPTIONS:
        raise ValueError(f"```{info.strip()}: unknown option {', '.join(sorted(wrong))}")
    if language not in LANGUAGES and language not in PLAIN and language != "diff":
        if options:
            raise ValueError(f"```{info.strip()}: no rules for this language, use text")
        return None
    lines = code.removesuffix("\n").expandtabs(8 if language in ("c", "h", "log") else 4).split("\n")
    marked = {int(n) for n in options.get("mark", "").split(",") if n}
    if not marked <= set(range(1, len(lines) + 1)):
        raise ValueError(f"```{info.strip()}: the block has {len(lines)} lines")
    bad = [escape(b, quote=False) for b in options.get("bad", "").split("|") if b]
    out, inside = [], options.get("lang", "text") if language == "diff" else language
    for n, line in enumerate(lines, 1):
        tag = "mark" if n in marked else "span"
        if language == "diff":
            tag = {"+": "ins", "-": "del"}.get(line[:1], "span")
            line = line[1:] if line[:1] in ("+", "-", " ") else line
        html = escape(line, quote=False)
        for b in bad:
            html = html.replace(b, f'<span class="bad">{b}</span>')
        out.append(f"<{tag}>{html}\n</{tag}>")
    text = "".join(out)
    if absent := [b for b in bad if f'<span class="bad">{b}</span>' not in text]:
        raise ValueError(f"```{info.strip()}: {', '.join(absent)} is not in the block")
    if inside in LANGUAGES:
        text = mark(text, inside)
    # The script of mdBook would take the marks away. It leaves only code without class="language-..." alone
    kind = f" is-{inside}" if inside in ("log", "console") else ""
    pre = f'<pre tabindex="0"><code class="nohighlight{kind}">{text}</code></pre>'
    title, note = (escape(options.get(k, "")) for k in ("title", "note"))
    if "tab" in options:
        return options["tab"], title, pre
    head = f"<figcaption><b>{title}</b> <span>{note}</span></figcaption>\n" if title or note else ""
    kind = "cf-change cf-change-e" if language == "diff" else "cf-code cf-code-e"
    count = ""
    if "first" in options:
        kind += " is-numbered"
        count = f' style="counter-reset: line {int(options["first"]) - 1}"'
    return None, title, f'<figure class="{kind}"{count}>\n{head}{pre}\n</figure>'


def callouts(text, words):
    def one(m):
        body = re.sub(r"^> ?", "", m["body"], flags=re.M).strip("\n")
        return f'<aside role="note" class="cf-callout-e{CALLOUTS[m["kind"]]}"><b>{words[m["kind"]]}</b>\n\n{body}\n\n</aside>\n'
    return re.sub(rf"^> \[!(?P<kind>{'|'.join(CALLOUTS)})\][ \t]*\n(?P<body>(?:>[^\n]*(?:\n|\Z))+)", one, text, flags=re.M)


def convert(text, name, words):
    """The Markdown of a chapter with its callouts and code blocks as HTML. Returns (text, problems)."""
    bad, out, group, at = [], [], [], 0

    def close():
        if group:
            key = f"tabs-{re.sub(r'[^A-Za-z0-9]+', '-', name)}-{len(out)}"
            title = next((t for _, t, _ in group if t), "")
            parts = "\n".join(f'<div><label><input type="radio" name="{key}" autocomplete="off"{"" if i else " checked"}>{escape(tab)}</label>\n<div>{pre}</div></div>' for i, (tab, _, pre) in enumerate(group))
            out.append(f'\n<div class="cf-tabs cf-tabs-e" role="radiogroup" aria-label="{title or escape(group[0][0])}">\n{f"<b>{title}</b>" if title else ""}{parts}\n</div>\n\n')
            group.clear()

    # A callout may hold code, so the callouts come first, but not those that a code block shows
    pieces, last = [], 0
    for m in FENCE.finditer(text):
        pieces += [callouts(text[last:m.start()], words), m[0]]
        last = m.end()
    text = "".join(pieces) + callouts(text[last:], words)
    for m in FENCE.finditer(text):
        between = text[at:m.start()]
        if between.strip():
            close()
        if between.strip() or not group:
            out.append(between)
        at = m.end()
        try:
            box = code_box(m["info"], m["code"])
        except ValueError as e:
            bad.append(f"{name}: {e}")
            box = None
        if box and box[0] is not None:
            group.append(box)
            continue
        close()
        out.append(f"\n{box[2]}\n\n" if box else m[0])
    close()
    return "".join(out) + text[at:], bad


def check_sources(src, figures):
    bad, used = [], set()
    summary = src / "SUMMARY.md"
    if not summary.is_file():
        return ["src/SUMMARY.md is missing"]
    listed = {unescape(name).removeprefix("./") for name in re.findall(r"\]\(([^)#]+\.md)\)", summary.read_text(encoding="utf-8"))}
    bad += [f"SUMMARY.md: {name} does not exist" for name in sorted(listed) if not (src / name).is_file()]
    for f in sorted(src.rglob("*.md")):
        name = f.relative_to(src).as_posix()
        if name == "SUMMARY.md":
            continue
        if name not in listed:
            bad.append(f"{name}: not in SUMMARY.md")
        text = FENCE.sub("", f.read_text(encoding="utf-8"))
        if len(re.findall(r"^# ", text, re.M)) != 1:
            bad.append(f"{name}: needs exactly one '# ' title")
        for figure in INCLUDE.findall(text):
            used.add(figure)
            if figure not in figures:
                bad.append(f"{name}: no figure {figure}")
        for m in re.finditer(r"(?<!\n)\n\{\{#include[^\n]*|\{\{#include[^\n]*\n(?!\n|\Z)", text):
            bad.append(f"{name}: needs an empty line before and after {m[0].strip()}")
        quizzes = re.findall(r'<div class="quiz([^"]*)"([^>]*)>\n(.*?)\n</div>', text, re.S)
        if len(quizzes) != text.count('<div class="quiz'):
            bad.append(f"{name}: a quiz does not end with </div> on a line of its own")
        for kind, attributes, body in quizzes:
            title = next((line for line in body.splitlines() if line.strip()), "")[:40]
            ask, _, answer = body.partition("<details>")
            answer = answer.partition("<!-- -->")[0]      # a longer solution may follow
            choices, reasons = (re.findall(r"^- \[([ x])\] ", part, re.M) for part in (ask, answer))
            at = re.search(r'data-at="([^"]*)"', attributes)
            for wrong, what in ((not choices or len(choices) != len(reasons), f"{len(choices)} choices, but {len(reasons)} explanations"),
                                ("x" in choices, "[x] belongs to the explanations, not to the choices"),
                                (reasons.count("x") != 1 and "all" not in kind.split() or "x" not in reasons, f"{reasons.count('x')} right answers"),
                                (at and len(at[1].split()) != len(choices), "data-at needs one place for each choice")):
                if wrong:
                    bad.append(f"{name}: quiz '{title}': {what}")
    return bad + [f"the figure {name} is in no chapter" for name in sorted(set(figures) - used)]


# ---------- the built pages ----------

def check_links(site):
    pages = {p.relative_to(site).as_posix(): p.read_text(encoding="utf-8") for p in site.rglob("*.html")}
    ids = {name: {unescape(i) for i in re.findall(r'\bid="([^"]+)"', text)} for name, text in pages.items()}
    bad = set()
    for name, text in pages.items():
        main = re.search(r"<main>(.*?)</main>", text, re.S)
        if name in ("print.html", "404.html", "toc.html") or not main:
            continue
        for link in map(unescape, re.findall(r'(?:href|src)="([^"]+)"', main[1])):
            target, _, place = link.partition("#")
            if re.match(r"[a-z][a-z+.-]*:|//", target):
                continue
            page = os.path.normpath((Path(name).parent / target).as_posix()).replace(os.sep, "/") if target else name
            if not (site / page).exists():
                bad.add(f"{name}: the link to {link} leads nowhere")
            elif place and page in ids and place not in ids[page]:
                bad.add(f"{name}: no place #{place} in {page}")
    return sorted(bad)


def changed(path):
    """Date of the last change of a chapter: its last commit, or that of the file when it is not committed like this."""
    git = lambda *a: subprocess.run(["git", *a, "--", path.name], cwd=path.parent, capture_output=True, text=True)
    when = git("log", "-1", "--format=%cI").stdout.strip()
    if when and not git("status", "--porcelain").stdout.strip():
        return datetime.datetime.fromisoformat(when)
    return datetime.datetime.fromtimestamp(path.stat().st_mtime).astimezone()


def catppuccin():
    """The colours of catppuccin.css for the themes of mdBook, and the rules for its own parts."""
    colours = (ASSETS / "catppuccin.css").read_text(encoding="utf-8").partition("/* ---- scripts/book.py")[0]
    for theme, (flavour, _) in FLAVOURS.items():
        colours = colours.replace(f'[data-theme="catppuccin-{flavour}"]', f"html.{theme}")
    colours = colours.replace('[data-theme^="catppuccin-"]', f"html:is({', '.join('.' + theme for theme in FLAVOURS)})")
    return colours + (ASSETS / "book-catppuccin.css").read_text(encoding="utf-8")


def own_theme(files):
    """The text of the CSS files of a theme, behind the rules that give the parts of mdBook its colours."""
    if missing := [str(f) for f in files if not Path(f).is_file()]:
        sys.exit(f"--theme: no file {', '.join(missing)}. It takes catppuccin, ink or CSS files")
    text = "\n".join(Path(f).read_text(encoding="utf-8") for f in files)
    if absent := [name for name in ("html.light", "html.ayu") if name not in text]:
        sys.exit(f"--theme: {' and '.join(absent)} missing. A theme needs colours for html.light (day) and html.ayu (night)")
    return (ASSETS / "book-catppuccin.css").read_text(encoding="utf-8") + text


def long_cells(page):
    """Mark the first cells of the rows that are too long for one line. A Korean letter counts as two."""
    size = lambda html: sum(2 if ord(c) > 0x1100 else 1 for c in unescape(re.sub(r"<[^>]+>", "", html)).strip())
    return re.sub(r"(<tr>\s*<td)((?: style=\"[^\"]*\")?>)(.*?)(?=</td>)", lambda m: m[1] + (' class="long"' if size(m[3]) > 40 else "") + m[2] + m[3], page, flags=re.S)


def finish_pages(site, src, names):
    dates = {}
    for f in src.rglob("*.md"):
        name = f.relative_to(src).with_suffix(".html")
        dates[(name.with_name("index.html") if name.name.lower() == "readme.html" else name).as_posix()] = f
    for page in site.rglob("*.html"):
        text = long_cells(glossary(page.read_text(encoding="utf-8")))
        name = page.relative_to(site).as_posix()
        if name in dates:
            date = in_language(UPDATED, text).format(f"{changed(dates[name]):%Y-%m-%d}")
            text = re.sub(r"(<main>.*?</h1>)", lambda m: f'{m[1]}\n<p class="updated">{date}</p>', text, count=1, flags=re.S)
        text = re.sub(r'\s*<li role="none"><button[^>]*id="mdbook-theme-(\w+)">[^<]*</button></li>', lambda m: m[0] if m[1] == "default_theme" else re.sub(">[^<>]+</button>", f">{names[m[1]]}</button>", m[0]) if m[1] in names else "", text)
        page.write_text(text, encoding="utf-8")
    for f in site.glob("elasticlunr*.js"):
        f.write_text(f.read_text(encoding="utf-8") + "\n" + (HERE / "search-cjk.js").read_text(encoding="utf-8"), encoding="utf-8")


def settings(config, css, js, dark):
    """The settings for mdBook as variables of the environment: they win over book.toml, which stays as it is."""
    html = config.get("output", {}).get("html", {})
    own = {"additional-css": css + html.get("additional-css", []), "additional-js": js + html.get("additional-js", []),
           "default-theme": "light", "preferred-dark-theme": dark, "playground": {**html.get("playground", {}), "copyable": False}}
    return {f"MDBOOK_OUTPUT__HTML__{k.upper().replace('-', '_')}": json.dumps(v) for k, v in own.items()} | {"MDBOOK_BUILD__CREATE_MISSING": "false"}


def build(book, out, draft=False, theme="catppuccin"):
    """theme: "catppuccin", "ink" or a list of CSS files. Returns (number of figures, problems, written)."""
    book, out = Path(book).resolve(), Path(out).resolve()
    if theme == "catppuccin":
        names, colours = {k: name for k, (_, name) in FLAVOURS.items()}, catppuccin()
    elif theme == "ink":
        names, colours = INK, ""
    else:
        names, colours = OWN, own_theme(theme)
    config = tomllib.loads((book / "book.toml").read_text(encoding="utf-8"))
    src = book / config.get("book", {}).get("src", "src")
    if out == book or out in book.parents or out == src or src in out.parents:
        sys.exit(f"{out}: choose a folder that is not a part of the sources")
    if out.exists() and any(out.iterdir()) and not (out / MARK).is_file():
        sys.exit(f"{out} has other files in it, and book.py did not write them: choose another folder")
    program = os.environ.get("MDBOOK") or shutil.which("mdbook")
    if not program:
        sys.exit("mdbook is not in the PATH. Get it from https://github.com/rust-lang/mdBook/releases, or set MDBOOK to its place")
    figures, bad = load_figures(book / "figs")
    bad += check_sources(src, figures)
    words = WORDS.get(config.get("book", {}).get("language", "en").split("-")[0], WORDS["en"])
    with tempfile.TemporaryDirectory(prefix="clean-book-") as tmp:
        work, site = Path(tmp) / "book", Path(tmp) / "site"
        shutil.copytree(book, work, ignore=lambda folder, names: [n for n in names if n in (".git", "__pycache__") or (Path(folder) / n).resolve() == out or (Path(folder) / n / MARK).is_file()])
        copy, korean = work / src.relative_to(book), False
        for f in copy.rglob("*.md"):
            text = f.read_text(encoding="utf-8")
            korean = korean or bool(HANGUL.search(text))
            if f.name != "SUMMARY.md":
                text, wrong = convert(text, f.relative_to(copy).as_posix(), words)
                bad += wrong
                f.write_text(text, encoding="utf-8")
        for folder in {copy, *(f.parent for f in copy.rglob("*.md"))}:
            (folder / "figures").mkdir(exist_ok=True)
            for name, html in figures.items():
                (folder / "figures" / f"{name}.html").write_text(html, encoding="utf-8")
        css = (["catppuccin-fonts-ko.css"] if korean else []) + CSS      # only the letters: Pretendard, and Sarasa Term K for code
        for f in [ASSETS / name for name in css] + [HERE / name for name in JS]:
            shutil.copy(f, work)
        # the fonts of headings and code, out of the file with all fonts of the themes
        (work / "book-fonts.css").write_text("\n".join(re.findall(r"^@font-face \{ font-family: '(?:Funnel Display|Geist Mono)'.*$", (ASSETS / "catppuccin-fonts.css").read_text(encoding="utf-8"), re.M)) + "\n", encoding="utf-8")
        css.append("book-fonts.css")
        if colours:
            (work / "theme-colours.css").write_text(colours, encoding="utf-8")
            css.append("theme-colours.css")
        run = subprocess.run([program, "build", "-d", str(site)], cwd=work, capture_output=True, text=True, env={**os.environ, **settings(config, css, JS, list(names)[-1])})
        if run.returncode:
            return len(figures), bad + [run.stderr.strip()], False
        for line in run.stderr.splitlines():
            if "search index is very large" in line:      # only a hint about the size of a download, the book is complete
                print("note:", line.strip())
            elif re.search(r"\b(?:ERROR|WARN)\b", line):
                bad.append(line.strip())
        for folder in list(site.rglob("figures")):
            for name in figures:
                (folder / f"{name}.html").unlink(missing_ok=True)
            if not any(folder.iterdir()):
                folder.rmdir()
        bad += check_links(site)
        if bad and not draft:
            return len(figures), bad, False
        finish_pages(site, src, names)
        (site / MARK).write_text("Written by book.py of clean-figures, which replaces this folder at the next build.\n")
        if out.exists():
            shutil.rmtree(out)
        shutil.copytree(site, out)
    return len(figures), bad, True


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("book", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--theme", action="append", metavar="catppuccin|ink|FILE.css", help="default: catppuccin")
    parser.add_argument("--draft", action="store_true")
    args = parser.parse_args()
    out = args.out or args.book / "site"
    theme = args.theme or ["catppuccin"]
    if named := {"catppuccin", "ink"} & set(theme):
        if len(theme) > 1:
            parser.error(f"--theme {named.pop()} goes with no other theme")
        theme = theme[0]
    count, problems, written = build(args.book, out, args.draft, theme)
    for problem in problems:
        print("problem:", problem)
    print(f"{count} figures, {len(problems)} problems,", f"written: {out.resolve()}/index.html" if written else "nothing written (--draft writes anyway)")
    sys.exit(1 if problems else 0)
