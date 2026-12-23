#!/usr/bin/env python3
"""
GitHub profile artwork · Mallory Culbert
THE RADIUM DIAL x LEISUREOPS · GITHUB PROFILE · NO GH-0003 · MC · 12/2026 · v3

Draws every image the README uses and writes them to ../assets as SVG.

Why the pictures are built this way:
  * GitHub shows README images through <img>, which loads no fonts, no outside
    files and no scripts. So all type is converted to outlines here, and every
    file is self-contained: no web fonts, no embedded bitmaps, no links out.
  * Colour, type and motifs follow the LinkedIn-header dress (green mist, gold
    Dial, Bodoni Moda italic, Poiret One, Space Mono) plus the tile system's
    glaze key. Radium #CBF54F appears once per picture at most.

To change words: edit CONTENT below, then run   python3 build.py
Needs: pip install fonttools uharfbuzz   (fonts download themselves on first run)
"""
import math
import random
import sys
import urllib.request
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

HERE = Path(__file__).resolve().parent
FONTS = HERE / "fonts"
OUT = HERE.parent / "assets"

# --------------------------------------------------------------------------
# CONTENT: every word that is drawn into a picture lives here.
# --------------------------------------------------------------------------
CONTENT = {
    "kicker": "DADA ENGINEER · LEISUREOPS",
    "name": "Mallory Culbert",
    "sub": "Self-healing data infrastructure designed with humans in mind",
    "meta": "DATA PLATFORM ENGINEER · AUTOMATION ARCHITECT · STORYTELLER",
    "serial": "NO GH-0003 · MC · 12/2026",
    "typing": [
        "> SELECT joy FROM life WHERE toil IS NULL;",
        "> robots do the work. humans get to play.",
        "> remediation designed in, never bolted on.",
    ],
    "buttons": {  # file name -> label
        "btn-linkedin": "LINKEDIN",
        "btn-substack": "SUBSTACK",
        "btn-site": "MALLORY.TECH",
        "btn-email": "EMAIL",
    },
    "cta": "SAY HI",
    "stats": [  # numeral, first line, second line
        ("7", "YEARS", "WORKING IN DATA"),
        ("1", "PLATFORM ENGINEER", "ON A TEAM OF DBAS"),
        ("3", "SPOKEN LANGUAGES", "EN · ES · KO"),
    ],
    "sections": ["ABOUT", "EXPERIENCE", "PROJECTS", "STACK"],
    "tiles": {
        "hourwatch": ("SPACE TECH · IN PROGRESS", "Hourwatch", "Mood-aware contact scheduling"),
        "economist": ("LEISUREOPS · ON SUBSTACK", "THE LEISURE ECONOMIST", "ROBOTS DO THE WORK · HUMANS GET TO PLAY"),
        "scaries": ("SUNDAY SCARIES", "Database horror, in doses", "GOOD BYE"),
        "more": ("MORE WORK", "Everything else", "Pipelines, streams and side quests"),
    },
    # the tile wall, row by row; the name in LIT is the one Radium tile
    "stack": [
        ["PYTHON", "SQL", "POWERSHELL", "PREFECT", "DBT"],
        ["TERRAFORM", "AZURE", "AWS", "SNOWFLAKE"],
        ["SQL SERVER", "POSTGRES", "KAFKA", "DOCKER", "GITHUB ACTIONS"],
        ["FASTAPI", "OPENTELEMETRY", "DELTA LAKE", "SUPABASE"],
    ],
    "lit": "SQL SERVER",
    "signoff": "See you outside.",
    "footer_index": "MALLORY CULBERT · README · NO GH-0003 · MC · 12/2026",
}

# --------------------------------------------------------------------------
# Tokens
# --------------------------------------------------------------------------
RADIUM = "#CBF54F"
CREAM = "#F4F1E0"
SUB = "#F6F0E1"
META = "#D3DBD0"
DIM = "#9DB0A7"
GOLD = "#A3A068"
RING = "#8F8C55"
CORE = "#5E652F"
SPARK = "#CBD0C6"
AMETHYST = "#C6A3CE"
HELIO = "#96709F"
FIELD = "#17302A"
PANEL = "#1E3A31"
WELL = "#12261F"
LINE = "#3E5C52"
SOCKET = "#0F231C"
# tile system · glaze key (base, glow)
GLAZE = {
    "blackout": ("#0A1F18", "#1F8F68"),
    "bottle": ("#0E3B2C", "#1FA877"),
    "verdigris_deep": ("#2C5246", "#2F8A70"),
    "verdigris": ("#3F6A5C", "#3E9C80"),
    "malachite": ("#12694D", "#27BD88"),
    "absinthe": ("#3E9467", "#9FD457"),
    "radium": ("#CBF54F", "#DDF96A"),
}
GROUT = "#050D0A"
BRASS = "#B5A857"

# The LinkedIn header's mist, sampled on an 8 x 5 grid from the banner's own ground.
MIST = [
    ["#2D4B41", "#3C5E53", "#43665A", "#426959", "#3F6455", "#39584F", "#37544D", "#2E4C44"],
    ["#406358", "#52786B", "#557B6E", "#4E7566", "#4A6B61", "#475E5C", "#435857", "#354B49"],
    ["#2E5345", "#375E52", "#395F5A", "#3B5F5C", "#3C5D5C", "#3B5655", "#354F49", "#2B473F"],
    ["#2A4E40", "#355A50", "#395C5A", "#375958", "#426561", "#4F6F67", "#536E60", "#445E52"],
    ["#2A4C40", "#2C4D42", "#274841", "#2D4F49", "#3A5B54", "#466155", "#485F53", "#3C5247"],
]

