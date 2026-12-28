#!/usr/bin/env python3
"""Registra il·lustracions SVG pròpies de les comarques i monuments.

Escenes vectorials conceptuals, no fotografies ni repliques arquitectòniques.
Les descripcions de referència es llegeixen de db/init.sql i db/03_fix_municipis_monuments.sql.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import random
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "frontend" / "public" / "images" / "content"


def slugify(value):
    normalized = unicodedata.normalize("NFD", value.lower())
    normalized = "".join(c for c in normalized if unicodedata.category(c) != "Mn")
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", normalized)).strip("-")


def tuples(section):
    return [m.replace("''", "'") for m in re.findall(r"\('((?:''|[^'])*)'", section)]


def between(text, start, end=None):
    part = text.split(start, 1)[1]
    return part.split(end, 1)[0] if end and end in part else part


def collect_names():
    init = (ROOT / "db" / "init.sql").read_text(encoding="utf-8")
    fix = (ROOT / "db" / "03_fix_municipis_monuments.sql").read_text(encoding="utf-8")
    ampliacio = (ROOT / "db" / "02_ampliacion_datos.sql").read_text(encoding="utf-8")
    final = (ROOT / "db" / "04_contingut_final.sql").read_text(encoding="utf-8")
    return {
        "monuments": list(dict.fromkeys(
            tuples(between(init, "INSERT INTO monuments", "ON CONFLICT"))
            + tuples(between(fix, "-- ---------- MONUMENTS"))
        )),
        "comarques": list(dict.fromkeys(
            tuples(between(init, "INSERT INTO comarques", "ON CONFLICT"))
            + tuples(between(ampliacio, "INSERT INTO comarques", "ON CONFLICT"))
        )),
        "plats": tuples(between(init, "INSERT INTO plats_tradicionals", "ON CONFLICT")),
        "festes": tuples(between(init, "INSERT INTO festes_tradicions", "ON CONFLICT")),
        "geografia": tuples(between(final, "INSERT INTO geografia", "ON CONFLICT")),
        "cultura": tuples(between(final, "INSERT INTO cultura_general", "ON CONFLICT")),
        "dites": tuples(between(final, "INSERT INTO dites", "-- ---------- ESTADÍSTIQUES")),
    }


COMARCA_SCENES = {
    "alt camp": "calcotada", "baix camp": "modernisme", "baix ebre": "delta",
    "baix penedes": "costa", "conca de barbera": "medieval", "montsia": "delta",
    "priorat": "vinyes", "ribera d ebre": "riu", "tarragones": "romans",
    "terra alta": "presseguers", "alt emporda": "salvapagès",
    "baix emporda": "medieval", "garrotxa": "volca", "girones": "medieval",
    "pla de l estany": "estany", "ripolles": "portalada", "selva": "bosc",
    "alt penedes": "vinyes", "anoia": "t industrial", "bages": "serrat",
    "baix llobregat": "delta", "barcelones": "ciutat", "bergueda": "patum",
    "garraf": "costa", "maresme": "costa", "moianes": "ermita",
    "osona": "porc", "valles occidental": "t industrial", "valles oriental": "montseny",
    "alt urgell": "pirineu", "alta ribagorca": "taull", "garrigues": "oliveres",
    "noguera": "montsec", "pallars jussa": "congost", "pallars sobira": "estanys",
    "pla d urgell": "regadiu", "segarra": "cereals", "segria": "fruita",
    "solsones": "roveres", "urgell": "t arrega", "val d aran": "aran",
    "vall d aran": "aran",
}

MONUMENT_SCENES = {
    "aqueducte de les ferreres": "ferreres", "amfiteatre de tarraco": "tarraco",
    "banys arabs de girona": "banys", "casa batllo": "batllo",
    "castell de cardona": "cardona", "castell de lleida la suda": "suda",
    "castell de miravet": "miravet", "castell de peralada": "peralada",
    "castell de sant ferran": "santferran", "castell de tortosa": "tortosa",
    "catedral de girona": "girona", "catedral de lleida seu nova": "seunova",
    "catedral de tarragona": "claustre", "catedral de tortosa": "claustre",
    "catedral de la seu d urgell": "urgell",
    "cripta de la colonia guell": "cripta", "esglesia de sant climent de taull": "taull",
    "hospital de sant pau": "santpau", "la paeria": "paeria",
    "la pedrera casa mila": "pedrera", "monestir de montserrat": "montserrat",
    "monestir de poblet": "poblet", "monestir de ripoll": "ripoll",
    "monestir de sant cugat": "santcugat", "monestir de santes creus": "santescreus",
    "palau de la musica catalana": "musica", "park guell": "guell",
    "sagrada familia": "sagrada", "seu vella": "seuvella", "teatre museu dali": "dali",
}

PALETTES = {
    "costa": ("#075c78", "#26c6c0", "#f2d5a0"), "vinyes": ("#51264a", "#d88c57", "#c6d66a"),
    "medieval": ("#2a3554", "#dc9a5c", "#e5d3ac"), "riu": ("#164d54", "#4dc0b1", "#c4ddc4"),
    "romans": ("#543a32", "#d8aa78", "#f1d6b5"), "salvapagès": ("#253c49", "#efbd73", "#b2c8bd"),
    "volca": ("#173d38", "#7daa65", "#e3bd7a"), "bosc": ("#163c32", "#62a56a", "#e0bc76"),
    "serrat": ("#35394c", "#bdb3ac", "#e6cfaf"), "ciutat": ("#273c5a", "#e59c74", "#efce9b"),
    "oliveres": ("#485338", "#b7b96b", "#e9dba4"), "congost": ("#253f49", "#aa7965", "#d0b49c"),
    "pirineu": ("#233b56", "#7eacc5", "#e8e4d3"), "aran": ("#243d49", "#83a58d", "#d8bd80"),
    "patum": ("#3b1c39", "#e66b62", "#e8b65d"), "modernisme": ("#47314a", "#e8a16f", "#e3d1b7"),
    "cereals": ("#57492c", "#d9b35d", "#f2dc9e"), "delta": ("#195a5e", "#62b4a0", "#e9cf99"),
}


def scene_palette(scene):
    if scene in {"calcotada", "patum", "t arrega", "t industrial", "fruita", "regadiu", "porc"}:
        return ("#54323c", "#e9a16b", "#e2cf97")
    if scene in {"presseguers", "portalada", "ermita", "roveres", "montseny", "montsec", "estanys", "estany", "taull"}:
        return ("#253f3d", "#88b78a", "#e1c994")
    if scene in MONUMENT_SCENES.values():
        return ("#243b52", "#d7b27a", "#efe0bd")
    return PALETTES[scene]


def sun(cx, cy, color):
    return f'<circle cx="{cx}" cy="{cy}" r="27" fill="none" stroke="{color}" stroke-width="2" opacity=".8"/><circle cx="{cx}" cy="{cy}" r="17" fill="{color}" opacity=".8"/>'


def hills(y=260, color="#ffffff"):
    return f'<path d="M0 {y} 70 {y-40} 130 {y-20} 220 {y-70} 300 {y-10} 390 {y-50} 470 {y-20} 550 {y-70} 640 {y-25}V360H0Z" fill="{color}" opacity=".10"/><path d="M0 {y+35} 130 {y-30} 240 {y+20} 370 {y-35} 510 {y+5} 640 {y-25}V360H0Z" fill="{color}" opacity=".12"/>'


def house(x, y, w=60, roof="#e9b06e"):
    return f'<path d="M{x} {y}h{w}v48H{x}z" fill="#e9dec9" opacity=".85"/><path d="M{x-8} {y}l{w/2+8}-24  {w/2+8} 24z" fill="{roof}"/><path d="M{x+12} {y+20}h8v28h-8zM{x+36} {y+20}h8v28h-8z" fill="#344653"/>'


def mountain(x, y, w, h, color="#ffffff", snow=True):
    cap = f'<path d="M{x+w/2} {y-h}l{w*.14} {h*.24}-14-7-12 11-11-12z" fill="#f5f1df" opacity=".85"/>' if snow else ""
    return f'<path d="M{x} {y}l{w/2}-{h} {w/2} {h}z" fill="{color}" opacity=".22"/>' + cap


def window(x, y, w=8, h=18, color="#e8bd79"):
    return f'<path d="M{x} {y+h}v-{h-6}q0-{w/2+2} {w/2}-{w/2+2}q{w/2} 0 {w/2} {w/2+2}v{h-6}z" fill="{color}" opacity=".75"/>'


def tower(x, y, w, h, roof="#e8b070"):
    return f'<path d="M{x} {y}v-{h}h{w}v{h}z" fill="#e8deca" opacity=".9"/><path d="M{x-8} {y-h}l{w/2+8}-{w*.7} {w/2+8} {w*.7}z" fill="{roof}"/>' + window(x+w*.35, y-h*.72, w*.3, h*.23)


def arch(cx, base, w, h, color="#e6d5b9"):
    r = w / 2
    return f'<path d="M{cx-r} {base}v-{h-r}a{r} {r} 0 0 1 {w} 0v{h-r}z" fill="{color}" opacity=".85"/><path d="M{cx-r*.55} {base}v-{h-r*.55}a{r*.55} {r*.55} 0 0 1 {w*.55} 0v{h-r*.55}z" fill="#173448" opacity=".9"/>'


def comarca_scene(scene, accent, secondary):
    common = hills(275, secondary)
    if scene == "costa":
        return common + '<path d="M0 260q160-38 320 0t320 0v100H0z" fill="#1aa8b3" opacity=".38"/><path d="M0 290q150-28 300 0t340 0" fill="none" stroke="#8ae3df" stroke-width="3" opacity=".7"/><path d="M0 275q95-60 180 0t160 0 170 0 130 0" fill="none" stroke="#e7d8b7" stroke-width="6" opacity=".7"/>' + sun(520, 125, secondary) + '<path d="M100 245l28-90 30 90z" fill="#b8d0b0" opacity=".8"/><path d="M140 245l30-115 34 115z" fill="#82ad91" opacity=".9"/>'
    if scene == "vinyes":
        rows = ''.join(f'<path d="M0 {y}q160-45 320 0t320 0" fill="none" stroke="#b7d36e" stroke-width="6" opacity=".65"/>' for y in [250, 280, 310])
        return common + rows + ''.join(f'<path d="M{x} 235v65" stroke="#7f543c" stroke-width="5"/><circle cx="{x}" cy="235" r="10" fill="#c6d76a"/>' for x in [130, 250, 370, 490]) + '<path d="M430 250v-60h70v60" fill="#d6b28a" opacity=".65"/>'
    if scene == "medieval":
        return common + ''.join(house(x, 230, 55, accent) for x in [95, 180, 390, 475]) + tower(275, 290, 55, 130, secondary) + '<path d="M80 290h480v45H80z" fill="#d9c8a8" opacity=".45"/><path d="M80 290v-24h30v14h30v-14h30v24m240 0v-24h30v14h30v-14h30v24" fill="#d9c8a8" opacity=".65"/>'
    if scene == "riu" or scene == "delta":
        return common + '<path d="M180 150q70 50 25 100t40 110" fill="none" stroke="#72d5c7" stroke-width="22" opacity=".65"/><path d="M430 150q-50 50 0 100t-20 110" fill="none" stroke="#72d5c7" stroke-width="16" opacity=".5"/>' + '<path d="M110 280q100-35 180 0t180 0" fill="none" stroke="#e5cc91" stroke-width="4" opacity=".7"/>'
    if scene == "romans":
        return common + ''.join(arch(x, 285, 65, 110, "#e4c99d") for x in [165, 250, 335, 420]) + '<path d="M110 285h390v25H110z" fill="#d7b98d" opacity=".75"/>'
    if scene == "salvapagès":
        return common + '<path d="M80 270l100-80 80 70 90-130 100 120 110-65" fill="none" stroke="#c6d6c4" stroke-width="8" opacity=".8"/><path d="M105 240l45-100 35 90z" fill="#e3c27a" opacity=".85"/><path d="M420 245l50-120 44 105z" fill="#e3c27a" opacity=".7"/>'
    if scene == "volca":
        return common + '<path d="M80 285l150-145 145 145z" fill="#6fa269" opacity=".7"/><path d="M210 165l45-22 40 26-35 17z" fill="#d1ad68" opacity=".85"/><path d="M170 230q50-20 100 0" fill="none" stroke="#e4d9af" stroke-width="4" opacity=".6"/>'
    if scene == "bosc" or scene == "roveres":
        trees = ''.join(f'<path d="M{x} 280v-70" stroke="#b18a5e" stroke-width="7"/><path d="M{x-40} 220l40-85 40 85zM{x-32} 250l32-80 32 80z" fill="#6fa86a" opacity=".8"/>' for x in [140, 260, 380, 500])
        return common + trees
    if scene == "serrat":
        return mountain(80, 300, 230, 205, secondary) + mountain(280, 300, 250, 255, secondary) + mountain(450, 300, 190, 165, secondary) + common
    if scene == "ciutat":
        blocks = ''.join(f'<path d="M{x} 300v-{h}h{w}v{h}z" fill="#b4c2c9" opacity=".7"/>' for x, h, w in [(70,100,45),(130,150,55),(205,120,40),(400,165,55),(480,115,50),(550,145,50)])
        return common + blocks + tower(285, 300, 55, 175, secondary) + '<path d="M0 305h640" stroke="#e5d0a5" stroke-width="4" opacity=".6"/>'
    if scene == "oliveres" or scene == "cereals":
        marks = ''.join(f'<path d="M{x} 300v-80" stroke="#b99b5f" stroke-width="4"/><ellipse cx="{x}" cy="205" rx="28" ry="14" fill="#b7bf70" opacity=".7" transform="rotate(-25 {x} 205)"/>' for x in [140, 260, 380, 500])
        return common + marks
    if scene in {"congost", "montsec"}:
        return '<path d="M0 0h640v360H0z" fill="#142e38"/><path d="M0 0h210l70 130-60 230H0z" fill="#9b7969" opacity=".55"/><path d="M640 0H450l-60 140 70 220h180z" fill="#9b7969" opacity=".55"/><path d="M250 170q70 40 140 0" fill="none" stroke="#6ac4c0" stroke-width="12" opacity=".7"/>' + sun(320, 85, secondary)
    if scene == "estany":
        return mountain(0, 310, 280, 235, secondary) + mountain(230, 310, 300, 280, secondary) + mountain(460, 310, 230, 190, secondary) + '<ellipse cx="320" cy="275" rx="150" ry="42" fill="#58bfc1" opacity=".65"/>'
    if scene in {"pirineu", "estanys", "montseny"}:
        return mountain(0, 310, 280, 235, secondary) + mountain(230, 310, 300, 280, secondary) + mountain(460, 310, 230, 190, secondary) + '<path d="M190 290q130-45 260 0v35H190z" fill="#58bfc1" opacity=".55"/>'
    if scene in {"patum", "calcotada", "t arrega"}:
        figures = ''.join(f'<circle cx="{x}" cy="205" r="12" fill="{secondary}"/><path d="M{x} 220v55m0-35-25 25m25-25 25 25" stroke="{accent}" stroke-width="8" fill="none"/>' for x in [180, 250, 320, 390, 460])
        return common + figures + '<path d="M80 310h480" stroke="#e8c07d" stroke-width="5" opacity=".65"/>'
    if scene == "modernisme":
        return common + '<path d="M170 290V180q0-80 80-80t80 80v110" fill="#e4b18c" opacity=".75"/><path d="M190 290V180q0-60 60-60t60 60v110" fill="none" stroke="#f0d7a9" stroke-width="6"/><path d="M220 150v140m40-140v140" stroke="#f0d7a9" stroke-width="5" opacity=".7"/>' + sun(470, 130, secondary)
    if scene == "t industrial":
        return common + '<path d="M90 300V185h120v115m0-90h90v90" fill="#b9c3c1" opacity=".6"/><path d="M150 185V110h25v75m-65 30v-40h30v40" fill="#d4b28b" opacity=".8"/>' + '<path d="M360 300V160h35v140m25 0V210h35v90" fill="#d4b28b" opacity=".7"/>'
    if scene == "delta":
        return common + '<path d="M0 260q120-35 240 0t240 0 160 0v100H0z" fill="#2aa9a3" opacity=".35"/><path d="M100 285q140-28 280 0t220 0" fill="none" stroke="#e3d39c" stroke-width="4" opacity=".65"/>'
    if scene == "ermita":
        return common + tower(260, 295, 65, 120, secondary) + house(180, 245, 55, accent) + '<path d="M0 300h640" stroke="#d7c28c" stroke-width="5" opacity=".5"/>'
    if scene == "porc":
        return common + '<ellipse cx="310" cy="230" rx="105" ry="60" fill="#d99a76" opacity=".8"/><circle cx="410" cy="220" r="50" fill="#d99a76"/><circle cx="390" cy="205" r="8" fill="#25313b"/><path d="M425 200l30-30 8 45m-160 20-45-30" fill="none" stroke="#d99a76" stroke-width="18"/>'
    if scene == "estany":
        return common + '<ellipse cx="320" cy="265" rx="225" ry="75" fill="#4ab7bb" opacity=".65"/><path d="M120 265q200-40 400 0M170 285q150-28 300 0" fill="none" stroke="#d8ead4" stroke-width="5" opacity=".7"/>' + '<path d="M90 265q70-90 140 0M410 265q70-90 140 0" fill="#6e9f72" opacity=".75"/>'
    if scene == "fruita" or scene == "regadiu":
        rows = ''.join(f'<path d="M{x} 300v-75" stroke="#9c7149" stroke-width="5"/><circle cx="{x-12}" cy="210" r="16" fill="#e69b55"/><circle cx="{x+15}" cy="230" r="13" fill="#d97853"/>' for x in [170, 280, 390, 500])
        return common + rows + '<path d="M100 300q220-40 440 0" fill="none" stroke="#6ed0c3" stroke-width="8" opacity=".6"/>'
    if scene == "t arrega":
        return common + '<path d="M250 170v125m-70-80h140" stroke="#e7bc75" stroke-width="10" opacity=".8"/><circle cx="250" cy="165" r="18" fill="#e7bc75"/><path d="M160 295h300" stroke="#d7b98a" stroke-width="5"/>'
    return common + mountain(80, 300, 200, 160, secondary) + mountain(350, 300, 240, 220, secondary)


def monument_scene(scene, accent, secondary):
    common = hills(290, secondary)
    if scene == "ferreres":
        arches = ''.join(arch(x, 285, 74, 115, "#d7b88a") for x in [145, 225, 305, 385, 465, 545])
        return common + arches + '<path d="M80 170h480" stroke="#e1c99d" stroke-width="16"/><path d="M80 300h480" stroke="#e1c99d" stroke-width="12"/>'
    if scene == "tarraco":
        return common + '<ellipse cx="320" cy="235" rx="220" ry="95" fill="none" stroke="#d9b783" stroke-width="34" opacity=".8"/><ellipse cx="320" cy="235" rx="160" ry="60" fill="#163b50" stroke="#d9b783" stroke-width="10" opacity=".8"/><path d="M120 235v75m80-100v110m300-110v110m80-85v85" stroke="#d9b783" stroke-width="10" opacity=".6"/>'
    if scene == "banys":
        return common + '<path d="M110 300V180h420v120" fill="#d8c5a4" opacity=".72"/><path d="M120 185q200-95 400 0" fill="none" stroke="#e9d4ae" stroke-width="12"/>' + ''.join(f'<path d="M{x} 300v-65a28 28 0 0 1 56 0v65z" fill="#183a50" stroke="#e9d4ae" stroke-width="7"/>' for x in [145, 235, 325, 415]) + '<path d="M120 315h400" stroke="#7ad4cb" stroke-width="8" opacity=".8"/>'
    if scene == "batllo":
        return common + '<path d="M170 300V150q0-55 55-55h190q55 0 55 55v150" fill="#d9a0ad" opacity=".75"/><path d="M180 150q70-45 140 0t140 0M180 195q70-45 140 0t140 0M180 240q70-45 140 0t140 0" fill="none" stroke="#f0d7c5" stroke-width="7" opacity=".8"/>' + '<path d="M220 150v150m80-150v150m80-150v150" stroke="#f0d7c5" stroke-width="5" opacity=".6"/>'
    if scene in {"cardona", "suda", "miravet", "peralada", "santferran", "tortosa"}:
        return common + '<path d="M95 300V190h450v110" fill="#c9aa7f" opacity=".72"/><path d="M95 190v-30h35v18h35v-18h35v18h35v-18h35v18h35v-18h35v18h35v-18h35v18h35v-18h35v18h35v-18h35v18h35v-18h35v30" fill="#c9aa7f" opacity=".85"/>' + tower(190, 300, 65, 155, secondary) + tower(385, 300, 65, 135, secondary) + '<path d="M280 300v-80q0-35 35-35t35 35v80" fill="#18384a" stroke="#e2c79c" stroke-width="8"/>'
    if scene in {"girona", "seunova", "claustre", "urgell"}:
        return common + '<path d="M155 300V170h330v130" fill="#d8c8aa" opacity=".75"/><path d="M135 170l185-105 185 105z" fill="#c99d72" opacity=".85"/>' + ''.join(window(x, 215, 22, 55, secondary) for x in [195, 245, 295, 345, 395, 445]) + '<path d="M155 300h330" stroke="#e3d4b2" stroke-width="10"/>'
    if scene == "cripta":
        return common + '<path d="M140 300V195q0-110 180-110t180 110v105" fill="#c7b28d" opacity=".7"/><path d="M190 300V195q0-70 130-70t130 70v105" fill="#18384a" stroke="#e1d0ae" stroke-width="8"/>' + ''.join(f'<path d="M{x} 300v-70" stroke="#e1d0ae" stroke-width="9"/><path d="M{x-20} 230q20-25 40 0" fill="none" stroke="#e1d0ae" stroke-width="7"/>' for x in [235, 320, 405])
    if scene == "taull":
        return common + tower(250, 300, 70, 170, secondary) + ''.join(window(265 + i*12, 155 + i*32, 8, 18, secondary) for i in range(4)) + '<path d="M120 300V215h130v85" fill="#d1b38a" opacity=".7"/><path d="M120 215l65-45 65 45z" fill="#b98b66" opacity=".8"/>'
    if scene == "santpau":
        return common + ''.join(f'<path d="M{x} 300V180h85v120" fill="#d8c7aa" opacity=".7"/><path d="M{x-8} 180l50-55 50 55z" fill="#e2b47a" opacity=".8"/>' + ''.join(window(x+15+i*23, 220, 12, 30, secondary) for i in range(3)) for x in [105, 235, 365, 495])
    if scene == "paeria":
        return common + '<path d="M130 300V155h380v145" fill="#c7b18c" opacity=".75"/><path d="M115 155l205-80 205 80z" fill="#b88963" opacity=".8"/>' + ''.join(window(x, 205, 18, 42, secondary) for x in [175, 230, 285, 340, 395, 450])
    if scene == "pedrera":
        return common + '<path d="M105 300V155q0-45 45-45h340q45 0 45 45v145" fill="#d8b18a" opacity=".8"/><path d="M110 165q80-65 160 0t160 0 100 0M110 220q80-65 160 0t160 0 100 0M110 275q80-65 160 0t160 0 100 0" fill="none" stroke="#efd0a8" stroke-width="7" opacity=".85"/>' + ''.join(f'<path d="M{x} 150v150" stroke="#efd0a8" stroke-width="5" opacity=".55"/>' for x in [190, 250, 310, 370, 430])
    if scene == "montserrat":
        return mountain(0, 310, 250, 240, secondary) + mountain(220, 310, 250, 280, secondary) + mountain(430, 310, 230, 215, secondary) + '<path d="M245 300V230h150v70" fill="#d8c8a9" opacity=".8"/><path d="M235 230l85-60 85 60z" fill="#b68c65" opacity=".85"/>' + tower(300, 300, 45, 125, secondary)
    if scene in {"poblet", "santescreus"}:
        return common + '<path d="M100 300V185h440v115" fill="#d2c4a5" opacity=".72"/><path d="M100 185v-28h40v15h40v-15h40v15h40v-15h40v15h40v-15h40v15h40v-15h40v15h40v-15h40v15h40v-15h40v28" fill="#d2c4a5" opacity=".8"/>' + tower(180, 300, 60, 145, secondary) + tower(420, 300, 60, 125, secondary) + '<path d="M265 300v-75q0-35 35-35t35 35v75" fill="#18384a" stroke="#e4d3b2" stroke-width="8"/>'
    if scene == "ripoll":
        return common + '<path d="M125 300V190h390v110" fill="#cbb28e" opacity=".75"/><path d="M125 190l195-110 195 110z" fill="#b88763" opacity=".85"/><path d="M255 300v-90q0-45 65-45t65 45v90" fill="#17384a" stroke="#e7d4ae" stroke-width="12"/>' + ''.join(f'<circle cx="{250+i*22}" cy="225" r="8" fill="#e7d4ae" opacity=".8"/>' for i in range(7))
    if scene == "santcugat":
        return common + '<path d="M130 300V180h380v120" fill="#d0bf9e" opacity=".72"/><path d="M110 180l210-115 210 115z" fill="#c0956c" opacity=".85"/>' + ''.join(arch(x, 280, 58, 90, "#e6d2ad") for x in [185, 265, 345, 425]) + '<path d="M130 300h380" stroke="#e4d3b2" stroke-width="10"/>'
    if scene == "musica":
        return common + '<path d="M105 300V170h430v130" fill="#c9a77d" opacity=".75"/><path d="M105 170q215-135 430 0" fill="none" stroke="#e6bc7e" stroke-width="14"/>' + ''.join(window(x, 215, 16, 50, secondary) for x in [145, 195, 245, 295, 345, 395, 445, 495])
    if scene == "guell":
        return common + '<path d="M100 300V170q0-70 70-70h300q70 0 70 70v130" fill="#d2ae83" opacity=".7"/><path d="M145 300V180q0-45 45-45h260q45 0 45 45v120" fill="#18384a" stroke="#e4c18c" stroke-width="8"/>' + ''.join(f'<path d="M{x} 235v65" stroke="#e4c18c" stroke-width="8"/><circle cx="{x}" cy="225" r="13" fill="#e4c18c"/>' for x in [220, 280, 340, 400]) + '<path d="M85 300q235-65 470 0" fill="none" stroke="#8fd0ba" stroke-width="18" opacity=".7"/>'
    if scene == "sagrada":
        spires = ''.join(f'<path d="M{x} 300V150l{20}-{90} {20} 90v150z" fill="#d5b58b" opacity=".78"/><path d="M{x+5} 150l15-70 15 70z" fill="#e8c991" opacity=".85"/>' + ''.join(window(x+10, 185+i*37, 20, 24, secondary) for i in range(3)) for x in [170, 230, 290, 350, 410])
        return common + spires + '<path d="M130 300h380" stroke="#e1c697" stroke-width="12"/>'
    if scene == "seuvella":
        return common + '<path d="M110 300V195h420v105" fill="#c7b08b" opacity=".7"/><path d="M110 195l210-115 210 115z" fill="#b78763" opacity=".8"/>' + tower(180, 300, 65, 145, secondary) + tower(395, 300, 65, 130, secondary) + '<path d="M275 300v-80q0-35 45-35t45 35v80" fill="#17384a" stroke="#e3cfaa" stroke-width="10"/>'
    if scene == "dali":
        return common + '<path d="M145 300V170h350v130" fill="#d4c39f" opacity=".72"/><path d="M145 170l175-100 175 100z" fill="#c39368" opacity=".85"/><path d="M225 300v-85q0-35 35-35h120q35 0 35 35v85" fill="#17384a" stroke="#e6cf9f" stroke-width="8"/><path d="M210 145q35-45 70 0M320 145q35-45 70 0" fill="none" stroke="#e6cf9f" stroke-width="6"/>' + '<circle cx="320" cy="110" r="18" fill="#e6cf9f" opacity=".8"/>'
    return common


def make_svg(category, name, scene):
    config = {"comarques": ("COMARCA", "#5cd1c1"), "monuments": ("MONUMENT", "#e4b06f")}
    label, accent = config[category]
    rng = random.Random(hashlib.sha256(f'{category}:{name}:{scene}'.encode()).hexdigest())
    deep, secondary, pale = scene_palette(scene)
    circles = ''.join(f'<circle cx="{rng.randint(40,600)}" cy="{rng.randint(45,325)}" r="{rng.randint(3,14)}" fill="{secondary}" opacity="{rng.random()*.22:.2f}"/>' for _ in range(10))
    lines = ''.join(f'<path d="M{rng.randint(0,240)} {rng.randint(45,320)}h{rng.randint(100,300)}" stroke="{accent}" stroke-width="1" opacity=".16"/>' for _ in range(5))
    motif = comarca_scene(scene, accent, secondary) if category == "comarques" else monument_scene(scene, accent, secondary)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="0 0 640 360" role="img" aria-labelledby="title desc">
<title id="title">{html.escape(name)}</title><desc id="desc">Il·lustració vectorial conceptual de {html.escape(name)}, inspirada en {html.escape(scene)}.</desc>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{deep}"/><stop offset="1" stop-color="#101a27"/></linearGradient></defs>
<rect width="640" height="360" rx="24" fill="url(#bg)"/>{circles}{lines}{motif}
<path d="M0 300 640 210v150H0z" fill="{accent}" opacity=".06"/>
<text x="34" y="42" fill="{pale}" font-family="sans-serif" font-size="12" font-weight="700" letter-spacing="3">EXPLORADOR DE CATALUNYA</text>
<text x="34" y="334" fill="{pale}" font-family="sans-serif" font-size="11" letter-spacing="2">IL·LUSTRACIO CONCEPTUAL · {label}</text></svg>'''


def resolve_scene(mapping, name):
    key = slugify(name).replace("-", " ")
    if key not in mapping:
        raise ValueError(f"Escena no definida per a: {name}")
    return mapping[key]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verifica noms, escenes i fitxers sense escriure")
    parser.add_argument("--category", choices=("comarques", "monuments", "all"), default="all")
    args = parser.parse_args()
    names = collect_names()
    mapping = {"comarques": COMARCA_SCENES, "monuments": MONUMENT_SCENES}
    selected = list(mapping) if args.category == "all" else [args.category]
    total = 0
    for category in selected:
        target = OUT / category
        target.mkdir(parents=True, exist_ok=True)
        if not args.check:
            for old in target.glob("*.svg"):
                old.unlink()
        for name in names[category]:
            scene = resolve_scene(mapping[category], name)
            path = target / f"{slugify(name)}.svg"
            if args.check:
                if not path.is_file() or path.read_text(encoding="utf-8") != make_svg(category, name, scene):
                    raise SystemExit(f"Cal regenerar: {path}")
            else:
                path.write_text(make_svg(category, name, scene), encoding="utf-8")
            total += 1
        print(f"{category}: {len(names[category])} fitxes, escenes {len(set(mapping[category].values()))}")
    print(f"{'Verificades' if args.check else 'Generades'}: {total} il·lustracions")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, IndexError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
