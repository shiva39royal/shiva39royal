"""Shared drawing helpers and the screen mockups used on the project cards.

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


# ------------------------------------------------------------------ screen mockups (drawn at 0..480 x 0..170)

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