FONT_FILES = {
    "BodoniModa-Italic.ttf": "ofl/bodonimoda/BodoniModa-Italic%5Bopsz,wght%5D.ttf",
    "PoiretOne-Regular.ttf": "ofl/poiretone/PoiretOne-Regular.ttf",
    "SpaceMono-Regular.ttf": "ofl/spacemono/SpaceMono-Regular.ttf",
    "SpaceMono-Bold.ttf": "ofl/spacemono/SpaceMono-Bold.ttf",
    "Limelight-Regular.ttf": "ofl/limelight/Limelight-Regular.ttf",
}


def ensure_fonts():
    FONTS.mkdir(exist_ok=True)
    for name, src in FONT_FILES.items():
        p = FONTS / name
        if not p.exists():
            url = "https://raw.githubusercontent.com/google/fonts/main/" + src
            print("fetching", name)
            urllib.request.urlretrieve(url, p)
    for name, loc in (("BodoniModa-Hero.ttf", {"opsz": 54, "wght": 900}), ("BodoniModa-Disp.ttf", {"opsz": 30, "wght": 900})):
        p = FONTS / name
        if not p.exists():
            inst = instancer.instantiateVariableFont(TTFont(FONTS / "BodoniModa-Italic.ttf"), loc)
            inst.save(p)


def num(v):
    s = "%.1f" % v
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Face:
    """One typeface: shapes a string with HarfBuzz and returns its outline as SVG path data."""

    def __init__(self, filename):
        path = FONTS / filename
        self.tt = TTFont(path)
        self.gs = self.tt.getGlyphSet()
        self.upem = self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(path.read_bytes()))
        os2 = self.tt["OS/2"]
        self.cap = (getattr(os2, "sCapHeight", 0) or 0.7 * self.upem) / self.upem
        self.xh = (getattr(os2, "sxHeight", 0) or 0.5 * self.upem) / self.upem

    def layout(self, s, size, tracking=0.0):
        buf = hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": True, "liga": True})
        k = size / self.upem
        x, out = 0.0, []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            out.append((info.codepoint, x + pos.x_offset * k, -pos.y_offset * k, pos.x_advance * k))
            x += pos.x_advance * k + tracking
        return out, (x - tracking if out else 0.0)

    def width(self, s, size, tracking=0.0):
        return self.layout(s, size, tracking)[1]

    def d(self, s, size, x, y, tracking=0.0, anchor="start"):
        glyphs, w = self.layout(s, size, tracking)
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        k = size / self.upem
        pen = SVGPathPen(self.gs, ntos=num)
        for gid, gx, gy, _ in glyphs:
            self.gs[self.tt.getGlyphName(gid)].draw(TransformPen(pen, (k, 0, 0, -k, x + gx, y + gy)))
        return pen.getCommands(), w, x

    def arc(self, s, size, cx, cy, r, tracking=0.0, start_deg=None):
        """Outline of s set along a circle of radius r centred on (cx, cy), reading left to right over the top."""
        glyphs, w = self.layout(s, size, tracking)
        k = size / self.upem
        span = w / r
        a0 = -math.pi / 2 - span / 2 if start_deg is None else math.radians(start_deg)
        pen = SVGPathPen(self.gs, ntos=num)
        for gid, gx, _, adv in glyphs:
            mid = a0 + (gx + adv / 2) / r
            px, py = cx + r * math.cos(mid), cy + r * math.sin(mid)
            rot = mid + math.pi / 2
            c, s_ = math.cos(rot), math.sin(rot)
            # glyph space: origin at the glyph's horizontal centre on the baseline
            t = (k * c, k * s_, k * s_, -k * c, px - (adv / 2) * c, py - (adv / 2) * s_)
            self.gs[self.tt.getGlyphName(gid)].draw(TransformPen(pen, t))
        return pen.getCommands()


F = {}


def load_faces():
    ensure_fonts()
    F["hero"] = Face("BodoniModa-Hero.ttf")
    F["disp"] = Face("BodoniModa-Disp.ttf")
    F["sub"] = Face("PoiretOne-Regular.ttf")
    F["mono"] = Face("SpaceMono-Regular.ttf")
    F["monob"] = Face("SpaceMono-Bold.ttf")
    F["lime"] = Face("Limelight-Regular.ttf")


# --------------------------------------------------------------------------
# Shared drawing
# --------------------------------------------------------------------------
def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    A, B = hex2rgb(a), hex2rgb(b)
    return "#%02X%02X%02X" % tuple(round(A[i] + (B[i] - A[i]) * t) for i in range(3))


def mist(W, H, uid, rows=(0, 5), cols=(0, 8), shade=0.0, reach=1.15):
    """The banner's green mist as overlapping soft lights. No bitmap, no filter."""
    r0, r1 = rows
    c0, c1 = cols
    grid = [row[c0:c1] for row in MIST[r0:r1]]
    ny, nx = len(grid), len(grid[0])
    cw, ch = W / nx, H / ny
    flat = [c for row in grid for c in row]
    avg = "#%02X%02X%02X" % tuple(round(sum(hex2rgb(c)[i] for c in flat) / len(flat)) for i in range(3))
    defs, body = [], ['<rect width="%s" height="%s" fill="%s"/>' % (num(W), num(H), avg)]
    rad = max(cw, ch) * reach
    for j, row in enumerate(grid):
        for i, col in enumerate(row):
            gid = "%s-m%d-%d" % (uid, j, i)
            cx, cy = (i + 0.5) * cw, (j + 0.5) * ch
            defs.append(
                '<radialGradient id="%s" gradientUnits="userSpaceOnUse" cx="%s" cy="%s" r="%s">'
                '<stop offset="0" stop-color="%s"/><stop offset=".55" stop-color="%s" stop-opacity=".55"/>'
                '<stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (gid, num(cx), num(cy), num(rad), col, col, col)
            )
            body.append('<rect width="%s" height="%s" fill="url(#%s)"/>' % (num(W), num(H), gid))
    if shade:
        body.append('<rect width="%s" height="%s" fill="%s" opacity="%s"/>' % (num(W), num(H), SOCKET, num2(shade)))
    return "".join(defs), "".join(body)


