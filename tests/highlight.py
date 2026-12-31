"""Check scripts/highlight.py: which words of code get which mark, and that nothing else changes. Usage: python3 tests/highlight.py (no browser needed)"""
import contextlib
import io
import re
import sys
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "skills" / "clean-figures"
sys.path[:0] = [str(KIT / "scripts"), str(ROOT / "examples")]
from finish import finish
from highlight import LANGUAGES, highlight
from listings import LISTINGS

problems = []


def check(ok, what):
    if not ok:
        problems.append(what)


def code(text, language):
    return f'<pre><code class="language-{language}">{escape(text, quote=False)}</code></pre>'


def marks(html):
    return [(kind[0], unescape(text)) for kind, text in re.findall(r'<span class="hl-(\w+)">([^<]*)</span>', html)]


def plain(html):
    return re.sub(r'<span class="hl-\w+">([^<]*)</span>', r"\1", html)


class Tags(HTMLParser):
    """Is every tag closed in the right order?"""
    def __init__(self, html):
        super().__init__()
        self.open, self.ok = [], True
        self.feed(html)
        self.ok = self.ok and not self.open

    def handle_starttag(self, tag, attrs):
        if tag not in ("wbr", "br", "input", "col"):
            self.open.append(tag)

    def handle_endtag(self, tag):
        self.ok = self.ok and bool(self.open) and self.open.pop() == tag


# language, code, and its marks: k(eyword) c(omment) s(tring) n(umber) t(ype) f(unction), with | between them
CASES = [
    ("c", '#include <a.h>\nif (x) y = f(0x1Fu, "a\\"b//", \'"\'); // if "c"', 'k#include|s<a.h>|kif|ff|n0x1Fu|s"a\\"b//"|s\'"\'|c// if "c"'),
    ("c", "/* int\n   x */ uint8_t a = NULL; u32 b = SR_WIP;", "c/* int\n   x */|tuint8_t|nNULL|tu32|nSR_WIP"),
    ("cpp", 'auto s = R"x(a)" // b)x"; n = 1\'000;', 'kauto|sR"x(a)" // b)x"|n1\'000'),
    ("rust", "fn f<'a>(x: &'a u8) { g!('a', x.0, 0..10); a.await }", "kfn|ff|tu8|fg!|s'a'|n0|n10|kawait"),
    ("rust", 'let s = r#"a "b" c"#; // x\nif a != b { Some(1) }', 'klet|sr#"a "b" c"#|c// x|kif|tSome|n1'),
    ("go", "x := `a\n// b` // c", "s`a\n// b`|c// c"),
    ("js", "a = b / 2 / c; r = /[/'\"]/g; o.default(1)", "n2|s/[/'\"]/g|fdefault|n1"),
    ("ts", "let n: number = `${a} // b`", "klet|knumber|s`${a} // b`"),
    ("python", '@a.b\ndef f(x: int):\n    """Don\'t\n    x"""\n    match = None  # it\'s', 't@a.b|kdef|ff|tint|s"""Don\'t\n    x"""|nNone|c# it\'s'),
    ("python", "match x:\n    case 1:\n        pass", "kmatch|kcase|n1|kpass"),
    ("sh", "if ! make; then exit 1; fi # done\necho don\\'t a#b | sort", "kif|fmake|kthen|kexit|kfi|c# done|fecho|fsort"),
    ("sh", "cat <<EOF\nif it's\nEOF\nA=$((i + 1))", "fcat|s<<EOF\nif it's\nEOF"),
    ("asm", "a:  ldr r1, [r0, #-4] ; 1\n    bne 1b @ x", "fa|kldr|n#-4|c; 1|kbne|c@ x"),
    ("verilog", "q <= 8'hFF + '0; // 1\nalways @(posedge clk) $stop;", "n8'hFF|n'0|c// 1|kalways|kposedge|f$stop"),
    ("dts", 'uart@4000c000 { reg = <0x10>; #size-cells = <0>; p = "a"; };', 'freg|n0x10|f#size-cells|n0|fp|s"a"'),
    ("ini", "[A b]\nType=notify\nSec=10\nPath=/a/10\n; x", "k[A b]|fType|fSec|n10|fPath|c; x"),
    ("toml", 'a = { b = true }  # c\nd = 2026-01-31', "fa|fb|ntrue|c# c|fd"),
    ("yaml", "- on: true\n  url: http://a/b  # c\n  t: 12:30", "fon|ntrue|furl|c# c|ft"),
    ("json", '{"a": "b", "c": -1.5, "d": null}', 'f"a"|s"b"|f"c"|n-1.5|f"d"|nnull'),
    ("html", '<!-- <a> --><a href="b">c &lt; d</a>', 'c<!-- <a> -->|f<a|thref|s"b"|n&lt;|f</a'),
    ("css", "a:hover { color: #fff; margin: -1px } /* b: c */", "fcolor|n#fff|fmargin|n-1px|c/* b: c */"),
    ("console", "$ make \\\n  -j8\ncosts $ 5\n# root\n$ ls", "c$|kmake \\\n  -j8|c$|kls"),
    ("log", "[  1.25] a [2]\n<3>[4.0] b\n[ERROR] c\n2026-01-31T10:00:00.5Z d\nJan  3 10:00:00 e\n10:00:00.123 f\n10 g", "c[  1.25]|c<3>[4.0]|c2026-01-31T10:00:00.5Z|cJan  3 10:00:00|c10:00:00.123"),
]
for language, text, expected in CASES:
    found = "|".join(kind + word for kind, word in marks(highlight(code(text, language))))
    check(found == expected, f"{language}: {text!r}\n    expected {expected!r}\n    found    {found!r}")
