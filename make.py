"""Draws the animated header of the GitHub profile: two SVG files, no scripts, no outside services.

The story: the tests fail, one line changes, the tests pass.
Without animation (or with "reduce motion" on) the picture shows the last frame.
"""
from html import escape
from pathlib import Path

W, CW, FS, LH, X0 = 600, 9.6, 16, 27, 24
T = 17.0  # seconds in one round
GAP = 16  # empty space under the window, so that the text does not stick to it
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
THEMES = {
    "dark": dict(bg="#0d1117", bar="#161b22", line="#30363d", text="#e6edf3", kw="#ff7b72", fn="#d2a8ff",
                 st="#a5d6ff", num="#79c0ff", dim="#8b949e", ok="#3fb950", bad="#f85149"),
    "light": dict(bg="#ffffff", bar="#f6f8fa", line="#d0d7de", text="#1f2328", kw="#cf222e", fn="#8250df",
                  st="#0a3069", num="#0550ae", dim="#59636e", ok="#1a7f37", bad="#cf222e"),
}
TEXT_BEFORE, DOTS, SEEN = "return ", 29, 20  # 29 tests, as in reliable-delivery; the 21st fails
OLD = [("response.status_code ", "text"), ("== ", "kw"), ("200", "num")]
NEW = [("response.json()[", "text"), ('"success"', "st"), ("]", "text")]
NOTE = "# 200 OK only means someone answered"
length = lambda parts: sum(len(p) for p, _ in parts)
# the cover starts 2 px early, so once it moves it goes 2 px further and cuts no letter
place = lambda n: n * CW + (2 if n else 0)
pct = lambda t: f"{100 * t / T:.3f}%"


def text(col, y, parts, cls=""):
    """Every piece has its own place and width, so any monospace font gives the same picture."""
    out = []
    for piece, colour in parts:
        if piece.strip():
            lead = len(piece) - len(piece.lstrip())
            body = piece.strip()
            out.append(f'<text class="{colour}" x="{X0 + (col + lead) * CW:.1f}" y="{y}" '
                       f'textLength="{len(body) * CW:.1f}">{escape(body)}</text>')
        col += len(piece)
    return f'<g class="{cls}">{"".join(out)}</g>' if cls else "".join(out)