def num2(v):
    s = ("%.2f" % v).rstrip("0").rstrip(".")
    return s[1:] if s.startswith("0.") else (s or "0")


def grit(W, H, uid, seed=9026, scan=True, grain=True):
    """Grain plus scanlines, as two cheap pattern fills."""
    defs, body = [], []
    if scan:
        defs.append('<pattern id="%s-scan" width="4" height="6" patternUnits="userSpaceOnUse"><rect width="4" height="1.6" fill="#081813" opacity=".12"/></pattern>' % uid)
        body.append('<rect width="%s" height="%s" fill="url(#%s-scan)"/>' % (num(W), num(H), uid))
    if grain:
        rnd = random.Random(seed)
        light, dark = [], []
        for _ in range(520):
            x, y = rnd.randrange(0, 220), rnd.randrange(0, 220)
            (light if rnd.random() < 0.5 else dark).append("M%d %dh1v1h-1z" % (x, y))
        defs.append(
            '<pattern id="%s-grain" width="220" height="220" patternUnits="userSpaceOnUse">'
            '<path d="%s" fill="#FFFFFF" opacity=".07"/><path d="%s" fill="#000000" opacity=".1"/></pattern>' % (uid, "".join(light), "".join(dark))
        )
        body.append('<rect width="%s" height="%s" fill="url(#%s-grain)"/>' % (num(W), num(H), uid))
    return "".join(defs), "".join(body)


def three_lines(x, y, scale, colour, sw=2.0):
    """The three-line mark: speed lines leading into a kicker. (x, y) is its top-left corner."""
    s = scale
    out = []
    for x1, x2, yy in ((10, 52, 1), (0, 43, 7), (6, 48, 13)):
        out.append('<line x1="%s" y1="%s" x2="%s" y2="%s"/>' % (num(x + x1 * s), num(y + yy * s), num(x + x2 * s), num(y + yy * s)))
    return '<g stroke="%s" stroke-width="%s">%s</g>' % (colour, num(sw * s), "".join(out))


def diamond(x, y, s, fill, opacity):
    return '<path d="M%s %sl%s %s-%s %s-%s-%sz" fill="%s" opacity="%s"/>' % (num(x), num(y - s), num(s), num(s), num(s), num(s), num(s), num(s), fill, num2(opacity))


def dial(cx, cy, k=1.0, rings=(70, 110, 155, 205), ticks=True, core=22, sw=1.0, hairs=True):
    """The Dial as the LinkedIn header draws it: gold hairline rings, eight ticks, an unlit olive core."""
    op = (0.45, 0.55, 0.48, 0.4, 0.4, 0.4)
    out = ['<g fill="none" stroke="%s" stroke-width="%s">' % (RING, num(sw))]
    for i, r in enumerate(rings):
        out.append('<circle cx="%s" cy="%s" r="%s" opacity="%s"/>' % (num(cx), num(cy), num(r * k), num2(op[i % len(op)])))
    if ticks:
        r_in, r_out = (rings[-1] + 10) * k, (rings[-1] + 57) * k
        out.append('<g opacity=".5">')
        for deg in range(0, 360, 45):
            a = math.radians(deg)
            out.append('<line x1="%s" y1="%s" x2="%s" y2="%s"/>' % (num(cx + r_in * math.cos(a)), num(cy + r_in * math.sin(a)), num(cx + r_out * math.cos(a)), num(cy + r_out * math.sin(a))))
        out.append("</g>")
    out.append("</g>")
    if core:
        out.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (num(cx), num(cy), num(core * k), CORE))
    return "".join(out)


def svg(W, H, label, defs, body):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" width="%s" height="%s" role="img" aria-label="%s">'
        "<title>%s</title><defs>%s</defs>%s</svg>\n" % (num(W), num(H), num(W), num(H), label, label, defs, body)
    )


def write(name, text):
    OUT.mkdir(exist_ok=True)
    (OUT / (name + ".svg")).write_text(text, encoding="utf-8")
    print("%-18s %6.1f KB" % (name + ".svg", len(text.encode()) / 1024))


# --------------------------------------------------------------------------
# Type helpers: every string is outlined once, stored in <defs>, and reused.
# --------------------------------------------------------------------------
class Sheet:
    """Collects <defs> and body markup for one picture."""

    def __init__(self, uid, W, H):
        self.uid, self.W, self.H = uid, W, H
        self.defs, self.body, self.n = [], [], 0

    def text(self, face, s, size, x, y, tracking=0.0, anchor="start"):
        """Outline a string into <defs>; returns (id, width, left edge)."""
        d, w, x0 = F[face].d(s, size, x, y, tracking, anchor)
        self.n += 1
        tid = "%s-t%d" % (self.uid, self.n)
        self.defs.append('<path id="%s" d="%s"/>' % (tid, d))
        return tid, w, x0

    def arc(self, face, s, size, cx, cy, r, tracking=0.0):
        d = F[face].arc(s, size, cx, cy, r, tracking)
        self.n += 1
        tid = "%s-t%d" % (self.uid, self.n)
        self.defs.append('<path id="%s" d="%s"/>' % (tid, d))
        return tid

    def use(self, tid, fill, extra=""):
        return '<use href="#%s" fill="%s"%s/>' % (tid, fill, (" " + extra) if extra else "")

    def put(self, *parts):
        self.body.extend(parts)

    def say(self, face, s, size, x, y, fill, tracking=0.0, anchor="start", extra=""):
        tid, w, x0 = self.text(face, s, size, x, y, tracking, anchor)
        self.put(self.use(tid, fill, extra))
        return w, x0

    def ground(self, rows=(0, 5), cols=(0, 8), shade=0.0, scan=True, grain=True, seed=9026):
        d, b = mist(self.W, self.H, self.uid, rows, cols, shade)
        self.defs.append(d)
        self.put(b)
        d, b = grit(self.W, self.H, self.uid, seed, scan, grain)
        self.defs.append(d)
        return b  # caller places the grit above the mist and its shading

    def save(self, name, label):
        write(name, svg(self.W, self.H, label, "".join(self.defs), "".join(self.body)))


