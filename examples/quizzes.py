"""Quizzes whose answer is a place in the figure. The places come from the same numbers as the drawing."""
from html import escape

from plainfig import figure, waveform

AT = {}      # figure name: places of the choices, filled while the figure is drawn
QUIZ = {}    # figure name: (question, choices, solution); a choice is (text, true or not, explanation)


def place(*numbers):
    return ",".join(f"{v:g}" for v in numbers)


REQUESTS = [(5, 13), (35, 49), (65, 72)]

@waveform("quiz-late-answer", "Three requests and their answers", "REQ rises at 5, 35 and 65 ns. ACK rises at 13, 49 and 72 ns. Both fall 8 ns after ACK rises.",
          "Illustrative values, to scale.", scale=[(0, 0), (90, 620)], unit="ns", ticks=[0, 5, 13, 35, 49, 65, 72, 90])
def _(w):
    w.bit("REQ", 0, [t for req, ack in REQUESTS for t in (req, ack + 8)])
    w.bit("ACK", 0, [t for req, ack in REQUESTS for t in (ack, ack + 8)])
    AT["quiz-late-answer"] = [place(w.x(req) - 12, 3, w.x(ack + 8) - w.x(req) + 24, w.y - 32) for req, ack in REQUESTS]

QUIZ["quiz-late-answer"] = ("ACK must rise within 10 ns after REQ. Which request gets its answer too late?", [
    ("The first", False, "13 − 5 = 8 ns. That is in time."),
    ("The second", True, "49 − 35 = 14 ns, 4 ns too late."),
    ("The third", False, "72 − 65 = 7 ns. It comes last, but its answer is the fastest."),
], "")


STAGES = [("Capture", 4), ("Decode", 6), ("Scale", 9), ("Encode", 7)]

@figure("quiz-slowest-stage", "Four stages of a video pipeline", "Capture takes 4 ms, Decode 6 ms, Scale 9 ms and Encode 7 ms for each frame. Frames go from one stage to the next.",
        "Time for one frame in each stage. The stages work at the same time, each on its own frame. Illustrative values.")
def _(f):
    boxes = [(i * 175, 0, 125, 60) for i in range(len(STAGES))]
    for (x, y, w, h), (name, ms) in zip(boxes, STAGES):
        f.box(x, y, w, h, name, f"{ms} ms", name=True)
    for (x, y, w, h), after in zip(boxes, boxes[1:]):
        f.line((x + w, 30), (after[0], 30), arrow="end")
    AT["quiz-slowest-stage"] = [place(x - 6, y - 6, w + 12, h + 12) for x, y, w, h in boxes]

QUIZ["quiz-slowest-stage"] = ("You can make one stage twice as fast. Which one gives more frames per second?", [
    ("Capture", False, "It already waits for the stages behind it."),
    ("Decode", False, "It would finish earlier, and then wait for Scale."),
    ("Scale", True, "The slowest stage sets the rate."),
    ("Encode", False, "It is the last stage, but it already waits for Scale."),
], "<p>Before: one frame every 9 ms, 111 frames per second. With Scale at 4.5 ms, Encode is the slowest stage: one frame every 7 ms, 143 frames per second.</p>")


# name, first byte, number of bytes
FIELDS = [("head", 0, 8), ("tail", 8, 8), ("lock", 56, 8), ("stats", 64, 16), ("buffer", 80, 48)]

@figure("quiz-false-sharing", "A structure in two cache lines", "Cache line 0, bytes 0 to 63: head at 0, tail at 8, unused bytes from 16, lock at 56. Cache line 1, bytes 64 to 127: stats at 64, buffer at 80.",
        "Each row is one cache line of 64 bytes. The numbers are byte offsets. Grey: unused. To scale.")
def _(f):
    where = lambda first, size: (first % 64 * 10, first // 64 * 80, size * 10, 40)
    f.box(*where(16, 40), "unused", cls="bar")
    f.text(163, -7, "16", "start", "small")
    for name, first, size in FIELDS:
        x, y, w, h = where(first, size)
        f.box(x, y, w, h, name)
        f.text(x + 3, y - 7, f"{first}", "start", "small")
    AT["quiz-false-sharing"] = [place(x + 4, y + 4, w - 8, h - 8) for x, y, w, h in (where(first, size) for _, first, size in FIELDS[1:])]   # inside the box, so that the frame shows

QUIZ["quiz-false-sharing"] = ("Core 0 writes <code>head</code> all the time. Which other fields become slow to read for core 1? Select all that are true.", [
    ("<code>tail</code>", True, "It lies in the same cache line as <code>head</code>."),
    ("<code>lock</code>", True, "It is 56 bytes away, but still in the same cache line."),
    ("<code>stats</code>", False, "It starts a new cache line, which core 0 does not write."),
    ("<code>buffer</code>", False, "It lies in the second cache line. Core 1 can keep its copy."),
], "<p>Each write to <code>head</code> takes the whole line away from core 1. This is called false sharing. Give <code>head</code> a cache line of its own.</p>")


def around(name, html):
    """The figure as a quiz, in the HTML that quiz.js expects."""
    question, choices, solution = QUIZ[name]
    many = sum(true for _, true, _ in choices) > 1
    box = '<li><input type="checkbox" disabled{}> {}</li>'
    return "\n".join([f'<div class="quiz{" all" if many else ""}" data-at="{escape(" ".join(AT[name]))}">', f"<p>{question}</p>", html.rstrip(),
                      "<ul>", *(box.format("", text) for text, _, _ in choices), "</ul>",
                      "<details><summary>Solution</summary>", "<ul>", *(box.format(" checked" * true, why) for _, true, why in choices), "</ul>", solution, "</details>", "</div>"])
