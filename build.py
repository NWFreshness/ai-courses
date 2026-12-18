"""Build every course in courses/ plus the hub page into site/.

    python3 build.py

Each course folder holds a course.json and its module fragments (m00.html, m01.html, ...).
The shared page shell lives in engine/. Output: site/index.html and site/<slug>/index.html.
"""
import json, os, pathlib, re, zipfile, html as htmlmod
SKIP_IN_ZIP = {"__pycache__", ".pytest_cache", ".venv", ".ruff_cache", ".mypy_cache", "uv.lock"}

ROOT = pathlib.Path(__file__).parent
ENGINE = ROOT / "engine"
SITE = ROOT / "site"


# ---------------------------------------------------------------- heroes
def hero_loom(cfg):
    """Harness Engineering: one wire per module, fanning out from the model."""
    mods = cfg["hero_modules"]
    W, H = 1000, 610
    parts = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="group">',
             '<defs><pattern id="stripe" patternUnits="userSpaceOnUse" width="12" height="12" patternTransform="rotate(45)">'
             '<rect width="6" height="12" fill="var(--w8)"/><rect x="6" width="6" height="12" fill="var(--w8b)"/></pattern>'
             '<linearGradient id="multi" gradientUnits="userSpaceOnUse" x1="190" y1="0" x2="620" y2="0">'
             '<stop offset="0" stop-color="var(--w2)"/><stop offset=".33" stop-color="var(--w4)"/><stop offset=".66" stop-color="var(--w6)"/><stop offset="1" stop-color="var(--w10)"/></linearGradient></defs>']
    strands, terms, signals = [], [], []
    for i, (mid, title, color) in enumerate(mods):
        step = 49 if len(mods) <= 12 else 45
        sy, ty = 262 + i * 7.5, 34 + i * step
        d = f"M190 {sy} H430 C530 {sy} 520 {ty} 612 {ty} H622"
        strands.append(f'<path class="strand" id="st{i}" d="{d}" style="stroke:{color}"/>')
        b = f"{2.2 + i * 0.62:.2f}"
        signals.append(f'<circle class="signal" r="4" style="fill:var(--paper);stroke:var(--ink);stroke-width:1.5" opacity="0">'
                       f'<animateMotion dur="8s" begin="{b}s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.35;1" calcMode="linear"><mpath href="#st{i}"/></animateMotion>'
                       f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.03;.32;.36;1" dur="8s" begin="{b}s" repeatCount="indefinite"/></circle>')
        terms.append(f'<a href="#{mid}" data-i="{i}" aria-label="Module {i+1}: {title}"><rect class="term" x="622" y="{ty-19}" width="360" height="38" rx="4"/>'
                     f'<text x="640" y="{ty+6}"><tspan style="font-variant-numeric:tabular-nums" class="muted">{i+1:>2}</tspan>  {title}</text></a>')
    parts += strands
    for x in (262, 352):
        parts.append(f'<rect x="{x}" y="252" width="10" height="106" rx="3" fill="var(--ink)"/>')
    parts.append('<rect x="20" y="236" width="170" height="138" rx="8" fill="var(--ink)"/>'
                 '<text x="105" y="300" text-anchor="middle" style="fill:var(--paper);font-size:26px;font-weight:700">Model</text>'
                 '<text x="105" y="326" text-anchor="middle" style="fill:var(--paper);font-size:14px;opacity:.75">the part you rent</text>')
    parts.append('<text x="300" y="392" text-anchor="middle" class="muted" style="font-size:14px">the harness: everything else</text>')
    parts += terms + signals + ['</svg>']
    mob = "".join(f'<li><a href="#{m}" data-mod="{m}" class="{"striped" if "stripe" in c else ("multi" if "multi" in c else "")}" '
                  f'style="--wire:{c if c.startswith("var") else "var(--ink)"};--i:{i}"><span>{i+1}. {t}</span><span class="done" aria-hidden="true">✓</span></a></li>'
                  for i, (m, t, c) in enumerate(mods))
    return "\n".join(parts) + '</div><ol class="mobile-index">' + mob + '</ol><div hidden>'


def hero_tokens(cfg):
    """LLM Engineering: the course as a model's streamed completion, one token per week."""
    prompt = htmlmod.escape(cfg["hero_prompt"])
    chips = []
    for i, (mid, label, color, tag) in enumerate(cfg["hero_modules"]):
        chips.append(f'<a class="tok" href="#{mid}" style="--tc:{color};--i:{i}" data-mod="{mid}">'
                     f'<small>{tag}</small><span>{htmlmod.escape(label)}</span><i class="done" aria-hidden="true">✓</i></a>')
    return (f'<div class="token-stream" aria-label="Course map: select a week to open it.">'
            f'<p class="ts-prompt"><span class="ts-role">prompt</span>{prompt}</p>'
            f'<p class="ts-out"><span class="ts-role">completion</span>{"".join(chips)}<span class="caret" aria-hidden="true"></span></p></div>')


def hero_trace(cfg):
    """Agentic AI: the course as one agent run, shown in a trace viewer. Each module is a span."""
    root = htmlmod.escape(cfg["hero_prompt"])
    rows = [f'<div class="tr-row tr-root"><span class="tr-kind">run</span><span class="tr-name"><code>{root}</code></span>'
            f'<span class="tr-lane"><i class="tr-bar" style="--s:0;--l:100;--i:0"></i></span></div>']
    for i, (mid, kind, label, color, start, length) in enumerate(cfg["hero_modules"]):
        rows.append(f'<a class="tr-row" href="#{mid}" data-mod="{mid}" style="--tc:{color}">'
                    f'<span class="tr-kind">{kind}</span><span class="tr-name">{htmlmod.escape(label)}'
                    f'<i class="done" aria-hidden="true"> ✓</i></span>'
                    f'<span class="tr-lane"><i class="tr-bar" style="--s:{start};--l:{length};--i:{i + 1}"></i></span></a>')
    return ('<div class="trace" aria-label="Course map as an agent trace: select a span to open that module.">'
            '<p class="tr-head"><span>Trace</span><span>one span per module</span></p>' + "".join(rows) + '</div>')


def hero_queue(cfg):
    """AI FDE: the course as a work queue, three columns of module cards that turn 'Decided' as you finish."""
    cols = []
    for w, name in enumerate(cfg["weeks"], start=1):
        cards = []
        for i, (mid, week, day, title) in enumerate(cfg["hero_modules"]):
            if week != w:
                continue
            cards.append(f'<a class="q-card" href="#{mid}" data-mod="{mid}" style="--i:{i}"><span class="q-id">M{int(mid[1:]):02d}</span>'
                         f'<span class="q-title">{htmlmod.escape(title)}</span><span class="q-st" aria-hidden="true"></span></a>')
        cols.append(f'<div class="q-col" style="--wc:var(--wk{w})"><h3>Week {w}</h3><p>{htmlmod.escape(name)}</p>'
                    f'<div class="q-cards">{"".join(cards)}</div></div>')
    return '<div class="queue" aria-label="Course map as a work queue: select a card to open that module.">' + "".join(cols) + '</div>'


def hero_day(cfg):
    """Applied AI for Small Business: the course as one working day at the client, a timeline entry per module."""
    rows, week = [], None
    for i, (mid, w, time, event, title) in enumerate(cfg["hero_modules"]):
        if w != week:
            week = w
            rows.append(f'<li class="day-wk" style="--wc:var(--wk{w})" aria-hidden="true"><span>Week {w}: {htmlmod.escape(cfg["weeks"][w - 1])}</span></li>')
        rows.append(f'<li><a class="day-row" href="#{mid}" data-mod="{mid}" style="--wc:var(--wk{w});--i:{i}">'
                    f'<span class="day-t">{htmlmod.escape(time)}</span><span class="day-dot" aria-hidden="true"></span>'
                    f'<span class="day-e"><em>{htmlmod.escape(event)}</em><b><i>Module {mid[1:]}:</i> {htmlmod.escape(title)}</b></span></a></li>')
    return (f'<div class="day" aria-label="Course map as one working day at the client: select an entry to open that module.">'
            f'<p class="day-head"><b>{htmlmod.escape(cfg["hero_title"])}</b><span>each entry is a module</span></p>'
            f'<ol>{"".join(rows)}</ol></div>')


AUDIENCE = {"Employers": "var(--emp)", "SMB clients": "var(--smb)", "Public sector": "var(--pub)", "Private sector": "var(--prv)"}


def hero_matrix(cfg):
    """Proving Ground: projects against the skills each one proves; a row's name gets a tick when you finish it."""
    cols = cfg["matrix_cols"]
    out = ['<div class="mx-table mx-headrow" aria-hidden="true"><span></span>' +
           "".join(f'<span class="mx-colh">{htmlmod.escape(c)}</span>' for c in cols) + '</div>']
    d = 0
    for mid, name, aud, cells in cfg["matrix_rows"]:
        if mid == cfg["matrix_rows"][-2][0]:
            out.append('<p class="mx-sep" aria-hidden="true">Capstones</p>')
        dots = []
        for i in range(len(cols)):
            on = i in cells
            dots.append(f'<span class="mx-cell"><i class="{"on" if on else "off"}"' + (f' style="--d:{d}"' if on else "") + '></i></span>')
            d += on
        label = f'Project {mid[1:]}: {name}, for {aud.lower()}. Proves {", ".join(cols[i] for i in cells)}.'
        out.append(f'<a class="mx-table mx-row" href="#{mid}" data-mod="{mid}" style="--rc:{AUDIENCE[aud]}" aria-label="{htmlmod.escape(label)}">'
                   f'<span class="mx-name">{htmlmod.escape(name)}<small>{htmlmod.escape(aud)}</small></span>{"".join(dots)}</a>')
    key = "".join(f'<span style="--c:{v}">{k}</span>' for k, v in AUDIENCE.items())
    return (f'<div class="mx"><p class="mx-head"><b>{htmlmod.escape(cfg["hero_title"])}</b><span>each row is a project; select one to open it</span></p>'
            + "".join(out) + f'<p class="mx-key">{key}</p></div>')


HEROES = {"loom": hero_loom, "tokens": hero_tokens, "trace": hero_trace, "queue": hero_queue, "day": hero_day, "matrix": hero_matrix}


# ---------------------------------------------------------------- charts
def leaderboard(cfg, stage):
    """Horizontal bar chart of the published Price Is Right results, up to a given week."""
    rows = [r for r in cfg["leaderboard"] if r["week"] <= stage]
    rows = sorted(rows, key=lambda r: -r["error"])
    top = max(r["error"] for r in rows)
    W, rowh, x0, x1 = 540, 28, 210, 460
    H = 40 + rowh * len(rows) + 30
    out = [f'<svg class="chart" viewBox="0 0 {W} {H}" role="img" aria-label="Average prediction error in dollars for each approach, lower is better.">',
           f'<text x="{x0}" y="22" class="muted" style="font-size:14px">average error in dollars, lower is better</text>']
    for i, r in enumerate(rows):
        y = 36 + i * rowh
        w = (x1 - x0) * r["error"] / top
        new = r["week"] == stage
        col = {"baseline": "var(--muted)", "human": "var(--ink)", "nn": "var(--w3)", "frontier": "var(--w1)",
               "finetune": "var(--w7)", "agent": "var(--w8)"}[r["kind"]]
        label = htmlmod.escape(r["name"])
        out.append(f'<g><text x="{x0-10}" y="{y+18}" text-anchor="end" style="font-size:15px{";font-weight:700" if new else ""}">{label}</text>'
                   f'<rect class="bar" x="{x0}" y="{y+3}" width="{w:.1f}" height="{rowh-8}" rx="3" style="fill:{col};opacity:{1 if new else .55}"/>'
                   f'<text x="{x0 + w + 8:.1f}" y="{y+18}" style="font-size:14px;font-variant-numeric:tabular-nums">${r["error"]:.2f}</text></g>')
    out.append('</svg>')
    return "\n".join(out)


# ---------------------------------------------------------------- code highlighting
# Modules can hold plain code in <code class="hl-py">, "hl-sh" or "hl-yaml"; the build colors it.
# The other courses carry hand-highlighted spans, which pass through untouched.
import io, keyword, tokenize

PY_KW = set(keyword.kwlist) | {"match", "case", "self"}


def _wrap(cls, text):
    return f'<span class="{cls}">{htmlmod.escape(text, quote=False)}</span>'


def hl_python(src):
    lines = src.splitlines(keepends=True)
    starts = [0]
    for ln in lines:
        starts.append(starts[-1] + len(ln))
    off = lambda rc: starts[rc[0] - 1] + rc[1]
    out, pos, prev, fdepth, fstart = [], 0, None, 0, None
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
    except (tokenize.TokenError, SyntaxError):
        return htmlmod.escape(src, quote=False)
    FS, FE = getattr(tokenize, "FSTRING_START", -1), getattr(tokenize, "FSTRING_END", -2)
    for t in toks:
        a, b = off(t.start), off(t.end)
        if fdepth:                       # inside an f-string: color it whole at its end
            if t.type == FS:
                fdepth += 1
            elif t.type == FE:
                fdepth -= 1
                if not fdepth:
                    out.append(_wrap("s", src[fstart:b])); pos = b
            continue
        if a > pos:
            out.append(htmlmod.escape(src[pos:a], quote=False))
        text = src[a:b]
        if t.type == FS:
            fdepth, fstart = 1, a
            continue
        if t.type == tokenize.STRING:
            out.append(_wrap("s", text))
        elif t.type == tokenize.COMMENT:
            out.append(_wrap("c", text))
        elif t.type == tokenize.NAME and text in PY_KW:
            out.append(_wrap("k", text))
        elif t.type == tokenize.NAME and prev and prev.string in ("def", "class", "@"):
            out.append(_wrap("f", text))
        elif t.type == tokenize.NUMBER:
            out.append(_wrap("s", text))
        else:
            out.append(htmlmod.escape(text, quote=False))
        pos = max(pos, b)
        if t.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT):
            prev = t
    out.append(htmlmod.escape(src[pos:], quote=False))
    return "".join(out)


