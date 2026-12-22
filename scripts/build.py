"""Generate the profile artwork in assets/dark and assets/light.

Engineering-drawing style: hairline strokes, drawing-sheet frames, title blocks,
one accent colour. Every asset is produced twice so it blends into GitHub's
dark and light themes (the README switches between them with <picture>).

Run:  python scripts/build.py
"""

from dataclasses import dataclass
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "assets"
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO = "SFMono-Regular, Consolas, 'Liberation Mono', Menlo, monospace"
NOMOTION = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"


@dataclass
class P:
    bg: str
    panel: str
    border: str
    line: str
    grid: str
    text: str
    muted: str
    dim: str
    accent: str
    accent_soft: str


DARK = P(bg="#0D1117", panel="#11161D", border="#2A313C", line="#3A4350", grid="#161C24",
         text="#E6EDF3", muted="#9198A1", dim="#5E6773", accent="#E3B341", accent_soft="#E3B34122")
LIGHT = P(bg="#FFFFFF", panel="#F6F8FA", border="#D0D7DE", line="#9AA4AF", grid="#EEF1F4",
          text="#1F2328", muted="#59636E", dim="#8C959F", accent="#9A6700", accent_soft="#9A670018")


def x(s: str) -> str:
    return escape(s, quote=False)


def svg(w, h, body, title, style="", defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}"><title>{x(title)}</title>'
            f"<style>{style} {NOMOTION}</style><defs>{defs}</defs>{body}</svg>\n")


def mono_w(s, size):
    return len(s) * size * 0.602


def txt(px, py, s, p_color, size=12, mono=False, weight=400, anchor="start", ls=0):
    fam = MONO if mono else SANS
    extra = f' letter-spacing="{ls}"' if ls else ""
    w = f' font-weight="{weight}"' if weight != 400 else ""
    return (f'<text x="{px:.1f}" y="{py:.1f}" font-family="{fam}" font-size="{size}"{w}{extra} '
            f'text-anchor="{anchor}" fill="{p_color}">{x(s)}</text>')


# ------------------------------------------------------------------ schematic helpers

def signal(p, sx, sy, up=True, label="", lit=False):
    """SIP-style signal symbol: post off the track, arm, two aspect heads."""
    d = -1 if up else 1
    post_top = sy + d * 16
    s = [f'<path d="M{sx} {sy + d * 4} V{post_top} H{sx + 8}" fill="none" stroke="{p.muted}" stroke-width="1.2"/>',
         f'<circle cx="{sx + 12}" cy="{post_top}" r="4" fill="{p.accent if lit else p.bg}" stroke="{p.accent if lit else p.muted}" stroke-width="1.2"/>',
         f'<circle cx="{sx + 20.5}" cy="{post_top}" r="4" fill="{p.bg}" stroke="{p.muted}" stroke-width="1.2"/>']
    if label:
        s.append(txt(sx + 28, post_top + 3.5, label, p.muted, 9, mono=True))
    return "".join(s)


def joint(p, jx, jy):
    return f'<path d="M{jx} {jy - 5} V{jy + 5}" stroke="{p.muted}" stroke-width="1.2"/>'


def tag(p, tx, ty, on=False):
    return (f'<rect x="{tx - 4}" y="{ty - 2.5}" width="8" height="5" fill="{p.accent if on else p.bg}" '
            f'stroke="{p.accent if on else p.muted}" stroke-width="1"/>')


def window(p, wx, wy, ww, wh, title):
    return (f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="5" fill="{p.bg}" stroke="{p.border}"/>'
            f'<path d="M{wx} {wy + 18} H{wx + ww}" stroke="{p.border}"/>'
            + "".join(f'<circle cx="{wx + 10 + i * 9}" cy="{wy + 9}" r="2.6" fill="none" stroke="{p.dim}"/>' for i in range(3))
            + txt(wx + ww / 2, wy + 12.5, title, p.dim, 8.5, mono=True, anchor="middle"))


# ------------------------------------------------------------------ banner

