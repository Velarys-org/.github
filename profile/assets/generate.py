#!/usr/bin/env python3
"""Génère les SVG animés du README de l'organisation Velarys.

    python3 profile/assets/generate.py path/to/velarys-logo.png

Le PNG est le logo officiel (src/assets/velarys-logo.svg du site) rasterisé
sur fond blanc, par exemple :
    inkscape velarys-logo.svg --export-type=png --export-width=1600 \
        --export-background=white --export-background-opacity=1 -o logo.png
"""
import random
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
RAMP = " .:-=+*#%@"

# Charte « Clarté premium »
TEAL, CYAN, BLUE, MINT, INK, PAPER = "#3fae93", "#a8e8fb", "#2e5ce6", "#34e0a1", "#211f1c", "#f1f2f1"
BG = "#0b1110"
FONT = "'JetBrains Mono','Fira Code','SFMono-Regular',Menlo,Consolas,'DejaVu Sans Mono','Liberation Mono',monospace"


def ascii_logo(png: Path, cols: int, aspect: float = 0.52) -> list[str]:
    im = Image.open(png).convert("L")
    w, h = im.size
    cw = w / cols
    ch = cw / aspect
    rows = int(round(h / ch))
    lines = []
    for r in range(rows):
        line = ""
        for c in range(cols):
            cell = im.crop((int(c * cw), int(r * ch), int((c + 1) * cw), min(h, int((r + 1) * ch))))
            hist = cell.histogram()
            n = sum(hist)
            cov = sum((255 - v) * k for v, k in enumerate(hist)) / (255 * n)
            line += RAMP[min(len(RAMP) - 1, int(cov * (len(RAMP) - 1) + 0.35))]
        lines.append(line.rstrip())
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, cw, size, fill, extra=""):
    """Ligne monospace calée au pixel : textLength neutralise l'écart entre polices."""
    s = s.rstrip()
    if not s:
        return ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size:.2f}" fill="{fill}" '
            f'textLength="{len(s) * cw:.1f}" lengthAdjust="spacingAndGlyphs" style="white-space:pre" {extra}>{esc(s)}</text>')


def typing(x, y, s, cw, size, fill, begin, per_char, cursor=True, cursor_after="indefinite", uid="t"):
    """Effet machine à écrire : clip qui s'élargit caractère par caractère + curseur qui suit."""
    n = len(s)
    widths = ";".join(f"{i * cw:.1f}" for i in range(n + 1))
    xs = ";".join(f"{x + i * cw:.1f}" for i in range(n + 1))
    dur = per_char * n
    out = [
        f'<clipPath id="clip-{uid}"><rect x="{x}" y="{y - size}" width="0" height="{size * 1.5}">'
        f'<animate attributeName="width" values="{widths}" calcMode="discrete" begin="{begin}s" dur="{dur:.2f}s" fill="freeze"/>'
        f'</rect></clipPath>',
        f'<g clip-path="url(#clip-{uid})">{text(x, y, s, cw, size, fill)}</g>',
    ]
    if cursor:
        out.append(
            f'<rect x="{x}" y="{y - size * 0.85:.1f}" width="{cw * 0.9:.1f}" height="{size * 1.05:.1f}" fill="{MINT}" opacity="0">'
            f'<set attributeName="opacity" to="1" begin="{begin - 0.4:.2f}s"/>'
            f'<animate attributeName="x" values="{xs}" calcMode="discrete" begin="{begin}s" dur="{dur:.2f}s" fill="freeze"/>'
            f'<animate attributeName="fill-opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" begin="{begin + dur:.2f}s" repeatCount="indefinite"/>'
            + (f'<set attributeName="opacity" to="0" begin="{cursor_after}s"/>' if cursor_after != "indefinite" else "")
            + "</rect>"
        )
    return "\n".join(out), begin + dur


