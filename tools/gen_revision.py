"""Builds _pages/resource-revision-booklet.html, the web version of the revision booklet.

The source of truth is the pair of LaTeX files in tools/revision/ (revision-booklet.tex
compiles to files/revision-booklet.pdf, the only PDF on the site: the solutions are
web-only on purpose, so students come to the page for them). This script parses them: sections become parts, each
top-level \\item becomes a card with its solution behind a click, sub-items keep their
(a), (b) labels, \\shorthint and \\answer become muted notes, and every pgfplots graph
is redrawn as an inline SVG coloured with the site tokens (so it follows dark mode).

Before anything is written, check() re-derives the numeric and symbolic answers of the
solutions with sympy; a wrong answer aborts the build. Questions and solutions must have
the same numbering, part by part.

To change an exercise: edit the .tex in tools/revision/, recompile the questions PDF if
the statements changed, then run
    pip install sympy && python tools/gen_revision.py
Do not edit the generated HTML.
"""
import html
import math
import os
import re
import sys

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC_Q = os.path.join(HERE, "revision", "revision-booklet.tex")
SRC_S = os.path.join(HERE, "revision", "revision-booklet-solutions.tex")
OUT = os.path.join(ROOT, "_pages", "resource-revision-booklet.html")

# Notes on the site that cover the theory behind a part (by part number).
THEORY = {
    1: [("Fractions and exponents", "/resources/fractions-exponents/")],
    4: [("Fractions and exponents", "/resources/fractions-exponents/")],
    5: [("Derivatives: a refresher", "/resources/derivatives/"),
        ("derivatives practice", "/resources/derivatives-warmup/")],
    6: [("Derivatives: a refresher", "/resources/derivatives/")],
    7: [("Partial derivatives", "/resources/partial-derivatives/")],
}

# ==========================================================================
# LaTeX reading
# ==========================================================================

def strip_comments(s):
    return re.sub(r"(?<!\\)%.*", "", s)


def read_group(s, i, open_="{", close="}"):
    """s[i] is an opening delimiter; return (inner text, index after the closing one)."""
    if s[i] != open_:
        raise ValueError("expected %r at: %s" % (open_, s[i:i + 60]))
    depth, j = 0, i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == open_:
            depth += 1
        elif c == close:
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1
    raise ValueError("unbalanced group at: " + s[i:i + 60])


BEGIN_END = re.compile(r"\\(begin|end)\{([^}]+)\}")


def env_end(s, i, name):
    """i is just inside \\begin{name}; return (start of \\end{name}, index after it)."""
    depth = 1
    for m in BEGIN_END.finditer(s, i):
        if m.group(2) != name:
            continue
        depth += 1 if m.group(1) == "begin" else -1
        if depth == 0:
            return m.start(), m.end()
    raise ValueError("no \\end{%s} after: %s" % (name, s[i:i + 60]))


def split_items(s):
    """Split the inside of a list at its own \\item tokens (not those of nested lists)."""
    parts, depth, last = [], 0, None
    for m in re.finditer(r"\\begin\{[^}]+\}|\\end\{[^}]+\}|\\item\b", s):
        t = m.group(0)
        if t.startswith("\\begin"):
            depth += 1
        elif t.startswith("\\end"):
            depth -= 1
        elif depth == 0:
            if last is not None:
                parts.append(s[last:m.start()])
            last = m.end()
    if last is not None:
        parts.append(s[last:])
    return parts


def parse_doc(path):
    s = strip_comments(open(path, encoding="utf-8").read())
    a = s.index(r"\begin{document}") + len(r"\begin{document}")
    body = s[a:s.index(r"\end{document}")]
    chunks = re.split(r"\\section\{([^}]*)\}", body)
    parts = []
    for k in range(1, len(chunks), 2):
        title, content = chunks[k], chunks[k + 1]
        i = content.index(r"\begin{enumerate}")
        j = i + len(r"\begin{enumerate}")
        start = 1
        m = re.match(r"\s*\[start=(\d+)\]", content[j:])
        if m:
            start = int(m.group(1))
            j += m.end()
        e, _ = env_end(content, j, "enumerate")
        items = split_items(content[j:e])
        parts.append(dict(title=title.strip(), note=content[:i], start=start,
                          items={start + n: it for n, it in enumerate(items)}))
    return s, parts


# ==========================================================================
# LaTeX to HTML
# ==========================================================================

def tex_math(m):
    m = m.replace(r"\text{\euro}", r"\text{€}").replace(r"\euro", r"\text{€}")
    return html.escape(re.sub(r"\s+", " ", m).strip(), quote=False)


def inline(s):
    """Running text with $...$ maths to HTML; maths stays TeX for MathJax."""
    out, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c == "$":
            j = s.index("$", i + 1)
            out.append(r"\( " + tex_math(s[i + 1:j]) + r" \)")
            i = j + 1
        elif c == "\\":
            m = re.compile(r"\\([A-Za-z]+|.)").match(s, i)
            name, i = m.group(1), m.end()
            if name in ("textbf", "emph", "texttt"):
                arg, i = read_group(s, i)
                tag = {"textbf": "strong", "emph": "em", "texttt": "code"}[name]
                out.append("<%s>%s</%s>" % (tag, inline(arg), tag))
            elif name == "euro":
                out.append("€")
            elif name == "\\":
                out.append("<br>")
            elif name in ("quad", "qquad"):
                out.append("&emsp;")
            elif name == ",":
                out.append("&thinsp;")
            elif name == " ":
                out.append(" ")
            elif name == "%":
                out.append("%")
            elif name in ("noindent", "small", "footnotesize", "scriptsize", "par", "smallskip"):
                pass
            elif name in ("color", "vspace"):
                _, i = read_group(s, i)
            else:
                raise ValueError("unhandled command \\%s in: %s" % (name, s[:90]))
        elif c in "{}":
            i += 1
        elif s.startswith("``", i):
            out.append("“")
            i += 2
        elif s.startswith("''", i):
            out.append("”")
            i += 2
        elif c == "~":
            out.append("&nbsp;")
            i += 1
        else:
            out.append(html.escape(c, quote=False))
            i += 1
    return re.sub(r"\s+", " ", "".join(out)).strip()


def paragraphs(t):
    return ["<p>%s</p>" % inline(p) for p in re.split(r"\n\s*\n", t) if inline(p)]


BLOCK = re.compile(r"\\begin\{(multicols|enumerate|center)\}|\\shorthint\{|\\answer\{|\\\[")


def render_blocks(s):
    out, buf, i = [], [], 0

    def flush():
        out.extend(paragraphs("".join(buf)))
        buf.clear()

    while True:
        m = BLOCK.search(s, i)
        if not m:
            buf.append(s[i:])
            break
        buf.append(s[i:m.start()])
        flush()
        tok = m.group(0)
        if tok.startswith("\\begin"):
            name, j = m.group(1), m.end()
            if name == "multicols":
                cols, j = read_group(s, j)
                e, i = env_end(s, j, "multicols")
                inner = s[j:e]
                k = inner.index(r"\begin{enumerate}")
                kk = k + len(r"\begin{enumerate}")
                e2, a2 = env_end(inner, kk, "enumerate")
                if inner[:k].strip() or inner[a2:].strip():
                    raise ValueError("text around a list inside multicols: " + inner[:80])
                out.append(render_sublist(inner[kk:e2], int(cols)))
            elif name == "enumerate":
                e, i = env_end(s, j, "enumerate")
                out.append(render_sublist(s[j:e], 1))
            else:
                e, i = env_end(s, j, "center")
                out.append(render_figure(s[j:e]))
        elif tok == "\\shorthint{":
            content, i = read_group(s, m.end() - 1)
            out.append('<p class="practice-instruction">%s</p>' % inline(content))
        elif tok == "\\answer{":
            content, i = read_group(s, m.end() - 1)
            out.append('<p class="practice-tip">%s</p>' % inline(content))
        else:
            j = s.index("\\]", m.end())
            out.append('<div class="math-display">\\[ %s \\]</div>' % tex_math(s[m.end():j]))
            i = j + 2
    flush()
    return "\n".join(out)