def fit(face, s, size, max_w, tracking=0.0):
    w = F[face].width(s, size, tracking)
    return size if w <= max_w else size * max_w / w


# --------------------------------------------------------------------------
# 1 · Header
# --------------------------------------------------------------------------
def header():
    W, H = 1200, 400
    C = CONTENT
    S = Sheet("h", W, H)
    g = S.ground()
    # edge depth, so the type sits in the lit part of the mist
    S.defs.append('<linearGradient id="h-edge" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#0F241D" stop-opacity=".42"/><stop offset=".2" stop-color="#0F241D" stop-opacity="0"/><stop offset=".86" stop-color="#0F241D" stop-opacity="0"/><stop offset="1" stop-color="#0F241D" stop-opacity=".4"/></linearGradient>')
    S.defs.append('<linearGradient id="h-top" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#0F241D" stop-opacity=".38"/><stop offset=".22" stop-color="#0F241D" stop-opacity="0"/><stop offset=".8" stop-color="#0F241D" stop-opacity="0"/><stop offset="1" stop-color="#0F241D" stop-opacity=".42"/></linearGradient>')
    S.put('<rect width="1200" height="400" fill="url(#h-edge)"/><rect width="1200" height="400" fill="url(#h-top)"/>', g)
    # the Dial, cropped by the right edge: the one broken symmetry
    cx, cy = 1062, 200
    S.put(dial(cx, cy, 1.0))
    S.put('<g stroke="#55604F" stroke-width="1" opacity=".6"><line x1="716" y1="200" x2="846" y2="200"/><line x1="%d" y1="0" x2="%d" y2="62"/><line x1="%d" y1="338" x2="%d" y2="400"/></g>' % (cx, cx, cx, cx))
    for x, y, s, col, op in ((486, 46, 4, SPARK, 0.6), (880, 352, 3, SPARK, 0.5), (925, 96, 3, SPARK, 0.45), (762, 128, 3, AMETHYST, 0.6), (300, 362, 2.5, SPARK, 0.4)):
        S.put(diamond(x, y, s, col, op))
    x0 = 72
    # kicker: the one lit thing. It charges on entry and decays slowly.
    kid, _, _ = S.text("mono", C["kicker"], 20, x0 + 84, 88, tracking=5)
    mark = three_lines(x0, 73, 64 / 52, RADIUM)
    S.defs.append('<filter id="h-kglow" x="-10%" y="-200%" width="120%" height="500%"><feGaussianBlur stdDeviation="5"/></filter>')
    S.put('<g filter="url(#h-kglow)" opacity=".4">%s%s<animate attributeName="opacity" values="0;1;.4" keyTimes="0;.1;1" dur="6s" calcMode="spline" keySplines=".3 0 .6 1;.1 .6 .3 1" fill="freeze"/></g>' % (mark, S.use(kid, RADIUM)))
    S.put('<g>%s%s<animate attributeName="opacity" values="0;1" dur=".7s" fill="freeze"/></g>' % (mark, S.use(kid, RADIUM)))
    # name
    size = fit("hero", C["name"], 104, 800)
    nid, _, _ = S.text("hero", C["name"], size, x0 - 4, 204)
    S.defs.append('<filter id="h-nglow" x="-5%" y="-40%" width="110%" height="180%"><feGaussianBlur stdDeviation="11"/></filter>')
    S.put('<g><g filter="url(#h-nglow)" opacity=".42">%s</g>%s%s<animate attributeName="opacity" values="0;0;1" keyTimes="0;.15;1" dur="1.9s" fill="freeze"/></g>' % (S.use(nid, "#EBF4BE"), S.use(nid, "#0A1411", 'opacity=".3" transform="translate(0 3)"'), S.use(nid, CREAM)))
    # sub, rule, meta
    sid, _, _ = S.text("sub", C["sub"], fit("sub", C["sub"], 30, 860, 0.6), x0, 258, tracking=0.6)
    S.put('<g>%s%s<animate attributeName="opacity" values="0;0;1" keyTimes="0;.45;1" dur="2.4s" fill="freeze"/></g>' % (S.use(sid, "#0A1411", 'opacity=".55" transform="translate(0 1.5)"'), S.use(sid, SUB)))
    S.put('<rect x="%d" y="282" width="68" height="3" fill="%s"/>' % (x0, RING))
    mid, _, _ = S.text("mono", C["meta"], fit("mono", C["meta"], 17, 880, 2.2), x0, 322, tracking=2.2)
    S.put(S.use(mid, "#0A1411", 'opacity=".5" transform="translate(0 1)"'), S.use(mid, META))
    S.say("mono", C["serial"], 13, 1144, 372, DIM, tracking=2.6, anchor="end")
    S.save("header", "Mallory Culbert. Dada engineer, LeisureOps. Self-healing data infrastructure designed with humans in mind.")