def window(w, h, title):
    """Fenêtre terminal à la forme signature Velarys : coin haut-gauche vif, les trois autres arrondis."""
    r, k = 22, 4
    shape = (f"M{k},0 H{w - r} A{r},{r} 0 0 1 {w},{r} V{h - r} A{r},{r} 0 0 1 {w - r},{h} "
             f"H{r} A{r},{r} 0 0 1 0,{h - r} V{k} A{k},{k} 0 0 1 {k},0 Z")
    return f"""
  <defs>
    <clipPath id="win"><path d="{shape}"/></clipPath>
    <radialGradient id="g1" cx="0.10" cy="0.15" r="0.55"><stop offset="0" stop-color="{TEAL}" stop-opacity="0.28"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>
    <radialGradient id="g2" cx="0.92" cy="0.95" r="0.55"><stop offset="0" stop-color="{BLUE}" stop-opacity="0.30"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
    <radialGradient id="g3" cx="0.75" cy="0.10" r="0.40"><stop offset="0" stop-color="{MINT}" stop-opacity="0.12"/><stop offset="1" stop-color="{MINT}" stop-opacity="0"/></radialGradient>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" opacity="0.025"/></pattern>
  </defs>
  <g clip-path="url(#win)">
    <rect width="{w}" height="{h}" fill="{BG}"/>
    <rect width="{w}" height="{h}" fill="url(#g1)"/>
    <rect width="{w}" height="{h}" fill="url(#g2)"/>
    <rect width="{w}" height="{h}" fill="url(#g3)"/>
    <rect width="{w}" height="40" fill="#ffffff" opacity="0.04"/>
    <rect y="40" width="{w}" height="1" fill="#ffffff" opacity="0.08"/>
    <circle cx="26" cy="20" r="6.5" fill="{TEAL}"/>
    <circle cx="48" cy="20" r="6.5" fill="{CYAN}"/>
    <circle cx="70" cy="20" r="6.5" fill="{BLUE}"/>
    <text x="{w / 2}" y="25" text-anchor="middle" font-size="13" fill="#8a9b96">{esc(title)}</text>
    <rect width="{w}" height="{h}" fill="url(#scan)"/>
  </g>
  <path d="{shape}" fill="none" stroke="#ffffff" stroke-opacity="0.10"/>"""


def hero(logo: list[str]) -> str:
    W, H = 1000, 470
    pad = 40
    cols = max(len(l) for l in logo)
    cw = (W - 2 * pad) / cols
    size = cw / 0.6
    lh = cw / 0.52
    prompt_size, pcw = 15, 9.0

    parts = [window(W, H, "velarys@annecy — ~/maison — zsh")]
    y = 78
    parts.append(text(pad, y, "~", pcw, prompt_size, CYAN))
    parts.append(text(pad + 2 * pcw, y, "❯", pcw, prompt_size, MINT))
    cmd, t = typing(pad + 4 * pcw, y, "velarys --logo --no-cloud", pcw, prompt_size, PAPER,
                    begin=0.6, per_char=0.055, cursor_after="2.25", uid="cmd")
    parts.append(cmd)

    # Logo ASCII : dégradé de la charte qui défile + halo, révélé par un balayage façon scanner
    top = 108
    bottom = top + lh * len(logo)
    reveal_begin, reveal_dur = t + 0.35, 1.5
    logo_lines = "\n".join(text(pad, top + (i + 0.8) * lh, l, cw, size, "url(#brand)") for i, l in enumerate(logo))
    parts.append(f"""
  <defs>
    <linearGradient id="brand" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="900" y2="120" spreadMethod="repeat">
      <stop offset="0" stop-color="{TEAL}"/><stop offset="0.28" stop-color="{CYAN}"/>
      <stop offset="0.52" stop-color="{BLUE}"/><stop offset="0.76" stop-color="{MINT}"/><stop offset="1" stop-color="{TEAL}"/>
      <animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="900 120" dur="7s" repeatCount="indefinite"/>
    </linearGradient>
    <filter id="glow" x="-5%" y="-20%" width="110%" height="140%">
      <feGaussianBlur stdDeviation="3.2" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <linearGradient id="beam" x1="0" x2="1"><stop offset="0" stop-color="{MINT}" stop-opacity="0"/><stop offset="0.5" stop-color="{MINT}"/><stop offset="1" stop-color="{MINT}" stop-opacity="0"/></linearGradient>
    <clipPath id="reveal"><rect x="0" y="{top}" width="{W}" height="0">
      <animate attributeName="height" from="0" to="{bottom - top + 8:.1f}" begin="{reveal_begin:.2f}s" dur="{reveal_dur}s" fill="freeze" calcMode="spline" keySplines="0.4 0 0.2 1" keyTimes="0;1"/>
    </rect></clipPath>
  </defs>
  <g clip-path="url(#reveal)" filter="url(#glow)" font-weight="700">
{logo_lines}
  </g>
  <rect x="{pad - 20}" y="{top}" width="{W - 2 * pad + 40}" height="2" fill="url(#beam)" opacity="0">
    <set attributeName="opacity" to="0.9" begin="{reveal_begin:.2f}s"/>
    <animate attributeName="y" from="{top}" to="{bottom + 8:.1f}" begin="{reveal_begin:.2f}s" dur="{reveal_dur}s" fill="freeze" calcMode="spline" keySplines="0.4 0 0.2 1" keyTimes="0;1"/>
    <animate attributeName="opacity" to="0" begin="{reveal_begin + reveal_dur:.2f}s" dur="0.4s" fill="freeze"/>
  </rect>""")

    # Slogan + ligne de statut
    t = reveal_begin + reveal_dur + 0.3
    y = bottom + 46
    parts.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{t - 0.4:.2f}s"/>'
                 + text(pad, y, "~", pcw, prompt_size, CYAN) + text(pad + 2 * pcw, y, "❯", pcw, prompt_size, MINT) + "</g>")
    slogan, t = typing(pad + 4 * pcw, y, "L'automatisme invisible.", pcw * 1.25, prompt_size * 1.25, PAPER,
                       begin=t, per_char=0.06, uid="slogan")
    parts.append(slogan)
    y += 34
    tags = [("● local-first", MINT), ("● zéro cloud obligatoire", CYAN), ("● Annecy → Mont-Blanc", TEAL), ("● Home Assistant", "#5b85ff")]
    x = pad
    for i, (label, color) in enumerate(tags):
        b = t + 0.25 + i * 0.18
        parts.append(f'<g opacity="0"><animate attributeName="opacity" to="1" begin="{b:.2f}s" dur="0.5s" fill="freeze"/>'
                     + text(x, y, label, 8.0, 13.3, color) + "</g>")
        x += (len(label) + 3) * 8.0

    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'font-family="{FONT}" xml:space="preserve" role="img" aria-label="Velarys — L\'automatisme invisible">\n'
            + "\n".join(parts) + "\n</svg>\n")


