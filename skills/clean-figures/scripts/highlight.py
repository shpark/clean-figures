#!/usr/bin/env python3
"""Mark the words of code in an HTML page, so that the stylesheet can set keywords in bold, comments in italics, and give both a colour in a theme.

    <pre tabindex="0"><code class="language-c">int n = 0;   // text</code></pre>

    python3 highlight.py PAGE.html ...      # changes the files. finish.py does this too, for standalone pages
    page = highlight(page)                  # in a script that builds a page

Only code with class="language-..." changes; LANGUAGES below has the names. Other tags in the code stay, such as <mark> or <ins>.
The marks are <span class="hl-KIND">, with six kinds: keyword, comment, string, number (also constants), type, function (also names of settings).
After a change of the code, run it again: it takes its old marks away first. It knows words, not grammar, so a rare word may get the wrong kind."""
import functools
import re
import sys
from html import unescape
from pathlib import Path

# A language is a list of (kind, expression). At each place in the code the first one that fits wins. The kind None leaves the text plain.
# "^" and "$" are the ends of a line, and "." is any character, also a new line. Spaces at the start of what fits stay outside the mark.
START = r"(?<![\w$])(?<!(?<!\.)\.)"      # of a word or a number: not in x.default or x.0, but in 0..10


def words(text, start=START, end=r"(?!\w)"):
    return f"{start}(?:{'|'.join(text.split())}){end}"


def value(start):
    """A number or a switch that is a whole value in a file of settings."""
    return "number", start + r"[ \t]*(?:(?i:true|false|yes|no|on|off|null|none)|[+-]?(?:0x[\da-fA-F_]+|\d[\d_]*(?:\.\d+)?)[A-Za-z%]*)(?=[ \t]*(?:$|[,;\]}]|\s#))"


DOUBLE, SINGLE = r'"(?:\\.|[^"\\\n])*"', r"'(?:\\.|[^'\\\n])*'"
STRING, STRINGS, LONG = ("string", DOUBLE), ("string", rf"(?<!\w)(?:{DOUBLE}|{SINGLE})"), r'""".*?(?:"""|\Z)|' + r"'''.*?(?:'''|\Z)"
SLASHES, HASH = ("comment", r"//[^\n]*|/\*.*?(?:\*/|\Z)"), ("comment", r"(?<!\S)#[^\n]*")
NUMBER = ("number", START + r"(?:0[xX][\da-fA-F_']+|\d(?:[\d_]|'\d)*(?:\.\d[\d_]*)?(?:[eE][+-]?\d+)?)\w*")
CONSTANT = ("number", r"\b[A-Z][A-Z\d_]+\b")
TYPE = ("type", r"\b[A-Z]\w*[a-z]\w*")
FUNCTION = ("function", r"\b[A-Za-z_]\w*(?=\s*\()")
INCLUDE = [("keyword", r"^[ \t]*#[ \t]*(?:include|define|undef|if|ifdef|ifndef|elif|else|endif|error|warning|pragma|line)\b"), ("string", r"(?<=include)[ \t]*<[^>\n]+>")]

C_WORDS = """asm auto bool break case char const continue default do double else enum extern float for goto if inline int long register restrict return short signed sizeof
static static_assert struct switch typedef typeof union unsigned void volatile while _Alignas _Alignof _Atomic _Bool _Generic _Noreturn _Static_assert __asm__ __attribute__"""
CPP_WORDS = C_WORDS + """ alignas alignof catch class co_await co_return co_yield concept consteval constexpr constinit const_cast decltype delete dynamic_cast explicit export
final friend mutable namespace new noexcept operator override private protected public reinterpret_cast requires static_cast template this throw try typeid typename using virtual"""
JS_WORDS = """as async await break case catch class const continue debugger default delete do else export extends finally for from function if import in instanceof let new of
return static super switch this throw try typeof var void while yield"""
TS_WORDS = JS_WORDS + " abstract any boolean declare enum implements interface keyof namespace never number private protected public readonly string type unknown"


