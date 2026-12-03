"""
Tableaux génératifs de la Galerie du Temps.

Chaque année de la frise devient une toile unique, rendue en SVG côté serveur :
- la composition dépend de la salle dominante de l'année (cosmos, vivant, planète…) ;
- les formes et les couleurs viennent d'un générateur pseudo-aléatoire initialisé
  par l'année, donc la même toile réapparaît à chaque visite ;
- les années du futur reçoivent une palette « souvenir », des aurores et des
  éclats de mémoire qui se brouillent.
"""

import math
import random
from collections import Counter

from django.utils.html import escape
from django.utils.safestring import mark_safe

W, H = 320, 240

STYLE_NAMES = {
    "cosmos": "Nocturne cosmique",
    "vivant": "Étude organique",
    "planete": "Paysage lumineux",
    "numerique": "Composition néo-plastique",
    "ensemble": "Ronde des humains",
    "curiosites": "Surréalisme domestique",
    "nuit": "Nocturne de la Nuit de l'Info",
}

# Fond haut, fond bas, couleur 1, couleur 2, lumière.
PALETTES = {
    "cosmos": ("#050a26", "#24195a", "#6d4bc3", "#8ecae6", "#ffd166"),
    "vivant": ("#240821", "#6e1d48", "#e0567f", "#ff9fb8", "#ffe5ec"),
    "planete": ("#123d5a", "#f2a65a", "#2f7d5b", "#95d5b2", "#fff1c9"),
    "numerique": ("#101236", "#f4f1e6", "#e63946", "#1d4ed8", "#ffd23f"),
    "ensemble": ("#3a1b06", "#c46a1d", "#f4a259", "#ffd166", "#fff3d6"),
    "curiosites": ("#1d1030", "#7a3b5e", "#e76f51", "#f4a261", "#f6e7c1"),
    # Les couleurs de la Nuit de l'Info : nuit bleu marine, turquoise et jaune lune.
    "nuit": ("#04152b", "#0d4f9c", "#2fc6d3", "#ffd23f", "#fff3b0"),
}
# Affluence record (2025) : sert à allumer les fenêtres de l'école à proportion des participants.
RECORD_PARTICIPANTS = 6177
FUTURE_TINT = "#2a0f6b"
INK = "#0b0b14"


def paint(year, exhibits, future, chronicle=None):
    """
    Renvoie le tableau d'une année : SVG prêt à insérer, titre, style et thème.
    Une année sans pièce exposée mais avec une Nuit de l'Info devient un « nocturne » :
    une école éclairée dans la nuit, d'autant plus illuminée que la Nuit a réuni de monde.
    """
    rng = random.Random(year * 7919 + 2026)
    if exhibits:
        theme = Counter(exhibit.room.theme for exhibit in exhibits).most_common(1)[0][0]
        icons = [exhibit.icon for exhibit in exhibits]
    else:
        theme = "nuit"
        icons = [(chronicle.night_icon if chronicle else "") or "🌙", "💻"]
    top, bottom, c1, c2, light = PALETTES[theme]
    if future:
        top = _mix(top, FUTURE_TINT, 0.55)
        bottom = _mix(bottom, FUTURE_TINT, 0.35)
    pal = {"top": top, "bottom": bottom, "c1": c1, "c2": c2, "light": light}
    uid = f"p{year}"

    layers = [_defs(uid, pal), f'<rect width="{W}" height="{H}" fill="url(#{uid}-sky)"/>']
    if theme == "nuit":
        participants = chronicle.participants if chronicle else None
        lit = 1.0 if participants is None else max(0.15, min(1.0, participants / RECORD_PARTICIPANTS))
        layers += _nuit(rng, pal, uid, lit)
    else:
        layers += COMPOSERS[theme](rng, pal, uid)
    layers += _brushwork(rng, pal)
    if future:
        layers += _aurora(rng, uid)
    layers += _subjects(rng, icons, uid)
    if future:
        layers += _memory_glitches(rng)
    layers.append(f'<rect width="{W}" height="{H}" fill="url(#{uid}-vignette)"/>')

    svg = (
        f'<svg class="painting-svg" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" '
        f'preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">'
        + "".join(layers)
        + "</svg>"
    )
    style = STYLE_NAMES[theme] + (", école du futur" if future else "")
    return {"svg": mark_safe(svg), "theme": theme, "style": style, "title": _title(year, exhibits, chronicle)}


