"""
Tableaux génératifs de la Galerie des Ailes (exploits Red Bull, 2006-2046).

Chaque année devient une toile unique, rendue en SVG côté serveur et servie comme une image :
- la composition dépend de la discipline de l'année (circuit, ciel, stratosphère, stade…) ;
- formes et couleurs viennent d'un générateur pseudo-aléatoire initialisé par l'année,
  donc la même toile réapparaît à chaque visite ;
- les années du futur reçoivent une teinte « souvenir », des aurores et des éclats qui se brouillent.
"""

import math
import random

from django.utils.html import escape

W, H = 320, 240

FUTURE_TINT = "#2a0f6b"


def _n(value):
    """Nombre compact pour le SVG : 12.0 → « 12 », 3.14159 → « 3.1 »."""
    text = f"{value:.1f}"
    return text[:-2] if text.endswith(".0") else text


def _mix(a, b, t):
    rgb_a = [int(a[i : i + 2], 16) for i in (1, 3, 5)]
    rgb_b = [int(b[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(rgb_a, rgb_b))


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


def _stripes(pal, y):
    """Bandeau diagonal rouge et jaune : la signature « course » des tableaux Red Bull."""
    return (
        f'<path d="M-10 {y + 26}L330 {y - 30}v9L-10 {y + 35}z" fill="{pal["c1"]}" opacity=".85"/>'
        f'<path d="M-10 {y + 39}L330 {y - 17}v4L-10 {y + 43}z" fill="{pal["c2"]}" opacity=".9"/>'
    )


# ---------------------------------------------------------------- la Galerie des Ailes (Red Bull)

# Fond haut, fond bas, couleur 1 (rouge), couleur 2, lumière.
REDBULL_PALETTES = {
    "circuit": ("#081238", "#1b2a6b", "#db0a40", "#ffc906", "#fff4c2"),
    "ciel": ("#1756a3", "#a9dcf7", "#db0a40", "#ffffff", "#ffe27a"),
    "stratos": ("#00010a", "#0b2a7a", "#3c63c9", "#8ecae6", "#ffc906"),
    "stade": ("#071033", "#14307a", "#db0a40", "#ffc906", "#fff3d6"),
    "montagne": ("#24164f", "#ff9a52", "#1f2f5a", "#db0a40", "#ffe27a"),
    "canette": ("#0b1846", "#2b3f8f", "#c9ced9", "#db0a40", "#ffc906"),
}


def _circuit(rng, pal, uid):
    """Une ligne droite vue de haut, en perspective, avec ses vibreurs et ses traînées de vitesse."""
    out = [_stars(rng, 14, 90)]
    out.append(f'<circle cx="{_n(rng.uniform(40, 280))}" cy="60" r="70" fill="url(#{uid}-glow)" opacity=".35"/>')
    out.append('<path d="M118 100L202 100L330 240L-10 240z" fill="#20232d"/>')
    kerbs = "".join(
        f"M{_n(118 - 1.0 * (y - 100))} {y}l-{_n(4 + (y - 100) * .08)} 0l-{_n(3 + (y - 100) * .05)} 14l{_n(7 + (y - 100) * .13)} 0z"
        for y in range(100, 240, 28)
    )
    out.append(f'<path d="{kerbs}" fill="{pal["c1"]}"/>')
    out.append(f'<path d="M160 104V118M160 132V156M160 176V214" stroke="{pal["light"]}" stroke-width="3" opacity=".8"/>')
    out.append(_stripes(pal, 70))
    trails = "".join(
        f"M{_n(rng.uniform(0, 200))} {_n(rng.uniform(150, 230))}h{_n(rng.uniform(40, 120))}" for _ in range(6)
    )
    out.append(f'<path d="{trails}" stroke="{pal["c2"]}" stroke-width="2" opacity=".45" stroke-linecap="round"/>')
    return out


def _ciel(rng, pal, uid):
    """Plein ciel : nuages, pylônes de course et traînée d'un avion qui vire."""
    out = [f'<circle cx="{_n(rng.uniform(200, 290))}" cy="48" r="80" fill="url(#{uid}-glow)" opacity=".7"/>']
    for _ in range(5):
        x, y = rng.uniform(-20, 300), rng.uniform(40, 200)
        out.append(
            f'<path d="M{_n(x)} {_n(y)}a18 14 0 0 1 30 -8a22 16 0 0 1 38 4a14 10 0 0 1 4 18h-72z" '
            f'fill="{pal["c2"]}" opacity="{_n(rng.uniform(.55, .9))}"/>'
        )
    for x in (rng.uniform(40, 120), rng.uniform(190, 270)):
        out.append(f'<path d="M{_n(x)} 236l7 -70l7 70z" fill="{pal["c1"]}" opacity=".9"/>')
        out.append(f'<path d="M{_n(x + 3)} 196h8" stroke="#fff" stroke-width="3"/>')
    out.append(
        f'<path d="M-10 {_n(rng.uniform(140, 180))} C80 60 200 210 330 {_n(rng.uniform(50, 90))}" '
        f'stroke="#ffffff" stroke-width="3" fill="none" opacity=".75" stroke-dasharray="10 6"/>'
    )
    return out


def _stratos(rng, pal, uid):
    """Le bord de l'espace : ciel noir, courbure bleue de la Terre, un ballon et sa capsule."""
    out = [_stars(rng, 40, 150)]
    out.append(f'<ellipse cx="160" cy="430" rx="330" ry="250" fill="{pal["c1"]}"/>')
    out.append(f'<ellipse cx="160" cy="432" rx="330" ry="250" fill="none" stroke="{pal["c2"]}" stroke-width="6" opacity=".7"/>')
    out.append(f'<ellipse cx="160" cy="440" rx="320" ry="245" fill="{_mix(pal["c1"], "#0a3d24", 0.4)}"/>')
    bx = rng.uniform(70, 250)
    out.append(f'<ellipse cx="{_n(bx)}" cy="44" rx="22" ry="28" fill="#e8ecf4" opacity=".9"/>')
    out.append(f'<path d="M{_n(bx - 18)} 62L{_n(bx)} 96L{_n(bx + 18)} 62" stroke="#e8ecf4" stroke-width="1" fill="none"/>')
    out.append(f'<rect x="{_n(bx - 7)}" y="96" width="14" height="12" rx="3" fill="{pal["light"]}"/>')
    out.append(
        f'<path d="M{_n(bx)} 112 Q{_n(bx + 10)} 140 {_n(bx + 4)} 168" stroke="{pal["light"]}" '
        'stroke-width="1.2" fill="none" stroke-dasharray="2 4" opacity=".8"/>'
    )
    return out


def _montagne(rng, pal, uid):
    """Des sommets découpés sur un soleil couchant, une ligne de descente qui dévale la pente."""
    sx = rng.uniform(80, 240)
    out = [
        f'<circle cx="{_n(sx)}" cy="120" r="90" fill="url(#{uid}-glow)"/>',
        f'<circle cx="{_n(sx)}" cy="120" r="26" fill="{pal["light"]}"/>',
    ]
    for base, color in ((150, _mix(pal["c1"], pal["top"], .3)), (180, pal["c1"]), (215, _mix(pal["c1"], "#000000", .45))):
        points = [(-10, H)]
        x = -10
        while x < W + 10:
            x += rng.uniform(30, 70)
            points.append((x, base - rng.uniform(10, 70)))
            x += rng.uniform(20, 50)
            points.append((x, base + rng.uniform(0, 20)))
        points.append((W + 10, H))
        out.append(f'<path d="M{"L".join(f"{_n(px)} {_n(py)}" for px, py in points)}z" fill="{color}"/>')
    out.append(
        f'<path d="M30 140 C90 170 120 150 170 190 S260 210 300 236" stroke="{pal["c2"]}" stroke-width="2.4" '
        'fill="none" stroke-dasharray="6 5"/>'
    )
    return out


REDBULL_COMPOSERS = {
    "circuit": _circuit,
    "ciel": _ciel,
    "stratos": _stratos,
    "stade": _ensemble,
    "montagne": _montagne,
    "canette": _ensemble,
}


def paint_redbull(entry):
    """Le tableau d'une année de la Galerie des Ailes : un SVG autonome, servi comme une image."""
    rng = random.Random(entry.year * 104729 + 1987)
    top, bottom, c1, c2, light = REDBULL_PALETTES[entry.discipline]
    if entry.is_future:
        top = _mix(top, FUTURE_TINT, 0.5)
        bottom = _mix(bottom, FUTURE_TINT, 0.3)
    pal = {"top": top, "bottom": bottom, "c1": c1, "c2": c2, "light": light}
    uid = f"rb{entry.year}"
    layers = [_defs(uid, pal), f'<rect width="{W}" height="{H}" fill="url(#{uid}-sky)"/>']
    layers += REDBULL_COMPOSERS[entry.discipline](rng, pal, uid)
    layers += _brushwork(rng, pal)
    if entry.is_future:
        layers += _aurora(rng, uid)
    layers += _subjects(rng, entry.icons, uid)
    if entry.is_future:
        layers += _memory_glitches(rng)
    layers.append(f'<rect width="{W}" height="{H}" fill="url(#{uid}-vignette)"/>')
    return (
        f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg" '
        f'preserveAspectRatio="xMidYMid slice">' + "".join(layers) + "</svg>"
    )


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
