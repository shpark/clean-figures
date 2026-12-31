"""All figures of the dummy book. Times are illustrative; the success rates are calculated."""
import math
from pathlib import Path

from cleanfig import figure, waveform


@figure("mailbox-parts", "The parts of a mailbox", "Core 0 and core 1 stand on both sides of a mailbox with a lock and four words of data. Core 0 writes to it, core 1 reads from it. A doorbell leads from core 0 to core 1.",
        "Solid: data. Dashed: the doorbell, an interrupt without data. Grey: the lock.")
def _(f):
    f.box(0, 40, 110, 80, "Core 0", "writes", name=True)
    f.box(220, 40, 160, 30, "lock", cls="bar")
    f.box(220, 70, 160, 50, "4 words of data")
    f.text(300, 30, "Mailbox", cls="name")
    f.box(490, 40, 110, 80, "Core 1", "reads", name=True)
    f.line((110, 95), (220, 95), arrow="end")
    f.line((380, 95), (490, 95), arrow="end")
    f.line((55, 120), (55, 160), (545, 160), (545, 120), cls="wave second", arrow="end")
    f.text(300, 151, "doorbell")


@waveform("mailbox-send", "A message gets across", "Core 0 holds the lock from 4 to 16 µs and writes the message. At 16 µs it frees the lock and rings the doorbell. Core 1 reads from 18 to 26 µs.",
          "Core 1 starts only after the doorbell. Grey: running, or lock taken. Illustrative values, to scale.",
          scale=[(0, 0), (32, 620)], unit="µs", ticks=[0, 4, 16, 18, 26, 32])
def _(w):
    w.lane("Mailbox", [(4, 16, "run", "lock = 1")])
    w.lane("Core 0", [(4, 16, "run", "write message")])
    w.lane("Core 1", [(18, 26, "run", "read message")])
    w.message("Core 0", 4, "Mailbox", 4, "take lock")
    w.message("Core 0", 16, "Mailbox", 16, "free lock")
    w.message("Core 0", 16, "Core 1", 18, "doorbell")


@waveform("mailbox-blocked", "A write that is blocked", "Core 0 holds the lock from 4 to 18 µs. Core 1 tries at 9 µs and finds the lock taken. It waits, tries again at 20 µs, and writes until 28 µs.",
          "The first write of core 1 finds the lock taken (X), so nothing is written. The second one, 11 µs later, gets through. Grey: running, or lock taken. Empty box: waiting. Illustrative values, to scale.",
          scale=[(0, 0), (32, 620)], unit="µs", ticks=[0, 4, 9, 18, 20, 28, 32])
def _(w):
    w.lane("Core 0", [(4, 18, "run", "write message")])
    w.lane("Mailbox", [(4, 18, "run", "lock = 1"), (20, 28, "run", "lock = 1")])
    w.lane("Core 1", [(7, 9, "run", ""), (9, 20, "wait", "waits"), (20, 28, "run", "write message")])
    w.blocked("Core 1", 9, "Mailbox", "already taken")
    w.message("Core 1", 20, "Mailbox", 20, "take lock")
    w.span(9, 20, "11 µs")


@waveform("mailbox-wide", "Four messages and one crash", "Core 0 sends at 5, 30, 55 and 80 µs and holds the lock for 10 µs each time. At 80 µs it crashes with the lock taken. Core 1 tries at 33 µs, waits until 40 µs and succeeds. It tries again at 86 µs and gives up at its limit, 126 µs.",
          "In normal work core 1 waits 7 µs. After the crash of core 0 the lock stays taken, and only the limit of 40 µs ends the wait. Grey: running, or lock taken. Empty box: waiting. Illustrative values, to scale.",
          scale=[(0, 0), (140, 960)], unit="µs", ticks=[0, 5, 15, 30, 40, 55, 65, 80, 86, 126, 140], width=1100)
def _(w):
    w.lane("Core 0", [(t, t + 10, "run", "send") for t in (5, 30, 55)] + [(80, 88, "run red", "crash")])
    w.lane("Mailbox", [(t, t + 10, "run", "lock = 1") for t in (5, 30, 55)] + [(80, 140, "run", "lock = 1, and nobody is left to free it")])
    w.lane("Core 1", [(33, 40, "wait", ""), (40, 48, "run", "send"), (86, 126, "wait", "waits"), (126, 138, "run", "report")])
    w.blocked("Core 1", 33, "Mailbox", "taken", side="left")
    w.message("Core 1", 40, "Mailbox", 40, "take lock")
    w.blocked("Core 1", 86, "Mailbox", "taken")
    w.blocked("Core 1", 126, "Mailbox", "still taken", side="left")
    w.span(33, 40, "7 µs")
    w.span(86, 126, "limit: 40 µs")