def hl_sh(src):
    out = []
    for line in src.splitlines(keepends=True):
        code, hash_, comment = line.partition(" #") if not line.lstrip().startswith("#") else ("", "", line)
        esc = htmlmod.escape(code, quote=False)
        esc = re.sub(r"(&quot;|\"|')(.*?)\1", lambda m: _wrap("s", htmlmod.unescape(m.group(0))), esc)
        out.append(esc + (_wrap("c", (" #" if hash_ else "") + comment.rstrip("\n")) + ("\n" if line.endswith("\n") else "") if comment else ""))
    return "".join(out)


def hl_yaml(src):
    out = []
    for line in src.splitlines(keepends=True):
        m = re.match(r"(\s*)([\w-]+)(:)(.*)", line, re.S)
        if line.lstrip().startswith("#"):
            out.append(_wrap("c", line.rstrip("\n")) + ("\n" if line.endswith("\n") else ""))
        elif m:
            out.append(m.group(1) + _wrap("k", m.group(2)) + m.group(3) + htmlmod.escape(m.group(4), quote=False))
        else:
            out.append(htmlmod.escape(line, quote=False))
    return "".join(out)


HL = {"py": hl_python, "sh": hl_sh, "yaml": hl_yaml}


def highlight(page):
    def one(m):
        lang, body = m.group(1), htmlmod.unescape(m.group(2))
        return "<code>" + HL[lang](body.strip("\n")) + "</code>"
    return re.sub(r'<code class="hl-(py|sh|yaml)">(.*?)</code>', one, page, flags=re.S)


