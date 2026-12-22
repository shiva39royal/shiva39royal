"""Generate the profile artwork in assets/dark and assets/light.

Run:  pip install fonttools brotli && python scripts/build.py

Icons: Lucide (ISC) and Simple Icons (CC0), fonts: Inter and JetBrains Mono (OFL),
all vendored in scripts/vendor with their licences.
"""

import base64
import io
import json
from dataclasses import dataclass
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

import mockups

HERE = Path(__file__).resolve().parent
VENDOR = HERE / "vendor"
ROOT = HERE.parent / "assets"
ICONS = json.loads((VENDOR / "icons.json").read_text())

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO = "SFMono-Regular, Consolas, 'Liberation Mono', Menlo, monospace"
NOMOTION = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"


@dataclass
class P:
    bg: str
    panel: str
    panel2: str
    border: str
    line: str
    grid: str
    text: str
    muted: str
    dim: str
    accent: str
    accent2: str
    ok: str
    accent_soft: str
    shadow: float
    dark: bool


DARK = P(bg="#0D1117", panel="#12161D", panel2="#181D26", border="#272D37", line="#3A4250", grid="#151A22",
         text="#ECEFF3", muted="#9BA4B0", dim="#606976", accent="#FF8C1A", accent2="#4CC2FF", ok="#3FD08F",
         accent_soft="#FF8C1A1C", shadow=0.55, dark=True)
LIGHT = P(bg="#FFFFFF", panel="#F6F8FA", panel2="#EEF1F5", border="#D0D7DE", line="#9AA4AF", grid="#EEF1F4",
          text="#1F2328", muted="#57606A", dim="#8C959F", accent="#C2570A", accent2="#0969DA", ok="#1A7F37",
          accent_soft="#C2570A14", shadow=0.14, dark=False)


def x(s):
    return escape(s, quote=False)


def svg(w, h, body, title, style="", defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}"><title>{x(title)}</title>'
            f"<style>{style} {NOMOTION}</style><defs>{defs}</defs>{body}</svg>\n")


def txt(px, py, s, color, size=12, mono=False, weight=400, anchor="start", ls=0, fam=None, extra=""):
    family = fam or (MONO if mono else SANS)
    a = f' letter-spacing="{ls}"' if ls else ""
    w = f' font-weight="{weight}"' if weight != 400 else ""
    return (f'<text x="{px:.1f}" y="{py:.1f}" font-family="{family}" font-size="{size}"{w}{a} '
            f'text-anchor="{anchor}" fill="{color}"{extra}>{x(s)}</text>')


def icon(name, ix, iy, size, color, sw=2.0):
    k = size / 24
    return (f'<g transform="translate({ix:.1f} {iy:.1f}) scale({k:.4f})" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{ICONS["lucide"][name]}</g>')


def brand(slug, bx, by, size, color):
    k = size / 24
    return (f'<g transform="translate({bx:.1f} {by:.1f}) scale({k:.4f})">'
            f'<path d="{ICONS["brands"][slug]["d"]}" fill="{color}"/></g>')