def c(keywords):
    return [SLASHES, *INCLUDE, ("string", r'\bR"(?P<mark>[^\s()\\]*)\(.*?\)(?P=mark)"'), ("string", rf"(?:\b(?:u8|[uUL]))?(?:{DOUBLE}|{SINGLE})"), NUMBER,
            ("number", words("true false NULL nullptr")), ("keyword", words(keywords)), CONSTANT, FUNCTION, ("type", r"\b(?:\w+_t|(?:__)?[us](?:8|16|32|64))\b"), TYPE]


def js(keywords):
    regex = r"(?<=[=(,:\[!&|?{};\n])[ \t]*/(?![*/\s])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\[\n])+/[a-z]*"
    return [SLASHES, ("string", rf"{DOUBLE}|{SINGLE}|`(?:\\.|[^`\\])*`|{regex}"), NUMBER, ("number", words("true false null undefined NaN Infinity")),
            ("keyword", words(keywords)), CONSTANT, TYPE, FUNCTION]


C, CPP, JS, TS = c(C_WORDS), c(CPP_WORDS), js(JS_WORDS), js(TS_WORDS)
RUST = [SLASHES, ("string", r'\b[bc]?r(?P<mark>#*)".*?"(?P=mark)|(?:\b[bc])?"(?:\\.|[^"\\])*"' + r"|(?:\bb)?'(?:\\[^\n]+?|[^\\'\n])'"), ("type", r"#!?\[[^\]\n]*\]"), NUMBER,
        ("number", words("true false")), ("keyword", words("""as async break const continue crate dyn else enum extern fn for if impl in let loop macro_rules match mod move mut pub ref
        return self Self static struct super trait type unsafe use where while""") + r"|(?<=\.)await\b"),
        ("type", words("i8 i16 i32 i64 i128 isize u8 u16 u32 u64 u128 usize f32 f64 bool char str")), CONSTANT, TYPE, ("type", r"\b[A-Z]\b"),
        ("function", r"(?<=\bfn )\w+|\b[a-z_]\w*(?:!(?!=)|(?=(?:::<[^()\n]*>)?\())")]
GO = [SLASHES, ("string", rf"{DOUBLE}|{SINGLE}|`[^`]*`"), NUMBER, ("number", words("true false nil iota")), ("keyword", words("""break case chan const continue default defer else
      fallthrough for func go goto if import interface map package range return select struct switch type var""")), FUNCTION,
      ("type", words("any bool byte error float32 float64 int int8 int16 int32 int64 rune string uint uint8 uint16 uint32 uint64 uintptr")), TYPE]
PYTHON = [("comment", r"#[^\n]*"), ("string", rf"(?:\b[rRbBfFuU]{{1,2}})?(?:{LONG}|{DOUBLE}|{SINGLE})"), ("type", r"^[ \t]*@[\w.]+"), NUMBER, ("number", words("True False None")),
          ("keyword", words("""and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise
          return try while with yield""") + r"|^[ \t]*(?:match|case)(?=[ \t]+[^\s=][^\n]*:[ \t]*$)"),
          ("type", words("bool bytes dict float int list object set str tuple")), CONSTANT, TYPE, FUNCTION]
SHELL = [HASH, (None, r"\\."), ("string", r'"(?:\\.|[^"\\])*"' + r"|\$?'[^']*'|<<-?[ \t]*['\"]?(?P<mark>\w+).*?(?:^[ \t]*(?P=mark)$|\Z)"), (None, r"\(\([^\n]*?\)\)|^[ \t]*\w+(?=\+?=)"),
         ("type", r"\$(?:\w+|[@*#?$!-]|\{[^}\n]*\})"), ("keyword", words("""if then elif else fi for while until do done case esac in function return exit break continue
         local export readonly declare set unset shift trap source eval exec""", r"(?<![^\s;|&(`])[ \t]*", r"(?![^\s;|&)`])")),
         ("function", r"(?:(?<!\\\n)^|(?<=[;|&(`])|(?<=\bif )|(?<=! )|(?<=\bdo )|(?<=\bthen )|(?<=\belse )|(?<=\bsudo ))[ \t]*[A-Za-z_./~][\w./~-]*(?![\w./~=)-])")]