# ---------------------------------------------------------------- "Build it with an agent" kits
# courses/<slug>/agent-kits.md holds, for each module, a brief to give a coding agent, a review prompt
# for a fresh session, and a checklist for the learner. Format:
#   === setup | Title            (the starter AGENTS.md, shown on the start page)
#   === m3 | What you're building
#   --- brief / --- review / --- check   (check: one "- item" per line)
def parse_kits(path):
    kits, cur, part = {}, None, None
    for line in path.read_text().splitlines():
        if line.startswith("=== "):
            key, _, title = line[4:].partition("|")
            cur = kits.setdefault(key.strip(), {"title": title.strip(), "brief": [], "review": [], "check": [], "intro": [], "diagram": []})
            part = "intro"
        elif line.startswith("--- ") and cur is not None:
            part = line[4:].strip()
        elif cur is not None:
            cur[part].append(line)
    for k in kits.values():
        for p in ("brief", "review", "intro"):
            k[p] = "\n".join(k[p]).strip("\n")
        k["check"] = [l[2:].strip() for l in k["check"] if l.startswith("- ")]
        k["diagram"] = parse_diagram(k["diagram"]) if k.get("diagram") else None
    return kits


# ---------------------------------------------------------------- kit system diagrams
# A kit may carry a "--- diagram" section describing the system after that module, on a grid:
#   node <id> <col>,<row> [w=2] [new] | Title | subtitle
#   group <col1>,<row1> <col2>,<row2> | Label          (a dashed boundary around those cells)
#   edge <from> -> <to> [dashed] [| label]
#   caption | One sentence shown under the diagram
# Columns are 230 px apart and rows 108 px; "new" marks what this module adds.
DG_CW, DG_RH, DG_W, DG_H, DG_M = 230, 108, 158, 54, 28


def parse_diagram(lines):
    d = {"nodes": {}, "groups": [], "edges": [], "caption": ""}
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        head, *rest = [p.strip() for p in line.split("|")]
        parts = head.split()
        if parts[0] == "node":
            col, row = (float(x) for x in parts[2].split(","))
            flags = parts[3:]
            span = next((float(f[2:]) for f in flags if f.startswith("w=")), 1)
            d["nodes"][parts[1]] = {"col": col, "row": row, "w": span, "new": "new" in flags,
                                   "title": rest[0] if rest else parts[1], "sub": rest[1] if len(rest) > 1 else ""}
        elif parts[0] == "group":
            (c1, r1), (c2, r2) = ((float(x) for x in p.split(",")) for p in parts[1:3])
            d["groups"].append({"c1": c1, "r1": r1, "c2": c2, "r2": r2, "label": rest[0] if rest else ""})
        elif parts[0] == "edge":
            d["edges"].append({"a": parts[1], "b": parts[3], "dashed": "dashed" in parts[4:], "label": rest[0] if rest else ""})
        elif parts[0] == "caption":
            d["caption"] = rest[0] if rest else ""
    return d