def lum(hexcol):
    r, g, b = (int(hexcol[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def brand_color(slug, p):
    h = ICONS["brands"][slug]["hex"]
    l = lum(h)
    if p.dark and l < 0.28:
        return p.text
    if not p.dark and l > 0.72:
        return p.text
    return "#" + h


def tw(s, size, weight=400):
    """Approximate sans text width."""
    f = 0.56 if weight < 600 else 0.6
    return sum(size * (0.3 if c in "il.,:;|!'() " else 0.78 if c in "MW@" else f) for c in s)


def shadow_filter(p, fid="sh", dy=10, blur=14):
    return (f'<filter id="{fid}" x="-20%" y="-20%" width="140%" height="160%">'
            f'<feDropShadow dx="0" dy="{dy}" stdDeviation="{blur}" flood-color="#000" flood-opacity="{p.shadow}"/></filter>')


# ------------------------------------------------------------------ fonts (embedded in the hero only)

def font_face(file, family, weight, text):
    font = TTFont(VENDOR / file)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga"]
    sub = subset.Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face {{ font-family: '{family}'; font-weight: {weight}; src: url(data:font/woff2;base64,{data}) format('woff2'); }}"


# ------------------------------------------------------------------ hero

HERO_STATS = [("123k+", "LINES OF CODE", "code-xml"), ("122", "COMMITS · Q4", "git-commit-horizontal"),
              ("6", "RAILWAY TOOLS", "train-track"), ("100%", "OFFLINE", "wifi-off")]


def hero():
    W, H = 1280, 520
    VX, VY = 930, 236
    eyebrow = "AI APPLICATION DEVELOPER  ·  RAILWAY SIGNALLING"
    name1, name2 = "Shiva Kalyan Rayal", "Darapaneni"
    tag1 = "I build AI-powered, offline-first tools that turn"
    tag2 = "railway station drawings into KAVACH-ready data."
    caption = "KAVACH · RDSO/SPN/196/2020"
    badge = "OPEN TO COLLABORATION"
    sans_text = name1 + name2 + tag1 + tag2 + "".join(s[0] for s in HERO_STATS) + "0123456789%"
    mono_text = eyebrow + caption + badge + "".join(s[1] for s in HERO_STATS)
    fonts = (font_face("inter-latin-800-normal.woff2", "HInter", 800, name1 + name2 + "0123456789%")
             + font_face("inter-latin-400-normal.woff2", "HInter", 400, tag1 + tag2)
             + font_face("jetbrains-mono-latin-500-normal.woff2", "HMono", 500, mono_text))
    IF, MF = "HInter, " + SANS, "HMono, " + MONO

    style = fonts + """
    .pulse { stroke-dasharray: 26 340; animation: run 3.2s linear infinite; }
    .p2 { animation-delay: -1.1s; } .p3 { animation-delay: -2.2s; }
    @keyframes run { from { stroke-dashoffset: 366; } to { stroke-dashoffset: 0; } }
    .lamp { animation: breathe 3s ease-in-out infinite; }
    @keyframes breathe { 0%,100% { opacity: .55; } 50% { opacity: 1; } }
    """
    defs = f"""
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0A0B0F"/><stop offset="1" stop-color="#0F1117"/></linearGradient>
    <radialGradient id="g1"><stop offset="0" stop-color="#FF8C1A" stop-opacity=".34"/><stop offset="1" stop-color="#FF8C1A" stop-opacity="0"/></radialGradient>
    <radialGradient id="g2"><stop offset="0" stop-color="#FF4D1A" stop-opacity=".18"/><stop offset="1" stop-color="#FF4D1A" stop-opacity="0"/></radialGradient>
    <radialGradient id="g3"><stop offset="0" stop-color="#4CC2FF" stop-opacity=".08"/><stop offset="1" stop-color="#4CC2FF" stop-opacity="0"/></radialGradient>
    <linearGradient id="rail" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFB55E" stop-opacity="0"/><stop offset=".35" stop-color="#FF9A33" stop-opacity=".55"/><stop offset="1" stop-color="#FFC27A" stop-opacity=".95"/></linearGradient>
    <linearGradient id="hz" x1="0" x2="1"><stop offset="0" stop-color="#FF8C1A" stop-opacity="0"/><stop offset=".5" stop-color="#FFB15C" stop-opacity=".9"/><stop offset="1" stop-color="#FF8C1A" stop-opacity="0"/></linearGradient>
    <linearGradient id="nm" x1="0" x2="1"><stop offset="0" stop-color="#FFC16B"/><stop offset="1" stop-color="#FF7A00"/></linearGradient>
    <linearGradient id="fadeL" x1="0" x2="1"><stop offset="0" stop-color="#0B0C10"/><stop offset=".55" stop-color="#0B0C10" stop-opacity=".9"/><stop offset="1" stop-color="#0B0C10" stop-opacity="0"/></linearGradient>
    <filter id="blur6"><feGaussianBlur stdDeviation="6"/></filter>
    <filter id="blur2"><feGaussianBlur stdDeviation="2"/></filter>
    <filter id="noise" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" stitchTiles="stitch"/>
      <feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .05 0"/></filter>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="22"/></clipPath>
    <clipPath id="ground"><rect x="0" y="{VY}" width="{W}" height="{H - VY}"/></clipPath>
    """
    b = [f'<rect width="{W}" height="{H}" fill="url(#bg)"/>',
         f'<circle cx="960" cy="150" r="470" fill="url(#g1)"/>',
         f'<circle cx="1210" cy="500" r="320" fill="url(#g2)"/>',
         f'<circle cx="160" cy="520" r="420" fill="url(#g3)"/>']
    # perspective floor grid
    g = []
    for i in range(-14, 15):
        g.append(f'<path d="M{VX} {VY} L{VX + i * 150} {H + 300}" />')
    for d in (1.0, 1.35, 1.8, 2.5, 3.6, 5.2, 8, 13):
        yy = VY + 300 / d
        g.append(f'<path d="M0 {yy:.1f} H{W}"/>')
    b.append(f'<g clip-path="url(#ground)" stroke="#FFFFFF" stroke-opacity=".045" stroke-width="1">{"".join(g)}</g>')
    # horizon glow
    b.append(f'<rect x="560" y="{VY - 1}" width="720" height="2" fill="url(#hz)"/>')
    b.append(f'<rect x="640" y="{VY - 8}" width="580" height="16" fill="url(#hz)" opacity=".35" filter="url(#blur6)"/>')

    def track(cx_bottom, gauge):
        out = []
        # sleepers at perspective depths
        for k in range(1, 40):
            d = 1 + k * 0.32
            yy = VY + 322 / d
            half = (gauge / 2 + 40) * (yy - VY) / 322
            th = max(1.2, 14 * (yy - VY) / 322)
            cxx = VX + (cx_bottom - VX) * (yy - VY) / 322
            out.append(f'<path d="M{cxx - half:.1f} {yy:.1f} L{cxx + half:.1f} {yy:.1f} L{cxx + half * .97:.1f} {yy + th:.1f} '
                       f'L{cxx - half * .97:.1f} {yy + th:.1f} Z" fill="#1B1E26" stroke="#2A2F3A" stroke-width=".6"/>')
        for side in (-1, 1):
            ex = cx_bottom + side * gauge / 2
            out.append(f'<path d="M{VX} {VY} L{ex:.1f} {VY + 322}" stroke="url(#rail)" stroke-width="3.2"/>')
            out.append(f'<path d="M{VX} {VY} L{ex:.1f} {VY + 322}" stroke="#FFB15C" stroke-width="7" opacity=".18" filter="url(#blur6)"/>')
            for cls in ("pulse", "pulse p2", "pulse p3"):
                out.append(f'<path class="{cls}" d="M{VX} {VY} L{ex:.1f} {VY + 322}" stroke="#FFE2B8" stroke-width="2.4" stroke-linecap="round" fill="none"/>')
        return "".join(out)

    b.append(f'<g clip-path="url(#ground)">{track(930, 300)}{track(1430, 300)}{track(430, 300)}</g>')

    def mast(mx, my, h, lit, scale):
        hw = 7 * scale
        out = [f'<path d="M{mx} {my} V{my - h}" stroke="#2E3440" stroke-width="{2.4 * scale:.1f}"/>',
               f'<rect x="{mx - hw}" y="{my - h - 30 * scale:.1f}" width="{2 * hw:.1f}" height="{30 * scale:.1f}" rx="{4 * scale:.1f}" fill="#0A0B0E" stroke="#3A404C" stroke-width="{1 * scale:.1f}"/>']
        for i, col in enumerate(("#FF4D4D", "#3FD08F")):
            cy = my - h - 30 * scale + (9 + i * 12) * scale
            on = (col == "#3FD08F") == lit
            out.append(f'<circle cx="{mx}" cy="{cy:.1f}" r="{3.6 * scale:.1f}" fill="{col}" opacity="{1 if on else .18}"/>')
            if on:
                out.append(f'<circle class="lamp" cx="{mx}" cy="{cy:.1f}" r="{10 * scale:.1f}" fill="{col}" opacity=".5" filter="url(#blur6)"/>')
        return "".join(out)

    for d, lit in ((1.25, True), (2.1, False), (3.6, True), (6.5, True)):
        yy = VY + 322 / d
        s = (yy - VY) / 322
        mx = VX + (930 + 230 - VX) * s
        b.append(mast(mx, yy, 70 * s + 8, lit, max(s * 1.6, .35)))
    # left fade so text reads cleanly
    b.append(f'<rect x="0" y="0" width="760" height="{H}" fill="url(#fadeL)"/>')
    b.append(f'<rect width="{W}" height="{H}" filter="url(#noise)"/>')

    # identity
    bw_ = len(badge) * 11 * 0.6 + len(badge) * 1.2 + 44
    b.append(f'<rect x="80" y="52" width="{bw_:.0f}" height="30" rx="15" fill="#3FD08F" fill-opacity=".10" stroke="#3FD08F" stroke-opacity=".45"/>')
    b.append(f'<circle cx="99" cy="67" r="4.5" fill="#3FD08F"/><circle class="lamp" cx="99" cy="67" r="9" fill="#3FD08F" opacity=".35" filter="url(#blur2)"/>')
    b.append(txt(112, 71, badge, "#7BE8B4", 11, fam=MF, weight=500, ls=1.2))
    b.append(txt(80, 118, eyebrow, "#FF9A33", 13, fam=MF, weight=500, ls=2.2))
    b.append(txt(76, 180, name1, "#F5F7FA", 58, fam=IF, weight=800, ls=-1.5))
    b.append(txt(76, 240, name2, "url(#nm)", 58, fam=IF, weight=800, ls=-1.5))
    b.append(f'<rect x="80" y="262" width="56" height="3" rx="1.5" fill="#FF8C1A"/>')
    b.append(txt(80, 300, tag1, "#B9C1CC", 20, fam=IF))
    b.append(txt(80, 328, tag2, "#B9C1CC", 20, fam=IF))
    # glass stat cards
    for i, (num, lab, ic) in enumerate(HERO_STATS):
        cx = 80 + i * 172
        b.append(f'<rect x="{cx}" y="360" width="160" height="92" rx="16" fill="#FFFFFF" fill-opacity=".04" stroke="#FFFFFF" stroke-opacity=".10"/>')
        b.append(f'<rect x="{cx + 16}" y="376" width="30" height="30" rx="9" fill="#FF8C1A" fill-opacity=".14"/>')
        b.append(icon(ic, cx + 22, 382, 18, "#FFA347"))
        b.append(txt(cx + 56, 396, lab, "#8E97A3", 10.5, fam=MF, weight=500, ls=1))
        b.append(txt(cx + 16, 438, num, "#F5F7FA", 28, fam=IF, weight=800))
    b.append(txt(80, H - 24, caption, "#5E6672", 11, fam=MF, weight=500, ls=1.5))
    body = (f'<g clip-path="url(#frame)">{"".join(b)}</g>'
            f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="#FFFFFF" stroke-opacity=".08"/>')
    return svg(W, H, body, "Shiva Kalyan Rayal Darapaneni, AI Application Developer, railway signalling. Open to collaboration. "
               "I build AI-powered, offline-first tools that turn railway station drawings into KAVACH-ready data. "
               "123k+ lines of code, 122 commits in Q4 2026, 6 railway tools, 100% offline.",
               style, defs)


# ------------------------------------------------------------------ nav buttons

NAV = [("projects", "Projects", "folder-kanban"), ("toolchain", "Toolchain", "workflow"),
       ("case-studies", "Case studies", "book-open"), ("tech-stack", "Tech stack", "layers"),
       ("build-log", "Build log", "chart-column"), ("contact", "Contact", "send")]


def linkedin_mark(bx, by, size):
    return (f'<rect x="{bx}" y="{by}" width="{size}" height="{size}" rx="{size * .18:.1f}" fill="#0A66C2"/>'
            + txt(bx + size * .5, by + size * .78, "in", "#FFFFFF", size * .72, weight=800, anchor="middle", ls=-.5))


def button(p, label, ic, w=196, primary=False, brand_slug=None):
    H = 52
    fill = p.accent if primary else p.panel
    stroke = p.accent if primary else p.border
    fg = "#FFFFFF" if primary else p.text
    icol = "#FFFFFF" if primary else p.accent
    lw = tw(label, 15, 600)
    total = 20 + 10 + lw
    x0 = (w - total) / 2
    if brand_slug == "@linkedin":
        ico = linkedin_mark(x0, 16, 20)
    elif brand_slug:
        ico = brand(brand_slug, x0, 16, 20, icol)
    else:
        ico = icon(ic, x0, 16, 20, icol)
    body = (f'<rect x=".5" y=".5" width="{w - 1}" height="{H - 1}" rx="12" fill="{fill}" stroke="{stroke}"/>'
            + ico + txt(x0 + 30, 31.5, label, fg, 15, weight=600))
    return svg(w, H, body, label)


# ------------------------------------------------------------------ section header

def header(p, ic, title, sub):
    W, H = 1000, 64
    defs = (f'<linearGradient id="u" x1="0" x2="1"><stop offset="0" stop-color="{p.accent}"/>'
            f'<stop offset=".25" stop-color="{p.border}"/><stop offset="1" stop-color="{p.border}" stop-opacity="0"/></linearGradient>')
    body = (f'<rect x=".5" y="6.5" width="43" height="43" rx="12" fill="{p.accent_soft}" stroke="{p.accent}" stroke-opacity=".45"/>'
            + icon(ic, 11, 17, 22, p.accent)
            + txt(60, 26, title, p.text, 21, weight=700)
            + txt(60, 47, sub, p.muted, 13.5)
            + f'<rect x="0" y="{H - 2}" width="{W}" height="1.5" fill="url(#u)"/>')
    return svg(W, H, body, f"{title}: {sub}", defs=defs)


# ------------------------------------------------------------------ toolchain

TOOLS = [
    ("READ AND DIGITISE", "scan-line", [
        ("scan-line", "Scan_CAD", True, ["PDF", "SCAN"], ["DWG · AutoCAD 2004"]),
        ("layers", "DWG Layout Viewer", False, ["DWG", "DXF"], ["BROWSER VIEW", "CIKMS TABLES"]),
        ("file-spreadsheet", "SIP Extractor", False, ["SIP · PDF"], ["XLSX", "PDF"]),
    ]),
    ("DESIGN AND GENERATE", "pen-tool", [
        ("pen-tool", "RFID Designer", False, ["STATION DATA", "RULE PACK"], ["TAG / TIN DRAWING"]),
        ("tags", "Track2Tag", False, ["PDF", "DXF", "DWG", "SCAN"], ["TAG DATA", "CRC-30"]),
        ("table-2", "X-Tractor", False, ["SIP", "ESP", "CAD / PDF"], ["TABLE OF CONTROL"]),
    ]),
]


def chipbox(p, cx, cy, label, align="left"):
    w = len(label) * 10 * 0.602 + 16
    x0 = cx - w if align == "right" else cx
    return (f'<rect x="{x0:.1f}" y="{cy - 11}" width="{w:.1f}" height="22" rx="6" fill="{p.panel}" stroke="{p.border}"/>'
            + txt(x0 + w / 2, cy + 3.5, label, p.muted, 10, mono=True, anchor="middle")), w


def toolchain(p):
    W = 1000
    defs = (f'<marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">'
            f'<path d="M0 0 L8 4 L0 8 Z" fill="{p.accent}"/></marker>' + shadow_filter(p, "sh", 4, 6))
    b = [f'<rect x=".5" y=".5" width="{W - 1}" height="100%" rx="16" fill="{p.bg}" stroke="{p.border}"/>']
    hy = 36
    for label, cx, anchor in (("INPUT", 330, "end"), ("TOOL", 510, "middle"), ("OUTPUT", 690, "start")):
        b.append(txt(cx, hy, label, p.dim, 10.5, mono=True, anchor=anchor, ls=1.5))
    b.append(f'<path d="M24 {hy + 12} H{W - 24}" stroke="{p.border}"/>')
    y = hy + 46
    for stage, sic, rows in TOOLS:
        b.append(icon(sic, 24, y - 13, 16, p.accent))
        b.append(txt(48, y, stage, p.accent, 10.5, mono=True, ls=1.5))
        b.append(f'<path d="M{48 + len(stage) * 6.9 + 14:.0f} {y - 4} H{W - 24}" stroke="{p.border}" stroke-dasharray="2 4"/>')
        y += 34
        for ic, name, pub, ins, outs in rows:
            cy = y + 16
            cx = 336
            for lab in reversed(ins):
                s, w = chipbox(p, cx, cy, lab, "right")
                b.append(s)
                cx -= w + 6
            b.append(f'<path d="M342 {cy} H374" stroke="{p.accent}" stroke-opacity=".7" marker-end="url(#a)"/>')
            b.append(f'<rect x="380" y="{y - 5}" width="262" height="42" rx="10" fill="{p.panel}" stroke="{p.accent if pub else p.border}" filter="url(#sh)"/>')
            b.append(f'<rect x="390" y="{cy - 13}" width="26" height="26" rx="7" fill="{p.accent_soft}"/>')
            b.append(icon(ic, 395, cy - 8, 16, p.accent))
            b.append(txt(426, cy + 5, name, p.text, 14.5, weight=600))
            b.append(f'<circle cx="{614}" cy="{cy}" r="4" fill="{p.ok if pub else p.dim}"/>')
            b.append(f'<path d="M646 {cy} H678" stroke="{p.accent}" stroke-opacity=".7" marker-end="url(#a)"/>')
            cx = 686
            for lab in outs:
                s, w = chipbox(p, cx, cy, lab)
                b.append(s)
                cx += w + 6
            y += 54
        y += 10
    b.append(txt(24, y + 8, "Each tool is a separate application; together they cover a station's path from source drawings to KAVACH data.",
                 p.muted, 12.5))
    b.append(f'<circle cx="{W - 190}" cy="{y + 4}" r="4" fill="{p.ok}"/>' + txt(W - 180, y + 8, "public", p.muted, 12)
             + f'<circle cx="{W - 120}" cy="{y + 4}" r="4" fill="{p.dim}"/>' + txt(W - 110, y + 8, "private", p.muted, 12))
    H = y + 30
    body = "".join(b).replace('height="100%"', f'height="{H - 1}"')
    return svg(W, H, body, "KAVACH toolchain: inputs, tool and outputs for Scan_CAD, DWG Layout Viewer, SIP Extractor, "
               "RFID Designer, Track2Tag and X-Tractor", defs=defs)


# ------------------------------------------------------------------ project cards

CW, CH, AH = 480, 356, 192

CARDS = {
    "scan-cad": dict(art=mockups.art_scan_cad, icon="scan-line", title="Scan_CAD", public=True,
                     desc=["Turns drawn or scanned PDF drawings into true-scale",
                           "AutoCAD DWG with layers, blocks, hatches and OCR text."],
                     tech=[("python", "Python"), ("fastapi", "FastAPI"), ("opencv", "OpenCV"), (None, "ezdxf")]),
    "x-tractor": dict(art=mockups.art_xtractor, icon="table-2", title="X-Tractor · TOC Studio", public=False,
                      desc=["Generates KAVACH Tables of Control from SIP, ESP and",
                            "CAD layouts: routes, points, track circuits and TINs."],
                      tech=[("typescript", "TypeScript"), ("react", "React"), ("express", "Express"), ("electron", "Electron")]),
    "track2tag": dict(art=mockups.art_track2tag, icon="tags", title="Track2Tag", public=False,
                      desc=["Turns a track layout into Annexure-D tag data, types",
                            "9 to 12, with PAGE-X / PAGE-Y frames and CRC-30."],
                      tech=[("python", "Python"), ("react", "React"), ("electron", "Electron"), (None, "PyInstaller")]),
    "rfid-designer": dict(art=mockups.art_rfid_designer, icon="pen-tool", title="RFID Designer", public=False,
                          desc=["Draws KAVACH RFID tag and TIN layout drawings without",
                                "CAD, from a component catalogue and rule packs."],
                          tech=[("python", "Python"), ("fastapi", "FastAPI"), ("react", "React"), ("mantine", "Mantine")]),
    "sip-extractor": dict(art=mockups.art_sip, icon="file-spreadsheet", title="SIP Extractor", public=False,
                          desc=["Reads Signal Interlocking Plans offline (PDF text + OCR)",
                                "into tables you can review, correct and export."],
                          tech=[("python", "Python"), ("fastapi", "FastAPI"), ("react", "React"), (None, "RapidOCR")]),
    "dwg-layout-viewer": dict(art=mockups.art_dwg_viewer, icon="layers", title="DWG Layout Viewer", public=False,
                              desc=["Opens AutoCAD DWG station layouts in the browser with",
                                    "tiled canvas rendering, and extracts CIKMS tables."],
                              tech=[("fastapi", "FastAPI"), ("react", "React"), ("typescript", "TypeScript"), (None, "ezdxf")]),
}


def card(p, key):
    c = CARDS[key]
    pub = c["public"]
    defs = (shadow_filter(p, "sh", 10, 12)
            + f'<radialGradient id="glow" cx=".5" cy="0" r=".9"><stop offset="0" stop-color="{p.accent}" stop-opacity="{.22 if p.dark else .12}"/>'
              f'<stop offset="1" stop-color="{p.accent}" stop-opacity="0"/></radialGradient>'
            + f'<pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{p.border}"/></pattern>'
            + f'<clipPath id="top"><path d="M0 16 A16 16 0 0 1 16 0 H{CW - 16} A16 16 0 0 1 {CW} 16 V{AH} H0 Z"/></clipPath>')
    art_p = mockups.P(bg=p.bg, panel=p.panel, border=p.border, line=p.line, grid=p.grid, text=p.text,
                      muted=p.muted, dim=p.dim, accent=p.accent, accent_soft=p.accent_soft)
    status_col = p.ok if pub else p.dim
    status = "Public repository" if pub else "Private · in development"
    cta = "Open repository ↗" if pub else "Read case study ↓"
    b = [f'<rect x=".5" y=".5" width="{CW - 1}" height="{CH - 1}" rx="16" fill="{p.bg}" stroke="{p.border}"/>',
         f'<g clip-path="url(#top)"><rect width="{CW}" height="{AH}" fill="{p.panel}"/><rect width="{CW}" height="{AH}" fill="url(#dots)" opacity=".7"/>'
         f'<rect width="{CW}" height="{AH}" fill="url(#glow)"/>'
         f'<g transform="translate(0 16)" filter="url(#sh)">{c["art"](art_p)}</g></g>',
         f'<path d="M0 {AH} H{CW}" stroke="{p.border}"/>',
         f'<rect x="22" y="{AH + 18}" width="40" height="40" rx="11" fill="{p.accent_soft}" stroke="{p.accent}" stroke-opacity=".4"/>',
         icon(c["icon"], 32, AH + 28, 20, p.accent),
         txt(74, AH + 35, c["title"], p.text, 18.5, weight=700),
         f'<circle cx="78" cy="{AH + 50}" r="3.5" fill="{status_col}"/>',
         txt(88, AH + 54, status, status_col, 12),
         txt(22, AH + 86, c["desc"][0], p.muted, 13.5),
         txt(22, AH + 105, c["desc"][1], p.muted, 13.5),
         f'<path d="M22 {AH + 118} H{CW - 22}" stroke="{p.border}"/>']
    tx = 22
    for slug, label in c["tech"]:
        if slug:
            b.append(brand(slug, tx, AH + 131, 14, brand_color(slug, p)))
            tx += 19
        b.append(txt(tx, AH + 142.5, label, p.muted, 11.5))
        tx += tw(label, 11.5) + 14
    b.append(txt(CW - 22, AH + 142.5, cta, p.accent, 12.5, weight=600, anchor="end"))
    return svg(CW, CH, "".join(b), f"{c['title']} ({status}): {' '.join(c['desc'])}", defs=defs)


# ------------------------------------------------------------------ capabilities

CAPS = [
    ("drafting-compass", "Drawing digitisation", ["Station layout PDFs and scans to true-scale DWG,",
                                                  "and DWG drawings viewable in any browser."], ["Scan_CAD", "DWG Layout Viewer"]),
    ("route", "Interlocking data", ["Signal Interlocking Plans to editable tables;",
                                    "routes, points and track circuits to TOC."], ["SIP Extractor", "X-Tractor"]),
    ("radio-tower", "RFID tag engineering", ["Tag and TIN layout drawings, and Annexure-D",
                                             "tag data with PAGE-X / PAGE-Y and CRC-30."], ["RFID Designer", "Track2Tag"]),
    ("shield-check", "Offline and reviewable", ["Runs on one PC with no cloud or API keys;",
                                                "uncertain values are flagged, never guessed."], ["Electron", "PyInstaller", "RapidOCR"]),
]


def capabilities(p):
    W, H = 1000, 352
    tw_, th, gap = 492, 168, 16
    defs = (f'<radialGradient id="gl" cx="0" cy="0" r="1"><stop offset="0" stop-color="{p.accent}" stop-opacity="{.10 if p.dark else .06}"/>'
            f'<stop offset="1" stop-color="{p.accent}" stop-opacity="0"/></radialGradient>')
    b = []
    for i, (ic, title, desc, tools) in enumerate(CAPS):
        x0, y0 = (i % 2) * (tw_ + gap), (i // 2) * (th + gap)
        b.append(f'<rect x="{x0 + .5}" y="{y0 + .5}" width="{tw_ - 1}" height="{th - 1}" rx="16" fill="{p.bg}" stroke="{p.border}"/>')
        b.append(f'<rect x="{x0 + 1}" y="{y0 + 1}" width="{tw_ - 2}" height="{th - 2}" rx="16" fill="url(#gl)"/>')
        b.append(f'<rect x="{x0 + 22}" y="{y0 + 22}" width="44" height="44" rx="12" fill="{p.accent_soft}" stroke="{p.accent}" stroke-opacity=".4"/>')
        b.append(icon(ic, x0 + 32, y0 + 32, 24, p.accent))
        b.append(txt(x0 + 82, y0 + 50, title, p.text, 18, weight=700))
        b.append(txt(x0 + 22, y0 + 96, desc[0], p.muted, 14))
        b.append(txt(x0 + 22, y0 + 116, desc[1], p.muted, 14))
        cx = x0 + 22
        for t_ in tools:
            w = tw(t_, 12) + 20
            b.append(f'<rect x="{cx}" y="{y0 + 132}" width="{w:.0f}" height="24" rx="12" fill="{p.panel}" stroke="{p.border}"/>')
            b.append(txt(cx + w / 2, y0 + 148, t_, p.text, 12, anchor="middle"))
            cx += w + 8
    return svg(W, H, "".join(b), "Capabilities: " + "; ".join(f"{c[1]} ({', '.join(c[3])})" for c in CAPS), defs=defs)


# ------------------------------------------------------------------ tech stack grid

STACK = [
    ("LANGUAGES", "code-xml", [("typescript", "TypeScript"), ("python", "Python"), ("javascript", "JavaScript"),
                               ("html5", "HTML5"), ("css", "CSS")]),
    ("FRONTEND", "monitor", [("react", "React"), ("vite", "Vite"), ("tailwindcss", "Tailwind"), ("mantine", "Mantine")]),
    ("BACKEND", "server", [("fastapi", "FastAPI"), ("nodedotjs", "Node.js"), ("express", "Express"), ("sqlite", "SQLite")]),
    ("CAD & VISION", "drafting-compass", [("opencv", "OpenCV"), ("numpy", "NumPy"), ("pandas", "pandas"),
                                          ("@drafting-compass", "ezdxf · DWG"), ("@scan-text", "RapidOCR")]),
    ("DELIVERY", "package", [("electron", "Electron"), ("githubactions", "Actions"), ("git", "Git"),
                             ("pytest", "pytest"), ("@package", "PyInstaller")]),
]


def techgrid(p):
    W = 1000
    tile, gap, rowh = 104, 12, 122
    H = len(STACK) * rowh + 8
    defs = shadow_filter(p, "sh", 3, 5)
    b = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="{p.bg}" stroke="{p.border}"/>']
    for r, (label, ic, items) in enumerate(STACK):
        y0 = 12 + r * rowh
        if r:
            b.append(f'<path d="M24 {y0 - 6} H{W - 24}" stroke="{p.border}" stroke-dasharray="2 4"/>')
        b.append(f'<rect x="24" y="{y0 + 34}" width="34" height="34" rx="10" fill="{p.accent_soft}"/>')
        b.append(icon(ic, 32, y0 + 42, 18, p.accent))
        b.append(txt(70, y0 + 56, label, p.muted, 11, mono=True, ls=1.4))
        for i, (slug, name) in enumerate(items):
            tx = 230 + i * (tile + gap)
            b.append(f'<rect x="{tx}" y="{y0 + 6}" width="{tile}" height="{tile - 2}" rx="16" fill="{p.panel}" stroke="{p.border}" filter="url(#sh)"/>')
            if slug.startswith("@"):
                b.append(icon(slug[1:], tx + tile / 2 - 17, y0 + 24, 34, p.accent))
            else:
                b.append(brand(slug, tx + tile / 2 - 17, y0 + 24, 34, brand_color(slug, p)))
            b.append(txt(tx + tile / 2, y0 + 88, name, p.text, 12.5, weight=600, anchor="middle"))
    return svg(W, H, "".join(b), "Tech stack: " + "; ".join(f"{l}: {', '.join(n for _, n in it)}" for l, _, it in STACK), defs=defs)


# ------------------------------------------------------------------ build log
# Counted from the git history of the six railway tools, all branches, on 22 Dec 2026 (ISO weeks 41-52).

WEEKS = [("5 Oct", 1), ("", 14), ("", 1), ("", 7), ("2 Nov", 0), ("", 1), ("", 3), ("", 17),
         ("30 Nov", 8), ("", 31), ("", 29), ("21 Dec", 10)]
KPIS = [("123k+", "lines of code", "code-xml"), ("122", "commits", "git-commit-horizontal"),
        ("6", "railway tools", "train-track"), ("21", "branches", "git-branch"), ("51 / 47", "% Python / TS", "binary")]
MILESTONES = [
    ("10 Oct", "DWG Layout Viewer", "first commit · 27 commits", False),
    ("24 Nov", "X-Tractor", "TOC studio · 57 commits, 8 branches", False),
    ("08 Dec", "RFID Designer", "27 commits across V1 – V3 branches", False),
    ("17 Dec", "Track2Tag", "tag data tool and Electron app", False),
    ("19 Dec", "Scan_CAD", "published as a public repository", True),
    ("22 Dec", "SIP Extractor", "review editor, Excel / PDF export", False),
]


def buildlog(p):
    W, H = 1000, 478
    defs = (f'<linearGradient id="bar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p.accent}"/>'
            f'<stop offset="1" stop-color="{p.accent}" stop-opacity=".55"/></linearGradient>')
    b = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="{p.bg}" stroke="{p.border}"/>']
    kw = (W - 48 - 48) / 5
    for i, (num, lab, ic) in enumerate(KPIS):
        x0 = 24 + i * (kw + 12)
        b.append(f'<rect x="{x0:.1f}" y="24" width="{kw:.1f}" height="92" rx="14" fill="{p.panel}" stroke="{p.border}"/>')
        b.append(f'<rect x="{x0 + 16:.1f}" y="40" width="30" height="30" rx="9" fill="{p.accent_soft}"/>')
        b.append(icon(ic, x0 + 22, 46, 18, p.accent))
        b.append(txt(x0 + 58, 63, num, p.text, 26, weight=700))
        b.append(txt(x0 + 16, 98, lab, p.muted, 12.5))
    cx0, top, ch, cw = 56, 170, 210, 480
    base = top + ch
    b.append(txt(24, 152, "Commits per week", p.text, 15, weight=700))
    b.append(txt(170, 152, "Oct – Dec 2026, all branches", p.dim, 11, mono=True))
    vmax = 35
    for gv in (0, 10, 20, 30):
        gy = base - gv / vmax * ch
        dash = "" if gv == 0 else ' stroke-dasharray="2 4"'
        b.append(f'<path d="M{cx0} {gy:.1f} H{cx0 + cw}" stroke="{p.border}"{dash}/>')
        b.append(txt(cx0 - 8, gy + 3.5, str(gv), p.dim, 10, mono=True, anchor="end"))
    step = cw / len(WEEKS)
    bw = step - 14
    for i, (lab, v) in enumerate(WEEKS):
        bx = cx0 + i * step + 7
        bh = v / vmax * ch
        if v:
            r = min(5, bh / 2)
            b.append(f'<path d="M{bx:.1f} {base} V{base - bh + r:.1f} Q{bx:.1f} {base - bh:.1f} {bx + r:.1f} {base - bh:.1f} '
                     f'H{bx + bw - r:.1f} Q{bx + bw:.1f} {base - bh:.1f} {bx + bw:.1f} {base - bh + r:.1f} V{base} Z" fill="url(#bar)"/>')
            if v >= 10:
                b.append(txt(bx + bw / 2, base - bh - 7, str(v), p.text, 11, mono=True, anchor="middle"))
        if lab:
            b.append(txt(bx + bw / 2, base + 19, lab, p.muted, 10.5, mono=True, anchor="middle"))
    mx = 606
    b.append(f'<path d="M582 140 V{H - 44}" stroke="{p.border}"/>')
    b.append(txt(mx, 152, "Milestones", p.text, 15, weight=700))
    b.append(f'<path d="M{mx + 9} 182 V{182 + 44 * 5}" stroke="{p.border}" stroke-width="2"/>')
    for i, (d, name, note, pub) in enumerate(MILESTONES):
        yy = 182 + i * 44
        col = p.ok if pub else p.accent
        b.append(f'<circle cx="{mx + 9}" cy="{yy}" r="9" fill="{p.bg}" stroke="{col}" stroke-width="2"/>')
        b.append(f'<circle cx="{mx + 9}" cy="{yy}" r="3.5" fill="{col}"/>')
        b.append(txt(mx + 28, yy + 4, d, p.dim, 10.5, mono=True))
        b.append(txt(mx + 84, yy + 1, name, p.text, 14, weight=600))
        b.append(txt(mx + 84, yy + 18, note, p.muted, 12))
    b.append(f'<path d="M1 {H - 36} H{W - 1}" stroke="{p.border}"/>')
    b.append(txt(24, H - 14, "Source: git history of the six railway tools (public and private, all branches), counted 22 Dec 2026. "
                 "Lines and languages at each tool's latest branch.", p.dim, 10, mono=True))
    return svg(W, H, "".join(b), "Railway build log: about 123 thousand lines of code and 122 commits across six railway tools "
               "and 21 branches from October to December 2026, peaking at 31 commits a week; 51% Python, 47% TypeScript", defs=defs)


# ------------------------------------------------------------------ footer

def footer(p):
    W, H = 1000, 120
    defs = (f'<linearGradient id="fl" x1="0" x2="1"><stop offset="0" stop-color="{p.accent}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{p.accent}"/><stop offset="1" stop-color="{p.accent}" stop-opacity="0"/></linearGradient>')
    ties = "".join(f'<rect x="{tx}" y="86" width="3" height="12" rx="1" fill="{p.border}"/>' for tx in range(40, 960, 18))
    body = (f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="{p.bg}" stroke="{p.border}"/>'
            + ties + f'<path d="M24 89 H976 M24 95 H976" stroke="{p.line}" stroke-opacity=".6"/>'
            + f'<rect x="200" y="91" width="600" height="1.5" fill="url(#fl)"/>'
            + f'<rect x="24" y="22" width="40" height="40" rx="11" fill="{p.accent_soft}" stroke="{p.accent}" stroke-opacity=".4"/>'
            + icon("train-front", 33, 31, 22, p.accent)
            + txt(80, 38, "Thanks for visiting", p.text, 17, weight=700)
            + txt(80, 58, "Building safer railways, one station drawing at a time.", p.muted, 13.5)
            + txt(W - 24, 38, "SHIVA KALYAN RAYAL DARAPANENI", p.dim, 10.5, mono=True, anchor="end", ls=1)
            + txt(W - 24, 58, "REV 2026.12 · END OF LINE", p.accent, 10.5, mono=True, anchor="end", ls=1))
    return svg(W, H, body, "Thanks for visiting. Building safer railways, one station drawing at a time.", defs=defs)


# ------------------------------------------------------------------ main

HEADERS = {
    "about": ("bot", "About me", "AI Application Developer · railway signalling software"),
    "toolchain": ("workflow", "The KAVACH toolchain", "Six tools, one station workflow"),
    "projects": ("folder-kanban", "Railway projects", "Select a card to open the repository or its case study"),
    "case-studies": ("book-open", "Case studies", "Select a project to expand it"),
    "capabilities": ("sparkles", "Capabilities", "What the tools do"),
    "tech-stack": ("layers", "Tech stack", "Languages, frameworks and libraries used in the railway tools"),
    "build-log": ("chart-column", "Build log", "Railway tools, October to December 2026"),
    "stats": ("activity", "GitHub stats", "Live from GitHub"),
    "contact": ("handshake", "Let's build together", "Open to collaboration with anyone: teams, start-ups, researchers and railway engineers"),
}

BUTTONS = {
    "linkedin": ("Connect on LinkedIn", None, "@linkedin", True, 250),
    "phone": ("+91 83175 08153", "phone", None, False, 230),
    "github": ("Follow on GitHub", None, "github", False, 230),
    "scan-cad": ("Explore Scan_CAD", "star", None, False, 230),
    "top": ("Back to top", "arrow-up", None, False, 200),
}


def main():
    hero_svg = hero()
    ROOT.mkdir(exist_ok=True)
    (ROOT / "hero.svg").write_text(hero_svg, encoding="utf-8")
    for mode, p in (("dark", DARK), ("light", LIGHT)):
        out = {"typing.svg": mockups.typing(mockups.P(
            bg=p.bg, panel=p.panel, border=p.border, line=p.line, grid=p.grid, text=p.text, muted=p.muted,
            dim=p.dim, accent=p.accent, accent_soft=p.accent_soft)),
               "toolchain.svg": toolchain(p), "capabilities.svg": capabilities(p), "tech-stack.svg": techgrid(p),
               "build-log.svg": buildlog(p), "footer.svg": footer(p)}
        out.update({f"headers/{k}.svg": header(p, *v) for k, v in HEADERS.items()})
        out.update({f"cards/{k}.svg": card(p, k) for k in CARDS})
        out.update({f"nav/{k}.svg": button(p, label, ic, 160) for k, label, ic in NAV})
        out.update({f"buttons/{k}.svg": button(p, label, ic, w, primary, slug)
                    for k, (label, ic, slug, primary, w) in BUTTONS.items()})
        for rel, content in out.items():
            f = ROOT / mode / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(content, encoding="utf-8")
        print(f"{mode}: {len(out)} files, {sum(len(c.encode()) for c in out.values()) / 1024:.0f} KB "
              f"(hero {len(hero_svg.encode()) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