ASM = [("comment", r"//[^\n]*|/\*.*?(?:\*/|\Z)|;[^\n]*|(?<!\S)[@#](?=\s)[^\n]*"), STRINGS, ("function", r"^[ \t]*[\w.$]+(?=:)"), ("keyword", r"(?:^|(?<=:))[ \t]*[A-Za-z.][\w.]*"),
       ("number", r"(?<![\w.])[#$]?-?(?:0[xX][\da-fA-F]+|0[bB][01]+|\d+)\b")]
VERILOG = [SLASHES, STRING, ("number", r"(?<![\w'])(?:\d[\d_]*)?'(?:[sS]?[bodhBODH][ \t]*[\da-fA-FxXzZ?_]+|[01xz]\b)"), NUMBER, ("function", r"\$\w+"),
           ("type", r"(?<=\bmodule )\w+|\b\w+_t\b|" + words("bit byte int integer logic real reg shortint longint signed time unsigned wire")),
           ("keyword", r"`\w+|" + words("""always always_comb always_ff always_latch and assert assign assume automatic begin case casex casez class clocking constraint cover default disable
           do else end endcase endclass endclocking endfunction endgenerate endinterface endmodule endpackage endproperty endsequence endtask enum extends final for force forever
           fork function generate genvar if iff import initial inout input inside interface join join_any join_none localparam modport module negedge new or output package packed
           parameter posedge property rand randc release repeat return sequence static struct task typedef union unique virtual void wait while""")), CONSTANT]
DTS = [SLASHES, *INCLUDE, STRING, ("keyword", r"/[a-z][\w-]*/"), ("type", r"&\w+|\b[A-Za-z_]\w*(?=:)"), ("function", r"[\w,.#?+-]+(?=[ \t]*=)"), (None, r"[A-Za-z][\w,.+-]*@[\da-fA-F,]+"),
       NUMBER, CONSTANT]
INI = [HASH, ("comment", r"^[ \t]*;[^\n]*"), ("keyword", r"^[ \t]*\[[^\n]*\](?=[ \t]*(?:$|[#;]))"), ("string", LONG), STRINGS,
       ("function", r"^[ \t]*[\w.\"'-]+(?=[ \t]*\+?=)|(?<=[{,])[ \t]*[\w.-]+(?=[ \t]*=)"), value(r"(?<=[=,\[])")]
YAML = [HASH, ("function", rf"(?:^|(?<=[{{,])|(?<=- ))[ \t]*(?:{DOUBLE}|{SINGLE}|[\w./$][\w./$ -]*)(?=[ \t]*:(?:\s|$))"), STRINGS, ("type", r"(?<!\S)[&*!][\w!./-]+"),
        value(r"(?:(?<=[:-] )|(?<=[,\[]))")]
JSON = [SLASHES, ("function", DOUBLE + r"(?=\s*:)"), STRING, ("number", r"-?\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b|\b(?:true|false|null)\b")]
HTML = [("comment", r"<!--.*?(?:-->|\Z)"), ("function", r"<[/?!]?[A-Za-z][\w:-]*"), ("string", r"(?<==)(?:\"[^\"]*\"|'[^']*')"), ("type", r"(?<=\s)[A-Za-z_:@][\w:.@-]*(?==[\"'])"),
        ("number", r"&#?\w+;")]
CSS = [("comment", r"/\*.*?(?:\*/|\Z)"), STRINGS, ("keyword", r"@[\w-]+|!important\b"), ("type", r"--[\w-]+"), ("function", r"[\w-]+(?=\s*:[^{};]*(?:[;}]|\Z))|[\w-]+(?=\()"),
       ("number", r"#[\da-fA-F]{3,8}\b(?![^;{}]*\{)|(?<![\w#.-])[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:%|[a-z]+\b)?")]