_CACHE = {}


def paint_cached(year, exhibits, future, chronicle=None):
    """
    Même tableau que paint(), mémorisé : une toile ne dépend que de son année et de ce qu'elle montre,
    il est inutile de la repeindre à chaque visite.
    """
    night = (chronicle.night_icon, chronicle.participants, chronicle.edition) if chronicle and not exhibits else None
    key = (year, future, tuple((e.icon, e.room.theme, e.title) for e in exhibits), night)
    if key not in _CACHE:
        if len(_CACHE) > 256:
            _CACHE.clear()
        _CACHE[key] = paint(year, exhibits, future, chronicle)
    return _CACHE[key]


# ---------------------------------------------------------------- outils


def _n(value):
    """Nombre compact pour le SVG : 12.0 → « 12 », 3.14159 → « 3.1 »."""
    text = f"{value:.1f}"
    return text[:-2] if text.endswith(".0") else text


def _mix(a, b, t):
    rgb_a = [int(a[i : i + 2], 16) for i in (1, 3, 5)]
    rgb_b = [int(b[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(rgb_a, rgb_b))


POLYPTYCHS = {2: "Diptyque", 3: "Triptyque"}


def _title(year, exhibits, chronicle=None):
    if not exhibits:
        return f"La {chronicle.edition_label}" if chronicle and chronicle.edition else f"Nocturne de {year}"
    if len(exhibits) == 1:
        return exhibits[0].title
    return f"{POLYPTYCHS.get(len(exhibits), 'Polyptyque')} de {year}"


def _wave_path(rng, base, amplitude, step=8):
    """Ligne de crête ondulée fermée vers le bas du tableau (collines, vagues…)."""
    f1, f2 = rng.uniform(0.012, 0.03), rng.uniform(0.04, 0.08)
    p1, p2 = rng.uniform(0, math.tau), rng.uniform(0, math.tau)
    points = []
    for x in range(-step, W + 2 * step, step):
        y = base + amplitude * math.sin(x * f1 + p1) + amplitude * 0.35 * math.sin(x * f2 + p2)
        points.append(f"{x} {_n(y)}")
    return f"M{points[0]} L" + " L".join(points[1:]) + f" L{W + 2 * step} {H} L{-step} {H}Z"


def _defs(uid, pal):
    return (
        "<defs>"
        f'<linearGradient id="{uid}-sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{pal["top"]}"/><stop offset="1" stop-color="{pal["bottom"]}"/>'
        "</linearGradient>"
        f'<radialGradient id="{uid}-glow">'
        f'<stop offset="0" stop-color="{pal["light"]}" stop-opacity=".95"/>'
        f'<stop offset=".45" stop-color="{pal["light"]}" stop-opacity=".3"/>'
        f'<stop offset="1" stop-color="{pal["light"]}" stop-opacity="0"/>'
        "</radialGradient>"
        f'<radialGradient id="{uid}-orb" cx=".35" cy=".35">'
        f'<stop offset="0" stop-color="{pal["c2"]}"/><stop offset="1" stop-color="{pal["c1"]}"/>'
        "</radialGradient>"
        f'<radialGradient id="{uid}-vignette" r=".78">'
        '<stop offset=".55" stop-color="#000" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#000" stop-opacity=".6"/>'
        "</radialGradient>"
        f'<radialGradient id="{uid}-neb1"><stop offset="0" stop-color="{pal["c1"]}" stop-opacity=".6"/>'
        f'<stop offset="1" stop-color="{pal["c1"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{uid}-neb2"><stop offset="0" stop-color="{pal["c2"]}" stop-opacity=".5"/>'
        f'<stop offset="1" stop-color="{pal["c2"]}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="{uid}-aurora" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#29c4d0" stop-opacity="0"/>'
        '<stop offset=".3" stop-color="#29c4d0" stop-opacity=".6"/>'
        '<stop offset=".7" stop-color="#b49cff" stop-opacity=".55"/>'
        '<stop offset="1" stop-color="#7cffcb" stop-opacity="0"/>'
        "</linearGradient>"
        "</defs>"
    )


# ---------------------------------------------------------------- compositions


def _stars(rng, count, bottom):
    """Un champ d'étoiles groupé : la couleur n'est écrite qu'une fois pour toutes les étoiles."""
    stars = "".join(
        f'<circle cx="{_n(rng.uniform(0, W))}" cy="{_n(rng.uniform(0, bottom))}" '
        f'r="{_n(rng.uniform(0.3, 1.4))}" opacity="{_n(rng.uniform(0.35, 1))}"/>'
        for _ in range(count)
    )
    return f'<g fill="#fff">{stars}</g>'


def _rects_path(boxes):
    """Plusieurs rectangles de même couleur dessinés d'un seul trait (un seul élément SVG)."""
    return "".join(f"M{_n(x)} {_n(y)}h{_n(w)}v{_n(h)}h{_n(-w)}z" for x, y, w, h in boxes)


def _cosmos(rng, pal, uid):
    out = [_stars(rng, 34, H * 0.8)]
    for index in range(3):
        cx, cy = rng.uniform(30, W - 30), rng.uniform(30, 150)
        out.append(
            f'<ellipse cx="{_n(cx)}" cy="{_n(cy)}" rx="{_n(rng.uniform(60, 120))}" ry="{_n(rng.uniform(22, 48))}" '
            f'fill="url(#{uid}-neb{index % 2 + 1})" '
            f'transform="rotate({_n(rng.uniform(-30, 30))} {_n(cx)} {_n(cy)})"/>'
        )
    px, py, pr = rng.uniform(70, 250), rng.uniform(55, 115), rng.uniform(20, 32)
    out.append(f'<circle cx="{_n(px)}" cy="{_n(py)}" r="{_n(pr)}" fill="url(#{uid}-orb)"/>')
    out.append(
        f'<ellipse cx="{_n(px)}" cy="{_n(py)}" rx="{_n(pr * 1.9)}" ry="{_n(pr * 0.42)}" fill="none" '
        f'stroke="{pal["light"]}" stroke-width="2.4" opacity=".75" '
        f'transform="rotate({_n(rng.uniform(-25, 25))} {_n(px)} {_n(py)})"/>'
    )
    hx, hy = rng.uniform(30, 110), rng.uniform(18, 60)
    out.append(
        f'<path d="M{_n(hx)} {_n(hy)} q60 16 118 34" stroke="{pal["light"]}" stroke-width="1.6" '
        'fill="none" opacity=".65" stroke-linecap="round"/>'
    )
    out.append(f'<circle cx="{_n(hx + 118)}" cy="{_n(hy + 34)}" r="2.6" fill="#fff"/>')
    out.append(f'<path d="{_wave_path(rng, 205, 14)}" fill="{_mix(pal["top"], "#000000", 0.45)}"/>')
    return out


def _vivant(rng, pal, uid):
    out = [f'<circle cx="160" cy="120" r="120" fill="url(#{uid}-glow)" opacity=".35"/>']
    for _ in range(11):
        cx, cy, r = rng.uniform(10, W - 10), rng.uniform(10, H - 10), rng.uniform(12, 52)
        out.append(
            f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(r)}" fill="{rng.choice((pal["c1"], pal["c2"]))}" '
            f'opacity="{_n(rng.uniform(0.16, 0.34))}" stroke="{pal["light"]}" stroke-opacity=".45" stroke-width="1.2"/>'
        )
        out.append(
            f'<circle cx="{_n(cx + r * 0.2)}" cy="{_n(cy - r * 0.15)}" r="{_n(r * 0.24)}" '
            f'fill="{pal["light"]}" opacity=".45"/>'
        )
    phase, amp, mid = rng.uniform(0, math.tau), rng.uniform(30, 44), rng.uniform(105, 135)
    strands = []
    for offset in (0, math.pi):
        points = [f"{x} {_n(mid + amp * math.sin(x / 22 + phase + offset))}" for x in range(-10, W + 12, 6)]
        strands.append("M" + " L".join(points))
    out.append(f'<path d="{strands[0]}" stroke="{pal["c2"]}" stroke-width="3.4" fill="none" opacity=".9"/>')
    out.append(f'<path d="{strands[1]}" stroke="{pal["light"]}" stroke-width="3.4" fill="none" opacity=".85"/>')
    rungs = "".join(
        f"M{x} {_n(mid + amp * math.sin(x / 22 + phase))}V{_n(mid + amp * math.sin(x / 22 + phase + math.pi))}"
        for x in range(0, W, 12)
    )
    out.append(f'<path d="{rungs}" stroke="{pal["light"]}" stroke-width="1.4" opacity=".4"/>')
    return out


def _planete(rng, pal, uid):
    sx, sy = rng.uniform(60, 260), rng.uniform(50, 90)
    out = [
        f'<circle cx="{_n(sx)}" cy="{_n(sy)}" r="78" fill="url(#{uid}-glow)"/>',
        f'<circle cx="{_n(sx)}" cy="{_n(sy)}" r="21" fill="{pal["light"]}"/>',
    ]
    for base, amp, color in (
        (150, 18, _mix(pal["c1"], pal["top"], 0.55)),
        (172, 14, pal["c1"]),
        (195, 10, _mix(pal["c1"], "#000000", 0.35)),
    ):
        out.append(f'<path d="{_wave_path(rng, base, amp)}" fill="{color}"/>')
    out.append(f'<rect y="208" width="{W}" height="{H - 208}" fill="{_mix(pal["top"], pal["c2"], 0.35)}"/>')
    waves = "".join(
        f"M{_n(rng.uniform(-10, W - 40))} {_n(rng.uniform(212, 236))}q8 -5 16 0t16 0t16 0" for _ in range(7)
    )
    out.append(
        f'<path d="{waves}" stroke="{pal["light"]}" stroke-width="1.4" fill="none" opacity=".45" stroke-linecap="round"/>'
    )
    birds = "".join(f"M{_n(rng.uniform(40, 280))} {_n(rng.uniform(30, 110))}q4 -4 8 0q4 -4 8 0" for _ in range(3))
    out.append(f'<path d="{birds}" stroke="{INK}" stroke-width="1.5" fill="none" opacity=".7"/>')
    return out


def _numerique(rng, pal, uid):
    rects = [(0.0, 0.0, float(W), float(H))]
    for _ in range(7):
        rects.sort(key=lambda r: r[2] * r[3])
        x, y, w, h = rects.pop()
        cut = rng.uniform(0.32, 0.68)
        if w >= h:
            rects += [(x, y, w * cut, h), (x + w * cut, y, w * (1 - cut), h)]
        else:
            rects += [(x, y, w, h * cut), (x, y + h * cut, w, h * (1 - cut))]
    fills = [pal["bottom"]] * 4 + [pal["c1"], pal["c2"], pal["light"], pal["top"]]
    out = [
        f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" fill="{rng.choice(fills)}" '
        f'stroke="{INK}" stroke-width="5"/>'
        for x, y, w, h in rects
    ]
    for _ in range(3):
        x, y = rng.uniform(20, W - 20), rng.uniform(20, H - 20)
        points = [f"{_n(x)} {_n(y)}"]
        for step in range(4):
            if step % 2:
                y = min(H - 12, max(12, y + rng.choice((-1, 1)) * rng.uniform(20, 50)))
            else:
                x = min(W - 12, max(12, x + rng.choice((-1, 1)) * rng.uniform(25, 70)))
            points.append(f"{_n(x)} {_n(y)}")
        out.append(
            f'<path d="M{" L".join(points)}" stroke="{INK}" stroke-width="2" fill="none" opacity=".6"/>'
        )
        out.append(f'<circle cx="{_n(x)}" cy="{_n(y)}" r="3.5" fill="{INK}" opacity=".7"/>')
    return out


def _ensemble(rng, pal, uid):
    out = [f'<circle cx="160" cy="128" r="120" fill="url(#{uid}-glow)" opacity=".55"/>']
    for radius in (34, 58, 84, 112):
        out.append(
            f'<circle cx="160" cy="132" r="{radius}" fill="none" stroke="{pal["light"]}" '
            f'stroke-width="1.2" opacity="{_n(rng.uniform(0.15, 0.32))}"/>'
        )
    out.append(
        f'<ellipse cx="160" cy="140" rx="108" ry="62" fill="none" stroke="{pal["light"]}" '
        'stroke-width="2.4" opacity=".6"/>'
    )
    count = rng.choice((10, 12, 14))
    for i in range(count):
        angle = i / count * math.tau + rng.uniform(-0.05, 0.05)
        x, y = 160 + 108 * math.cos(angle), 140 + 62 * math.sin(angle)
        color = (pal["c1"], pal["c2"], pal["light"])[i % 3]
        out.append(f'<ellipse cx="{_n(x)}" cy="{_n(y + 4)}" rx="7" ry="10" fill="{color}"/>')
        out.append(f'<circle cx="{_n(x)}" cy="{_n(y - 11)}" r="5.5" fill="{color}"/>')
    return out


def _curiosites(rng, pal, uid):
    horizon = 132
    mx = rng.uniform(210, 280)
    out = [
        f'<circle cx="{_n(mx)}" cy="52" r="26" fill="{pal["light"]}"/>',
        f'<circle cx="{_n(mx + 11)}" cy="46" r="23" fill="{_mix(pal["top"], pal["bottom"], 0.3)}"/>',
    ]
    # Damier en perspective : une couleur par tracé, donc deux éléments au lieu de soixante-dix.
    rows, cols = 7, 10
    tiles = {0: [], 1: []}
    for row in range(rows):
        t0, t1 = row / rows, (row + 1) / rows
        y0 = horizon + (H - horizon) * t0 ** 1.6
        y1 = horizon + (H - horizon) * t1 ** 1.6
        s0, s1 = 0.35 + 1.4 * t0, 0.35 + 1.4 * t1
        for col in range(cols):
            u0, u1 = col / cols - 0.5, (col + 1) / cols - 0.5
            quad = [
                (160 + u0 * W * s0, y0),
                (160 + u1 * W * s0, y0),
                (160 + u1 * W * s1, y1),
                (160 + u0 * W * s1, y1),
            ]
            tiles[(row + col) % 2].append("M" + "L".join(f"{_n(x)} {_n(y)}" for x, y in quad) + "z")
    out.append(f'<path d="{"".join(tiles[0])}" fill="{pal["light"]}" opacity=".88"/>')
    out.append(f'<path d="{"".join(tiles[1])}" fill="{pal["c1"]}" opacity=".88"/>')
    dx = rng.uniform(28, 70)
    out.append(
        f'<rect x="{_n(dx)}" y="62" width="40" height="72" fill="{_mix(pal["top"], "#8ecae6", 0.55)}" '
        f'stroke="{pal["light"]}" stroke-width="3"/>'
    )
    out.append(f'<circle cx="{_n(dx + 31)}" cy="100" r="2.2" fill="{pal["light"]}"/>')
    for x in (rng.uniform(250, 300), rng.uniform(12, 24)):
        out.append(f'<ellipse cx="{_n(x)}" cy="104" rx="7" ry="32" fill="{_mix(pal["top"], "#000000", 0.4)}"/>')
    out.append('<ellipse cx="160" cy="206" rx="46" ry="7" fill="#000" opacity=".35"/>')
    return out


def _nuit(rng, pal, uid, lit):
    """Une école dans la nuit, sous la lune : chaque fenêtre allumée est une équipe qui code."""
    out = [_stars(rng, 26, 110)]
    mx, my = rng.uniform(220, 285), rng.uniform(34, 58)
    out.append(f'<circle cx="{_n(mx)}" cy="{_n(my)}" r="46" fill="url(#{uid}-glow)" opacity=".5"/>')
    out.append(f'<circle cx="{_n(mx)}" cy="{_n(my)}" r="22" fill="{pal["c2"]}"/>')
    out.append(f'<circle cx="{_n(mx + 9)}" cy="{_n(my - 6)}" r="19" fill="{pal["top"]}"/>')
    # Chiffres binaires qui tombent, comme sur les affiches de la Nuit.
    digits = "".join(
        f'<text x="{_n(rng.uniform(8, 200))}" y="{_n(rng.uniform(16, 100))}">{rng.choice(("0", "1", "01", "10"))}</text>'
        for _ in range(10)
    )
    out.append(f'<g font-size="9" font-family="monospace" fill="{pal["c1"]}" opacity=".55">{digits}</g>')
    # L'école : un corps de bâtiment, un fronton, une horloge qui marque la nuit.
    out.append(f'<path d="{_wave_path(rng, 214, 4)}" fill="#061024"/>')
    out.append('<rect x="38" y="122" width="244" height="104" fill="#0a1b38"/>')
    out.append('<polygon points="30,124 160,86 290,124" fill="#0d2347"/>')
    out.append(f'<circle cx="160" cy="108" r="9" fill="{pal["light"]}" opacity=".9"/>')
    out.append(f'<path d="M160 108v-6M160 108l4 3" stroke="{pal["top"]}" stroke-width="1.6" stroke-linecap="round"/>')
    cols, rows = 9, 3  # trois étages de fenêtres au-dessus de la porte
    lit_windows = set(rng.sample(range(cols * rows), max(1, round(cols * rows * lit))))
    windows = {True: [], False: []}
    for index in range(cols * rows):
        windows[index in lit_windows].append((50 + (index % cols) * 25, 134 + (index // cols) * 22, 14, 13))
    out.append(f'<path d="{_rects_path(windows[False])}" fill="#132a52"/>')
    out.append(f'<path d="{_rects_path(windows[True])}" fill="{pal["c2"]}"/>')
    out.append(f'<rect x="146" y="198" width="28" height="28" fill="{pal["c2"]}" opacity=".85"/>')
    return out


COMPOSERS = {
    "cosmos": _cosmos,
    "vivant": _vivant,
    "planete": _planete,
    "numerique": _numerique,
    "ensemble": _ensemble,
    "curiosites": _curiosites,
}


# ---------------------------------------------------------------- touches finales


def _brushwork(rng, pal):
    """Coups de pinceau translucides : la texture « peinte à la main »."""
    out = []
    for _ in range(8):
        x1, y1 = rng.uniform(-20, W), rng.uniform(0, H)
        x2, y2 = x1 + rng.uniform(30, 120), y1 + rng.uniform(-30, 30)
        cx, cy = (x1 + x2) / 2 + rng.uniform(-20, 20), (y1 + y2) / 2 + rng.uniform(-25, 25)
        out.append(
            f'<path d="M{_n(x1)} {_n(y1)} Q{_n(cx)} {_n(cy)} {_n(x2)} {_n(y2)}" '
            f'stroke="{rng.choice((pal["light"], pal["c2"], "#ffffff"))}" '
            f'stroke-width="{_n(rng.uniform(1, 5))}" opacity="{_n(rng.uniform(0.07, 0.2))}" '
            'fill="none" stroke-linecap="round"/>'
        )
    return out


def _aurora(rng, uid):
    # Deux passes, une large et pâle puis une fine et vive : un halo sans filtre de flou.
    out = []
    for _ in range(2):
        y = rng.uniform(25, 85)
        d = f"M-10 {_n(y)} Q80 {_n(y - rng.uniform(15, 35))} 160 {_n(y)} T330 {_n(y)}"
        out.append(f'<path d="{d}" stroke="url(#{uid}-aurora)" stroke-width="{_n(rng.uniform(26, 36))}" fill="none" opacity=".25"/>')
        out.append(f'<path d="{d}" stroke="url(#{uid}-aurora)" stroke-width="{_n(rng.uniform(8, 12))}" fill="none" opacity=".55"/>')
    return out


def _subjects(rng, icons, uid):
    """Les réussites de l'année (ou l'emblème de sa Nuit), sujets du tableau, posées au premier plan."""
    layouts = {
        1: [(160, 126, 78)],
        2: [(104, 132, 60), (218, 124, 60)],
        3: [(74, 140, 48), (160, 116, 54), (246, 140, 48)],
        4: [(64, 140, 42), (128, 112, 44), (194, 142, 42), (258, 114, 44)],
    }
    icons = list(icons)[:4]
    out = []
    for (x, y, size), icon in zip(layouts[len(icons)], icons):
        out.append(
            f'<ellipse cx="{x}" cy="{_n(y + size * 0.5)}" rx="{_n(size * 0.42)}" ry="{_n(size * 0.1)}" '
            'fill="#000" opacity=".35"/>'
        )
        out.append(f'<circle cx="{x}" cy="{y}" r="{_n(size * 0.66)}" fill="url(#{uid}-glow)" opacity=".5"/>')
        out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="middle" dominant-baseline="central" '
            f'transform="rotate({_n(rng.uniform(-8, 8))} {x} {y})">{escape(icon)}</text>'
        )
    return out


def _memory_glitches(rng):
    """Éclats horizontaux : le souvenir du futur commence à se brouiller."""
    out = []
    for _ in range(5):
        out.append(
            f'<rect x="{_n(rng.uniform(0, W - 60))}" y="{_n(rng.uniform(10, H - 10))}" '
            f'width="{_n(rng.uniform(40, 130))}" height="{_n(rng.uniform(1.5, 3.5))}" '
            f'fill="{rng.choice(("#29c4d0", "#b49cff", "#ffffff"))}" opacity="{_n(rng.uniform(0.3, 0.6))}"/>'
        )
    return out
