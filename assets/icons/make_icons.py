"""Writes one favicon per course (and the hub and review pages) as SVG, plus PNG fallbacks.

Run locally after changing a glyph: python3 assets/icons/make_icons.py  (needs rsvg-convert).
The outputs are committed; build.py only copies them into site/assets/icons/.
"""
import pathlib, subprocess

HERE = pathlib.Path(__file__).parent
W = "#fff"
ACCENTS = ["#12806B", "#C2561F", "#2D62B0", "#8A4FD0", "#B4363F", "#B26B00"]

def tiles():
    out = []
    for i, c in enumerate(ACCENTS):
        x, y = 7 + (i % 3) * 18, 15 + (i // 3) * 18
        out.append(f'<rect x="{x}" y="{y}" width="14" height="14" rx="3" fill="{c}"/>')
    return "".join(out)

ICONS = {
    # Harness Engineering: a model block with strands fanning out (the loom)
    "harness-engineering": ("#2D62B0",
        f'<rect x="8" y="23" width="15" height="18" rx="3" fill="{W}"/>'
        + "".join(f'<path d="M22 32 C36 32 38 {y} 56 {y}" fill="none" stroke="{W}" stroke-width="4.5" stroke-linecap="round"/>'
                  for y in (13, 26, 38, 51))),
    # Agentic AI: a trace waterfall of spans
    "agents": ("#12806B",
        "".join(f'<rect x="{x}" y="{y}" width="{w}" height="8" rx="4" fill="{W}"/>'
                for x, y, w in ((9, 11, 46), (15, 23, 24), (24, 35, 27), (31, 47, 18)))),
    # AI Forward Deployed Engineer: a map pin (deployed in the field)
    "ai-fde": ("#C2561F",
        f'<path d="M32 8c-10.5 0-18 7.6-18 17.6C14 38.3 32 56 32 56s18-17.7 18-30.4C50 15.6 42.5 8 32 8z" fill="{W}"/>'
        '<circle cx="32" cy="25.5" r="7" fill="#C2561F"/>'),
    # LLM Engineering: a sentence split into tokens
    "llm-engineering": ("#8A4FD0",
        "".join(f'<rect x="{x}" y="{y}" width="{w}" height="13" rx="3.5" fill="{W}"/>'
                for x, y, w in ((8, 17, 17), (29, 17, 27), (8, 34, 26), (38, 34, 18)))),
    # Proving Ground: a project-by-skill matrix
    "projects": ("#B4363F",
        "".join((f'<circle cx="{16 + c * 16}" cy="{16 + r * 16}" r="5.5" fill="{W}"/>' if (r, c) in {(0, 0), (0, 2), (1, 1), (2, 0), (2, 1), (2, 2), (1, 2)}
                 else f'<circle cx="{16 + c * 16}" cy="{16 + r * 16}" r="4.5" fill="none" stroke="{W}" stroke-width="2.5"/>')
                for r in range(3) for c in range(3))),
    # Applied AI for Small Business: a shopfront with an awning
    "smb-ai": ("#B26B00",
        f'<path d="M10 13h44l3 11H7z" fill="{W}"/>'
        + "".join(f'<path d="M{x} 24a5.5 5 0 0 0 11 0" fill="{W}"/>' for x in (7, 18, 29, 40))
        + f'<path d="M13 31v20h38V31" fill="none" stroke="{W}" stroke-width="4" stroke-linejoin="round"/>'
          f'<rect x="27" y="38" width="10" height="13" fill="{W}"/>'),
    # The hub: one tile per course
    "hub": ("#18212B", tiles()),
    # The review page: a recall card with a check mark
    "review": ("#18212B",
        f'<rect x="16" y="10" width="38" height="28" rx="4" fill="none" stroke="{W}" stroke-width="3" opacity=".55"/>'
        f'<rect x="10" y="18" width="38" height="30" rx="4" fill="{W}"/>'
        '<path d="M19 33l6 6 13-13" fill="none" stroke="#3E9B3A" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'),
}

def svg(bg, glyph, rx):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            f'<rect width="64" height="64" rx="{rx}" fill="{bg}"/>{glyph}</svg>\n')

for name, (bg, glyph) in ICONS.items():
    (HERE / f"{name}.svg").write_text(svg(bg, glyph, 14))
    square = HERE / f".{name}-square.svg"
    square.write_text(svg(bg, glyph, 0))            # iOS rounds touch icons itself
    subprocess.run(["rsvg-convert", "-w", "32", "-h", "32", "-o", str(HERE / f"{name}-32.png"), str(HERE / f"{name}.svg")], check=True)
    subprocess.run(["rsvg-convert", "-w", "180", "-h", "180", "-o", str(HERE / f"{name}-180.png"), str(square)], check=True)
    square.unlink()
print("wrote", len(ICONS), "icons")
