#!/usr/bin/env python3
"""Genera il·lustracions SVG conceptuals per a les fitxes del frontend."""

from __future__ import annotations

import hashlib
import html
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "frontend" / "public" / "images" / "content"

CATEGORIES = {
    "monuments": {"label": "MONUMENT", "hue": 12},
    "comarques": {"label": "COMARCA", "hue": 205},
    "plats": {"label": "GASTRONOMIA", "hue": 32},
    "festes": {"label": "FESTA", "hue": 315},
    "geografia": {"label": "GEOGRAFIA", "hue": 145},
    "cultura": {"label": "CULTURA", "hue": 265},
    "dites": {"label": "DITA", "hue": 180},
}


def slugify(value: str) -> str:
    import unicodedata

    normalized = unicodedata.normalize("NFD", value.lower())
    normalized = "".join(c for c in normalized if unicodedata.category(c) != "Mn")
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", normalized)).strip("-")


def unique(values):
    return list(dict.fromkeys(value for value in values if value))


def tuples(section: str):
    return [m.replace("''", "'") for m in re.findall(r"\('((?:''|[^'])*)'", section)]


def between(text: str, start: str, end: str | None = None) -> str:
    part = text.split(start, 1)[1]
    return part.split(end, 1)[0] if end and end in part else part


def collect_names():
    init = (ROOT / "db" / "init.sql").read_text(encoding="utf-8")
    fix = (ROOT / "db" / "03_fix_municipis_monuments.sql").read_text(encoding="utf-8")
    ampliacio = (ROOT / "db" / "02_ampliacion_datos.sql").read_text(encoding="utf-8")
    final = (ROOT / "db" / "04_contingut_final.sql").read_text(encoding="utf-8")

    monuments = unique(
        tuples(between(init, "INSERT INTO monuments", "ON CONFLICT"))
        + tuples(between(fix, "-- ---------- MONUMENTS"))
    )
    comarques = unique(
        tuples(between(init, "INSERT INTO comarques", "ON CONFLICT"))
        + tuples(between(ampliacio, "INSERT INTO comarques", "ON CONFLICT"))
    )
    plats = tuples(between(init, "INSERT INTO plats_tradicionals", "ON CONFLICT"))
    festes = tuples(between(init, "INSERT INTO festes_tradicions", "ON CONFLICT"))
    geografia = tuples(between(final, "INSERT INTO geografia", "ON CONFLICT"))
    cultura = tuples(between(final, "INSERT INTO cultura_general", "ON CONFLICT"))
    dites = tuples(between(final, "INSERT INTO dites", "-- ---------- ESTADÍSTIQUES"))

    return {
        "monuments": monuments,
        "comarques": comarques,
        "plats": plats,
        "festes": festes,
        "geografia": geografia,
        "cultura": cultura,
        "dites": dites,
    }