def draw(c):
    row = lambda n: 62 + n * LH
    term = row(3) + 6
    trow = lambda n: term + 36 + n * LH
    H = trow(2) + 20
    css, body = [], []

    def shown(name, spans, last):
        """Visible only inside the spans; `last` is the state without animation."""
        edges = [(0, 0)] + [e for a, b in spans for e in ((a, 1), (b, 0))]
        if spans[0][0] == 0:
            edges = edges[1:]
        frames = "".join(f"{pct(min(t, T))}{{opacity:{v}}}" for t, v in edges if t < T)
        end = 1 if spans[-1][1] >= T else 0
        css.append(f"@keyframes {name}{{{frames}100%{{opacity:{end}}}}}")
        return f".{name}{{opacity:{int(last)}}}", f".{name}{{animation:{name} {T}s step-end infinite}}"

    def typed(name, moves, last):
        """A cover in the background colour slides off the text, one letter at a time.
        moves: (start, end, from letter, to letter)"""
        frames, x = [], moves[0][2]
        frames.append(f"0%{{transform:translateX({place(x):.1f}px)}}")
        for a, b, p, q in moves:
            frames.append(f"{pct(a)}{{transform:translateX({place(p):.1f}px);animation-timing-function:steps({max(abs(q - p), 1)})}}")
            frames.append(f"{pct(b)}{{transform:translateX({place(q):.1f}px)}}")
            x = q
        frames.append(f"100%{{transform:translateX({place(x):.1f}px)}}")
        css.append(f"@keyframes {name}{{{''.join(frames)}}}")
        return (f".{name}{{transform:translateX({place(last):.1f}px)}}",
                f".{name}{{animation:{name} {T}s linear infinite}}")

    def cover(name, col, y, cursor):
        x = X0 + col * CW
        return (f'<g class="{name}"><rect x="{x - 2:.1f}" y="{y - 19}" width="{W}" height="{LH - 1}" class="cover"/>'
                f'<g class="{cursor}"><rect x="{x:.1f}" y="{y - 15}" width="{CW - 1:.1f}" height="19" class="cur"/></g></g>')

    n_old, n_new = length(OLD), length(NEW)
    rules = [
        shown("old", [(0, 6.0)], False), shown("new", [(6.0, T)], True),
        typed("edit", [(5.0, 5.9, n_old, 0), (6.2, 7.5, 0, n_new)], n_new), shown("c1", [(4.6, 7.9)], False),
        typed("note", [(10.9, 12.5, 0, len(NOTE))], len(NOTE)), shown("c2", [(10.6, T)], True),
        shown("badmark", [(3.2, 6.0)], False), shown("okmark", [(9.9, T)], True),
        typed("cmd", [(0.9, 1.6, 0, 6), (7.9, 7.95, 6, 0), (8.2, 8.7, 0, 6)], 6),
        shown("c3", [(0, 1.9), (7.95, 9.0)], False),
        shown("run1", [(2.0, 7.9)], False), shown("run2", [(9.0, T)], True),
        typed("dots", [(2.0, 3.0, 0, DOTS), (7.9, 7.95, DOTS, 0), (9.0, 9.7, 0, DOTS)], DOTS),
        shown("fail", [(3.2, 7.9)], False), shown("pass", [(9.9, T)], True),
    ]
    css.append(f"@keyframes round{{0%{{opacity:0}}{pct(.35)}{{opacity:1}}{pct(T - .45)}{{opacity:1}}100%{{opacity:0}}}}")
    css.append("@keyframes blink{0%{opacity:1}55%{opacity:0}100%{opacity:0}}")

    # the editor
    for n in range(3):
        body.append(text(0, row(n), [(str(n + 1), "dim")]))
    body.append(text(3, row(0), [("def ", "kw"), ("is_saved", "fn"), ("(response):", "text")]))
    body.append(text(7, row(1), [(NOTE, "dim")]) + cover("note", 7, row(1), "c2"))
    start = 7 + len(TEXT_BEFORE)
    body.append(text(7, row(2), [(TEXT_BEFORE, "kw")]) + text(start, row(2), OLD, "old") + text(start, row(2), NEW, "new"))
    body.append(cover("edit", start, row(2), "c1"))
    for name, colour in (("badmark", "bad"), ("okmark", "ok")):
        body.append(f'<g class="{name}"><rect x="{X0 + 1.6 * CW:.1f}" y="{row(2) - 17}" width="4" height="23" rx="2" class="{colour}"/></g>')
    # the terminal
    body.append(f'<rect x="0" y="{term}" width="{W}" height="{H - term}" class="bar"/><rect x="0" y="{term}" width="{W}" height="1" class="edge"/>')
    term_body = text(0, trow(0), [("$ ", "dim"), ("pytest", "text")]) + cover("cmd", 2, trow(0), "c3")
    fail = [("." * SEEN, "ok"), ("F", "bad"), ("." * (DOTS - SEEN - 1), "ok")]
    term_body += text(0, trow(1), fail, "run1") + text(0, trow(1), [("." * DOTS, "ok")], "run2") + cover("dots", 0, trow(1), "none")
    term_body += text(0, trow(2), [("1 failed", "bad"), ("  it said 200 and lost the record", "dim")], "fail")
    term_body += text(0, trow(2), [("29 passed", "ok")], "pass")
    body.append(f'<g class="term">{term_body}</g>')

    colours = "".join(f".{k}{{fill:{c[k]}}}" for k in ("text", "kw", "fn", "st", "num", "dim", "ok", "bad", "bar"))
    style = (f"text{{font:{FS}px {FONT};white-space:pre}}{colours}.edge{{fill:{c['line']}}}.cover{{fill:{c['bg']}}}"
             f".term .cover{{fill:{c['bar']}}}.cur{{fill:{c['text']};opacity:.75}}.none{{opacity:0}}"
             + "".join(a for a, _ in rules) + "".join(css)
             + "@media (prefers-reduced-motion:no-preference){" + "".join(b for _, b in rules)
             + f".all{{animation:round {T}s linear infinite}}.cur{{animation:blink 1.1s step-end infinite}}}}")
    title = "A short coding story: a test fails because the code trusts the status 200. One line changes, and all 29 tests pass."
    dots = "".join(f'<circle cx="{24 + 18 * i}" cy="18" r="5.5" fill="{col}"/>' for i, col in enumerate(("#ff5f57", "#febc2e", "#28c840")))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H + GAP}" width="{W}" height="{H + GAP}" role="img" aria-label="{title}">'
            f'<title>{title}</title><style>{style}</style>'
            f'<clipPath id="w"><rect width="{W}" height="{H}" rx="10"/></clipPath><g clip-path="url(#w)">'
            f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/><g class="all">{"".join(body)}</g>'
            f'<rect width="{W}" height="36" class="bar"/><rect y="36" width="{W}" height="1" class="edge"/>{dots}'
            f'<text class="dim" x="{W / 2}" y="23" text-anchor="middle" style="font-size:13px">delivery.py</text></g>'
            f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="9.5" fill="none" stroke="{c["line"]}"/></svg>')


if __name__ == "__main__":
    for theme, colours in THEMES.items():
        path = Path(__file__).with_name(f"header-{theme}.svg")
        path.write_text(draw(colours), encoding="utf-8")
        print(path.name, path.stat().st_size, "bytes")