def render_diagram(d, uid, where="", new_color="var(--wire)"):
    esc = lambda t: htmlmod.escape(t, quote=False)
    N = d["nodes"]
    for e in d["edges"]:
        for k in (e["a"], e["b"]):
            if k not in N:
                raise SystemExit(f"{where}: diagram edge names unknown node {k!r}")
    box = lambda n: (DG_M + n["col"] * DG_CW, DG_M + 16 + n["row"] * DG_RH, DG_W + (n["w"] - 1) * DG_CW, DG_H)
    for k, n in N.items():
        x, y, w, h = box(n)
        if len(n["title"]) * 7.2 > w - 10 or len(n["sub"]) * 5.9 > w - 10:
            print(f"     warning: {where}: node {k!r} text may not fit its box")
    W = max(box(n)[0] + box(n)[2] for n in N.values()) + DG_M
    H = max(box(n)[1] + box(n)[3] for n in N.values()) + DG_M + 34
    out = [f'<svg viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="{htmlmod.escape(d["caption"] or "System diagram")}">',
           f'<defs><marker id="kd{uid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
           '<path d="M0 0 L10 5 L0 10z" fill="var(--ink)"/></marker></defs><g style="font-size:13px">']
    for g in d["groups"]:
        x1, y1 = DG_M + g["c1"] * DG_CW - 10, DG_M + 16 + g["r1"] * DG_RH - 24
        x2, y2 = DG_M + g["c2"] * DG_CW + DG_W + 10, DG_M + 16 + g["r2"] * DG_RH + DG_H + 10
        out.append(f'<rect x="{x1:.0f}" y="{y1:.0f}" width="{x2 - x1:.0f}" height="{y2 - y1:.0f}" rx="10" fill="none" '
                   f'stroke="var(--muted)" stroke-dasharray="5 4"/><text x="{x1 + 10:.0f}" y="{y1 + 15:.0f}" class="muted" style="font-size:11px">{esc(g["label"])}</text>')
    labels, lanes = [], {}
    def lane(key):
        lanes[key] = lanes.get(key, -1) + 1
        k = lanes[key]
        return (k + 1) // 2 * (1 if k % 2 else -1) * 10
    halo = 'paint-order:stroke;stroke:var(--surface);stroke-width:4px;stroke-linejoin:round;font-size:11px'
    for e in d["edges"]:
        a, b = N[e["a"]], N[e["b"]]
        ax, ay, aw, ah = box(a); bx, by, bw, bh = box(b)
        if bx >= ax + aw - 1:                      # forward: right side to left side
            x1, y1, x2, y2 = ax + aw, ay + ah / 2, bx, by + bh / 2
            if abs(y1 - y2) < 1:
                p = f"M{x1:.0f} {y1:.0f} H{x2 - 2:.0f}"; lx, ly, anc = (x1 + x2) / 2, y1 - 7, "middle"
            else:
                g = DG_CW - DG_W
                def clear(x):                      # a vertical at x mustn't cut through another box
                    lo, hi = min(y1, y2), max(y1, y2)
                    return not any(o is not a and o is not b and box(o)[0] - 4 < x < box(o)[0] + box(o)[2] + 4
                                   and box(o)[1] < hi and box(o)[1] + box(o)[3] > lo for o in N.values())
                mx = next((x for x in ((x1 + x2) / 2, x2 - g / 2, x1 + g / 2) if clear(x)), (x1 + x2) / 2)
                mx += lane(("gap", round(mx)))
                p = f"M{x1:.0f} {y1:.0f} H{mx:.0f} V{y2:.0f} H{x2 - 2:.0f}"
                lx, ly, anc = mx + 6, (y1 + y2) / 2 + 4, "start"
        elif abs(ay - by) < 1:                     # backward on the same row: over the top
            x1, x2, yt = ax + aw / 2, bx + bw / 2, ay - 20 + lane(("top", round(ay)))
            p = f"M{x1:.0f} {ay:.0f} V{yt:.0f} H{x2:.0f} V{by - 2:.0f}"
            lx, ly, anc = (x1 + x2) / 2, yt - 5, "middle"
        elif ax >= bx + bw - 1:                    # backward across rows: along the bottom of the lower one
            x1, y1, x2, y2 = ax + aw / 2, ay + ah, bx + bw / 2, by + bh
            yb = max(y1, y2) + 20 + lane(("bottom", round(max(y1, y2))))
            p = f"M{x1:.0f} {y1:.0f} V{yb:.0f} H{x2:.0f} V{y2 + 2:.0f}"
            lx, ly, anc = (x1 + x2) / 2, yb - 5, "middle"
        else:                                      # same columns: vertical, pairs side by side
            cx = (max(ax, bx) + min(ax + aw, bx + bw)) / 2 + (12 if by > ay else -12)
            if by > ay:
                p = f"M{cx:.0f} {ay + ah:.0f} V{by - 2:.0f}"; ly = (ay + ah + by) / 2 + 4
            else:
                p = f"M{cx:.0f} {ay:.0f} V{by + bh + 2:.0f}"; ly = (by + bh + ay) / 2 + 4
            lx, anc = (cx + 6, "start") if by > ay else (cx - 6, "end")
        dash = ' stroke-dasharray="5 4"' if e["dashed"] else ""
        out.append(f'<path d="{p}" class="ln"{dash} marker-end="url(#kd{uid})"/>')
        if e["label"]:
            labels.append(f'<text x="{lx:.0f}" y="{ly:.0f}" text-anchor="{anc}" class="muted" style="{halo}">{esc(e["label"])}</text>')
    for n in N.values():
        x, y, w, h = box(n)
        style = f' style="stroke:{new_color};stroke-width:2.5;fill:color-mix(in srgb,{new_color} 10%,var(--paper))"' if n["new"] else ""
        out.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="6" class="box"{style}/>')
        ty = y + (h / 2 + 5 if not n["sub"] else h / 2 - 3)
        out.append(f'<text x="{x + w / 2:.0f}" y="{ty:.0f}" text-anchor="middle" style="font-weight:600">{esc(n["title"])}</text>')
        if n["sub"]:
            out.append(f'<text x="{x + w / 2:.0f}" y="{ty + 16:.0f}" text-anchor="middle" class="muted" style="font-size:11px">{esc(n["sub"])}</text>')
    out += labels
    if any(n["new"] for n in N.values()):
        out.append(f'<rect x="{DG_M:.0f}" y="{H - 26:.0f}" width="14" height="10" rx="2" style="stroke:{new_color};stroke-width:2;fill:color-mix(in srgb,{new_color} 10%,var(--paper))"/>'
                   f'<text x="{DG_M + 20:.0f}" y="{H - 17:.0f}" class="muted" style="font-size:11px">New in this module</text>')
    out.append("</g></svg>")
    cap = f'<figcaption>{esc(d["caption"])}</figcaption>' if d["caption"] else ""
    return '<figure class="diagram">' + "".join(out) + cap + "</figure>"