def motif(category: str, accent: str, secondary: str) -> str:
    if category == "monuments":
        return f'''
          <path d="M205 286V174c0-74 90-74 90 0v112" fill="none" stroke="{accent}" stroke-width="12"/>
          <path d="M232 286V181c0-43 36-43 36 0v105" fill="none" stroke="{secondary}" stroke-width="6"/>
          <rect x="176" y="278" width="148" height="16" rx="8" fill="{accent}"/>
          <rect x="185" y="150" width="18" height="128" fill="{accent}" opacity=".75"/>
          <rect x="297" y="150" width="18" height="128" fill="{accent}" opacity=".75"/>
          <path d="M165 318h170" stroke="{secondary}" stroke-width="5" opacity=".65"/>
        '''
    if category == "comarques":
        return f'''
          <path d="M185 102 290 74l113 45 44 103-81 78-135-18-73-86z" fill="{accent}" opacity=".22" stroke="{accent}" stroke-width="5"/>
          <path d="M226 131 307 112l70 29 25 66-53 48-88-11-46-54z" fill="none" stroke="{secondary}" stroke-width="4" stroke-dasharray="8 8"/>
          <circle cx="290" cy="176" r="12" fill="{secondary}"/>
          <circle cx="355" cy="214" r="8" fill="{accent}"/>
          <circle cx="240" cy="235" r="8" fill="{accent}"/>
        '''
    if category == "plats":
        return f'''
          <circle cx="250" cy="184" r="91" fill="none" stroke="{accent}" stroke-width="12"/>
          <circle cx="250" cy="184" r="62" fill="{secondary}" opacity=".28"/>
          <path d="M214 179c20-28 55-28 75 0-19 31-55 31-75 0z" fill="{accent}" opacity=".8"/>
          <path d="M225 208c18 14 40 14 58 0" fill="none" stroke="{secondary}" stroke-width="6" stroke-linecap="round"/>
          <circle cx="236" cy="162" r="6" fill="{secondary}"/>
          <circle cx="267" cy="159" r="6" fill="{secondary}"/>
        '''
    if category == "festes":
        return f'''
          <path d="M250 91c14 42 55 54 55 105 0 52-38 85-73 85s-73-33-73-85c0-42 29-63 49-95 3 34 19 43 28 54 8-20 11-40 14-64z" fill="{accent}" opacity=".82"/>
          <path d="M250 168c9 24 29 33 29 59 0 28-20 46-40 46s-40-18-40-46c0-23 16-36 27-54 2 18 11 24 16 30 4-11 6-21 8-35z" fill="{secondary}" opacity=".85"/>
          <path d="M180 300h140" stroke="{accent}" stroke-width="8" stroke-linecap="round"/>
        '''
    if category == "geografia":
        return f'''
          <path d="M145 277 225 143l54 72 39-50 91 112z" fill="{accent}" opacity=".72"/>
          <path d="m225 143 25 34-20 13-20-20z" fill="{secondary}"/>
          <path d="M145 277c74-25 132-23 190 0 52 20 104 18 160-3" fill="none" stroke="{secondary}" stroke-width="8"/>
          <circle cx="345" cy="108" r="24" fill="{secondary}" opacity=".8"/>
        '''
    if category == "cultura":
        return f'''
          <path d="m250 91 82 93-82 105-82-105z" fill="{accent}" opacity=".72"/>
          <path d="m250 125 48 59-48 76-48-76z" fill="none" stroke="{secondary}" stroke-width="6"/>
          <path d="M173 300h154" stroke="{accent}" stroke-width="8" stroke-linecap="round"/>
          <circle cx="250" cy="184" r="11" fill="{secondary}"/>
        '''
    return f'''
      <path d="M174 115h162c25 0 45 20 45 45v65c0 25-20 45-45 45h-72l-57 37 10-37h-43c-25 0-45-20-45-45v-65c0-25 20-45 45-45z" fill="{accent}" opacity=".74"/>
      <path d="M196 158h110M196 190h145M196 222h88" stroke="{secondary}" stroke-width="8" stroke-linecap="round" opacity=".9"/>
    '''


def make_svg(category: str, name: str) -> str:
    config = CATEGORIES[category]
    digest = hashlib.sha256(f'{category}:{name}'.encode()).hexdigest()
    rng = random.Random(digest)
    hue = (config['hue'] + rng.randint(-18, 18)) % 360
    accent = f'hsl({hue} 72% 61%)'
    secondary = f'hsl({(hue + 42) % 360} 78% 72%)'
    deep = f'hsl({(hue + 205) % 360} 42% 11%)'
    circles = ''.join(
        f'<circle cx="{rng.randint(40, 600)}" cy="{rng.randint(35, 325)}" '
        f'r="{rng.randint(3, 16)}" fill="{secondary}" opacity="{rng.random() * .25:.2f}"/>'
        for _ in range(10)
    )
    lines = ''.join(
        f'<path d="M{rng.randint(0, 250)} {rng.randint(40, 320)}h{rng.randint(90, 300)}" '
        f'stroke="{accent}" stroke-width="1" opacity=".18"/>'
        for _ in range(5)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="0 0 640 360" role="img" aria-labelledby="title desc">
  <title id="title">{html.escape(name)}</title>
  <desc id="desc">Il·lustració conceptual de {html.escape(name)} per a l'Explorador de Catalunya.</desc>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{deep}"/>
      <stop offset="1" stop-color="hsl(220 45% 7%)"/>
    </linearGradient>
  </defs>
  <rect width="640" height="360" rx="24" fill="url(#bg)"/>
  {circles}{lines}
  <path d="M0 300 640 210v150H0z" fill="{accent}" opacity=".08"/>
  <g>{motif(category, accent, secondary)}</g>
  <text x="34" y="42" fill="{secondary}" font-family="sans-serif" font-size="12" font-weight="700" letter-spacing="3">EXPLORADOR DE CATALUNYA</text>
  <text x="34" y="334" fill="{accent}" font-family="sans-serif" font-size="11" letter-spacing="2">IL·LUSTRACIO CONCEPTUAL · {config['label']}</text>
</svg>
'''


def main():
    names_by_category = collect_names()
    total_records = 0
    total_files = 0
    for category, names in names_by_category.items():
        target = OUT / category
        target.mkdir(parents=True, exist_ok=True)
        for old in target.glob('*.svg'):
            old.unlink()
        for name in names:
            path = target / f'{slugify(name)}.svg'
            path.write_text(make_svg(category, name), encoding='utf-8')
            total_files += 1
        total_records += len(names)
        print(f'{category}: {len(names)} fitxes, {len(names)} SVG')
    print(f'Total: {total_records} fitxes, {total_files} fitxers SVG a {OUT}')


if __name__ == '__main__':
    main()