def banner(p):
    W, H = 1200, 400
    style = (".route { stroke-dasharray: 560; stroke-dashoffset: 560; animation: draw 7s ease-in-out infinite; }"
             "@keyframes draw { 0% { stroke-dashoffset: 560; } 40%, 85% { stroke-dashoffset: 0; } 100% { stroke-dashoffset: -560; } }")
    defs = (f'<pattern id="g" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="{p.grid}"/></pattern>'
            f'<marker id="ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0 0 L8 4 L0 8" fill="none" stroke="{p.dim}" stroke-width="1.2"/></marker>')
    b = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="6" fill="{p.bg}" stroke="{p.border}"/>',
         f'<rect x="16" y="16" width="{W - 32}" height="{H - 32}" fill="none" stroke="{p.border}"/>']
    # zone markers like a drawing sheet
    for i in range(8):
        zx = 16 + (W - 32) * (i + 0.5) / 8
        b.append(txt(zx, 11.5, str(i + 1), p.dim, 8, mono=True, anchor="middle"))
        b.append(txt(zx, H - 4.5, str(i + 1), p.dim, 8, mono=True, anchor="middle"))
        if i:
            tx = 16 + (W - 32) * i / 8
            b.append(f'<path d="M{tx} 16 V22 M{tx} {H - 16} V{H - 22}" stroke="{p.border}"/>')
    for i, z in enumerate("ABC"):
        zy = 16 + (H - 32) * (i + 0.5) / 3
        b.append(txt(8, zy + 3, z, p.dim, 8, mono=True, anchor="middle"))
        b.append(txt(W - 8, zy + 3, z, p.dim, 8, mono=True, anchor="middle"))

    # left: identity
    b += [txt(56, 82, "RAILWAY SIGNALLING SOFTWARE", p.accent, 11, mono=True, ls=2.5),
          txt(54, 138, "Shiva Kalyan Rayal", p.text, 44, weight=600, ls=-0.5),
          txt(54, 188, "Darapaneni", p.text, 44, weight=600, ls=-0.5),
          txt(56, 226, "Engineering software for railway signalling:", p.muted, 16.5),
          txt(56, 248, "station drawings in, KAVACH-ready data out.", p.muted, 16.5)]
    fields = [("FOCUS", "KAVACH data tooling · CAD automation"),
              ("INPUTS", "SIP · ESP · vector PDF · scans · DWG"),
              ("OUTPUTS", "DWG · RFID tag data · Table of Control")]
    fy = 282
    b.append(f'<path d="M56 {fy - 16} H540" stroke="{p.border}"/>')
    for i, (k, v) in enumerate(fields):
        yy = fy + i * 24
        b.append(txt(56, yy, k, p.dim, 10, mono=True, ls=1.5))
        b.append(txt(140, yy, v, p.text, 12, mono=True))
        b.append(f'<path d="M56 {yy + 8} H540" stroke="{p.border}"/>')

    # right: schematic figure
    fx, fy0, fw, fh = 610, 48, 560, 252
    b.append(f'<rect x="{fx}" y="{fy0}" width="{fw}" height="{fh}" fill="url(#g)" stroke="{p.border}"/>')
    track = f'stroke="{p.line}" stroke-width="1.6" fill="none"'
    L1, L2, L3 = 118, 172, 226
    b.append(f'<path d="M{fx + 20} {L1} H{fx + fw - 20}" {track}/>')
    b.append(f'<path d="M{fx + 20} {L2} H{fx + fw - 20}" {track}/>')
    b.append(f'<path d="M{fx + 120} {L2} L{fx + 164} {L3} H{fx + 400} L{fx + 444} {L2}" {track}/>')
    b.append(f'<path d="M{fx + 230} {L1} L{fx + 284} {L2}" {track}/>')
    route = f"M{fx + 40} {L1} H{fx + 230} L{fx + 284} {L2} H{fx + fw - 40}"
    b.append(f'<path class="route" d="{route}" stroke="{p.accent}" stroke-width="2.4" fill="none"/>')
    for jx in (fx + 90, fx + 200, fx + 330, fx + 480):
        b.append(joint(p, jx, L1))
    for jx in (fx + 70, fx + 220, fx + 360, fx + 500):
        b.append(joint(p, jx, L2))
    for jx in (fx + 200, fx + 360):
        b.append(joint(p, jx, L3))
    b.append(txt(fx + 145, L1 - 7, "1T", p.dim, 9, mono=True, anchor="middle"))
    b.append(txt(fx + 265, L1 - 7, "2T", p.dim, 9, mono=True, anchor="middle"))
    b.append(txt(fx + 405, L1 - 7, "3T", p.dim, 9, mono=True, anchor="middle"))
    b.append(txt(fx + 290, L2 + 16, "4T", p.dim, 9, mono=True, anchor="middle"))
    b.append(txt(fx + 430, L2 + 16, "5T", p.dim, 9, mono=True, anchor="middle"))
    b.append(txt(fx + 280, L3 + 16, "LOOP · 6T", p.dim, 9, mono=True, anchor="middle"))
    # points
    for px_, py_, lab, ly_ in ((fx + 230, L1, "101", L1 - 9), (fx + 284, L2, "102", L2 - 9),
                               (fx + 120, L2, "103", L2 - 9), (fx + 444, L2, "104", L2 - 9)):
        b.append(f'<circle cx="{px_}" cy="{py_}" r="2.4" fill="{p.bg}" stroke="{p.text}" stroke-width="1.2"/>')
        b.append(txt(px_ + 12, ly_, lab, p.muted, 8.5, mono=True, anchor="middle"))
    # signals
    b.append(signal(p, fx + 52, L1, True, "S1", lit=True))
    b.append(signal(p, fx + 300, L1, True, "S3"))
    b.append(signal(p, fx + 470, L2, False, "S4", lit=True))
    b.append(signal(p, fx + 180, L2, False, "S2"))
    # RFID tags
    for tx_, ty_, on in ((fx + 110, L1, True), (fx + 122, L1, True), (fx + 170, L1, True), (fx + 380, L1, False),
                         (fx + 330 + 50, L2, True), (fx + 392, L2, True), (fx + 520, L2, True), (fx + 90, L2, False),
                         (fx + 250, L3, False), (fx + 262, L3, False)):
        b.append(tag(p, tx_, ty_, on))
    # dimension line
    dy = 262
    b.append(f'<path d="M{fx + 40} {dy - 8} V{dy + 6} M{fx + fw - 40} {dy - 8} V{dy + 6}" stroke="{p.dim}"/>')
    b.append(f'<path d="M{fx + 46} {dy} H{fx + fw - 46}" stroke="{p.dim}" marker-start="url(#ar)" marker-end="url(#ar)"/>')
    b.append(f'<rect x="{fx + fw / 2 - 74}" y="{dy - 8}" width="148" height="16" fill="{p.bg}"/>')
    b.append(txt(fx + fw / 2, dy + 3.5, "ROUTE S1 → S4 · NTS", p.muted, 9.5, mono=True, anchor="middle"))
    # legend
    lg = fy0 + 16
    b.append(tag(p, fx + 18, lg - 3, True))
    b.append(txt(fx + 28, lg, "RFID TAG", p.dim, 8.5, mono=True))
    b.append(f'<path d="M{fx + 92} {lg - 7} V{lg + 1}" stroke="{p.muted}" stroke-width="1.2"/>')
    b.append(txt(fx + 98, lg, "TRACK CIRCUIT JOINT", p.dim, 8.5, mono=True))
    b.append(f'<path d="M{fx + 214} {lg - 3} H{fx + 232}" stroke="{p.accent}" stroke-width="2.4"/>')
    b.append(txt(fx + 238, lg, "SET ROUTE", p.dim, 8.5, mono=True))
    b.append(txt(fx, fy0 + fh + 16, "FIG. 1  STATION LAYOUT, SCHEMATIC", p.dim, 9, mono=True))

    # title block
    tbx, tby, tbw, tbh = 820, 316, 350, 64
    b.append(f'<rect x="{tbx}" y="{tby}" width="{tbw}" height="{tbh}" fill="{p.bg}" stroke="{p.border}"/>')
    b.append(f'<path d="M{tbx} {tby + 32} H{tbx + tbw} M{tbx + 230} {tby} V{tby + tbh} M{tbx + 290} {tby + 32} V{tby + tbh}" stroke="{p.border}"/>')
    b.append(txt(tbx + 8, tby + 12, "TITLE", p.dim, 7.5, mono=True))
    b.append(txt(tbx + 8, tby + 26, "KAVACH TOOLING PORTFOLIO", p.text, 11, mono=True))
    b.append(txt(tbx + 238, tby + 12, "SCALE", p.dim, 7.5, mono=True))
    b.append(txt(tbx + 238, tby + 26, "NTS", p.text, 11, mono=True))
    b.append(txt(tbx + 8, tby + 44, "DRAWN", p.dim, 7.5, mono=True))
    b.append(txt(tbx + 8, tby + 58, "S. K. R. DARAPANENI", p.text, 11, mono=True))
    b.append(txt(tbx + 238, tby + 44, "REV", p.dim, 7.5, mono=True))
    b.append(txt(tbx + 238, tby + 58, "2026.12", p.text, 11, mono=True))
    b.append(txt(tbx + 298, tby + 44, "SHEET", p.dim, 7.5, mono=True))
    b.append(txt(tbx + 298, tby + 58, "01/01", p.text, 11, mono=True))
    return svg(W, H, "".join(b), "Shiva Kalyan Rayal Darapaneni — engineering software for Indian Railways' KAVACH programme",
               style, defs)