def ridge(peaks, cols, rnd, jag=0.0, base=0.6):
    """Ligne de crête : pics triangulaires (centre, hauteur, pente) + dents de scie aléatoires."""
    noise = [rnd.uniform(-jag, jag) for _ in range(cols + 1)]
    return [max(base, max(h - abs(c - x) * s for x, h, s in peaks) + noise[c]) for c in range(cols)]


def draw(hm, rows, layer, grid, owner, rnd, snowline, fill):
    """Pose une chaîne dans la grille ; les cellules sous la crête appartiennent à la couche (occlusion)."""
    cols = len(hm)
    for c in range(cols):
        h = hm[c]
        hl, hr = hm[c - 1] if c else h, hm[c + 1] if c + 1 < cols else h
        d = (hr - hl) / 2
        top = rows - int(round(h))
        if h >= hl and h >= hr and (h - min(hl, hr)) > 0.3:
            ch = "^"
        elif d > 0.22:
            ch = "/"
        elif d < -0.22:
            ch = "\\"
        else:
            ch = "-" if layer == 0 else "_"
        for r in range(max(0, top), rows):
            owner[r][c] = layer
            depth = r - top
            if depth == 0:
                grid[r][c] = ch
            elif depth <= int(abs(d)) - 0 and ch in "/\\":
                grid[r][c] = ch
            else:
                alt = rows - r
                if alt >= snowline and depth <= 3:
                    grid[r][c] = rnd.choice(["'", " ", ".", " ", "`"])
                else:
                    grid[r][c] = rnd.choice(fill)


