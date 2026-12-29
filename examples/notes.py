"""Side notes: what helps some readers, beside the text instead of in it. The number is calculated."""
from tables import lost


def with_note(text, note):
    return f'<div class="with-note"><p>{text}</p><aside>{note}</aside></div>\n'


# title, HTML
NOTES = [
    ("What a term means", with_note(
        "A signal from another clock domain goes through two flip-flops in a row. The output of the first one can be undecided for a moment after the clock edge. "
        "The second one samples it a full clock period later, when it has almost certainly settled.",
        "<b>Undecided</b>: the usual word is <i>metastable</i>. It can happen when the input changes within the setup and hold time.")),
    ("Where a number comes from", with_note(
        f"A cable of 20 m with copper wires of 0.75 mm² loses {lost(20, 0.75, 10):.1f} V at 10 A. From a 12 V supply, only {12 - lost(20, 0.75, 10):.1f} V would reach the load. "
        "A thicker wire or a higher supply voltage solves this.",
        "<b>20 m</b>: the current flows there and back, so the calculation uses 40 m of wire.")),
]