# Not languages, but text from a machine. In a console the commands after "$ " stand out from their output. In a log the time at the start of a line steps back.
CONSOLE = [("comment", r"^\$(?= )"), ("keyword", r"(?<=^\$ )(?:[^\\\n]|\\.)+")]
LOG = [("comment", r"^(?:<\d>)?(?:\[[ \t]*\d[^\]\n]*\]|\d{4}-\d\d-\d\d[T ]\d\d:\d\d[\d:.,]*(?:Z|[+-]\d\d:?\d\d)?|[A-Z][a-z]{2} [ \d]\d \d\d:\d\d:\d\d|\d\d:\d\d:\d\d[\d.,]*)(?=\s)")]
LANGUAGES = {"c": C, "h": C, "cpp": CPP, "c++": CPP, "hpp": CPP, "rust": RUST, "rs": RUST, "go": GO, "javascript": JS, "js": JS, "typescript": TS, "ts": TS, "python": PYTHON, "py": PYTHON,
             "bash": SHELL, "sh": SHELL, "shell": SHELL, "asm": ASM, "armasm": ASM, "verilog": VERILOG, "systemverilog": VERILOG, "sv": VERILOG, "dts": DTS, "ini": INI, "systemd": INI,
             "toml": INI, "yaml": YAML, "yml": YAML, "json": JSON, "html": HTML, "xml": HTML, "css": CSS, "console": CONSOLE, "log": LOG}
PLAIN = {"text", "txt", "plaintext", "none"}      # not a language: no message


def blank(page):
    """The page with scripts, styles, figures and comments as blanks of the same length, so that positions stay right."""
    return re.sub(r"<(script|style|svg)\b.*?</\1>|<!--.*?-->", lambda m: " " * len(m[0]), page, flags=re.S)


@functools.lru_cache(None)
def rules(language):
    return re.compile("|".join(f"(?P<rule{n}>{expression})" for n, (_, expression) in enumerate(LANGUAGES[language])), re.S | re.M)


def mark(code, language):
    """The HTML of a piece of code, with a <span> around each word of a kind. A mark never crosses another tag: it ends there and starts again."""
    code = re.sub(r'<span class="hl-\w+">([^<]*)</span>', r"\1", code)
    parts = re.findall(r"<!--.*?-->|</?[A-Za-z][^>]*>|&#?\w+;|.", code, re.S)
    tag = [len(p) > 1 and p[0] == "<" for p in parts]
    text = "".join(unescape(p)[0] for p, t in zip(parts, tag) if not t)      # one character for each part that is no tag
    kinds = [None] * len(text)
    for m in rules(language).finditer(text):
        kind = LANGUAGES[language][int(m.lastgroup[4:])][0]
        start = m.end() - len(m[0].lstrip())
        kinds[start:m.end()] = [kind] * (m.end() - start)
    out, now, kinds = [], None, iter(kinds)
    for part, t in zip(parts, tag):
        kind = None if t else next(kinds)
        if kind != now:
            out.append(("</span>" if now else "") + (f'<span class="hl-{kind}">' if kind else ""))
            now = kind
        out.append(part)
    return "".join(out) + ("</span>" if now else "")


def highlight(page):
    for m in reversed(list(re.finditer(r"<code\b[^>]*(?<![\w-])language-([\w+#-]+)[^>]*>(.*?)</code>", blank(page), re.S))):
        language = m[1].lower()
        if language in LANGUAGES:
            page = page[:m.start(2)] + mark(page[m.start(2):m.end(2)], language) + page[m.end(2):]
        elif language not in PLAIN:
            print(f"highlight: no rules for language-{language}, so this code stays plain", file=sys.stderr)
    return page


if __name__ == "__main__":
    if not sys.argv[1:]:
        sys.exit(__doc__)
    for name in sys.argv[1:]:
        path = Path(name)
        path.write_bytes(highlight(path.read_bytes().decode("utf-8")).encode("utf-8"))      # bytes: the ends of the lines stay as they are