def render_sublist(content, cols):
    lis = []
    for n, it in enumerate(split_items(content)):
        lis.append('<li><span class="rb-l">(%s)</span><div class="rb-c">%s</div></li>'
                   % ("abcdefghijklmnop"[n], render_blocks(it)))
    return '<ol class="rb-sub rb-cols-%d">%s</ol>' % (cols, "".join(lis))


def sub_count(s):
    """Number of (a), (b) items in the first sub-list of an item, 0 if none."""
    k = s.find(r"\begin{enumerate}")
    if k < 0:
        return 0
    j = k + len(r"\begin{enumerate}")
    e, _ = env_end(s, j, "enumerate")
    return len(split_items(s[j:e]))


# ==========================================================================
# pgfplots to SVG
# ==========================================================================

CM = 46.0           # px per cm of the LaTeX figure
CLIP = [0]          # counter for unique clipPath ids
COLORS = {"spred": "var(--accent)", "spblue": "var(--heading)", "spgrey": "var(--muted)"}
SUP = dict(zip("0123456789-+xn()", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺ˣⁿ⁽⁾"))
SUB = dict(zip("0123456789n", "₀₁₂₃₄₅₆₇₈₉ₙ"))


def split_top(s):
    out, depth, cur = [], 0, []
    for c in s:
        if c in "{[":
            depth += 1
        elif c in "}]":
            depth -= 1
        if c == "," and depth == 0:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(c)
    out.append("".join(cur))
    return [x.strip() for x in out if x.strip()]


def parse_opts(s):
    d = {}
    for part in split_top(s):
        if "=" in part:
            k, v = part.split("=", 1)
            v = v.strip()
            if v.startswith("{") and v.endswith("}"):
                v = v[1:-1]
            d[k.strip()] = v
        else:
            d[part] = True
    return d


def sup(t):
    return "".join(SUP[c] for c in t) if all(c in SUP for c in t) else "^(" + t + ")"


def math_to_text(m):
    """Short label maths (titles, tick labels) to Unicode text for SVG."""
    frac = r"\\[td]?frac\{((?:[^{}]|\{[^{}]*\})*)\}\{((?:[^{}]|\{[^{}]*\})*)\}"
    m = re.sub(frac, lambda g: g.group(1) + "/" + g.group(2), m)
    m = re.sub(r"\\sqrt\{([^{}]*)\}", "√\\1", m)
    for a, b in ((r"\times", "×"), (r"\cdot", "·"), (r"\ln", "ln"), (r"\pi", "π"), ("'", "′")):
        m = m.replace(a, b)
    m = re.sub(r"\^\{([^{}]*)\}", lambda g: sup(g.group(1)), m)
    m = re.sub(r"\^(\w)", lambda g: sup(g.group(1)), m)
    m = re.sub(r"_\{?(\w)\}?", lambda g: SUB.get(g.group(1), "_" + g.group(1)), m)
    m = m.replace("-", "−").replace("{", "").replace("}", "")
    m = re.sub(r"\s*([=+−×])\s*", r" \1 ", m).strip()
    m = re.sub(r"^− ", "−", m)
    m = m.replace("( − ", "(−")
    return m


def label_segments(s):
    """Split a pgf label into [(text, is_math)], dropping font-size commands."""
    s = re.sub(r"\\(footnotesize|scriptsize|small)\s*", "", s)
    segs = []
    for k, seg in enumerate(s.split("$")):
        if seg:
            segs.append((math_to_text(seg) if k % 2 else seg, bool(k % 2)))
    return segs


def label_text(s):
    return re.sub(r"\s+", " ", "".join(t for t, _ in label_segments(s))).strip()


def fmt(v):
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v))).replace("-", "−")
    return ("%g" % v).replace("-", "−")


def make_fn(expr):
    code = compile(expr.replace("^", "**").replace("ln(", "log("), "<pgf>", "eval")

    def f(x):
        try:
            return float(eval(code, {"__builtins__": {}}, {"x": x, "exp": math.exp, "log": math.log}))
        except (ValueError, ZeroDivisionError, OverflowError):
            return None
    return f


def color_of(o):
    for k, v in COLORS.items():
        if k in o:
            return v
    return "var(--heading)"


def render_figure(s):
    if r"\begin{tikzpicture}" not in s:
        raise ValueError("center block without a figure: " + s[:80])
    axes = []
    for m in re.finditer(r"\\begin\{axis\}", s):
        opts, j = read_group(s, m.end(), "[", "]")
        e, _ = env_end(s, j, "axis")
        axes.append(render_axis(parse_opts(opts), s[j:e]))
    return '<div class="rb-fig">%s</div>' % "".join(axes)