# --------------------------------------------------------------------------
# 2 · Typing line: Space Mono, typed and erased by a sliding cover. No clip paths.
# --------------------------------------------------------------------------
def typing():
    W, H = 1200, 64
    S = Sheet("t", W, H)
    size, track = 21.0, 1.6
    step = F["mono"].layout("M", size)[0][0][3] + track  # one character cell
    base = 40
    S.put('<rect width="1200" height="64" fill="%s"/>' % WELL)
    S.put('<rect y="0" width="1200" height="1" fill="%s"/><rect y="63" width="1200" height="1" fill="%s"/>' % (LINE, LINE))
    S.put(three_lines(36, 25, 0.62, RING, sw=2.4), three_lines(1132, 25, 0.62, RING, sw=2.4))
    lines = CONTENT["typing"]
    type_s, hold_s, erase_s, gap_s = 0.058, 2.4, 0.022, 0.45
    total = sum(len(l) * (type_s + erase_s) + hold_s + gap_s for l in lines)
    xs, ts, starts = [], [], []
    t = 0.0
    lefts = []
    for l in lines:
        w = len(l) * step - track
        lefts.append((W - w) / 2)
    for k, l in enumerate(lines):
        n, x0 = len(l), lefts[k]
        starts.append(t)
        for i in range(n + 1):  # type forward
            xs.append(x0 + i * step)
            ts.append(t)
            t += type_s
        t += hold_s - type_s
        for i in range(n - 1, -1, -1):  # erase
            xs.append(x0 + i * step)
            ts.append(t)
            t += erase_s
        t += gap_s
    key_times = ";".join(("%.4f" % (v / total)).rstrip("0").rstrip(".") or "0" for v in ts)
    for k, l in enumerate(lines):
        tid, _, _ = S.text("mono", l, size, lefts[k], base, tracking=track)
        vals = ";".join("1" if j == k else "0" for j in range(len(lines)))
        kt = ";".join(("%.4f" % (s / total)).rstrip("0").rstrip(".") or "0" for s in starts)
        S.put('<g opacity="%d">%s<animate attributeName="opacity" calcMode="discrete" values="%s" keyTimes="%s" dur="%.2fs" repeatCount="indefinite"/></g>' % (1 if k == 0 else 0, S.use(tid, RADIUM), vals, kt, total))
    end0 = lefts[0] + len(lines[0]) * step
    cover_vals = ";".join(num(v - 1) for v in xs)
    caret_vals = ";".join(num(v + 2) for v in xs)
    S.put('<rect x="%s" y="14" width="1100" height="36" fill="%s"><animate attributeName="x" calcMode="discrete" values="%s" keyTimes="%s" dur="%.2fs" repeatCount="indefinite"/></rect>' % (num(end0 - 1), WELL, cover_vals, key_times, total))
    # the cover must not swallow the right-hand mark
    S.put('<rect x="1100" y="14" width="100" height="36" fill="%s"/>' % WELL, three_lines(1132, 25, 0.62, RING, sw=2.4))
    S.put('<rect x="%s" y="20" width="11" height="25" fill="%s"><animate attributeName="x" calcMode="discrete" values="%s" keyTimes="%s" dur="%.2fs" repeatCount="indefinite"/><animate attributeName="opacity" calcMode="discrete" values="1;0" keyTimes="0;.55" dur="0.9s" repeatCount="indefinite"/></rect>' % (num(end0 + 2), GOLD, caret_vals, key_times, total))
    S.save("typing", " ".join(l.lstrip("> ") for l in lines))


# --------------------------------------------------------------------------
# 3 · Link buttons
# --------------------------------------------------------------------------
def buttons():
    for name, label in CONTENT["buttons"].items():
        w = F["mono"].width(label, 13, 2.8)
        W, H = round(w + 74), 44
        S = Sheet(name, W, H)
        S.put('<rect width="%d" height="44" fill="%s"/><rect x=".5" y=".5" width="%d" height="43" fill="none" stroke="%s"/>' % (W, FIELD, W - 1, GOLD))
        S.put(diamond(24, 22, 4, HELIO, 1))
        S.say("mono", label, 13, 40, 26.6, CREAM, tracking=2.8)
        S.save(name, label.title() if label != "MALLORY.TECH" else "mallory.tech")
    label = CONTENT["cta"]
    w = F["monob"].width(label, 14, 3.4)
    W = round(w + 84)
    S = Sheet("btn-say-hi", W, 48)
    S.put('<rect width="%d" height="48" fill="%s"/><rect x="3.5" y="3.5" width="%d" height="41" fill="none" stroke="%s" opacity=".55"/>' % (W, CREAM, W - 7, WELL))
    S.say("monob", label, 14, W / 2, 29, WELL, tracking=3.4, anchor="middle")
    S.save("btn-say-hi", "Say hi")


# --------------------------------------------------------------------------
# 4 · Highlight plates
# --------------------------------------------------------------------------
def stats():
    for i, (n, a, b) in enumerate(CONTENT["stats"], 1):
        W, H = 372, 84
        S = Sheet("s%d" % i, W, H)
        S.put('<rect width="372" height="84" fill="%s"/><rect width="112" height="84" fill="%s"/>' % (FIELD, WELL))
        S.put('<rect x=".5" y=".5" width="371" height="83" fill="none" stroke="%s"/><rect x="112" y="0" width="1" height="84" fill="%s"/>' % (LINE, GOLD))
        size = fit("disp", n, 50, 80)
        S.say("disp", n, size, 55, 42 + size * 0.33, CREAM, anchor="middle")
        S.say("mono", a, 11.5, 134, 36, DIM, tracking=2.4)
        S.say("mono", b, fit("mono", b, 13.5, 214, 2.0), 134, 58, META, tracking=2.0)
        S.save("stat-%d" % i, "%s: %s %s" % (n, a.lower(), b.lower()))