# ------------------------------------------------------------------ typing line

PHRASES = [
    "Building KAVACH tooling: RFID tag data and Tables of Control",
    "Converting station drawings and scans into true-scale DWG",
    "Reading Signal Interlocking Plans into reviewable tables",
    "Encoding Annexure-D tag frames with PAGE-X/Y and CRC-30",
]


def typing(p):
    W, H, size = 820, 34, 15
    cw, x0 = size * 0.602, 26
    n, dur = len(PHRASES), 5.0 * len(PHRASES)
    defs, parts = [], []
    for i, ph in enumerate(PHRASES):
        L, s, w = len(ph), i / n, 1 / n
        pts = [(0.0, 0.0)]
        pts += [(s + 0.42 * w * k / L, k * cw) for k in range(1, L + 1)]
        pts += [(s + 0.86 * w + 0.1 * w * (L - k) / L, k * cw) for k in range(L - 1, -1, -1)]
        clean = []
        for tm, v in pts:
            tm = round(tm, 5)
            if clean and tm <= clean[-1][0]:
                clean[-1] = (clean[-1][0], v)
            else:
                clean.append((tm, v))
        if clean[-1][0] < 1:
            clean.append((1.0, 0.0))
        kt = ";".join(f"{a:g}" for a, _ in clean)
        vals = ";".join(f"{v:.1f}" for _, v in clean)
        xs = ";".join(f"{x0 + v + 1:.1f}" for _, v in clean)
        on, off = round(s, 5), round(min(s + 0.98 * w, 1), 5)
        okt, ov = (f"0;{off:g}", "1;0") if on == 0 else (f"0;{on:g};{off:g}", "0;1;0")
        defs.append(f'<clipPath id="c{i}"><rect x="{x0}" y="0" height="{H}" width="0"><animate attributeName="width" dur="{dur}s" '
                    f'repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{vals}"/></rect></clipPath>')
        parts.append(f'<g clip-path="url(#c{i})">{txt(x0, 22, ph, p.text, size, mono=True)}</g>'
                     f'<rect y="9" width="1.6" height="17" fill="{p.accent}" x="{x0}" opacity="0">'
                     f'<animate attributeName="x" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{xs}"/>'
                     f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{okt}" values="{ov}"/></rect>')
    body = txt(6, 22, "›", p.accent, size, mono=True) + "".join(parts)
    return svg(W, H, body, " ".join(PHRASES), defs="".join(defs))


# ------------------------------------------------------------------ section header

def header(p, num, title, sub):
    W, H = 1000, 44
    tw = len(title) * 15 * 0.66 + 2.4 * len(title)
    sx = 52 + tw + 14
    ex = sx + len(sub) * 13 * 0.5 + 18
    body = (txt(0, 27, num, p.accent, 12, mono=True)
            + f'<path d="M30 14 V32" stroke="{p.border}"/>'
            + txt(42, 27.5, title, p.text, 15, weight=600, ls=2.4)
            + txt(sx, 27, sub, p.muted, 13)
            + f'<path d="M{ex:.0f} 22 H{W}" stroke="{p.border}"/>'
            + f'<path d="M{W - 1} 17 V27" stroke="{p.border}"/>')
    return svg(W, H, body, f"{num} {title}: {sub}")


# ------------------------------------------------------------------ tool matrix

TOOLS = [
    ("READ AND DIGITISE", [
        ("T-01", "Scan_CAD", True, ["PDF", "SCAN"], ["DWG (AutoCAD 2004)"]),
        ("T-02", "DWG Layout Viewer", False, ["DWG", "DXF"], ["BROWSER VIEW", "CIKMS TABLES"]),
        ("T-03", "SIP Extractor", False, ["SIP (PDF)"], ["XLSX", "PDF"]),
    ]),
    ("DESIGN AND GENERATE", [
        ("T-04", "RFID Designer", False, ["STATION DATA", "RULE PACK"], ["TAG / TIN DRAWING"]),
        ("T-05", "Track2Tag", False, ["PDF", "DXF", "DWG", "SCAN"], ["TAG DATA", "CRC-30"]),
        ("T-06", "X-Tractor", False, ["SIP", "ESP", "CAD / PDF"], ["TABLE OF CONTROL"]),
    ]),
]


def chipbox(p, cx, cy, label, align="left", strong=False):
    w = mono_w(label, 10) + 14
    x0 = cx - w if align == "right" else cx
    return (f'<rect x="{x0:.1f}" y="{cy - 10}" width="{w:.1f}" height="20" rx="3" fill="{p.panel}" '
            f'stroke="{p.accent if strong else p.border}"/>'
            + txt(x0 + w / 2, cy + 3.5, label, p.text if strong else p.muted, 10, mono=True, anchor="middle")), w


def toolmatrix(p):
    W = 1000
    defs = (f'<marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">'
            f'<path d="M0 0 L8 4 L0 8 Z" fill="{p.dim}"/></marker>')
    b = [txt(330, 20, "INPUT", p.dim, 10, mono=True, anchor="end", ls=1.5),
         txt(510, 20, "TOOL", p.dim, 10, mono=True, anchor="middle", ls=1.5),
         txt(688, 20, "OUTPUT", p.dim, 10, mono=True, ls=1.5),
         f'<path d="M0 30 H{W}" stroke="{p.border}"/>']
    y = 58
    for stage, rows in TOOLS:
        b.append(txt(0, y, stage, p.accent, 10, mono=True, ls=1.5))
        b.append(f'<path d="M{mono_w(stage, 10) + 1.5 * len(stage) + 10:.0f} {y - 4} H{W}" stroke="{p.border}" stroke-dasharray="2 4"/>')
        y += 30
        for tid, name, pub, ins, outs in rows:
            cy = y + 14
            # inputs right-aligned toward the tool box
            cx = 330
            for lab in reversed(ins):
                s, w = chipbox(p, cx, cy, lab, "right")
                b.append(s)
                cx -= w + 6
            b.append(f'<path d="M336 {cy} H372" stroke="{p.dim}" marker-end="url(#a)"/>')
            b.append(f'<rect x="378" y="{y - 6}" width="264" height="40" rx="4" fill="{p.panel}" stroke="{p.accent if pub else p.border}"/>')
            b.append(txt(390, cy + 4, tid, p.dim, 10, mono=True))
            b.append(txt(430, cy + 5, name, p.text, 14.5, weight=600))
            b.append(txt(630, cy + 4, "PUBLIC" if pub else "PRIVATE", p.accent if pub else p.dim, 8.5, mono=True, anchor="end", ls=1))
            b.append(f'<path d="M644 {cy} H680" stroke="{p.dim}" marker-end="url(#a)"/>')
            cx = 688
            for lab in outs:
                s, w = chipbox(p, cx, cy, lab, strong=False)
                b.append(s)
                cx += w + 6
            y += 50
        y += 10
    b.append(f'<path d="M0 {y - 6} H{W}" stroke="{p.border}"/>')
    b.append(txt(0, y + 14, "Each tool is a separate application. Together they cover one station's path from source drawings to KAVACH data.",
                 p.muted, 12))
    H = y + 22
    return svg(W, H, "".join(b), "KAVACH tool matrix: inputs, tool and outputs for Scan_CAD, DWG Layout Viewer, SIP Extractor, "
               "RFID Designer, Track2Tag and X-Tractor", defs=defs)


# ------------------------------------------------------------------ project cards

CW, CH, AH = 480, 290, 168


def art_scan_cad(p):
    s = [window(p, 20, 14, 440, 142, "scan-to-dwg · 127.0.0.1:8000")]
    s.append(f'<path d="M240 32 V156" stroke="{p.border}"/>')
    s.append(txt(32, 46, "SOURCE.PDF", p.dim, 8.5, mono=True))
    s.append(txt(252, 46, "OUTPUT.DWG", p.dim, 8.5, mono=True))
    dot = f'stroke="{p.dim}" stroke-width="1.6" stroke-dasharray="1.2 1.6" fill="none"'
    s.append(f'<path d="M36 82 H224 M36 118 H224 M90 82 L126 118" {dot}/>')
    s.append(f'<circle cx="176" cy="66" r="4" {dot}/><path d="M176 70 V82" {dot}/>')
    s += [f'<rect x="{xx}" y="{yy - 2.5}" width="8" height="5" {dot}/>' for xx, yy in ((60, 82), (190, 118), (150, 82))]
    s.append(txt(36, 142, "raster · 300 dpi", p.dim, 8.5, mono=True))
    ln = f'stroke="{p.text}" stroke-width="1.3" fill="none"'
    s.append(f'<path d="M256 82 H444 M256 118 H444 M310 82 L346 118" {ln}/>')
    s.append(f'<path d="M346 118 H444" stroke="{p.accent}" stroke-width="2" fill="none"/>')
    s.append(f'<rect x="342" y="114" width="8" height="8" fill="none" stroke="{p.accent}"/><rect x="440" y="114" width="8" height="8" fill="none" stroke="{p.accent}"/>')
    s.append(signal(p, 390, 82, True))
    s += [tag(p, xx, yy) for xx, yy in ((280, 82), (410, 118), (370, 82))]
    s.append(txt(256, 142, "LINE · LAYER LINES-RED · 98.00 mm", p.accent, 8.5, mono=True))
    return "".join(s)


def art_dwg_viewer(p):
    s = [window(p, 20, 14, 440, 142, "station_layout.dwg · model")]
    s.append(f'<rect x="20" y="32" width="92" height="124" fill="{p.panel}"/><path d="M112 32 V156" stroke="{p.border}"/>')
    s.append(txt(30, 46, "LAYERS", p.dim, 8.5, mono=True))
    for i, (lab, on) in enumerate([("TRACK", True), ("SIGNALS", True), ("RFID", True), ("TEXT", False), ("HATCH", False)]):
        yy = 62 + i * 16
        s.append(f'<rect x="30" y="{yy - 6}" width="7" height="7" fill="{p.text if on else "none"}" stroke="{p.muted}"/>')
        s.append(txt(44, yy, lab, p.muted, 8.5, mono=True))
    for gx in range(112, 460, 58):
        s.append(f'<path d="M{gx} 32 V156" stroke="{p.grid}"/>')
    for gy in (70, 112):
        s.append(f'<path d="M112 {gy} H460" stroke="{p.grid}"/>')
    s.append(f'<rect x="228" y="70" width="58" height="42" fill="{p.accent_soft}" stroke="{p.accent}" stroke-dasharray="3 2"/>')
    ln = f'stroke="{p.text}" stroke-width="1.3" fill="none"'
    s.append(f'<path d="M124 92 H448 M124 128 H448 M250 92 L286 128 M360 128 L396 92" {ln}/>')
    s.append(signal(p, 160, 92, True))
    s += [tag(p, xx, yy) for xx, yy in ((200, 92), (320, 128), (420, 92))]
    s.append(f'<path d="M112 142 H460" stroke="{p.border}"/>')
    s.append(txt(122, 152, "MODEL  LAYOUT1   tile 5/24 · 400%", p.dim, 8.5, mono=True))
    s.append(txt(450, 152, "CIKMS ▸", p.accent, 8.5, mono=True, anchor="end"))
    return "".join(s)


def art_sip(p):
    s = [window(p, 20, 14, 440, 142, "sip-extractor · review")]
    s.append(f'<path d="M210 32 V156" stroke="{p.border}"/>')
    ln = f'stroke="{p.muted}" stroke-width="1.2" fill="none"'
    s.append(f'<path d="M32 84 H198 M32 120 H198 M82 84 L116 120 M140 120 L174 84" {ln}/>')
    s.append(signal(p, 46, 84, True, "S1"))
    s.append(signal(p, 150, 120, False, "S7"))
    s.append(txt(32, 146, "SIP · SHEET 1", p.dim, 8.5, mono=True))
    cols = [(222, "ROUTE"), (282, "SIGNAL"), (342, "POINTS"), (402, "TRACKS")]
    s.append(f'<rect x="216" y="38" width="238" height="18" fill="{p.panel}"/>')
    s += [txt(cx, 50.5, h, p.muted, 8, mono=True) for cx, h in cols]
    vals = [["R1", "S1-S4", "101N", "1T 2T"], ["R2", "S1-S5", "101R", "1T 3T"], ["R3", "S2-S6", "102N", "4T"],
            ["R4", "S3-S7", "103R", "5T 6T"]]
    for r, row in enumerate(vals):
        yy = 56 + r * 18
        s.append(f'<path d="M216 {yy + 18} H454" stroke="{p.grid}"/>')
        for (cx, _), v in zip(cols, row):
            s.append(txt(cx, yy + 12.5, v, p.text, 8.5, mono=True))
    s.append(f'<rect x="338" y="110" width="58" height="18" fill="{p.accent_soft}" stroke="{p.accent}"/>')
    s.append(txt(454, 148, "1 cell to review · export XLSX / PDF", p.accent, 8.5, mono=True, anchor="end"))
    return "".join(s)


def art_rfid_designer(p):
    s = [window(p, 20, 14, 440, 142, "rfid-designer · sheet 1 · NTS")]
    s.append(f'<rect x="20" y="32" width="82" height="124" fill="{p.panel}"/><path d="M102 32 V156" stroke="{p.border}"/>')
    s.append(txt(30, 46, "LIBRARY", p.dim, 8.5, mono=True))
    for i, lab in enumerate(["Signal", "Tag pair", "TIN span", "LC gate", "Buffer"]):
        s.append(txt(30, 64 + i * 16, lab, p.muted, 9))
    s.append(f'<path d="M370 32 V156" stroke="{p.border}"/>')
    ln = f'stroke="{p.text}" stroke-width="1.3" fill="none"'
    s.append(f'<path d="M114 100 H358" {ln}/>')
    for i, (a, bnd) in enumerate([(118, 178), (178, 248), (248, 308), (308, 356)]):
        s.append(f'<path d="M{a} 120 V114 H{bnd} V120" stroke="{p.dim}" fill="none"/>')
        s.append(txt((a + bnd) / 2, 132, f"TIN {i + 1:02d}", p.muted, 8, mono=True, anchor="middle"))
    for xx in (150, 222, 282, 340):
        s += [tag(p, xx - 6, 100, xx == 222), tag(p, xx + 6, 100, xx == 222)]
    s.append(signal(p, 126, 100, True, "S1"))
    s.append(f'<path d="M222 92 V68 H246" stroke="{p.accent}" fill="none" stroke-dasharray="2 2"/>')
    s.append(txt(380, 46, "PROPERTIES", p.dim, 8.5, mono=True))
    for i, (k, v) in enumerate([("ID", "T-0412"), ("TYPE", "Main"), ("DUP", "T-0413"), ("TIN", "02")]):
        s.append(txt(380, 64 + i * 16, k, p.dim, 8.5, mono=True))
        s.append(txt(452, 64 + i * 16, v, p.text, 8.5, mono=True, anchor="end"))
    return "".join(s)


def art_track2tag(p):
    s = [window(p, 20, 14, 440, 142, "track2tag · tag 10 · main")]
    ln = f'stroke="{p.text}" stroke-width="1.3" fill="none"'
    s.append(f'<path d="M34 56 H446" {ln}/>')
    for xx in (80, 160, 260, 360):
        s.append(joint(p, xx, 56))
    s += [tag(p, xx, 56, xx in (200, 212)) for xx in (110, 122, 200, 212, 300, 312, 410, 422)]
    s.append(signal(p, 236, 56, True, "S2"))
    s.append(f'<path d="M206 62 V74 H40" stroke="{p.accent}" fill="none" stroke-dasharray="2 2"/>')
    hexes = ["A7", "3C", "9E", "12", "F0", "4B", "D2", "88", "1A", "6E", "C5", "07", "B3", "59", "E1", "2D"]
    for r, lab in enumerate(["PAGE-X", "PAGE-Y"]):
        yy = 96 + r * 22
        s.append(txt(34, yy, lab, p.muted, 9, mono=True))
        for i, h in enumerate(hexes[r * 3:] + hexes[:r * 3]):
            s.append(txt(92 + i * 22, yy, h, p.text, 9.5, mono=True))
    s.append(f'<path d="M30 132 H450" stroke="{p.border}"/>')
    s.append(txt(34, 147, "128-bit frames · Annexure-D type 10", p.dim, 8.5, mono=True))
    s.append(txt(446, 147, "CRC-30  OK", p.accent, 9, mono=True, anchor="end"))
    return "".join(s)


def art_xtractor(p):
    s = [window(p, 20, 14, 440, 142, "x-tractor · table of control")]
    s.append(f'<path d="M220 32 V156" stroke="{p.border}"/>')
    ln = f'stroke="{p.line}" stroke-width="1.3" fill="none"'
    s.append(f'<path d="M30 70 H210 M30 108 H210 M30 140 H210 M96 70 L132 108 M150 108 L182 140" {ln}/>')
    s.append(f'<path d="M30 70 H96 L132 108 H210" stroke="{p.accent}" stroke-width="2" fill="none"/>')
    s.append(signal(p, 36, 70, True, "S1", lit=True))
    s.append(signal(p, 150, 108, False, "S4"))
    s.append(txt(96, 62, "", p.dim, 8, mono=True))
    s.append(f'<circle cx="96" cy="70" r="2.4" fill="{p.bg}" stroke="{p.text}"/>')
    s.append(txt(104, 62, "101 N", p.accent, 8.5, mono=True))
    cols = [(228, "ROUTE"), (282, "POINTS"), (340, "TC UP"), (398, "TINs")]
    s.append(f'<rect x="220" y="32" width="240" height="18" fill="{p.panel}"/>')
    s += [txt(cx, 44.5, h, p.muted, 8, mono=True) for cx, h in cols]
    rows = [["S1-S4", "101N", "1T 2T 4T", "11 12"], ["S1-S5", "101R", "1T 3T", "11 13"], ["S2-S6", "102N", "4T 5T", "14"],
            ["S3-S7", "103R", "5T 6T", "15 16"], ["S4-S8", "104N", "6T", "16"]]
    for r, row in enumerate(rows):
        yy = 50 + r * 19
        if r == 0:
            s.append(f'<rect x="220" y="{yy}" width="240" height="19" fill="{p.accent_soft}"/>')
        s.append(f'<path d="M220 {yy + 19} H460" stroke="{p.grid}"/>')
        for (cx, _), v in zip(cols, row):
            s.append(txt(cx, yy + 13, v, p.accent if r == 0 and cx == 228 else p.text, 8.5, mono=True))
    s.append(txt(228, 151, "RDSO/SPN/196/2020 · export XLSX / CSV / JSON", p.dim, 8, mono=True))
    return "".join(s)


CARDS = {
    "scan-cad": (art_scan_cad, "Scan_CAD", True,
                 ["Turns drawn or scanned PDF drawings into true-scale",
                  "AutoCAD DWG with layers, blocks, hatches and OCR'd text."],
                 "Python · FastAPI · OpenCV · ezdxf · PyMuPDF"),
    "x-tractor": (art_xtractor, "X-Tractor · TOC Studio", False,
                  ["Generates KAVACH Tables of Control from SIP, ESP and",
                   "CAD layouts: routes, points, track circuits and TINs."],
                  "TypeScript · React · Express · Electron · LibreDWG"),
    "track2tag": (art_track2tag, "Track2Tag", False,
                  ["Turns a track layout into Annexure-D tag data, types",
                   "9 to 12, with PAGE-X / PAGE-Y frames and CRC-30."],
                  "Python · React · Electron · PyInstaller"),
    "rfid-designer": (art_rfid_designer, "RFID Designer", False,
                      ["Draws KAVACH RFID tag and TIN layout drawings without",
                       "CAD, from a component catalogue and rule packs."],
                      "Python · FastAPI · React · Mantine · PyMuPDF"),
    "sip-extractor": (art_sip, "SIP Extractor", False,
                      ["Reads Signal Interlocking Plans offline (PDF text + OCR)",
                       "into tables you can review, correct and export."],
                      "Python · FastAPI · RapidOCR · React"),
    "dwg-layout-viewer": (art_dwg_viewer, "DWG Layout Viewer", False,
                          ["Opens AutoCAD DWG station layouts in the browser with",
                           "tiled canvas rendering, and extracts CIKMS tables."],
                          "FastAPI · ezdxf · React · Canvas 2D · Web Workers"),
}


def card(p, key):
    art, title, pub, desc, tech = CARDS[key]
    status = "PUBLIC ↗" if pub else "PRIVATE · IN DEVELOPMENT"
    body = (f'<rect x=".5" y=".5" width="{CW - 1}" height="{CH - 1}" rx="6" fill="{p.bg}" stroke="{p.border}"/>'
            f'<rect x="1" y="1" width="{CW - 2}" height="{AH - 1}" rx="5" fill="{p.panel}"/>'
            f'<path d="M0 {AH} H{CW}" stroke="{p.border}"/>'
            + art(p)
            + txt(22, AH + 32, title, p.text, 18, weight=600)
            + txt(CW - 22, AH + 31, status, p.accent if pub else p.dim, 9.5, mono=True, anchor="end", ls=0.8)
            + txt(22, AH + 56, desc[0], p.muted, 13)
            + txt(22, AH + 74, desc[1], p.muted, 13)
            + f'<path d="M22 {AH + 90} H{CW - 22}" stroke="{p.border}"/>'
            + txt(22, AH + 108, tech, p.dim, 10.5, mono=True))
    return svg(CW, CH, body, f"{title}: {' '.join(desc)} ({tech})")


# ------------------------------------------------------------------ capabilities

CAPS = [
    ("01", "Drawing digitisation", ["Station layout PDFs and scans to true-scale DWG,", "and DWG drawings viewable in any browser."],
     "Scan_CAD · DWG Layout Viewer"),
    ("02", "Interlocking data", ["Signal Interlocking Plans to editable tables;", "routes, points and track circuits to TOC."],
     "SIP Extractor · X-Tractor"),
    ("03", "RFID tag engineering", ["Tag and TIN layout drawings, and Annexure-D", "tag data with PAGE-X / PAGE-Y and CRC-30."],
     "RFID Designer · Track2Tag"),
    ("04", "Offline and reviewable", ["Runs on one PC with no cloud or API keys;", "uncertain values are flagged, never guessed."],
     "Electron · PyInstaller · RapidOCR"),
]


def capabilities(p):
    W, H = 1000, 292
    tw, th, gap = 492, 138, 16
    b = []
    for i, (n, title, desc, tools) in enumerate(CAPS):
        x0, y0 = (i % 2) * (tw + gap), (i // 2) * (th + gap)
        b.append(f'<rect x="{x0 + .5}" y="{y0 + .5}" width="{tw - 1}" height="{th - 1}" rx="6" fill="{p.bg}" stroke="{p.border}"/>')
        b.append(f'<path d="M{x0 + .5} {y0 + 12} V{y0 + 40}" stroke="{p.accent}" stroke-width="2"/>')
        b.append(txt(x0 + 20, y0 + 32, n, p.accent, 11, mono=True))
        b.append(txt(x0 + 46, y0 + 32, title, p.text, 16.5, weight=600))
        b.append(txt(x0 + 20, y0 + 62, desc[0], p.muted, 13.5))
        b.append(txt(x0 + 20, y0 + 81, desc[1], p.muted, 13.5))
        b.append(f'<path d="M{x0 + 20} {y0 + 100} H{x0 + tw - 20}" stroke="{p.border}"/>')
        b.append(txt(x0 + 20, y0 + 121, tools, p.dim, 10.5, mono=True))
    return svg(W, H, "".join(b), "Capabilities: " + "; ".join(f"{c[1]} ({c[3]})" for c in CAPS))


# ------------------------------------------------------------------ toolkit

TOOLKIT = [
    ("RAILWAY DOMAIN", "KAVACH · RDSO/SPN/196/2020 · Annexure-D · SIP · ESP · Table of Control · RFID tags & TINs · CIKMS"),
    ("CAD & DOCUMENTS", "PyMuPDF · ezdxf · LibreDWG · ODA File Converter · OpenCV · RapidOCR · pdf.js · ExcelJS"),
    ("APPLICATION", "TypeScript · Python · React · FastAPI · Express · Vite · Tailwind CSS"),
    ("DELIVERY", "Electron · electron-builder · PyInstaller · PowerShell · pytest · GitHub Actions"),
]


def toolkit(p):
    W, rh = 1000, 34
    H = rh * len(TOOLKIT) + 1
    b = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="6" fill="{p.bg}" stroke="{p.border}"/>']
    for i, (k, v) in enumerate(TOOLKIT):
        y0 = i * rh
        if i:
            b.append(f'<path d="M1 {y0 + .5} H{W - 1}" stroke="{p.border}"/>')
        b.append(f'<rect x="1" y="{y0 + 1}" width="170" height="{rh - 1}" fill="{p.panel}"/>')
        b.append(txt(18, y0 + 21.5, k, p.muted, 10, mono=True, ls=1.2))
        b.append(txt(188, y0 + 21.5, v, p.text, 12, mono=True))
    b.append(f'<path d="M171 1 V{H - 1}" stroke="{p.border}"/>')
    return svg(W, H, "".join(b), "Toolkit: " + "; ".join(f"{k}: {v}" for k, v in TOOLKIT))


# ------------------------------------------------------------------ build log
# Counted from the git history of the six railway tools on 22 Dec 2026 (ISO weeks 41-52).

WEEKS = [("5 Oct", 1), ("", 14), ("", 1), ("", 7), ("2 Nov", 0), ("", 1), ("", 0), ("", 17),
         ("30 Nov", 8), ("", 20), ("", 20), ("21 Dec", 2)]
KPIS = [("91", "commits on railway tools"), ("6", "tools since Oct 2026"), ("~92k", "lines of code"),
        ("55 / 42", "% TypeScript / Python")]
MILESTONES = [
    ("10 Oct", "DWG Layout Viewer", "first commit · 24 commits to 10 Nov", False),
    ("24 Nov", "X-Tractor", "TOC studio started · 55 commits", False),
    ("08 Dec", "RFID Designer", "foundation and component catalogue", False),
    ("17 Dec", "Track2Tag", "tag data tool and Electron app", False),
    ("19 Dec", "Scan_CAD", "published as a public repository", True),
    ("22 Dec", "SIP Extractor", "review editor, Excel / PDF export", False),
]


def buildlog(p):
    W, H = 1000, 440
    b = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="6" fill="{p.bg}" stroke="{p.border}"/>',
         f'<path d="M1 96 H{W - 1}" stroke="{p.border}"/>']
    kw = W / 4
    for i, (num, lab) in enumerate(KPIS):
        x0 = i * kw
        if i:
            b.append(f'<path d="M{x0} 1 V96" stroke="{p.border}"/>')
        b.append(txt(x0 + 24, 52, num, p.text, 30, weight=600))
        b.append(txt(x0 + 24, 76, lab, p.muted, 12.5))
    # weekly bars
    cx0, top, ch, cw = 52, 150, 200, 480
    base = top + ch
    b.append(txt(24, 130, "Commits per week", p.text, 14, weight=600))
    b.append(txt(24 + 146, 130, "Oct – Dec 2026", p.dim, 11, mono=True))
    vmax = 25
    for g in (0, 10, 20):
        gy = base - g / vmax * ch
        dash = "" if g == 0 else ' stroke-dasharray="2 4"'
        b.append(f'<path d="M{cx0} {gy:.1f} H{cx0 + cw}" stroke="{p.border}"{dash}/>')
        b.append(txt(cx0 - 8, gy + 3.5, str(g), p.dim, 10, mono=True, anchor="end"))
    step = cw / len(WEEKS)
    bw = step - 16
    for i, (lab, v) in enumerate(WEEKS):
        bx = cx0 + i * step + 8
        bh = v / vmax * ch
        if v:
            b.append(f'<rect x="{bx:.1f}" y="{base - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{p.accent}"/>')
            if v >= 10:
                b.append(txt(bx + bw / 2, base - bh - 6, str(v), p.text, 10.5, mono=True, anchor="middle"))
        if lab:
            b.append(f'<path d="M{bx + bw / 2:.1f} {base} V{base + 4}" stroke="{p.dim}"/>')
            b.append(txt(bx + bw / 2, base + 18, lab, p.muted, 10, mono=True, anchor="middle"))
    # milestones
    mx = 600
    b.append(f'<path d="M576 112 V{H - 40}" stroke="{p.border}"/>')
    b.append(txt(mx, 130, "Milestones", p.text, 14, weight=600))
    b.append(f'<path d="M{mx + 4} 156 V{156 + 41 * 5}" stroke="{p.border}"/>')
    for i, (d, name, note, pub) in enumerate(MILESTONES):
        yy = 156 + i * 41
        b.append(f'<rect x="{mx}" y="{yy - 4}" width="8" height="8" fill="{p.accent if pub else p.bg}" stroke="{p.accent if pub else p.muted}"/>')
        b.append(txt(mx + 20, yy + 4, d, p.dim, 10.5, mono=True))
        b.append(txt(mx + 76, yy + 1, name, p.text, 13.5, weight=600))
        b.append(txt(mx + 76, yy + 17, note, p.muted, 11.5))
    b.append(f'<path d="M1 {H - 34} H{W - 1}" stroke="{p.border}"/>')
    b.append(txt(24, H - 13, "Source: git history of the six railway tools (public and private), counted 22 Dec 2026. "
                 "Lines exclude generated and vendored files.", p.dim, 10, mono=True))
    return svg(W, H, "".join(b), "Railway build log: 91 commits across six railway tools from October to December 2026, "
               "peaking at 20 a week in December; 55% TypeScript, 42% Python")


# ------------------------------------------------------------------ footer title block

def footer(p):
    W, H = 1000, 58
    cells = [("NAME", "SHIVA KALYAN RAYAL DARAPANENI", 300), ("DISCIPLINE", "RAILWAY SIGNALLING SOFTWARE", 260),
             ("PROFILE", "github.com/shiva39royal", 210), ("REV", "2026.12", 100), ("SHEET", "END", 130)]
    b = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" fill="{p.bg}" stroke="{p.border}"/>']
    cx = 0
    for i, (k, v, w) in enumerate(cells):
        if i:
            b.append(f'<path d="M{cx} 1 V{H - 1}" stroke="{p.border}"/>')
        b.append(txt(cx + 14, 20, k, p.dim, 8.5, mono=True, ls=1))
        b.append(txt(cx + 14, 41, v, p.accent if k == "SHEET" else p.text, 11.5, mono=True))
        cx += w
    return svg(W, H, "".join(b), "Shiva Kalyan Rayal Darapaneni · railway signalling software · end of sheet")


# ------------------------------------------------------------------ main

HEADERS = {
    "about": ("01", "ABOUT", "who I am and how I work"),
    "tools": ("02", "THE KAVACH TOOLCHAIN", "six tools, one station workflow"),
    "projects": ("03", "RAILWAY PROJECTS", "one public, five in active development"),
    "capabilities": ("04", "CAPABILITIES", "what the tools do"),
    "stack": ("05", "TECH STACK", "used across the railway tools"),
    "log": ("06", "BUILD LOG", "railway tools, Oct – Dec 2026"),
    "stats": ("07", "GITHUB STATS", "live from GitHub"),
    "contact": ("08", "CONTACT", "railway signalling, KAVACH data, CAD automation"),
}


def main():
    for mode, p in (("dark", DARK), ("light", LIGHT)):
        out = {
            "banner.svg": banner(p),
            "typing.svg": typing(p),
            "toolchain.svg": toolmatrix(p),
            "capabilities.svg": capabilities(p),
            "toolkit.svg": toolkit(p),
            "build-log.svg": buildlog(p),
            "footer.svg": footer(p),
        }
        out.update({f"headers/{k}.svg": header(p, *v) for k, v in HEADERS.items()})
        out.update({f"cards/{k}.svg": card(p, k) for k in CARDS})
        for rel, content in out.items():
            f = ROOT / mode / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(content, encoding="utf-8")
        print(f"{mode}: {len(out)} files, {sum(len(c.encode()) for c in out.values()) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