def code_block(caption, text):
    return (f'<figure class="code kit-code"><figcaption>{caption}</figcaption>'
            f'<pre class="wrap"><code>{htmlmod.escape(text, quote=False)}</code></pre></figure>')


def render_kit(slug, mid, kit, wire):
    checks = "".join(f'<li><label><input type="checkbox" data-key="kit:{slug}:{mid}:{i}"> {htmlmod.escape(c, quote=False)}</label></li>'
                     for i, c in enumerate(kit["check"]))
    return (f'<section class="agent-kit" style="--wire:{wire}"><h2>Build it with an agent</h2>'
            f'<p class="kit-what">{htmlmod.escape(kit["title"], quote=False)}</p>'
            + "".join(f'<p class="kit-intro">{p}</p>' for p in kit["intro"].split("\n\n") if p.strip())
            + (f'<h3 class="kit-diagram-h">How it fits together</h3>' + render_diagram(kit["diagram"], f"{slug}-{mid}", f"{slug} {mid}",
                           "var(--kd-new)" if wire in ("var(--w0)", "var(--w9)", "var(--w11)") else "var(--wire)") if kit.get("diagram") else "")
            + f'<ol class="kit-steps"><li>Save the brief in your repo as <code>docs/briefs/{mid}.md</code>.</li>'
            f'<li>In a fresh session, ask your agent: <em>"Read docs/briefs/{mid}.md and plan it."</em> Read the plan and correct it.</li>'
            f'<li>Tell it to build the plan. Then review the result in another fresh session, and check the list below yourself.</li></ol>'
            + code_block(f"docs/briefs/{mid}.md: the brief", kit["brief"])
            + '<details class="kit-more"><summary>Review prompt, for a fresh session afterwards</summary>'
            + code_block("Review prompt", kit["review"]) + '</details>'
            + f'<div class="kit-check"><h3>Check it yourself before you trust it</h3><ul class="check">{checks}</ul></div></section>')


def render_setup(slug, kit):
    return ('<section class="agent-kit kit-setup"><h2>Building with a coding agent</h2>'
            + "".join(f"<p>{p}</p>" for p in kit["intro"].split("\n\n") if p.strip())
            + code_block("AGENTS.md: put this at the root of your repo", kit["brief"]) + '</section>')


def insert_kits(body, slug, folder):
    path = folder / "agent-kits.md"
    if not path.exists():
        return body
    kits = parse_kits(path)
    for mid, kit in kits.items():
        if mid == "setup":
            m = re.search(r'<section class="module" id="start"', body)
            foot = body.find('<div class="mod-foot">', m.start())
            body = body[:foot] + render_setup(slug, kit) + "\n" + body[foot:]
            continue
        m = re.search(rf'<section class="module" id="{mid}" data-title="[^"]+" data-wire="([^"]+)"', body)
        assert m, f"{slug}: no module {mid} for its agent kit"
        nxt = body.find('<section class="module"', m.end())
        end = nxt if nxt > 0 else len(body)
        at = body.find('<div class="takeaways">', m.end(), end)
        if at < 0:                                   # no takeaways (a capstone): put it before the module's footer
            at = body.rfind('<div class="mod-foot">', m.end(), end)
        assert at > 0, f"{slug} {mid}: nowhere to put the kit"
        body = body[:at] + render_kit(slug, mid, kit, m.group(1)) + "\n\n" + body[at:]
    return body


# ---------------------------------------------------------------- prompt library (one reference page per course)
# Collects every prompt from the lessons' code figures (system prompts, instructions, templates, graders,
# example task prompts, agent files) and from agent-kits.md (briefs and review prompts), grouped by module.
PROMPT_NAME = re.compile(r"(PROMPT|SYSTEM|INSTRUCTION|BRIEF|RUBRIC|TEMPLATE|PERSONA|CRITIC|JUDGE|GRADER)", re.I)
PROMPT_KW = {"system", "instructions", "system_prompt", "prompt", "system_message", "developer"}
PROMPT_ONE = {"system": "System prompt", "template": "Template", "grader": "Grader", "task": "Task prompt",
              "file": "Agent file", "brief": "Agent brief", "review": "Review prompt"}
PROMPT_KINDS = [("system", "System prompts"), ("template", "Templates"), ("grader", "Graders and judges"),
                ("task", "Task prompts"), ("file", "Agent files"), ("brief", "Agent briefs"), ("review", "Review prompts")]


def _strval(node, top=True):
    """A string literal, f-string or concatenation as text, with expressions shown as {placeholders}."""
    import ast
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else "{" + ast.unparse(v.value) + "}" for v in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        a, b = _strval(node.left, False), _strval(node.right, False)
        if a is None or b is None:
            return None
        r = a + b
        return None if top and not re.sub(r"\{[^}]*\}", "", r).strip() else r
    if not top:
        return "{" + ast.unparse(node) + "}"
    return None


def _prompts_in_code(code):
    import ast
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None
    hits = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and PROMPT_NAME.search(n.targets[0].id):
            v = _strval(n.value)
            if v and len(v.strip()) > 25 and not v.startswith("{"):
                hits.append((n.targets[0].id, v))
        elif isinstance(n, ast.Call):
            who = next((k.value.value for k in n.keywords if k.arg == "name" and isinstance(k.value, ast.Constant)), None)
            for k in n.keywords:
                v = _strval(k.value) if k.arg in PROMPT_KW else None
                if v and len(v.strip()) > 25 and not v.startswith("{"):
                    hits.append((f'{k.arg} for "{who}"' if who else k.arg, v))
        elif isinstance(n, ast.Dict):
            keys = [k.value if isinstance(k, ast.Constant) else None for k in n.keys]
            if "role" in keys and "content" in keys:
                role, v = _strval(n.values[keys.index("role")]), _strval(n.values[keys.index("content")])
                if v and len(v.strip()) > 25 and role in ("system", "developer", "user") and not v.startswith("{"):
                    hits.append((f"{role} message", v))
    return hits


def _prompt_kind(name, text, cap):
    low = (name + " " + cap).lower()
    if re.search(r"judge|grader|rubric|critic", low) or re.match(r"\s*you are judging", text, re.I):
        return "grader"
    if name == "user message" or name.split(" ")[0] == "prompt":
        return "template" if re.search(r"\{[A-Za-z_][^}]*\}", text) else "task"
    if re.search(r"template", low) or (re.search(r"\{[A-Za-z_][^}]*\}", text) and not re.search(r"system|instruction", low)):
        return "template"
    return "system"