# --------------------------------------------------------------------------
# 5 · Section headers: the Notion-header grammar, cut down to a strip
# --------------------------------------------------------------------------
def sections():
    names = CONTENT["sections"]
    for i, name in enumerate(names, 1):
        W, H = 1200, 84
        uid = "c%d" % i
        S = Sheet(uid, W, H)
        g = S.ground(rows=(2, 4), cols=(0, 8), shade=0.5, seed=9026 + i)
        S.put(g)
        S.put('<rect y="0" width="1200" height="1" fill="%s" opacity=".7"/><rect y="83" width="1200" height="1" fill="%s" opacity=".7"/>' % (LINE, LINE))
        S.put(three_lines(36, 34, 1.0, RING))
        S.say("mono", "%02d/%02d" % (i, len(names)), 14, 106, 47, DIM, tracking=3)
        tid, w, x = S.text("lime", name, 38, 204, 55.5, tracking=1.5)
        S.put(S.use(tid, RADIUM, 'opacity=".42" transform="translate(2 1)"'), S.use(tid, CREAM))
        S.put('<rect x="%s" y="41" width="64" height="2" fill="%s"/>' % (num(x + w + 30), HELIO))
        # the Dial at the right edge keeps count: its hand moves a quarter turn per section
        cx, cy = 1118, 42
        S.put(dial(cx, cy, 1.0, rings=(20, 36, 56, 80), ticks=False, core=0, sw=1.0))
        a = math.radians((i - 1) * 90 - 90)
        S.put('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="2"/>' % (num(cx), num(cy), num(cx + 36 * math.cos(a)), num(cy + 36 * math.sin(a)), GOLD))
        for h in range(4):
            b = math.radians(h * 90 - 90)
            S.put('<circle cx="%s" cy="%s" r="%s" fill="%s" opacity="%s"/>' % (num(cx + 36 * math.cos(b)), num(cy + 36 * math.sin(b)), "3.2" if h == i - 1 else "2", GOLD, "1" if h == i - 1 else ".55"))
        S.put('<circle cx="%s" cy="%s" r="6.5" fill="%s"/>' % (num(cx), num(cy), CORE))
        S.save("sec-%s" % name.lower(), name.title())


# --------------------------------------------------------------------------
# 6 · Project tiles: one palette, four costumes
# --------------------------------------------------------------------------
def tile_base(uid, cols, shade, seed):
    S = Sheet(uid, 560, 180)
    g = S.ground(rows=(0, 5), cols=cols, shade=shade, seed=seed)
    S.put(g)
    return S