def render_axis(o, body):
    W = float(o["width"].replace("cm", "")) * CM
    H = float(o["height"].replace("cm", "")) * CM
    xmin, xmax, ymin, ymax = (float(o[k]) for k in ("xmin", "xmax", "ymin", "ymax"))
    left = o.get("axis lines", "middle") == "left"
    title = o.get("title")
    pt = 24 if title else 10
    pl, pr, pb = (30, 10, 20) if left else (12, 14, 14)
    X0, X1, Y0, Y1 = pl, W - pr, pt, H - pb

    def sx(x):
        return X0 + (x - xmin) / (xmax - xmin) * (X1 - X0)

    def sy(y):
        return Y1 - (y - ymin) / (ymax - ymin) * (Y1 - Y0)

    plots = []
    for m in re.finditer(r"\\addplot\[", body):
        po, j = read_group(body, m.end() - 1, "[", "]")
        po = parse_opts(po)
        rest = body[j:].lstrip()
        k = body.index("{", j)
        arg, j2 = read_group(body, k)
        if rest.startswith("coordinates"):
            pts = [(float(a), float(b)) for a, b in
                   re.findall(r"\(\s*([-\d.]+)\s*,\s*([-\d.]+)\s*\)", arg)]
            plots.append(("marks", po, pts))
        else:
            closed = body[j2:].lstrip().startswith(r"\closedcycle")
            plots.append(("fn", po, arg, closed))

    CLIP[0] += 1
    cid = "rb-clip-%d" % CLIP[0]
    el = ['<defs><clipPath id="%s"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/></clipPath></defs>'
          % (cid, X0, Y0, X1 - X0, Y1 - Y0)]

    def sample(p):
        f = make_fn(p[2])
        a, b = (float(v) for v in p[1]["domain"].split(":"))
        n = max(int(p[1].get("samples", 100)), 200)
        span = ymax - ymin
        segs, cur = [], []
        for i in range(n + 1):
            x = a + (b - a) * i / n
            y = f(x)
            if y is None or not (ymin - 3 * span < y < ymax + 3 * span):
                if cur:
                    segs.append(cur)
                cur = []
            else:
                cur.append((x, y))
        if cur:
            segs.append(cur)
        return segs, a, b

    # shaded regions first, under everything
    for p in plots:
        if p[0] == "fn" and p[3]:
            segs, a, b = sample(p)
            pts = [(sx(x), sy(y)) for seg in segs for x, y in seg]
            poly = pts + [(sx(b), sy(0)), (sx(a), sy(0))]
            el.append('<polygon clip-path="url(#%s)" style="fill:var(--accent-soft)" points="%s"/>'
                      % (cid, " ".join("%.1f,%.1f" % q for q in poly)))

    # axes, with an arrowhead at the positive end
    ay = ymin if left else (0 if ymin <= 0 <= ymax else ymin)
    ax = xmin if left else (0 if xmin <= 0 <= xmax else xmin)
    axis = 'style="stroke:var(--muted)" stroke-width="1"'
    el.append('<line %s x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (axis, X0, sy(ay), X1, sy(ay)))
    el.append('<line %s x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (axis, sx(ax), Y1, sx(ax), Y0))
    el.append('<polygon style="fill:var(--muted)" points="%.1f,%.1f %.1f,%.1f %.1f,%.1f"/>'
              % (X1 + 6, sy(ay), X1, sy(ay) - 3.2, X1, sy(ay) + 3.2))
    el.append('<polygon style="fill:var(--muted)" points="%.1f,%.1f %.1f,%.1f %.1f,%.1f"/>'
              % (sx(ax), Y0 - 6, sx(ax) - 3.2, Y0, sx(ax) + 3.2, Y0))

    # ticks and their labels
    txt = 'style="fill:var(--muted)" font-size="11"'
    for key, lab_key, horiz in (("xtick", "xticklabels", True), ("ytick", "yticklabels", False)):
        raw = o.get(key)
        if not raw or raw == r"\empty" or raw is True:
            continue
        vals = [float(v) for v in split_top(raw)]
        labels = [label_text(v) for v in split_top(o[lab_key])] if lab_key in o else [fmt(v) for v in vals]
        # labels of ticks that sit close together are pushed apart so they never overlap
        ticks = sorted(zip([sx(v) if horiz else sy(v) for v in vals], labels))
        placed = []
        for pos, lab in ticks:
            if placed:
                prev_pos, prev_lab = placed[-1]
                gap = (len(prev_lab) + len(lab)) * 3.4 + 6 if horiz else 12
                pos = max(pos, prev_pos + gap)
            placed.append((pos, lab))
        for (tick, _), (pos, lab) in zip(ticks, placed):
            if horiz:
                Y = sy(ay)
                el.append('<line %s x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (axis, tick, Y - 3, tick, Y + 3))
                el.append('<text %s x="%.1f" y="%.1f" text-anchor="middle">%s</text>'
                          % (txt, pos, Y + 14, html.escape(lab)))
            else:
                X = sx(ax)
                el.append('<line %s x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (axis, X - 3, tick, X + 3, tick))
                el.append('<text %s x="%.1f" y="%.1f" text-anchor="end">%s</text>'
                          % (txt, X - 5, pos + 4, html.escape(lab)))
    if "xlabel" in o:
        el.append('<text %s x="%.1f" y="%.1f" text-anchor="end">%s</text>'
                  % (txt, X1, sy(ay) - 7, html.escape(label_text(o["xlabel"]))))
    if "ylabel" in o:
        el.append('<text %s x="%.1f" y="%.1f">%s</text>'
                  % (txt, sx(ax) + 8, Y0 + 4, html.escape(label_text(o["ylabel"]))))

    # curves
    curves = [p for p in plots if p[0] == "fn" and not p[3] and p[1].get("draw") != "none"]
    for p in curves:
        segs, _, _ = sample(p)
        for seg in segs:
            d = "M" + " L".join("%.1f %.1f" % (sx(x), sy(y)) for x, y in seg)
            el.append('<path clip-path="url(#%s)" d="%s" fill="none" style="stroke:%s" '
                      'stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>'
                      % (cid, d, color_of(p[1])))

    # marks
    for p in plots:
        if p[0] != "marks":
            continue
        col = color_of(p[1])
        square = str(p[1].get("mark", "*")).startswith("square")
        for x, y in p[2]:
            if square:
                el.append('<rect x="%.1f" y="%.1f" width="6.6" height="6.6" style="fill:%s"/>'
                          % (sx(x) - 3.3, sy(y) - 3.3, col))
            else:
                el.append('<circle cx="%.1f" cy="%.1f" r="3.5" style="fill:%s"/>' % (sx(x), sy(y), col))

    # title; when it names several curves drawn in different colours, its maths is coloured to match
    label = ""
    if title:
        segs = label_segments(title)
        maths = [k for k, (_, is_m) in enumerate(segs) if is_m]
        cols = [color_of(p[1]) for p in curves]
        coloured = len(curves) > 1 and len(set(cols)) == len(cols) == len(maths)
        spans = []
        for k, (t, is_m) in enumerate(segs):
            t = html.escape(t)
            if coloured and is_m:
                spans.append('<tspan style="fill:%s" font-weight="600">%s</tspan>' % (cols[maths.index(k)], t))
            else:
                spans.append(t)
        el.append('<text style="fill:var(--heading)" font-size="12.5" x="%.1f" y="15" text-anchor="middle">%s</text>'
                  % (W / 2, "".join(spans).strip()))
        label = label_text(title)
    aria = "Graph" + (" " + label if label else "")
    return ('<svg class="rb-plot" viewBox="0 0 %.0f %.0f" width="%.0f" height="%.0f" role="img" aria-label="%s">%s</svg>'
            % (W, H, W, H, html.escape(aria), "".join(el)))


# ==========================================================================
# sympy checks of the solutions
# ==========================================================================

def check():
    R = sp.Rational
    x = sp.Symbol("x", positive=True)
    xr, Q, P, K, L, t = sp.symbols("x Q P K L t", real=True)
    y = sp.Symbol("y", positive=True)
    E = sp.E
    T = {2: R("0.69"), 3: R("1.10"), 5: R("1.61"), 7: R("1.95"), 10: R("2.30"),
         1.05: R("0.049"), 1.1: R("0.095"), 1.2: R("0.182"), 0.9: R("-0.105"), 0.8: R("-0.223")}

    def z(a, b):
        return sp.simplify(sp.sympify(a) - sp.sympify(b)) == 0

    def d(f, g, v=x, n=1):
        return z(sp.diff(f, v, n), g)

    def rts(f, v=xr):
        return set(sp.solve(f, v))

    def disc(f, v=xr):
        p = sp.Poly(f, v)
        a, b, c = p.all_coeffs()
        return b * b - 4 * a * c

    def r1(v, want, nd=1):
        return round(float(v), nd) == want

    def tangent(f, a):
        return sp.expand(sp.diff(f, x).subs(x, a) * (x - a) + f.subs(x, a))

    def vertex(f, v=xr):
        c = sp.solve(sp.diff(f, v), v)[0]
        return (c, f.subs(v, c))

    C = {}
    C[1] = [45 * 12 == 540, 25 * 36 == 900, R(7, 8) * 320 == 280, R("0.25") * 480 == 120,
            608 - 299 == 309, 5 * 86 == 430]
    C[2] = [R("2.4") * R("1.5") == R("3.6"), R("0.6") * R("0.8") == R("0.48"), R("3.6") / R("0.09") == 40,
            R("0.56") / R("0.8") == R("0.7"), R("1.2") * R("0.05") == R("0.06"), R("0.144") / R("1.2") == R("0.12")]
    C[3] = [R(42, 56) == R(3, 4), R(2, 3) * R(9, 8) == R(3, 4), R(3, 4) / R(1, 8) == 6,
            R(1, 3) + R(1, 4) == R(7, 12), R(5, 6) - R(1, 4) == R(7, 12), R(3, 8) * 400 == 150]
    C[4] = [R(15, 100) * 240 == 36, R("0.025") * 800 == 20, R(7, 8) * 100 == R("87.5"),
            R("0.045") * 100 == R("4.5"), R(18, 120) * 100 == 15, 350 * R("1.12") == 392]
    C[5] = [2 ** 7 == 128, sp.Integer(3) ** -2 == R(1, 9), (5 ** 2) ** 3 == 15625, 10 ** 6 // 10 ** 2 == 10000,
            4 ** 0 + 2 ** 3 == 9, 2 ** 3 + 2 ** 3 == 16 == 2 ** 4]
    C[6] = [3 + 4 * 5 == 23, (3 + 4) * 5 == 35, 12 - 3 * 2 ** 2 == 0, 20 // 4 + 6 == 11,
            2 + 3 * (8 - 6) ** 2 == 14, -5 + 3 * (-2) == -11]
    C[7] = [(-3) ** 2 == 9, -3 ** 2 == -9, (-2) ** 3 == -8, R(-8, -4) == 2, -7 - (-5) == -2, 5 - 8 * 2 == -11]
    C[8] = [3 * 10 ** 4 * 2 * 10 ** 3 == 60_000_000, R(4 * 10 ** 5, 2 * 10 ** 2) == 2000,
            R("0.0003") == 3 * R(10) ** -4, R("2.5") * 10 ** 6 * 4 == 10 ** 7, R(1, 100) * R("3.2") * 10 ** 9 == 32 * 10 ** 6]
    C[9] = [240 * R(3, 8) == 90, 240 * R(5, 8) == 150, R(21, 7) * 11 == 33, 4 * 50_000 == 2 * 10 ** 5, R(3 * 12, 4) == 9]
    C[10] = [R(1, 2) != 2, R("1.5") * R("0.5") == R("0.75")]
    C[11] = [1 + R("0.07") == R("1.07"), 1 - R("0.15") == R("0.85"), R("2.5") - 1 == R("1.5"), 1 - R("0.6") == R("0.4")]
    C[12] = [R("0.9") * R("1.15") == R("1.035"), R("0.75") * R("0.8") == R("0.6"), R("1.5") ** 2 == R("2.25")]
    C[13] = [r1(1 / 0.7, 1.4286, 4), r1((1 / 0.7 - 1) * 100, 42.9), 1 / R("1.25") == R("0.8"), 230 / R("1.15") == 200]
    C[15] = [11 + 7 * 20 == 151, 4 * 3 ** 4 == 324]
    C[16] = [2 + 5 * 3 == 17, 2 + 5 * 8 == 42, 2 * 3 ** 2 == 18, 2 * 3 ** 4 == 162]
    C[17] = [sum(range(1, 61)) == 1830, 4 + 5 * 20 == 104, sum(4 + 5 * k for k in range(21)) == 1134,
             3 * 2 ** 6 == 192, sum(3 * 2 ** k for k in range(7)) == 381, sum(2 * 3 ** k for k in range(7)) == 2186]
    C[18] = [sum(range(1, 40, 2)) == 400 == 20 ** 2, sum(2 ** k for k in range(11)) == 2047]
    C[19] = [28_000 + 900 * 10 == 37_000, sum(28_000 + 900 * n for n in range(11)) == 357_500]
    C[20] = [40_000 * R("0.75") ** 4 == R("12656.25"), 40_000 * R(1, 4) == 10_000, 30_000 * R(1, 4) == 7_500,
             22_500 * R(1, 4) == 5_625]
    C[21] = [800 + 50 * 10 == 1300, round(800 * 1.03 ** 10) == 1075, 22 < math.log(2) / math.log(1.03) < 24]
    C[22] = [1000 + 30 * 20 == 1600, round(1000 * 1.02 ** 20) == 1486]
    C[23] = [round(1000 * sum(1.05 ** k for k in range(1, 7))) == 7142,
             round(1000 * 1.05 * (1.05 ** 6 - 1) / 0.05) == 7142, round(1000 * 1.05 ** 6) == 1340]
    C[24] = [disc(xr**2 + 3*xr - 4) == 25, rts(xr**2 + 3*xr - 4) == {1, -4}, disc(xr**2 + 2*xr + 5) == -16,
             disc(xr**2 - 6*xr + 9) == 0, rts(xr**2 - 6*xr + 9) == {3},
             disc(2*xr**2 - 7*xr + 3) == 25, rts(2*xr**2 - 7*xr + 3) == {3, R(1, 2)},
             disc(3*xr**2 + 5*xr - 2) == 49, rts(3*xr**2 + 5*xr - 2) == {R(1, 3), -2},
             disc(xr**2 + 4*xr - 21) == 100, rts(xr**2 + 4*xr - 21) == {3, -7}]
    C[25] = [z((xr-3)*(xr-7), xr**2 - 10*xr + 21), vertex(xr**2 - 10*xr + 21) == (5, -4),
             z((xr+4)*(xr-2), xr**2 + 2*xr - 8), vertex(xr**2 + 2*xr - 8) == (-1, -9),
             z((xr+5)*(xr+1), xr**2 + 6*xr + 5), vertex(xr**2 + 6*xr + 5) == (-3, -4),
             z(3*xr*(xr-8), 3*xr**2 - 24*xr), vertex(3*xr**2 - 24*xr) == (4, -48),
             z(-(xr-1)*(xr-9), -xr**2 + 10*xr - 9), vertex(-xr**2 + 10*xr - 9) == (5, 16)]
    C[26] = [all(disc(xr**2 + k*xr + c) == 0 for k, c in ((10, 25), (-10, 25), (12, 36), (-12, 36), (14, 49), (-14, 49)))]
    C[27] = [disc(-2*xr**2 + 8*xr - 3) == 40, disc(xr**2 + xr + 4) == -15, disc(5*xr**2 - 20*xr + 20) == 0,
             disc(-xr**2 - 6*xr - 10) == -4]
    C[28] = [z((xr+3)**2 - 4, xr**2 + 6*xr + 5), z((xr-2)**2 + 3, xr**2 - 4*xr + 7), z(2*(xr+3)**2 - 8, 2*xr**2 + 12*xr + 10)]
    ineq = sp.solve_univariate_inequality
    C[29] = [ineq(xr**2 - 5*xr + 6 > 0, xr, relational=False) == sp.Union(sp.Interval.open(-sp.oo, 2), sp.Interval.open(3, sp.oo)),
             ineq(xr**2 - 9 < 0, xr, relational=False) == sp.Interval.open(-3, 3),
             ineq(-xr**2 + 4*xr >= 0, xr, relational=False) == sp.Interval(0, 4)]
    C[30] = [rts(xr**2 - 2*xr - 3) == {3, -1}, rts(xr**2 + xr - 12) == {-4, 3}, rts(-3*xr**2 + 12*xr) == {0, 4}]
    f31a, f31b = 2*xr**2 - 8*xr + 5, 2*xr**2 - 6*xr - 8
    C[31] = [f31a.subs(xr, 0) == 5, vertex(f31a) == (2, -3), rts(f31b) == {-1, 4}, f31b.subs(xr, 1) == -12]
    f32 = xr**2 - 10*xr + 21
    C[32] = [f32.subs(xr, 0) == 21, rts(f32) == {3, 7}, vertex(f32) == (5, -4)]
    p33 = -2*Q**2 + 60*Q - 250
    C[33] = [rts(p33, Q) == {5, 25}, vertex(p33, Q) == (15, 200)]
    C[34] = [z(xr*(20 - xr), 20*xr - xr**2), rts(20*xr - xr**2) == {0, 20}, vertex(20*xr - xr**2) == (10, 100)]
    C[35] = [z(sp.exp(3*x)*sp.exp(5*x), sp.exp(8*x)), z(sp.exp(7*x)/sp.exp(4*x), sp.exp(3*x)),
             z(sp.exp(2*x)**4, sp.exp(8*x)), z(sp.exp(x)*sp.exp(-x), 1), z(1/sp.exp(-3*x), sp.exp(3*x))]
    el = lambda a, b: z(sp.expand_log(a, force=True), sp.expand_log(b, force=True))
    C[36] = [el(sp.log(x**4), 4*sp.log(x)), el(sp.log(3*x) + sp.log(4*x), sp.log(12*x**2)),
             el(sp.log(x**2) - sp.log(x), sp.log(x)), el(sp.log(1/x), -sp.log(x)),
             z(sp.log(sp.exp(5*x)), 5*x), z(sp.exp(sp.log(2*x)), 2*x)]
    C[37] = [T[2] + T[7] == R("2.64"), T[5] + T[7] == R("3.56"), 2 * T[7] == R("3.90"), 3 * T[10] == R("6.90"),
             T[7] - T[5] == R("0.34"), 4 * T[3] == R("4.40"),
             all(abs(float(T[k]) - math.log(k)) < 0.006 for k in (2, 3, 5, 7, 10))]
    C[38] = [r1(T[2] / T[1.05], 14.1), r1(T[5] / T[1.2], 8.8), r1(T[2] / -T[0.9], 6.6)]
    C[39] = [rts(3**xr - 81) == {4}, rts(2**xr - R(1, 8)) == {-3}, rts(5*xr - (2*xr + 9)) == {3},
             rts(2*xr + 1 - 1) == {0}, {r for r in rts(xr*(xr - 3) - 10) if r > 3} == {5}, rts(sp.exp(xr) + 2) == set()]
    C[40] = [sp.sqrt(R(1800, 200)) == 3, sp.cbrt(R(4000, 500)) == 2, sp.sqrt(R(250, 1000)) == R(1, 2),
             sp.cbrt(R(270, 80)) == R(3, 2)]
    C[41] = [r1(T[2] / T[1.05], 14.1), r1(T[2] / T[1.2], 3.8), r1(14.1 / 3, 4.7), 14.1 / 4 < 3.8 < 14.1 / 3]
    C[42] = [R(150, 1200) == R(1, 2) ** 3, r1(T[2] / -T[0.8], 3.1)]
    C[43] = [r1(math.e ** 2, 7.4), round(math.e ** 8) == 2981,
             min(n for n in range(1, 50) if 2 ** n > 100 * n) == 10]
    C[45] = [d(f, g) for f, g in ((x**9, 9*x**8), (4*x**3, 12*x**2), (7*x, 7), (sp.Integer(-5), 0),
             (x**2 - 6*x + 1, 2*x - 6), (2*x**4 - 3*x**2 + 8, 8*x**3 - 6*x), (1/x, -1/x**2), (3/x**2, -6/x**3),
             (sp.sqrt(x), 1/(2*sp.sqrt(x))), (5*sp.sqrt(x), 5/(2*sp.sqrt(x))), (4*sp.exp(x), 4*sp.exp(x)),
             (3*sp.log(x), 3/x))]
    C[47] = [d(f, g) for f, g in (((3*x + 1)**4, 12*(3*x + 1)**3), ((5 - 2*x)**3, -6*(5 - 2*x)**2),
             (sp.exp(4*x), 4*sp.exp(4*x)), (sp.exp(-x/2), -sp.exp(-x/2)/2), (sp.log(6*x + 5), 6/(6*x + 5)),
             (sp.log(x**2 + 4), 2*x/(x**2 + 4)), (sp.sqrt(2*x + 9), 1/sp.sqrt(2*x + 9)),
             ((x**2 - 1)**5, 10*x*(x**2 - 1)**4))]
    C[48] = [d(f, g) for f, g in ((sp.exp(x**2 + 1), 2*x*sp.exp(x**2 + 1)), (sp.sqrt(x**2 + 16), x/sp.sqrt(x**2 + 16)),
             ((1 - x)**5, -5*(1 - x)**4), (sp.log(x**3 + x), (3*x**2 + 1)/(x**3 + x)),
             ((4*x**2 + 3)**6, 48*x*(4*x**2 + 3)**5), (sp.exp(-3*x + 2), -3*sp.exp(-3*x + 2)))]
    C[49] = [d(f, g) for f, g in ((x*sp.exp(2*x), sp.exp(2*x)*(1 + 2*x)), (x**3*sp.log(x), x**2*(3*sp.log(x) + 1)),
             ((x + 2)*sp.exp(x), (x + 3)*sp.exp(x)), (x**2*sp.exp(-x), x*(2 - x)*sp.exp(-x)),
             (x/(x + 4), 4/(x + 4)**2), (sp.exp(x)/x, (x - 1)*sp.exp(x)/x**2), (sp.log(x)/x, (1 - sp.log(x))/x**2),
             ((x**2 + 1)/(x - 1), (x**2 - 2*x - 1)/(x - 1)**2))]
    C[50] = [d(f, g) for f, g in ((x*sp.log(x), sp.log(x) + 1), ((x**2 + 1)*sp.exp(x), (x + 1)**2*sp.exp(x)),
             (x*sp.exp(-3*x), (1 - 3*x)*sp.exp(-3*x)), ((x + 1)/x**2, (-x - 2)/x**3),
             (x**2/sp.log(x), x*(2*sp.log(x) - 1)/sp.log(x)**2), ((1 - x)/(1 + x), -2/(1 + x)**2))]
    C[51] = [d(f, g) for f, g in ((sp.log(x**7), 7/x), (sp.exp(3*x)*sp.exp(5*x), 8*sp.exp(8*x)),
             (sp.exp(7*x)/sp.exp(4*x), 3*sp.exp(3*x)), ((x**6 + x**4)/x**2, 4*x**3 + 2*x),
             (sp.log(2*x) + sp.log(5*x), 2/x), (sp.sqrt(x**8), 4*x**3), (x**3*x**5, 8*x**7),
             (sp.exp(x)**6, 6*sp.exp(6*x)))]
    C[52] = [d(f, g) for f, g in ((sp.exp(7*x), 7*sp.exp(7*x)), (x**3*sp.exp(x), x**2*(3 + x)*sp.exp(x)),
             (sp.log(5*x), 1/x), ((2*x + 1)**4, 8*(2*x + 1)**3), (x/(x + 2), 2/(x + 2)**2),
             (sp.sqrt(x), 1/(2*sp.sqrt(x))))]
    C[53] = [d(f, g, n=2) for f, g in ((x**3 - 6*x**2 + 2*x, 6*x - 12), (sp.exp(2*x), 4*sp.exp(2*x)),
             (sp.log(x), -1/x**2), (x**4, 12*x**2), (1/x, 2/x**3), (x*sp.exp(x), (x + 2)*sp.exp(x)))]
    C[54] = [z(tangent(x**2 - 4*x + 1, 3), 2*x - 8), z(tangent(x**3 - 3*x**2 + 2, 1), -3*x + 3),
             z(tangent(sp.log(x), 1), x - 1)]
    C[55] = [rts(sp.diff(xr**2 - 12*xr, xr)) == {6}, rts(sp.diff(xr**3 - 3*xr, xr)) == {1, -1},
             rts(sp.diff(xr*sp.exp(-xr), xr)) == {1}]
    a, b = sp.symbols("a b")
    C[56] = [sp.solve([a + b + 1 - 4, 2*a + b - 5], [a, b]) == {a: 2, b: 1},
             sp.solve([b + 12, 12*a + b], [a, b]) == {a: 1, b: -12}]

    def classify(f, c, kind, val, v=xr):
        f2 = sp.diff(f, v, 2).subs(v, c)
        return (sp.diff(f, v).subs(v, c) == 0 and f.subs(v, c) == val
                and (f2 > 0 if kind == "min" else f2 < 0))
    C[59] = [classify(xr**2 - 14*xr + 40, 7, "min", -9), classify(-xr**2 + 10*xr - 16, 5, "max", 9),
             classify(xr**3 - 12*xr**2, 0, "max", 0), classify(xr**3 - 12*xr**2, 8, "min", -256),
             classify(xr**3 - 48*xr, -4, "max", 128), classify(xr**3 - 48*xr, 4, "min", -128)]
    f63 = xr**3 - 4*xr**2 + 4*xr
    C[63] = [z(f63, xr*(xr - 2)**2), z(sp.diff(f63, xr), (3*xr - 2)*(xr - 2)), classify(f63, R(2, 3), "max", R(32, 27)),
             classify(f63, 2, "min", 0), rts(sp.diff(f63, xr, 2)) == {R(4, 3)}, f63.subs(xr, R(4, 3)) == R(16, 27)]
    g64 = xr**4 - 8*xr**2
    C[64] = [rts(g64) == {0, 2*sp.sqrt(2), -2*sp.sqrt(2)}, z(sp.diff(g64, xr), 4*xr*(xr - 2)*(xr + 2)),
             classify(g64, 2, "min", -16), classify(g64, -2, "min", -16), classify(g64, 0, "max", 0),
             rts(sp.diff(g64, xr, 2)) == {2/sp.sqrt(3), -2/sp.sqrt(3)}, z(g64.subs(xr, 2/sp.sqrt(3)), R(-80, 9))]
    h65 = xr*sp.exp(-xr/3)
    C[65] = [z(sp.diff(h65, xr), (3 - xr)/3*sp.exp(-xr/3)), z(h65.subs(xr, 3), 3/E),
             z(sp.diff(h65, xr, 2), (xr - 6)/9*sp.exp(-xr/3)), z(h65.subs(xr, 6), 6/E**2), r1(3/math.e, 1.10, 2),
             r1(6/math.e**2, 0.81, 2)]
    p66 = xr**3 - 6*xr**2 + 9*xr
    C[66] = [z(p66, xr*(xr - 3)**2), z(sp.diff(p66, xr), 3*(xr - 1)*(xr - 3)), classify(p66, 1, "max", 4),
             classify(p66, 3, "min", 0), rts(sp.diff(p66, xr, 2)) == {2}, p66.subs(xr, 2) == 2]
    k67 = (xr - 1)*sp.exp(xr)
    C[67] = [k67.subs(xr, 0) == -1, rts(k67) == {1}, z(sp.diff(k67, xr), xr*sp.exp(xr)),
             z(sp.diff(k67, xr, 2), (xr + 1)*sp.exp(xr)), z(k67.subs(xr, -1), -2/E), r1(-2/math.e, -0.74, 2)]
    pi68 = (100 - 4*Q)*Q - 20*Q - 200
    A68 = 200*xr - 2*xr**2
    C[68] = [z(pi68, -4*Q**2 + 80*Q - 200), vertex(pi68, Q) == (10, 200), 100 - 4*10 == 60,
             vertex(A68) == (50, 5000), 200 - 2*50 == 100,
             classify(xr + 16/xr, 4, "min", 8)]
    V69 = xr*(24 - 2*xr)**2
    C[69] = [z(V69, 4*xr**3 - 96*xr**2 + 576*xr), z(sp.diff(V69, xr), 12*(xr - 4)*(xr - 12)),
             sp.diff(V69, xr, 2).subs(xr, 4) == -96, V69.subs(xr, 4) == 1024]
    p70 = -Q**2 + 50*Q - 10*Q - 100
    C[70] = [z(p70, -Q**2 + 40*Q - 100), vertex(p70, Q) == (20, 300), (50 - 2*Q).subs(Q, 20) == 10,
             rts(p70, Q) == {20 - 10*sp.sqrt(3), 20 + 10*sp.sqrt(3)}, r1(20 - 10*math.sqrt(3), 2.7),
             r1(20 + 10*math.sqrt(3), 37.3)]

    def pd(f, fx, fy):
        return z(sp.diff(f, x), fx) and z(sp.diff(f, y), fy)
    C[71] = [pd(5*x**2 + 3*y**2, 10*x, 6*y), pd(x**4*y, 4*x**3*y, x**4), pd(2*x*y + y**2, 2*y, 2*x + 2*y),
             pd(x/y**2, 1/y**2, -2*x/y**3), pd(y*sp.exp(x), y*sp.exp(x), sp.exp(x)),
             pd(x**2 + 3*x*y + y**3, 2*x + 3*y, 3*x + 3*y**2)]
    C[72] = [pd(3*x**2*y**3, 6*x*y**3, 9*x**2*y**2), pd(x + y + x*y, 1 + y, 1 + x),
             pd(sp.exp(x + y), sp.exp(x + y), sp.exp(x + y)), pd(sp.log(x*y), 1/x, 1/y), pd(x**2/y, 2*x/y, -x**2/y**2)]
    Q73 = 8*K + 4*K*L
    C[73] = [z(sp.diff(Q73, K), 8 + 4*L), z(sp.diff(Q73, L), 4*K), 4*5 == 20, 4*20 == 80]
    C[74] = [pd(x*y + 2*y, y, x + 2)]
    Q75 = 10*K + 5*L + 2*K*L
    C[75] = [z(sp.diff(Q75, K), 10 + 2*L), z(sp.diff(Q75, L), 5 + 2*K), 10 + 2*3 == 16, 10 + 2*10 == 30]
    C[76] = [(xr**2 - 6*xr + 5).subs(xr, 0) == 5, rts(xr**2 - 6*xr + 5) == {1, 5}, vertex(xr**2 - 6*xr + 5) == (3, -4),
             rts(-xr**2 + 4*xr) == {0, 4}, vertex(-xr**2 + 4*xr) == (2, 4),
             (2*xr**2 - 8*xr + 6).subs(xr, 0) == 6, rts(2*xr**2 - 8*xr + 6) == {1, 3}, vertex(2*xr**2 - 8*xr + 6) == (2, -2),
             disc(xr**2 + 2*xr + 5) == -16, vertex(xr**2 + 2*xr + 5) == (-1, 4)]
    f77 = xr**3 - 3*xr**2 + 2
    C[77] = [f77.subs(xr, 0) == 2, rts(f77) == {1, 1 + sp.sqrt(3), 1 - sp.sqrt(3)}, r1(1 - math.sqrt(3), -0.7),
             r1(1 + math.sqrt(3), 2.7), classify(f77, 0, "max", 2), classify(f77, 2, "min", -2),
             rts(sp.diff(f77, xr, 2)) == {1}, sp.diff(f77, xr, 2).subs(xr, 3) > 0]
    C[79] = [[2 + 3*n for n in range(7)] == [2, 5, 8, 11, 14, 17, 20],
             all(abs(2*R(3, 2)**n - R(str(v))) <= R(1, 200) for n, v in enumerate([2, 3, 4.5, 6.75, 10.13, 15.19, 22.78])),
             all(abs(100*R(7, 10)**n - R(str(v))) <= R(1, 200) for n, v in enumerate([100, 70, 49, 34.3, 24.01, 16.81, 11.76]))]
    C[80] = [2**2 == 2**2 == 4, 2**4 == 4**2 == 16, 2**3 < 3**2, 2**5 > 5**2]
    C[81] = [(-(xr - 1)**2 + 3).subs(xr, 0) == 2, vertex(-(xr - 1)**2 + 3) == (1, 3),
             z((xr - 2)**2 - 4, xr**2 - 4*xr), vertex(xr**2 - 4*xr) == (2, -4), (xr**2 - 4*xr).subs(xr, 0) == 0]
    F82 = xr**3/3 - 2*xr**2 + 3*xr
    C[82] = [z(xr**2 - 4*xr + 3, (xr - 1)*(xr - 3)), z(sp.diff(F82, xr), xr**2 - 4*xr + 3), F82.subs(xr, 0) == 0,
             F82.subs(xr, 1) == R(4, 3), F82.subs(xr, 2) == R(2, 3), F82.subs(xr, 3) == 0,
             rts(sp.diff(xr**2 - 4*xr + 3, xr)) == {2}]
    f83 = xr**3 - 3*xr**2
    C[83] = [rts(f83) == {0, 3}, z(sp.diff(f83, xr), 3*xr*(xr - 2)), classify(f83, 0, "max", 0),
             classify(f83, 2, "min", -4), rts(sp.diff(f83, xr, 2)) == {1}, f83.subs(xr, 1) == -2]
    f84 = xr**2*sp.exp(-xr)
    C[84] = [z(sp.diff(f84, xr), xr*(2 - xr)*sp.exp(-xr)), z(f84.subs(xr, 2), 4/E**2), r1(4/math.e**2, 0.54, 2)]
    f85 = R("0.15")*xr**3 - R("1.35")*xr**2 + R("2.25")*xr + 3
    C[85] = [f85.subs(xr, 0) == 3, f85.subs(xr, 4) == 0, classify(f85, 1, "max", R("4.05")),
             classify(f85, 5, "min", R("-0.75")), sp.diff(f85, xr, 2).subs(xr, 3) == 0, f85.subs(xr, 3) == R("1.65")]
    C[86] = [R("1.2") * R("0.8") == R("0.96")]
    C[87] = [R("0.85") * R("0.8") == R("0.68"), 2500 * R("0.68") == 1700]
    C[88] = [18 + 3 * 24 == 90, R(25 * (18 + 90), 2) == 1350, 1350 * 40 == 54_000]
    R89 = 120*Q - 3*Q**2
    C[89] = [z(sp.diff(R89, Q), 120 - 6*Q), vertex(R89, Q) == (20, 1200), 120 - 3*20 == 60]
    C90 = Q**3 - 9*Q**2 + 30*Q + 50
    C[90] = [z(sp.diff(C90, Q), 3*Q**2 - 18*Q + 30), vertex(sp.diff(C90, Q), Q) == (3, 3)]
    C[91] = [r1(T[3] / T[1.1], 11.6), -2 * T[2] == R("-1.38"), r1(R("1.38") / R("0.223"), 6.2)]
    C[92] = [40_000 * R("0.75") ** 4 == R("12656.25"), T[3] - 2 * T[2] == R("-0.28"), r1(T[2] / R("0.28"), 2.5)]
    C[93] = [R("1.10") * R("0.85") == R("0.935"), 500 * 20 * R("0.935") == 9350, r1((1 - 1 / 1.1) * 100, 9.1),
             500 * R("0.15") == 75]
    C[94] = [10_000 * R("1.45") == 14_500, r1(1.217 ** 2, 1.48, 2), r1(1.04 ** 10, 1.48, 2), 10_000 * R("1.48") == 14_800]
    a_, b_, c_, x1, x2 = sp.symbols("a b c x_1 x_2")
    C[95] = [sp.solve(sp.diff(a_*xr**2 + b_*xr + c_, xr), xr) == [-b_/(2*a_)],
             z(sp.expand(a_*(xr - x1)*(xr - x2)).coeff(xr, 1), -a_*(x1 + x2))]
    C[96] = [d(f, g) for f, g in (((x**2 + 1)**3*sp.exp(-x), (x**2 + 1)**2*sp.exp(-x)*(6*x - x**2 - 1)),
             (sp.log(sp.log(x)), 1/(x*sp.log(x))), (x**4*sp.exp(-x), x**3*sp.exp(-x)*(4 - x)),
             (sp.exp(2*x)/(x**2 + 1), 2*sp.exp(2*x)*(x**2 - x + 1)/(x**2 + 1)**2))]
    n = sp.Symbol("n", positive=True, integer=True)
    C[97] = [d(x**n*sp.exp(-x), x**(n - 1)*sp.exp(-x)*(n - x))]
    f98 = x - sp.log(x)
    C[98] = [d(f98, (x - 1)/x), d(f98, 1/x**2, n=2), f98.subs(x, 1) == 1]
    E99 = -2*P/(100 - 2*P)
    C[99] = [z(E99, P/(P - 50)), E99.subs(P, 20) == R(-2, 3), E99.subs(P, 40) == -4, rts(E99 + 1, P) == {25},
             vertex(P*(100 - 2*P), P) == (25, 1250)]
    C[100] = [1000 * R("1.08") == 1080, round(1000 * 1.02 ** 4, 2) == 1082.43, round(1000 * math.exp(0.08), 2) == 1083.29]
    p101 = 90*Q - 3*Q**2 - 18*Q - 189
    C[101] = [z(p101, -3*Q**2 + 72*Q - 189), rts(90 - 6*Q - 18, Q) == {12}, vertex(p101, Q) == (12, 243),
              rts(p101, Q) == {3, 21}, 90 - 3*12 == 54]
    C[102] = [d(x + 36/x, 1 - 36/x**2), rts(1 - 36/xr**2) == {6, -6}, classify(xr + 36/xr, 6, "min", 12)]
    R103 = P*(90 - 3*P)
    C103 = 6*(90 - 3*P) + 240
    p103 = R103 - C103
    C[103] = [z(R103, -3*P**2 + 90*P), rts(R103, P) == {0, 30}, vertex(R103, P) == (15, 675),
              z(C103, 780 - 18*P), z(p103, -3*P**2 + 108*P - 780), vertex(p103, P) == (18, 192),
              rts(p103, P) == {10, 26}]
    C104 = Q**3 - 12*Q**2 + 60*Q + 100
    C[104] = [z(sp.diff(C104, Q), 3*Q**2 - 24*Q + 60), vertex(sp.diff(C104, Q), Q) == (4, 12), C104.subs(Q, 4) == 212]
    C[105] = [200_000 * R("0.85") ** 2 == 144_500, r1(T[2] / R("0.163"), 4.2)]
    f106 = xr**3 - 9*xr**2 + 24*xr - 16
    C[106] = [z(f106, (xr - 4)**2*(xr - 1)), f106.subs(xr, 0) == -16, z(sp.diff(f106, xr), 3*(xr - 2)*(xr - 4)),
              classify(f106, 2, "max", 4), classify(f106, 4, "min", 0), rts(sp.diff(f106, xr, 2)) == {3},
              f106.subs(xr, 3) == 2]
    F107 = -xr**3/3 + R(7, 2)*xr**2 - 10*xr
    C[107] = [z(sp.diff(F107, xr), -xr**2 + 7*xr - 10), z(-xr**2 + 7*xr - 10, -(xr - 2)*(xr - 5)),
              F107.subs(xr, 2) == R(-26, 3), F107.subs(xr, R(7, 2)) == R(-77, 12), F107.subs(xr, 5) == R(-25, 6),
              z(sp.diff(-xr**2 + 7*xr - 10, xr), 7 - 2*xr)]
    M = 80*t*sp.exp(-t/4)
    C[108] = [z(sp.diff(M, t), 20*(4 - t)*sp.exp(-t/4)), z(sp.diff(M, t, 2), 5*(t - 8)*sp.exp(-t/4)),
              z(M.subs(t, 4), 320/E), round(320/math.e) == 118, z(M.subs(t, 8), 640/E**2), round(640/math.e**2) == 87]
    C[109] = [round(500 * sum(1.04 ** k for k in range(1, 9))) == 4791 == round(500 * 1.04 * (1.04 ** 8 - 1) / 0.04),
              sum(range(1, 41)) == 820, 5 + 4 * 19 == 81, sum(5 + 4 * k for k in range(20)) == 860,
              round(500 * 1.04 * (1.04 ** 8 - 1) / 0.04 - 4000) == 791]
    C[110] = [pd(x*y**2 + 4*x, y**2 + 4, 2*x*y), z(sp.diff(7*K + 3*K*L, K), 7 + 3*L), z(sp.diff(7*K + 3*K*L, L), 3*K),
              3*8 == 24]
    C111 = x**2/2 + 10*x + 50
    C[111] = [C111.subs(x, 20) == 450, sp.diff(C111, x).subs(x, 20) == 30, z(tangent(C111, 20), 30*x - 150),
              30*21 - 150 == 480, C111.subs(x, 21) == R("480.5")]
    p112 = -2*Q**2 + 28*Q - 80
    C[112] = [z(p112, -2*(Q - 7)**2 + 18), vertex(p112, Q) == (7, 18), rts(p112, Q) == {4, 10},
              z(p112 - 18, -2*(Q - 7)**2), rts(p112 - 18, Q) == {7}]
    C[113] = [R(900, 400) == R("2.25"), 2 * T[3] - 2 * T[2] == R("0.82"), T[1.1] - T[1.05] == R("0.046"),
              r1(R("0.82") / R("0.046"), 17.8)]
    C[114] = [R("0.8") * R("1.2") == R("0.96"), d(x**2*sp.exp(3*x), x*(3*x + 2)*sp.exp(3*x)), r1(2 ** 0.25, 1.19, 2),
              rts(-Q**2 + 10*Q - 16, Q) == {2, 8}, z(sp.diff(x**2*y, y), x**2)]

    bad = [q for q, conds in sorted(C.items()) for c in conds if not c]
    return C, sorted(set(bad))


# ==========================================================================
# page
# ==========================================================================

def lntable(src):
    m = re.search(r"\\toprule(.*?)\\bottomrule", src, re.S)
    cells = [c.strip() for row in m.group(1).split(r"\\") for c in row.split("&") if c.strip()]
    return "\n".join("    <li>%s</li>" % inline(c) for c in cells)


def build():
    src_q, parts_q = parse_doc(SRC_Q)
    _, parts_s = parse_doc(SRC_S)
    if [p["title"] for p in parts_q] != [p["title"] for p in parts_s]:
        sys.exit("The two files do not have the same parts.")
    for pq, ps in zip(parts_q, parts_s):
        if list(pq["items"]) != list(ps["items"]):
            sys.exit("Numbering differs in part %r: %s against %s"
                     % (pq["title"], list(pq["items"]), list(ps["items"])))
        for num in pq["items"]:
            a, b = sub_count(pq["items"][num]), sub_count(ps["items"][num])
            if a and b and a != b:
                sys.exit("Question %d has %d parts but its solution has %d." % (num, a, b))

    C, bad = check()
    if bad:
        sys.exit("sympy disagrees with the solutions of questions: %s" % bad)
    numbers = [num for p in parts_q for num in p["items"]]
    unchecked = [num for num in numbers if num not in C]

    toc, body = [], []
    for k, (pq, ps) in enumerate(zip(parts_q, parts_s), start=1):
        toc.append('    <li><a href="#part-%d">%s</a></li>' % (k, html.escape(pq["title"])))
        body.append('  <h2 class="rb-part" id="part-%d"><span class="eyebrow">Part %d</span>%s</h2>'
                    % (k, k, html.escape(pq["title"])))
        note = inline(pq["note"])
        if note:
            body.append('  <p class="rb-part-note">%s</p>' % note)
        if k in THEORY:
            links = " and ".join('<a href="%s">%s</a>' % (u, html.escape(t)) for t, u in THEORY[k])
            body.append('  <p class="rb-part-note">Theory for this part: %s.</p>' % links)
        body.append('  <ol class="practice-list practice-list--long">')
        for num, q in pq["items"].items():
            body.append('    <li class="practice-item" id="q%d">' % num)
            body.append('      <span class="practice-n">%d.</span>' % num)
            body.append('      <div class="practice-q">%s</div>' % render_blocks(q))
            body.append('      <details class="practice-sol"><summary>Solution</summary>')
            body.append('        <div class="practice-a tex2jax_ignore">%s</div>' % render_blocks(ps["items"][num]))
            body.append('      </details>')
            body.append('    </li>')
        body.append('  </ol>')

    page = """---
layout: archive
title: "Revision Booklet: All Topics"
permalink: /resources/revision-booklet/
---
<!-- Generated by tools/gen_revision.py from tools/revision/*.tex. Edit those and re-run; do not edit this file. -->

<p class="resource-intro">Every topic of the introductory mathematics course in one place, in eleven parts that follow the course in order, from mental arithmetic to exam-style problems. There is no calculator anywhere: where you need a logarithm, use the table below.</p>

<p class="resource-intro">Do a whole question on paper before you open its solution. Parts 1 to 9 cover the course. Part 10 goes beyond what the exam asks. Part 11 is the one to do before the exam: problems in several steps, of the kind the exam sets.</p>

<p class="rb-downloads">Prefer paper?
  <a class="pill" href="/files/revision-booklet.pdf">Print the questions (PDF)</a>
</p>

<h2 class="eyebrow rb-subhead">Logarithm table</h2>
<ul class="rb-ln">
%(ln)s
</ul>

<h2 class="eyebrow rb-subhead">Contents</h2>
<ol class="rb-toc">
%(toc)s
</ol>

<div class="practice practice--long rb" id="practice">
  <div class="practice-bar">
    <button type="button" class="practice-btn" data-all="open">Show all solutions</button>
    <button type="button" class="practice-btn" data-all="close">Hide all</button>
  </div>
  {%% raw %%}
%(body)s
  {%% endraw %%}
</div>

<p class="resource-intro rb-closing">If an answer here disagrees with yours and you cannot see why, bring it to a session or send me an email. A disagreement you have thought about is worth more than ten exercises you got right first time. The other notes and practice sheets are on the <a href="/resources/">resources page</a>.</p>

{%% include practice-reveal.html %%}
""" % dict(ln=lntable(src_q), toc="\n".join(toc), body="\n".join(body))

    for bad_char in ("—", "→"):
        if bad_char in page:
            sys.exit("House style: no %r in the page." % bad_char)
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(page)
    print("Wrote %s: %d questions in %d parts, %d checks passed%s."
          % (os.path.relpath(OUT, ROOT), len(numbers), len(parts_q), sum(len(v) for v in C.values()),
             (", no check for " + ", ".join(map(str, unchecked))) if unchecked else ""))


if __name__ == "__main__":
    build()