def _plain(s):
    return htmlmod.unescape(re.sub(r"<[^>]+>", "", s))


def prompt_library(slug, folder, body, kits):
    groups, seen = [], {}
    mods = list(re.finditer(r'<section class="module" id="([^"]+)" data-title="([^"]+)"', body))
    for i, m in enumerate(mods):
        sid, title = m.group(1), _plain(m.group(2))
        if sid == "prompts":
            continue
        chunk = body[m.start(): mods[i + 1].start() if i + 1 < len(mods) else len(body)]
        num = re.match(r"m(\d+)$", sid)
        head = (num.group(1) + ". " if num else "") + ("Start here" if sid == "start" else title)
        items = []
        for fm in re.finditer(r'<figure class="code[^"]*">\s*<figcaption>(.*?)</figcaption>(.*?)</figure>', chunk, re.S):
            cap, code = _plain(fm.group(1)).strip(), _plain(fm.group(2))
            hits = _prompts_in_code(code)
            if hits is None:
                hits = [("file", code.strip("\n"))] if re.search(r"AGENTS\.md|CLAUDE\.md|\bprompt\b|\bbrief\b|rubric", cap, re.I) else []
            for name, text in hits:
                kind = "file" if name == "file" else _prompt_kind(name, text, cap)
                key = text.strip()
                if key in seen:
                    seen[key]["also"].append(head)
                    continue
                where = cap.split(":")[0].strip()
                where = where if re.search(r"\.\w{1,5}\b", where) else "“" + where + "”"
                label = where if name == "file" else f"{name} in {where}"
                it = {"kind": kind, "label": label, "cap": cap, "text": text.strip("\n"), "sid": sid, "also": []}
                seen[key] = it
                items.append(it)
        kit = kits.get(sid if sid != "start" else "setup")
        if kit:
            if sid == "start":
                items.append({"kind": "file", "label": "AGENTS.md for your repo", "cap": "AGENTS.md: put this at the root of your repo", "text": kit["brief"], "sid": sid, "also": []})
            else:
                if kit["brief"]:
                    items.append({"kind": "brief", "label": f'Agent brief: {kit["title"]}', "cap": f"docs/briefs/{sid}.md", "text": kit["brief"], "sid": sid, "also": []})
                if kit["review"]:
                    items.append({"kind": "review", "label": f'Review prompt: {kit["title"]}', "cap": "Review prompt: run it in a fresh session after the build", "text": kit["review"], "sid": sid, "also": []})
        if items:
            groups.append((sid, head, items))
    total = sum(len(g[2]) for g in groups)
    if not total:
        return ""
    counts = {k: sum(1 for g in groups for it in g[2] if it["kind"] == k) for k, _ in PROMPT_KINDS}
    names = dict(PROMPT_KINDS)
    chips = "".join(f'<button type="button" class="pl-chip" data-kind="{k}" aria-pressed="false">{n} <span>{counts[k]}</span></button>'
                    for k, n in PROMPT_KINDS if counts[k])
    out = ['<section class="module" id="prompts" data-title="Prompt library" data-wire="var(--w0)" data-group="Reference">',
           '<div class="wire-band" style="--wire:var(--w0)"></div>',
           '<header class="mod-head"><p class="mod-num">Reference</p><h1>Prompt library</h1>',
           f'<p class="lede">Every prompt in this course in one place: {total} in all, from the lessons\' code and the agent kits, '
           'grouped by module and labeled with where each one comes from. Placeholders in braces, such as <code>{claim}</code>, '
           'are filled in by the code at run time.</p></header>',
           f'<div class="pl-filter" role="group" aria-label="Show one kind of prompt"><button type="button" class="pl-chip" data-kind="" aria-pressed="true">All <span>{total}</span></button>{chips}</div>']
    for sid, head, items in groups:
        out.append(f'<div class="pl-group"><h2><a href="#{sid}">{htmlmod.escape(head, quote=False)}</a></h2>')
        for it in items:
            also = (f'<p class="pl-src">Also used in {", ".join(htmlmod.escape(a, quote=False) for a in it["also"])}.</p>' if it["also"] else "")
            out.append(f'<div class="pl-item" data-kind="{it["kind"]}"><h3>{htmlmod.escape(it["label"], quote=False)} '
                       f'<span class="pl-tag">{PROMPT_ONE[it["kind"]]}</span></h3>'
                       + also + code_block(htmlmod.escape(it["cap"], quote=False), it["text"]) + '</div>')
        out.append('</div>')
    out.append('<div class="mod-foot"></div></section>')
    out.append("""<script>(function(){var s=document.getElementById('prompts');if(!s)return;
s.querySelectorAll('.pl-chip').forEach(function(b){b.addEventListener('click',function(){var k=b.dataset.kind;
s.querySelectorAll('.pl-chip').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false');});
s.querySelectorAll('.pl-item').forEach(function(it){it.hidden=!!k&&it.dataset.kind!==k;});
s.querySelectorAll('.pl-group').forEach(function(g){g.hidden=!g.querySelector('.pl-item:not([hidden])');});});});})();</script>""")
    return "\n".join(out)


# ---------------------------------------------------------------- retention: recall cards and mixed reviews
# courses/<slug>/cards.md holds recall cards for the Review page's spaced-repetition deck:
#   === m3
#   Q: question       (backticks become <code>)
#   A: answer
import hashlib


def inline_md(s):
    s = htmlmod.escape(s.strip(), quote=False)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)


def parse_cards(slug, folder):
    path = folder / "cards.md"
    if not path.exists():
        return []
    cards, mid, q = [], None, None
    for line in path.read_text().splitlines():
        if line.startswith("=== "):
            mid = line[4:].strip()
        elif line.startswith("Q: "):
            q = line[3:]
        elif line.startswith("A: ") and q is not None:
            cid = f"{slug}:{mid}:" + hashlib.sha1(q.strip().encode()).hexdigest()[:8]
            cards.append({"id": cid, "c": slug, "m": mid, "q": inline_md(q), "a": inline_md(line[3:])})
            q = None
    ids = [c["id"] for c in cards]
    assert len(ids) == len(set(ids)), f"{slug}: duplicate card"
    return cards