def success(limit, mean):
    """Share of the sends that get the lock within the limit, for exponential hold times."""
    return 1 - math.exp(-limit / mean)


assert [f"{100 * success(t, m):.1f}" for t in (20, 40, 80) for m in (10, 20)] == ["86.5", "63.2", "98.2", "86.5", "100.0", "98.2"]      # the table in chapter 3


@figure("mailbox-success", "Success and limit", "Share of the sends that succeed against the limit, from 0 to 100 µs. With a mean hold time of 10 µs it is 86.5% at 20 µs and 98.2% at 40 µs. With 20 µs it is 63.2% at 20 µs, 86.5% at 40 µs and 98.2% at 80 µs.",
        "A longer mean hold time needs a longer limit by the same factor. Calculated.")
def _(f):
    X, Y = lambda us: 70 + 5.6 * us, lambda share: 250 - 200 * share
    f.axes(X(0), X(100), Y(0), Y(1), [(X(v), f"{v}") for v in range(0, 101, 20)], [(Y(v / 100), f"{v}") for v in range(0, 101, 25)], "Limit (µs)", "Sends that succeed (%)")
    for mean, cls in ((10, "wave"), (20, "wave second")):
        f.line(*[(X(t), Y(success(t, mean))) for t in range(0, 101, 2)], cls=cls)
    f.legend((X(0), X(100), Y(1), Y(0)), [("mean hold time 10 µs", "wave"), ("20 µs", "wave second")])


def ring(f, full, blocked):
    for i in range(6):
        f.rect(170 + 34 * i, 0, 34, 40, "bar" if i >= 6 - full else "wave")
    f.box(0, 0, 80, 40, "Core 0", name=True)
    f.text(272, -12, "Queue", cls="name")
    f.line((374, 20), (420, 20), arrow="end")
    if blocked:
        f.blocked((80, 20), (170, 20), "full")
    else:
        f.line((80, 20), (170, 20), arrow="end")
        f.text(125, 8, "send")


@figure("ring-before", "Queue is full", "A queue with six slots, all full. The send of core 0 is blocked.", "Before: all six slots are full, so the send does not get through (X). Grey: full slots.")
def _(f):
    ring(f, 6, True)


@figure("ring-after", "Queue has room", "The same queue with four full slots. The send of core 0 gets through.", "After core 1 has read two messages, the same send gets through.")
def _(f):
    ring(f, 4, False)


HELD, WAITS = [(2, 18), (22, 36), (44, 54)], [(10, 18), (25, 36), (47, 54)]


@waveform("quiz-limit", "Three waits for the lock", "Core 0 holds the lock from 2 to 18, from 22 to 36 and from 44 to 54 µs. Core 1 waits from 10 to 18, from 25 to 36 and from 47 to 54 µs, and sends after each wait.",
          "Grey: core 0 holds the lock, or core 1 sends. Empty box: core 1 waits. Illustrative values, to scale.",
          scale=[(0, 0), (60, 620)], unit="µs", ticks=[2, 10, 18, 22, 25, 36, 44, 47, 54])
def _(w):
    w.lane("Core 0", [(a, b, "run", "lock = 1") for a, b in HELD])
    w.lane("Core 1", [part for a, b in WAITS for part in ((a, b, "wait", "waits"), (b, b + 3, "run", ""))])
    y = w.rows["Core 1"]
    places = " ".join(",".join(f"{v:g}" for v in (round(w.x(a) - 5, 1), y - 6, round(w.x(b) - w.x(a) + 10, 1), 36)) for a, b in WAITS)
    assert f'data-at="{places}"' in (Path(__file__).parent.parent / "src/04-elements.md").read_text(encoding="utf-8"), f'the quiz in chapter 4 needs data-at="{places}"'


@waveform("korean-lock", "막힌 쓰기", "코어 0이 4에서 18 µs까지 잠금을 쥔다. 코어 1은 9 µs에 쓰려다 막히고 20 µs에 다시 쓴다.", "코어 1의 첫 쓰기는 잠금에 막히고(X), 두 번째 쓰기만 우편함에 들어간다. 회색: 실행 중. 빈 상자: 기다림. 예시 값.",
          scale=[(0, 0), (32, 620)], unit="µs", ticks=[0, 4, 9, 18, 20, 28, 32], axis="시간")
def _(w):
    w.lane("코어 0", [(4, 18, "run", "잠금을 쥐고 쓴다")])
    w.lane("우편함", [])
    w.lane("코어 1", [(7, 9, "run", ""), (9, 20, "wait", "기다림"), (20, 28, "run", "쓰기")])
    w.blocked("코어 1", 9, "우편함", "잠겨 있음")
    w.message("코어 1", 20, "우편함", 20, "새 값")
