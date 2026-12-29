"""A table of values in the style of the figures, for pages that have no table style of their own. The values are calculated."""
from html import escape
from pathlib import Path

CSS = Path(__file__).resolve().parent.parent / "skills" / "clean-figures" / "assets" / "clean-figures.css"

COPPER = 0.0172                      # resistivity, ohm mm2 / m
AMPS = (1, 2, 4, 6, 8, 10)
CABLES, WIRES = (5, 10, 20), (0.75, 1.5)     # m, mm2


def lost(metres, area, amps):
    """Volts lost on the way there and back."""
    return 2 * metres * COPPER / area * amps


def cable_loss():
    rows = ['<div class="scroll"><table class="data">',
            "<caption>Voltage lost in the cable, in V, by current (A). Copper, 20 °C. Grey: the thicker wire.</caption>",
            '<thead><tr><th>Cable</th><th class="text">Wire</th>' + "".join(f"<th>{a}</th>" for a in AMPS) + "</tr></thead>", "<tbody>"]
    for metres in CABLES:
        for k, area in enumerate(WIRES):
            name = "" if k else f'<th rowspan="{len(WIRES)}">{metres} m<small>{2 * metres} m of wire</small></th>'
            values = "".join(f"<td>{lost(metres, area, a):.2f}</td>" for a in AMPS)
            rows.append(f'<tr class="{"alt" if k else "group"}">{name}<td class="text">{area} mm²</td>{values}</tr>')
    return "\n".join(rows + ["</tbody>", "</table></div>"]) + "\n"


# file name, title, description for the picture, HTML, height of the picture in px
TABLES = [("cable-loss", "Voltage lost in a copper cable",
           "For cables of 5, 10 and 20 m, wires of 0.75 and 1.5 mm² and currents of 1 to 10 A. "
           f"The most is {lost(20, 0.75, 10):.2f} V, for 20 m of 0.75 mm² at 10 A. The thicker wire halves every value.", cable_loss(), 236)]


def picture(name, title, desc, html, height, width=620):
    """The table as an SVG file for a README: the real HTML and the real CSS, black on white. Only browsers show it."""
    css = "\n".join(l for l in CSS.read_text(encoding="utf-8").splitlines() if l.startswith("table.data "))
    return (f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="{name}-t {name}-d" xmlns="http://www.w3.org/2000/svg">\n'
            f'<title id="{name}-t">{escape(title)}</title>\n<desc id="{name}-d">{escape(desc)}</desc>\n<style>\n{css}\n</style>\n'
            f'<rect width="{width}" height="{height}" fill="#fff"/>\n<foreignObject width="{width}" height="{height}">\n'
            f'<div xmlns="http://www.w3.org/1999/xhtml" style="color:#000;font:16px/1.4 \'Open Sans\',Pretendard,system-ui,sans-serif">\n{html}</div>\n</foreignObject>\n</svg>\n')


def write(out):
    for table in TABLES:
        (out / f"{table[0]}.html").write_text(table[3], encoding="utf-8")
        (out / f"{table[0]}.svg").write_text(picture(*table), encoding="utf-8")