def module_sections(body):
    """(id, title, wire, group, start, end, has_quiz) for each core module, in page order."""
    heads = list(re.finditer(r'<section class="module" id="([^"]+)" data-title="([^"]+)" data-wire="([^"]+)"([^>]*)>', body))
    out = []
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
        if not re.match(r"m\d+$", m.group(1)):
            continue
        grp = re.search(r'data-group="([^"]+)"', m.group(4)).group(1)
        wire = "stripe" if "data-stripe" in m.group(4) else m.group(3)
        out.append((m.group(1), m.group(2), wire, grp, m.start(), end, 'class="quiz"' in body[m.start():end]))
    return out


def insert_retention(body, slug, cards):
    """Before each module's footer: a note about its recall cards, and at the end of each section
    a mixed review drawn from every module so far (when at least two new quizzes have arrived since the last one)."""
    mods = module_sections(body)
    counts = {}
    for c in cards:
        counts[c["m"]] = counts.get(c["m"], 0) + 1
    since, seen, inserts = 0, [], []
    for i, (mid, title, wire, grp, start, end, quiz) in enumerate(mods):
        seen.append((mid, wire))
        since += quiz
        block = ""
        last_in_group = i + 1 == len(mods) or mods[i + 1][3] != grp
        if last_in_group and since >= 2 and sum(1 for m in mods[:i + 1] if m[6]) >= 3:
            strip = "".join(f'<i class="stripe" title="Module {m[1:]}"></i>' if w == "stripe" else
                            f'<i style="--c:{w}" title="Module {m[1:]}"></i>' for m, w in seen)
            first = mods[0][0][1:]
            block += (f'<section class="mixed-review" data-upto="{mid}" aria-labelledby="mx-{mid}">'
                      f'<h2 id="mx-{mid}">Mixed review</h2>'
                      f'<div class="mx-strip" aria-hidden="true">{strip}</div>'
                      f'<p>Six questions from Modules {first} to {mid[1:]}, shuffled together and weighted toward the ones you missed before. '
                      f'You won\'t know which module a question comes from until you answer it.</p>'
                      f'<div class="mx-box"></div>'
                      f'<p class="mx-foot"><span class="mx-score" aria-live="polite"></span><button type="button" class="mx-again">Deal a new set</button></p>'
                      f'</section>\n')
            since = 0
        if counts.get(mid):
            block += (f'<p class="deck-note">Marking this module complete adds its {counts[mid]} recall cards to your '
                      f'<a href="../review/">review deck</a>, which brings each one back just as you\'re about to forget it.</p>\n')
        if block:
            foot = body.rfind('<div class="mod-foot">', start, end)
            assert foot > 0, f"{slug} {mid}: no footer"
            inserts.append((foot, block))
    for at, block in sorted(inserts, reverse=True):
        body = body[:at] + block + body[at:]
    return body


def quiz_bank(slug, body):
    """Every module quiz question, for the Review page's mixed quiz."""
    out = []
    for mid, title, wire, grp, start, end, quiz in module_sections(body):
        sec = body[start:end]
        for i, q in enumerate(re.finditer(r'<div class="q" data-correct="(\d+)">(.*?)<p class="q-why">(.*?)</p></div>', sec, re.S)):
            prompt = re.search(r'<p class="q-prompt">(.*?)</p>', q.group(2), re.S).group(1)
            opts = re.findall(r'<button>(.*?)</button>', q.group(2), re.S)
            out.append({"id": f"{mid}:{i}", "c": slug, "m": mid, "p": prompt, "o": opts, "k": int(q.group(1)), "w": q.group(3)})
    return out


# ---------------------------------------------------------------- page assembly
attr_re = re.compile(r'\s(fill|stroke|stop-color)="((?:var|color-mix)\([^"]*\))"')


def fix_tag(m):
    """CSS variables are unreliable in SVG presentation attributes; move them into style."""
    tag = m.group(0)
    moved = attr_re.findall(tag)
    if not moved:
        return tag
    tag = attr_re.sub('', tag)
    decl = ";".join(f"{k}:{v}" for k, v in moved)
    if ' style="' in tag:
        return tag.replace(' style="', f' style="{decl};', 1)
    return re.sub(r'(/?>)$', f' style="{decl}"\\1', tag)


