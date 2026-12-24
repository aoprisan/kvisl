#!/usr/bin/env python3
"""Draws the pictures of docs/operators.md, and checks that the docs match the code.

    python3 docs/build.py           writes docs/img/*.svg
    python3 docs/build.py --check   writes nothing, and fails if something is out of date

The pictures come from diagram_tests.blood: the inputs, the call and the output that the test
asserts. So first make the tests pass, then run this.

--check also makes sure that every picture is shown in docs/operators.md, that links between the
docs lead somewhere, and that every block of Blood in docs/tutorial is in tutorial_tests.blood.
Mark a sketch as ```text to leave it out.
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "docs" / "img"

LEFT, RIGHT, WIDTH = 92, 24, 680
ROW, LANE, SIZE = 44, 32, 13
COLORS = ["#64748b", "#2563eb", "#c2410c", "#15803d", "#7e22ce", "#be123c", "#0e7490", "#a16207", "#4d5b9e", "#9d174d"]

STYLE = """
.bg{fill:#ffffff;stroke:#d0d7de}.line{stroke:#57606a;stroke-width:1.5}.guide{stroke:#d0d7de;stroke-dasharray:3 4}
.box{fill:#f6f8fa;stroke:#8c959f}.text{fill:#1f2328}.dim{fill:#57606a}.group{fill:#ddf4ff;stroke:#0969da}.grouptext{fill:#0a3069}
text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
@media(prefers-color-scheme:dark){.bg{fill:#0d1117;stroke:#30363d}.line{stroke:#9198a1}.guide{stroke:#3d444d}
.box{fill:#151b23;stroke:#656c76}.text{fill:#f0f6fc}.dim{fill:#9198a1}.group{fill:#0c2d6b;stroke:#4493f8}.grouptext{fill:#cae8ff}}
"""


def split_top(text):
    """Splits at the commas that are not inside brackets."""
    parts, depth, start = [], 0, 0
    for i, c in enumerate(text):
        if c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
        elif c == "," and depth == 0:
            parts.append(text[start:i].strip())
            start = i + 1
    tail = text[start:].strip()
    return parts + [tail] if tail else parts


def label_of(value):
    if value.startswith(".Err"):
        return "x"
    inner = re.fullmatch(r"\.Ok\((.*)\)", value)
    return (inner.group(1) if inner else value).replace(" ", "")


def pictures():
    text = (ROOT / "diagram_tests.blood").read_text()
    for name, body in re.findall(r'^test "picture: (\w+)" \{\n(.*?)^\}', text, re.S | re.M):
        inputs, end = [], 0
        for var, items, stop in re.findall(r"let (\w+)(?:: Line<.*>)? = (?:line|timed)\(\[(.*)\], (\d+)\)$", body, re.M):
            marks = []
            for pair in split_top(items):
                at, value = split_top(pair[1:-1])
                marks.append((int(at), label_of(value)))
            inputs.append((var, marks))
            end = int(stop)
        call = re.search(r"let s = kvisl\.(.*)$", body, re.M)
        want = re.search(r"assert out == \[(.*)\]$", body, re.M)
        if not (inputs and call and want):
            sys.exit(f"diagram_tests.blood: cannot read the picture {name}")
        out = [(int(at), label) for at, label in (w.split(":", 1) for w in re.findall(r'"([^"]*)"', want.group(1)))]
        yield {
            "name": name, "inputs": inputs, "end": end, "out": out,
            "call": call.group(1).replace("move ", ""),
            "timed": "= timed(" in body,
            "own": "output's own time" in body,
        }


def draw(p):
    def x(at):
        return LEFT + 14 + (WIDTH - LEFT - RIGHT - 44) * at / p["end"]

    def width(label):
        return max(26, 14 + 7.9 * len(label))

    def lanes(marks):
        """Puts marks that would overlap under each other."""
        free, placed = [], []
        for at, label in marks:
            half = width(label) / 2
            for lane, right in enumerate(free):
                if x(at) - half > right + 3:
                    break
            else:
                lane = len(free)
                free.append(0)
            free[lane] = x(at) + half
            placed.append((at, label, lane))
        return placed, max(1, len(free))

    def mark(at, label, y):
        w, cx = width(label), x(at)
        if label == "x":
            return (f'<circle cx="{cx:.1f}" cy="{y}" r="13" fill="#cf222e"/>'
                    f'<path d="M{cx-5:.1f} {y-5}l10 10m0-10l-10 10" stroke="#fff" stroke-width="2.5"/>')
        if label.isdigit():
            n = int(label)
            color, box, kind = COLORS[(n if n < 10 else n // 10) % len(COLORS)], "", "fill='#fff'"
            shape = f'fill="{color}"'
        else:
            shape, kind = 'class="group"', "class='grouptext'"
        return (f'<rect x="{cx-w/2:.1f}" y="{y-13}" width="{w:.1f}" height="26" rx="13" {shape}/>'
                f'<text x="{cx:.1f}" y="{y+4.5}" font-size="{SIZE}" text-anchor="middle" font-weight="600" {kind}>{html.escape(label)}</text>')

    def row(name, marks, y):
        placed, count = lanes(marks)
        low = y + (count - 1) * LANE
        s = [f'<text class="dim" x="14" y="{y+4.5}" font-size="{SIZE}">{name}</text>',
             f'<line class="line" x1="{LEFT}" y1="{y}" x2="{WIDTH-RIGHT}" y2="{y}"/>',
             f'<line class="line" x1="{x(p["end"]):.1f}" y1="{y-10}" x2="{x(p["end"]):.1f}" y2="{y+10}"/>']
        s += [mark(at, label, y + lane * LANE) for at, label, lane in placed]
        return s, low

    body, y = [], 32
    for name, marks in p["inputs"]:
        s, low = row(name, marks, y)
        body += s
        y = low + ROW
    first = 32
    box = y - 12
    y = box + 30 + 34
    s, low = row("out", p["out"], y)
    guides = [f'<line class="guide" x1="{x(at):.1f}" y1="{first}" x2="{x(at):.1f}" y2="{y}"/>' for at in sorted({a for a, _ in p["out"]})]
    middle = [f'<rect class="box" x="{LEFT}" y="{box}" width="{WIDTH-LEFT-RIGHT}" height="30" rx="6"/>',
              f'<text class="text" x="{(LEFT+WIDTH-RIGHT)/2}" y="{box+19.5}" font-size="{SIZE}" text-anchor="middle">{html.escape(p["call"])}</text>']
    bottom = low + 26
    if p["timed"]:
        bottom += 10
        for t in range(0, p["end"] + 1, 10):
            body.append(f'<text class="dim" x="{x(t):.1f}" y="{bottom}" font-size="11" text-anchor="middle">{t}</text>')
        note = "out is drawn at its own time" if p["own"] else "out is drawn when it comes out"
        bottom += 17
        body.append(f'<text class="dim" x="{WIDTH-RIGHT}" y="{bottom}" font-size="11" text-anchor="end">{note}</text>')
    height = bottom + 12
    spoken = "; ".join(f"{n}: {', '.join(l for _, l in m) or 'nothing'}" for n, m in p["inputs"] + [("out", p["out"])])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" height="{height}" role="img">'
            f'<title>{html.escape(p["call"])}. {html.escape(spoken)}</title><style>{STYLE}</style>'
            f'<rect class="bg" x=".5" y=".5" width="{WIDTH-1}" height="{height-1}" rx="8"/>'
            + "".join(guides + body + middle + s) + "</svg>\n")


def blocks(path):
    return re.findall(r"^```blood\n(.*?)^```", path.read_text(), re.S | re.M)


def check(drawn):
    wrong = []
    for name, svg in drawn.items():
        file = IMG / name
        if not file.exists() or file.read_text() != svg:
            wrong.append(f"docs/img/{name} is out of date: run python3 docs/build.py")
    wrong += [f"docs/img/{f.name} has no test" for f in IMG.glob("*.svg") if f.name not in drawn]
    reference = (ROOT / "docs" / "operators.md").read_text()
    wrong += [f"docs/operators.md does not show {name}" for name in drawn if f"img/{name}" not in reference]
    known = {line.strip() for line in (ROOT / "tutorial_tests.blood").read_text().splitlines()}
    whole = "\n".join(line.strip() for line in (ROOT / "tutorial_tests.blood").read_text().splitlines())
    for page in sorted((ROOT / "docs" / "tutorial").glob("*.md")):
        for block in blocks(page):
            code = "\n".join(line.strip() for line in block.strip().splitlines())
            if code not in whole:
                odd = next((line for line in code.splitlines() if line not in known), code.splitlines()[0])
                wrong.append(f"{page.relative_to(ROOT)}: not in tutorial_tests.blood in this form: {odd}")
    pages = [ROOT / "README.md", *(ROOT / "docs").glob("*.md"), *(ROOT / "docs" / "tutorial").glob("*.md")]
    for page in pages:
        for target in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", page.read_text()):
            if "://" not in target and not (page.parent / target).exists():
                wrong.append(f"{page.relative_to(ROOT)}: the link to {target} leads nowhere")
    return wrong


def main():
    drawn = {f"{p['name']}.svg": draw(p) for p in pictures()}
    if "--check" in sys.argv[1:]:
        wrong = check(drawn)
        print("\n".join(wrong) or f"ok: {len(drawn)} pictures and the lessons match the code")
        sys.exit(1 if wrong else 0)
    IMG.mkdir(exist_ok=True)
    for name, svg in drawn.items():
        (IMG / name).write_text(svg)
    print(f"wrote {len(drawn)} pictures")


main()