def alps() -> str:
    """Panorama ASCII : ciel étoilé, massif du Mont-Blanc, montagnes d'Annecy, lac, chalet qui s'allume seul."""
    W, H = 1000, 356
    cw, size, lh = 8.0, 13.3, 15.0
    cols, rows = 125, 13
    rnd = random.Random(1786)  # première ascension du Mont-Blanc

    # Fond : massif du Mont-Blanc (Goûter, Mont-Blanc, Aiguilles, Verte) et Bornes à gauche
    back = ridge([(14, 5.5, 0.45), (36, 7.0, 0.5), (52, 6.0, 0.55), (80, 10.5, 0.42), (90, 12.6, 0.48),
                  (99, 11.0, 0.7), (104, 11.4, 0.9), (108, 10.6, 0.9), (115, 11.3, 0.6), (124, 8.0, 0.5)],
                 cols, rnd, jag=0.3, base=3)
    # Devant : Semnoz, Tournette, Dents de Lanfon, rives du lac
    front = ridge([(6, 4.2, 0.35), (26, 6.4, 0.42), (31, 5.8, 0.5), (47, 4.6, 0.35), (60, 5.2, 0.6), (63, 5.6, 0.9),
                   (66, 5.0, 0.9), (82, 3.4, 0.3), (110, 3.8, 0.3)], cols, rnd, jag=0.2, base=1.2)
    grid = [[" "] * cols for _ in range(rows)]
    owner = [[-1] * cols for _ in range(rows)]
    draw(back, rows, 0, grid, owner, rnd, snowline=8, fill=[" "] * 14 + ["."])
    draw(front, rows, 1, grid, owner, rnd, snowline=99, fill=[" "] * 9 + [":", "."])

    def layer_lines(k):
        return ["".join(grid[r][c] if owner[r][c] == k else " " for c in range(cols)) for r in range(rows)]

    y0 = 58
    shore = y0 + rows * lh
    parts = [f"""<defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070b0b"/><stop offset="0.65" stop-color="#0d1a18"/><stop offset="1" stop-color="#0a1322"/></linearGradient>
    <linearGradient id="snow" gradientUnits="userSpaceOnUse" x1="0" y1="{y0 + 10}" x2="0" y2="{shore}"><stop offset="0" stop-color="#ffffff"/><stop offset="0.35" stop-color="{CYAN}"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0.7"/></linearGradient>
    <linearGradient id="hills" gradientUnits="userSpaceOnUse" x1="0" y1="{y0 + 90}" x2="0" y2="{shore}"><stop offset="0" stop-color="{MINT}"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0.6"/></linearGradient>
    <radialGradient id="warm"><stop offset="0" stop-color="#ffd27a" stop-opacity="0.85"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></radialGradient>
    <radialGradient id="moonglow"><stop offset="0" stop-color="{CYAN}" stop-opacity="0.35"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  <circle cx="190" cy="52" r="70" fill="url(#moonglow)"/>
  <mask id="crescent"><rect width="{W}" height="{H}" fill="#fff"/><circle cx="197" cy="47" r="13" fill="#000"/></mask>
  <circle cx="190" cy="52" r="15" fill="{PAPER}" opacity="0.9" mask="url(#crescent)"/>"""]

    for _ in range(55):
        x, y = rnd.uniform(10, W - 10), rnd.uniform(14, 150)
        d, b = rnd.uniform(2.2, 5.5), rnd.uniform(0, 4)
        parts.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="{rnd.uniform(9, 14):.0f}" fill="{PAPER}" opacity="0.2">'
                     f'{rnd.choice(["·", "·", "+", "*", "."])}'
                     f'<animate attributeName="opacity" values="0.12;0.9;0.12" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/></text>')
    parts.append(f'<g opacity="0"><text x="0" y="0" font-size="13" fill="{MINT}" style="white-space:pre">  .-=*</text>'
                 f'<animateTransform attributeName="transform" type="translate" values="420 20;640 70" dur="1.1s" begin="2.5s;shoot.end+6s" id="shoot"/>'
                 f'<animate attributeName="opacity" values="0;1;0" dur="1.1s" begin="2.5s;shoot.begin"/></g>')

    # Étiquette du sommet
    mb = max(range(cols), key=lambda c: back[c])
    mx, my = mb * cw + cw / 2, y0 + (rows - round(back[mb]) - 0.6) * lh
    parts.append(f'<line x1="{mx}" y1="{my - 22}" x2="{mx}" y2="{my - 4}" stroke="{PAPER}" stroke-opacity="0.35" stroke-dasharray="2 3"/>')
    parts.append(text(mx - 7.5 * 7.0, my - 28, "Mont-Blanc 4806", 7.0, 11.5, "#9fb3ae"))

    for k, fill, wgt in ((0, "url(#snow)", "700"), (1, "url(#hills)", "700")):
        for i, line in enumerate(layer_lines(k)):
            parts.append(text(0, y0 + (i + 1) * lh, line, cw, size, fill, f'font-weight="{wgt}"'))

    # Lac : reflet ondulant des crêtes + vaguelettes
    flip = str.maketrans("/\\^-_'`;:", "\\/v~~.,.:")
    refl = []
    for i, r in enumerate(reversed(range(rows - 6, rows))):
        line = "".join(grid[r][c] for c in range(cols)).translate(flip)
        refl.append(text(0, shore + 10 + i * lh * 0.62, line, cw, size * 0.62, CYAN, f'opacity="{0.32 - i * 0.045:.2f}"'))
    parts.append(f'<rect y="{shore + 2}" width="{W}" height="{H - shore}" fill="{BLUE}" opacity="0.07"/>')
    parts.append('<g>' + "\n".join(refl) +
                 '<animateTransform attributeName="transform" type="translate" values="0 0;4 0;0 0;-4 0;0 0" dur="5s" repeatCount="indefinite"/></g>')
    parts.append(text(0, shore + 4, "_" * cols, cw, size, TEAL, 'opacity="0.5"'))
    for i in range(2):
        wave = "".join(rnd.choice(["~", "~", "-", " ", " ", " ", " "]) for _ in range(cols + 20))
        parts.append(f'<g opacity="{0.45 - i * 0.15:.2f}">' + text(-80, shore + 44 + i * 18, wave, cw, size, CYAN) +
                     f'<animateTransform attributeName="transform" type="translate" values="0 0;{36 if i else -36} 0;0 0" dur="{10 + 5 * i}s" repeatCount="indefinite"/></g>')

    # Chalet au bord du lac : la lumière s'allume toute seule
    cx, cy = 30 * cw, shore - 3 * lh + 3
    parts.append(f'<rect x="{cx - 4}" y="{cy - lh * 1.9:.1f}" width="{6 * cw + 8}" height="{lh * 3.9:.1f}" fill="#0b1615"/>')
    for i, l in enumerate(["  /\\  ", " /  \\ ", "/____\\", "|[]  |"]):
        parts.append(text(cx, cy + i * lh - lh, l, cw, size, PAPER, 'font-weight="700"'))
    wx, wy = cx + cw, cy + 2 * lh - size * 0.78
    blink = 'values="0;0;1;1;0" keyTimes="0;0.3;0.34;0.93;1" dur="8s" repeatCount="indefinite"'
    parts.append(f'<circle cx="{wx + cw:.1f}" cy="{wy + 5:.1f}" r="30" fill="url(#warm)" opacity="0"><animate attributeName="opacity" {blink}/></circle>')
    parts.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="{2 * cw:.1f}" height="{size * 0.8:.1f}" fill="#ffd27a" opacity="0"><animate attributeName="opacity" {blink}/></rect>')
    note = "<- personne n'a touché l'interrupteur"
    parts.append(f'<g opacity="0"><rect x="{cx + 7.5 * cw:.1f}" y="{cy + 2 * lh - 13:.1f}" width="{len(note) * 7.2 + 8:.1f}" height="18" rx="4" fill="#0b1615" opacity="0.92"/>'
                 + text(cx + 8 * cw, cy + 2 * lh, note, 7.2, 12, MINT) +
                 '<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.38;0.42;0.88;1" dur="8s" repeatCount="indefinite"/></g>')

    legend = "45.899°N 6.129°E · lac d'Annecy → Mont-Blanc"
    parts.append(f'<rect y="{H - 34}" width="{W}" height="34" fill="#070b0b" opacity="0.75"/>')
    parts.append(text(W - 28 - len(legend) * 7.2, H - 13, legend, 7.2, 12, "#6f8580"))
    parts.append("</g>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'font-family="{FONT}" xml:space="preserve" role="img" aria-label="Panorama ASCII des Alpes, du lac d\'Annecy au Mont-Blanc">\n'
            + "\n".join(parts) + "\n</svg>\n")


if __name__ == "__main__":
    png = Path(sys.argv[1])
    (HERE / "hero.svg").write_text(hero(ascii_logo(png, 110)), encoding="utf-8")
    (HERE / "alps.svg").write_text(alps(), encoding="utf-8")
    (HERE / "logo.txt").write_text("\n".join(ascii_logo(png, 88)) + "\n", encoding="utf-8")
    print("hero.svg, alps.svg, logo.txt générés")