def build_course(folder):
    cfg = json.loads((folder / "course.json").read_text())
    body = "".join((folder / f).read_text() for f in sorted(p.name for p in folder.glob("m*.html")))
    kits_all = parse_kits(folder / "agent-kits.md") if (folder / "agent-kits.md").exists() else {}
    library = prompt_library(cfg["slug"], folder, body, kits_all)
    body = insert_kits(body, cfg["slug"], folder)
    cards = parse_cards(cfg["slug"], folder)
    bank = quiz_bank(cfg["slug"], body)
    body = insert_retention(body, cfg["slug"], cards)
    body += library
    head = (ENGINE / "head.html").read_text()
    css = (folder / "course.css").read_text() if (folder / "course.css").exists() else ""
    css += f"\n:root{{--kd-new:{cfg['accent']}}}"
    public = {k: cfg[k] for k in ("slug", "title", "storage")}
    for k, v in {"{{TITLE}}": cfg["title"], "{{SHORT}}": cfg["short"], "{{KIND}}": cfg["kind"],
                 "{{SUBTITLE}}": cfg["subtitle"], "{{COURSE_CSS}}": css,
                 "{{COURSE_JSON}}": json.dumps(public),
                 "{{ICONS}}": icon_links(cfg["slug"] if (ROOT / "assets" / "icons" / f"{cfg['slug']}.svg").exists() else "hub", "../")}.items():
        head = head.replace(k, v)
    mixed = "<script>\n" + (ENGINE / "mixed.js").read_text() + "</script>\n"
    page = highlight(head + body + mixed + (ENGINE / "tail.html").read_text())
    if (folder / "sims.js").exists():          # hands-on simulators: shared toolkit, then the course's own
        js = (ENGINE / "sims.js").read_text() + "\n" + (folder / "sims.js").read_text()
        page = page.replace("</body>", "<script>\n" + js + "\n</script>\n</body>", 1)

    # static navigation from the sections themselves
    secs = re.findall(r'<section class="module" id="([^"]+)" data-title="([^"]+)" data-wire="([^"]+)"([^>]*)>', page)
    nav, last = [], None
    for sid, title, wire, rest in secs:
        grp = re.search(r'data-group="([^"]+)"', rest).group(1)
        cls = "striped" if "data-stripe" in rest else ("multi" if "data-multi" in rest else "")
        if not re.match(r"m\d+$", sid):
            cls = (cls + " ref").strip()
        if grp != last:
            nav.append(f'<li class="grp" aria-hidden="true">{grp}</li>')
            last = grp
        num = re.match(r"m(\d+)$", sid)
        label = (num.group(1) + ". " if num else "") + title
        nav.append(f'<li><a href="#{sid}" data-mod="{sid}" class="{cls}" style="--wire:{wire}"><span>{label}</span>'
                   f'<span class="done" aria-hidden="true">✓</span></a></li>')
    page = page.replace("{{NAV}}", "".join(nav))
    page = page.replace("{{HERO}}", HEROES[cfg["hero"]](cfg))
    page = re.sub(r"\{\{LEADERBOARD:(\d+)\}\}", lambda m: leaderboard(cfg, int(m.group(1))), page)

    # diagrams: drawable connector lines, swipe on phones
    page = re.sub(r'<figure class="diagram">.*?</figure>',
                  lambda m: re.sub(r'<(path|line)((?:(?!>).)*?class="ln")', r'<\1 pathLength="1"\2', m.group(0)), page, flags=re.S)
    page = re.sub(r'(<figure class="diagram">)\s*(<svg.*?</svg>)',
                  r'\1\n<p class="diagram-hint">Swipe sideways to see the whole diagram.</p><div class="diagram-scroll">\2</div>', page, flags=re.S)
    page = re.sub(r'<(?:rect|circle|path|stop|line|ellipse|polygon|text)\b[^>]*>', fix_tag, page)

    out = SITE / cfg["slug"] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page)
    # courses/<slug>/starter/<name>/ becomes a download at site/<slug>/<name>.zip
    for kit in sorted((folder / "starter").glob("*/")) if (folder / "starter").is_dir() else []:
        zpath = out.parent / f"{kit.name}.zip"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(kit.rglob("*")):
                rel = f.relative_to(kit.parent)
                if f.is_dir() or any(p in SKIP_IN_ZIP for p in rel.parts):
                    continue
                info = zipfile.ZipInfo(str(rel), date_time=(2026, 1, 1, 0, 0, 0))
                info.external_attr = (0o755 if os.access(f, os.X_OK) else 0o644) << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, f.read_bytes())
        print(f"     download: {zpath.relative_to(ROOT)}")
    core = len([s for s in secs if re.match(r"m\d+$", s[0])])
    print(f"  {out.relative_to(ROOT)}  {len(page):,} bytes, {core} modules")
    print(f"     {len(cards)} recall cards, {len(bank)} quiz questions, {page.count('class=\"mixed-review\"')} mixed reviews")
    return cfg, core, [(s[0], s[1]) for s in secs if re.match(r"m\d+$", s[0])], cards, bank


def icon_links(name, prefix):
    """Favicon tags for one page; the files come from assets/icons/ (see make_icons.py there)."""
    return (f'<link rel="icon" href="{prefix}assets/icons/{name}-32.png" sizes="32x32" type="image/png">\n'
            f'<link rel="icon" href="{prefix}assets/icons/{name}.svg" type="image/svg+xml">\n'
            f'<link rel="apple-touch-icon" href="{prefix}assets/icons/{name}-180.png">')


def copy_icons():
    out = SITE / "assets" / "icons"
    out.mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "assets" / "icons").iterdir():
        if f.suffix in (".svg", ".png"):
            (out / f.name).write_bytes(f.read_bytes())


def build_hub(courses):
    tpl = (ROOT / "hub" / "index.html").read_text()
    data = [{"slug": c["slug"], "title": c["title"], "storage": c["storage"], "modules": n,
             "titles": dict(titles), "cards": {m: sum(1 for x in cards if x["m"] == m) for m, _ in titles}}
            for c, n, titles, cards, bank in courses]
    cards = []
    for c, n, *_ in courses:
        cards.append(f'<li class="course" data-slug="{c["slug"]}" style="--accent:{c["accent"]}">'
                     f'<a href="{c["slug"]}/"><span class="motif motif-{c["hero"]}" aria-hidden="true">{c["motif"]}</span>'
                     f'<span class="c-body"><b>{c["title"]}</b><span class="c-blurb">{c["blurb"]}</span>'
                     f'<span class="c-meta">{n} modules · {c["time"]}</span>'
                     f'<span class="c-prog"><i></i></span><span class="c-status"></span></span></a></li>')
    page = tpl.replace("{{CARDS}}", "".join(cards)).replace("{{COURSES_JSON}}", json.dumps(data)).replace("{{ICONS}}", icon_links("hub", ""))
    (SITE / "index.html").write_text(page)
    (SITE / ".nojekyll").write_text("")
    print(f"  site/index.html  hub with {len(courses)} courses")


def build_review(courses):
    """site/review/: the spaced-repetition deck and a mixed quiz across every course."""
    label = lambda mid, title: title if re.match(r"Week \d", title) else f"Module {mid[1:]}: {title}"
    data = {"courses": [{"slug": c["slug"], "title": c["title"], "storage": c["storage"], "accent": c["accent"],
                         "modules": [{"id": m, "label": label(m, t)} for m, t in titles]} for c, n, titles, cards, bank in courses],
            "cards": [x for *_, cards, bank in courses for x in cards],
            "quiz": [x for *_, cards, bank in courses for x in bank]}
    page = (ROOT / "hub" / "review.html").read_text()
    page = page.replace("{{ICONS}}", icon_links("review", "../"))
    page = page.replace("{{MIXED_JS}}", (ENGINE / "mixed.js").read_text())
    page = page.replace("{{DATA}}", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    out = SITE / "review" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page)
    print(f"  site/review/index.html  {len(data['cards'])} cards, {len(data['quiz'])} quiz questions")


if __name__ == "__main__":
    folders = sorted(p for p in (ROOT / "courses").iterdir() if (p / "course.json").exists())
    order = {"llm-engineering": 0, "agents": 1, "harness-engineering": 2, "ai-fde": 3, "smb-ai": 4, "projects": 5}
    folders.sort(key=lambda p: order.get(p.name, 9))
    import sys
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None   # quick rebuild of one course
    if only:
        folders = [f for f in folders if f.name == only]
    print("Building courses:")
    built = [build_course(f) for f in folders]
    copy_icons()
    if not only:
        build_hub(built)
        build_review(built)