untested = {id(rules) for rules in LANGUAGES.values()} - {id(LANGUAGES[case[0]]) for case in CASES}
check(not untested, f"no case for {[name for name, rules in LANGUAGES.items() if id(rules) in untested]}")

# All that the pages show: without the marks it is what it was, the tags fit, and a second run changes nothing
pages = {title: html for title, html in LISTINGS} | {p.name: p.read_text(encoding="utf-8") for p in sorted((KIT / "components").glob("*.html"))} | {str(c[:2]): code(c[1], c[0]) for c in CASES}
for name, html in pages.items():
    new = highlight(html)
    check(plain(new) == html, f"{name}: more than the marks has changed")
    check(Tags(new).ok, f"{name}: the tags do not fit into each other")
    check(highlight(new) == new, f"{name}: a second run changes it again")
    check("language-" not in html or marks(new), f"{name}: no marks")
    check("<pre" not in html or "language-" in html, f"{name}: a listing without its language")

check(highlight('<code class="language-c">/* a <mark>b */ int</mark></code>') ==
      '<code class="language-c"><span class="hl-comment">/* a </span><mark><span class="hl-comment">b */</span> <span class="hl-keyword">int</span></mark></code>', "a mark crosses a tag")
check(highlight('<code class="language-log">[1.0] <span class="bad">error -5</span></code>') ==
      '<code class="language-log"><span class="hl-comment">[1.0]</span> <span class="bad">error -5</span></code>', "the mark of an error in a log is lost")
for same in ("<pre><code>int a;</code></pre>", f'<!-- {code("int a;", "c")} -->', code("int a;", "text"), f'<script>"{code("int a;", "c")}"</script>'):
    check(highlight(same) == same, f"should stay as it is: {same}")
with contextlib.redirect_stderr(io.StringIO()) as said:
    check(highlight(code("int a;", "cobol")) == code("int a;", "cobol") and "cobol" in said.getvalue(), "an unknown language is changed, or there is no message")
check("hl-keyword" in finish(f"<!doctype html><title>T</title><h1>T</h1><p>A.</p>{code('int a;', 'c')}"), "finish.py does not mark the words")

print(*problems, f"highlight: {len(CASES)} cases, {len(pages)} listings, {len(problems)} problems", sep="\n")
sys.exit(1 if problems else 0)