def tile_hourwatch():
    k, title, sub = CONTENT["tiles"]["hourwatch"]
    S = tile_base("ph", (0, 5), 0.34, 11)
    cx, cy = 444, 90
    # orbit and watch face
    S.put('<g fill="none" stroke="%s"><ellipse cx="%d" cy="%d" rx="138" ry="40" transform="rotate(-24 %d %d)" opacity=".5"/><ellipse cx="%d" cy="%d" rx="112" ry="24" transform="rotate(31 %d %d)" opacity=".3"/></g>' % (RING, cx, cy, cx, cy, cx, cy, cx, cy))
    S.put(dial(cx, cy, 1.0, rings=(30, 50, 70), ticks=False, core=6, sw=1.0))
    ticks = []
    for h in range(12):
        a = math.radians(h * 30 - 90)
        ticks.append('<line x1="%s" y1="%s" x2="%s" y2="%s"/>' % (num(cx + 76 * math.cos(a)), num(cy + 76 * math.sin(a)), num(cx + 84 * math.cos(a)), num(cy + 84 * math.sin(a))))
    S.put('<g stroke="%s" opacity=".6">%s</g>' % (GOLD, "".join(ticks)))
    # a satellite on the orbit
    a = math.radians(-24)
    sx, sy = cx + 138 * math.cos(math.radians(205)) * math.cos(a) - 40 * math.sin(math.radians(205)) * math.sin(a), cy + 138 * math.cos(math.radians(205)) * math.sin(a) + 40 * math.sin(math.radians(205)) * math.cos(a)
    S.put(diamond(sx, sy, 4, CREAM, 0.9))
    # the one lit thing: a lume pip at ten o'clock, seated in a dark socket
    pa = math.radians(10 * 30 - 90)
    px, py = cx + 50 * math.cos(pa), cy + 50 * math.sin(pa)
    S.defs.append('<radialGradient id="ph-lume"><stop offset="0" stop-color="%s" stop-opacity=".55"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (RADIUM, RADIUM))
    S.put('<circle cx="%s" cy="%s" r="20" fill="url(#ph-lume)"/><circle cx="%s" cy="%s" r="9" fill="%s"/><circle cx="%s" cy="%s" r="5.5" fill="%s"/>' % (num(px), num(py), num(px), num(py), SOCKET, num(px), num(py), RADIUM))
    S.put(three_lines(28, 30, 0.62, RING, sw=2.4))
    S.say("mono", k, 11.5, 70, 40, META, tracking=3)
    tid, _, _ = S.text("disp", title, 54, 26, 106)
    S.put(S.use(tid, "#0A1411", 'opacity=".3" transform="translate(0 2)"'), S.use(tid, CREAM))
    S.say("sub", sub, 19, 28, 142, SUB, tracking=0.4)
    S.save("tile-hourwatch", "Hourwatch. Space tech, in progress.")


def tile_economist():
    k, title, tag = CONTENT["tiles"]["economist"]
    S = tile_base("pe", (2, 7), 0.5, 12)
    S.put('<g fill="%s"><rect x="28" y="24" width="504" height="3"/><rect x="28" y="31" width="504" height="1" opacity=".8"/><rect x="28" y="124" width="504" height="1" opacity=".8"/><rect x="28" y="129" width="504" height="3"/></g>' % CREAM)
    S.say("mono", k, 10.5, 280, 54, DIM, tracking=3.2, anchor="middle")
    size = fit("lime", title, 37, 490, 1.2)
    tid, _, _ = S.text("lime", title, size, 280, 102, tracking=1.2, anchor="middle")
    S.put(S.use(tid, RADIUM, 'opacity=".4" transform="translate(2 1)"'), S.use(tid, CREAM))
    S.put(diamond(40, 50, 3, HELIO, 1), diamond(520, 50, 3, HELIO, 1))
    S.say("mono", tag, 10.5, 280, 156, META, tracking=2.6, anchor="middle")
    S.save("tile-economist", "The Leisure Economist. LeisureOps on Substack.")


def tile_scaries():
    k, _, bye = CONTENT["tiles"]["scaries"]
    S = tile_base("ps", (3, 8), 0.56, 13)
    S.put('<g fill="none" stroke="%s"><rect x="10.5" y="10.5" width="539" height="159" opacity=".75"/><rect x="15.5" y="15.5" width="529" height="149" opacity=".4"/></g>' % GOLD)
    S.say("sub", "YES", 19, 40, 48, CREAM, tracking=3)
    S.say("sub", "NO", 19, 520, 48, CREAM, tracking=3, anchor="end")
    # a moon for YES and a sun for NO, drawn, not typed
    S.put('<path d="M106 34a10 10 0 1 0 0 16a8 8 0 1 1 0-16z" fill="%s" opacity=".85"/>' % GOLD)
    S.put('<g stroke="%s" opacity=".85"><circle cx="462" cy="42" r="5.5" fill="none"/>%s</g>' % (GOLD, "".join('<line x1="%s" y1="%s" x2="%s" y2="%s"/>' % (num(462 + 8 * math.cos(math.radians(d))), num(42 + 8 * math.sin(math.radians(d))), num(462 + 11.5 * math.cos(math.radians(d))), num(42 + 11.5 * math.sin(math.radians(d)))) for d in range(0, 360, 45))))
    tid = S.arc("lime", k, 30, 280, 466, 388, tracking=5)
    S.put(S.use(tid, CREAM))
    # planchette, pointing at the letters
    S.put('<g transform="translate(280 122) scale(.82)"><path d="M0 -31C8 -25 19 -19 24 -6C30 10 17 26 0 26C-17 26 -30 10 -24 -6C-19 -19 -8 -25 0 -31Z" fill="%s" opacity=".92"/><circle cx="0" cy="4" r="9" fill="%s"/><circle cx="0" cy="4" r="9" fill="none" stroke="%s"/></g>' % (GOLD, SOCKET, CREAM))
    w, x = S.say("mono", bye, 10.5, 280, 158, META, tracking=3.4, anchor="middle")
    S.put(diamond(x - 16, 154.5, 3, SPARK, 0.7), diamond(x + w + 16, 154.5, 3, SPARK, 0.7))
    S.save("tile-scaries", "Sunday Scaries. Database horror stories.")


def tile_more():
    k, title, sub = CONTENT["tiles"]["more"]
    S = tile_base("pm", (1, 6), 0.4, 14)
    rnd = random.Random(7)
    nodes = [(386, 44), (446, 30), (508, 58), (402, 96), (466, 84), (526, 118), (430, 146), (364, 132), (492, 150)]
    links = [(0, 1), (1, 2), (0, 3), (1, 4), (3, 4), (4, 2), (4, 5), (3, 7), (3, 6), (4, 6), (6, 8), (5, 8), (6, 7)]
    S.put('<g stroke="%s" opacity=".55">%s</g>' % (RING, "".join('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (nodes[a] + nodes[b]) for a, b in links)))
    for i, (x, y) in enumerate(nodes):
        if i == 4:
            S.put('<circle cx="%d" cy="%d" r="7" fill="%s"/>' % (x, y, AMETHYST))
        else:
            S.put('<circle cx="%d" cy="%d" r="%s" fill="%s" stroke="%s"/>' % (x, y, "4.5" if i % 2 else "3.5", SOCKET, GOLD))
    S.put(three_lines(28, 30, 0.62, RING, sw=2.4))
    S.say("mono", k, 11.5, 70, 40, META, tracking=3)
    tid, _, _ = S.text("disp", title, 48, 26, 104)
    S.put(S.use(tid, "#0A1411", 'opacity=".3" transform="translate(0 2)"'), S.use(tid, CREAM))
    S.say("sub", sub, 19, 28, 142, SUB, tracking=0.4)
    S.save("tile-more", "Everything else. More work on GitHub.")


# --------------------------------------------------------------------------
# 7 · Stack: the tile system. Running bond, half offset, one Radium tile.
# --------------------------------------------------------------------------
def stack():
    rows = CONTENT["stack"]
    tw, th, j = 232, 112, 8
    W = 1200
    H = len(rows) * th + (len(rows) + 1) * j
    S = Sheet("k", W, H)
    S.put('<rect width="%d" height="%d" fill="%s"/>' % (W, H, GROUT))
    S.defs.append('<linearGradient id="k-glaze" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".16"/><stop offset=".45" stop-color="#FFFFFF" stop-opacity="0"/><stop offset="1" stop-color="#000000" stop-opacity=".22"/></linearGradient>')
    brass = []
    for r in range(len(rows) + 1):
        brass.append('<rect x="0" y="%s" width="%d" height="1.5"/>' % (num(r * (th + j) + j / 2 - 0.75), W))
    order = ["deep", "ground", "light", "ground"]
    for r, labels in enumerate(rows):
        y = j + r * (th + j)
        offset = 0 if r % 2 == 0 else -(tw + j) / 2
        x = j / 2 + offset
        c = 0
        labels = list(labels)
        while x < W:
            is_half = x < 0 or x + tw > W
            label = None if is_half or not labels else labels.pop(0)
            kind = order[(c + r) % 4]
            if kind == "deep":
                glaze = "blackout" if r % 2 == 0 else "bottle"
            elif kind == "light":
                glaze = "absinthe" if r % 2 == 0 else "malachite"
            else:
                glaze = "verdigris_deep" if (c + r) % 4 == 1 else "verdigris"
            lit = label == CONTENT["lit"]
            if lit:
                glaze = "radium"
            base_c, glow_c = GLAZE[glaze]
            gid = "k-g-%s" % glaze
            if not any(gid in d for d in S.defs):
                S.defs.append('<radialGradient id="%s" cx=".28" cy=".2" r=".9"><stop offset="0" stop-color="%s" stop-opacity="%s"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (gid, glow_c, ".8" if lit else ".3", glow_c))
            S.put('<rect x="%s" y="%s" width="%d" height="%d" rx="3" fill="%s"/>' % (num(x), num(y), tw, th, base_c))
            S.put('<rect x="%s" y="%s" width="%d" height="%d" rx="3" fill="url(#%s)"/>' % (num(x), num(y), tw, th, gid))
            S.put('<rect x="%s" y="%s" width="%d" height="%d" rx="3" fill="url(#k-glaze)"/>' % (num(x), num(y), tw, th))
            # one hard sheen per tile, never centred
            sx = x + tw * (0.56 if (c + r) % 2 else 0.16)
            S.put('<path d="M%s %sh%s l-%s %s h-%sz" fill="#FFFFFF" opacity="%s"/>' % (num(sx + 44), num(y + 2), num(26), num(44), num(th - 4), num(26), ".1" if lit else ".055"))
            S.put('<path d="M%s %sh%s" stroke="#FFFFFF" stroke-opacity=".2" fill="none"/>' % (num(x + 3), num(y + 1), num(tw - 6)))
            if x > 0:
                brass.append('<rect x="%s" y="%s" width="1.5" height="%d"/>' % (num(x - j / 2 - 0.75), num(y - j / 2), th + j))
            if label:
                dark_ink = glaze in ("absinthe", "radium")
                ink = "#06140F" if dark_ink else CREAM
                size = fit("monob", label, 19, tw - 40, 2.6)
                if lit:
                    S.say("mono", "LEARNING NOW", 10.5, x + tw / 2, y + 44, "#1E3A12", tracking=3, anchor="middle")
                    S.say("monob", label, size, x + tw / 2, y + 70, ink, tracking=2.6, anchor="middle")
                else:
                    S.say("monob", label, size, x + tw / 2, y + th / 2 + size * 0.34, ink, tracking=2.6, anchor="middle")
            x += tw + j
            c += 1
    S.put('<g fill="%s" opacity=".85">%s</g>' % (BRASS, "".join(brass)))
    flat = [l for row in rows for l in row]
    S.save("stack", "Stack: " + ", ".join(w.title() if w not in ("SQL", "AWS", "DBT") else w for w in flat))


# --------------------------------------------------------------------------
# 8 · Footer
# --------------------------------------------------------------------------
def footer():
    W, H = 1200, 168
    S = Sheet("f", W, H)
    g = S.ground(rows=(3, 5), cols=(0, 8), shade=0.22, seed=77)
    S.defs.append('<linearGradient id="f-edge" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#0F241D" stop-opacity=".5"/><stop offset=".25" stop-color="#0F241D" stop-opacity="0"/><stop offset=".75" stop-color="#0F241D" stop-opacity="0"/><stop offset="1" stop-color="#0F241D" stop-opacity=".5"/></linearGradient>')
    S.put('<rect width="1200" height="168" fill="url(#f-edge)"/>', g)
    S.put(dial(1096, 84, 1.0, rings=(30, 54, 82, 114), ticks=False, core=8))
    S.put(dial(104, 84, 1.0, rings=(30, 54, 82, 114), ticks=False, core=8))
    S.put(diamond(300, 40, 3, SPARK, 0.5), diamond(905, 128, 3, SPARK, 0.5), diamond(832, 36, 2.5, AMETHYST, 0.6))
    S.put('<rect x="566" y="30" width="68" height="3" fill="%s"/>' % RING)
    tid, _, _ = S.text("hero", CONTENT["signoff"], 62, 600, 104, anchor="middle")
    S.defs.append('<filter id="f-glow" x="-10%" y="-60%" width="120%" height="220%"><feGaussianBlur stdDeviation="9"/></filter>')
    S.put('<g filter="url(#f-glow)" opacity=".4">%s</g>' % S.use(tid, "#EBF4BE"), S.use(tid, "#0A1411", 'opacity=".3" transform="translate(0 2)"'), S.use(tid, CREAM))
    S.say("mono", CONTENT["footer_index"], 12, 600, 140, DIM, tracking=3, anchor="middle")
    S.save("footer", CONTENT["signoff"])


JOBS = [header, typing, buttons, stats, sections, tile_hourwatch, tile_economist, tile_scaries, tile_more, stack, footer]

if __name__ == "__main__":
    load_faces()
    only = sys.argv[1:]
    for job in JOBS:
        if not only or job.__name__ in only:
            job()
