#!/usr/bin/env python3
"""SVGs do perfil do GitHub na identidade do Grupo DonatoTI: cards dos projetos e painel de estatísticas.

    python scripts/generate.py cards           # assets/projects/<slug>.svg (texto fixo; rode ao mudar um card)
    python scripts/generate.py stats <pasta>   # <pasta>/stats.svg com dados ao vivo (roda no GitHub Action)
    python scripts/generate.py selftest

Animação só em CSS (roda dentro de <img>); prefers-reduced-motion desliga tudo e deixa o quadro parado.
Só biblioteca padrão. Fontes (OFL) embutidas a partir de scripts/fonts.
"""
import base64
import json
import os
import random
import re
import sys
import urllib.request
from datetime import date
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
USER = "CadmielMatioli"
BG, PANEL, MUTED, DIM, TEXT = "#06070d", "#0c0d1a", "#a1a1b5", "#6b6b85", "#f4f4f8"
GREEN = "#22c55e"


def mix(c, d, t):
    c1 = [int(c[k:k + 2], 16) for k in (1, 3, 5)]
    c2 = [int(d[k:k + 2], 16) for k in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(c1, c2))


def pct(x):
    return f"{x * 100:.2f}%"


def font_css():
    def b64(name):
        return base64.b64encode((HERE / "fonts" / name).read_bytes()).decode()
    faces = (("SoraE", "sora.woff2"), ("InterE", "inter.woff2"), ("JBM", "jetbrains-mono.woff2"))
    return "".join(f"@font-face{{font-family:{n};font-weight:100 900;src:url(data:font/woff2;base64,{b64(f)}) format('woff2')}}"
                   for n, f in faces)


BASE_CSS = """
.t{font-family:SoraE,sans-serif}.i{font-family:InterE,sans-serif}.m{font-family:JBM,monospace}
.run{animation:run 7s linear infinite}@keyframes run{to{stroke-dashoffset:-100}}
.pulse{transform-box:fill-box;transform-origin:50% 50%;animation:pulse 1.8s ease-out infinite}
@keyframes pulse{from{transform:scale(1);opacity:.75}to{transform:scale(2.3);opacity:0}}
.drift{animation:drift 10s ease-in-out infinite alternate}@keyframes drift{to{transform:translate(80px,26px) scale(1.15)}}
.bob{animation:bob 4s ease-in-out infinite}.bob2{animation:bob 4s ease-in-out -2s infinite}
@keyframes bob{50%{transform:translateY(-5px)}}
.tw{animation:tw 3s ease-in-out infinite}@keyframes tw{50%{opacity:.2}}
.shn{animation:shn 4.5s ease-in-out infinite}@keyframes shn{0%{transform:translateX(-80px)}45%,100%{transform:translateX(220px)}}
"""
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}.rmh{display:none}}"

BRAND_DEFS = (
    '<linearGradient id="brand" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7c3aed"/>'
    '<stop offset=".5" stop-color="#db2777"/><stop offset="1" stop-color="#f97316"/></linearGradient>'
    '<linearGradient id="brandH" x1="0" x2="1"><stop offset="0" stop-color="#c4b5fd"/>'
    '<stop offset=".5" stop-color="#f9a8d4"/><stop offset="1" stop-color="#fdba74"/></linearGradient>'
    '<linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
    '<stop offset=".5" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
)


def svg(w, h, body, label, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{escape(label)}"><title>{escape(label)}</title>'
            f'<style>{font_css()}{BASE_CSS}{css}{REDUCED}</style>{body}</svg>')


def check(cx, cy, color="#fff", s=1.0):
    return (f'<path d="M{cx - 3.5 * s:.1f} {cy:.1f}l{2.5 * s:.1f} {2.5 * s:.1f} {4.5 * s:.1f}-{5 * s:.1f}" stroke="{color}" '
            f'stroke-width="{1.7 * s:.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def dots3(x, y):
    return "".join(f'<circle cx="{x + k * 10}" cy="{y}" r="3" fill="{c}"/>'
                   for k, c in enumerate(("#f87171", "#fbbf24", "#34d399")))


# ------------------------------------------------------------------ ilustrações (painel: x 14..406, y 14..210)
def art_infodados(a, la):
    o = ['<defs><linearGradient id="barg" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="{la}"/><stop offset="1" stop-color="{a}" stop-opacity=".45"/></linearGradient></defs>',
         '<g class="bob">',
         f'<rect x="88" y="64" width="236" height="132" rx="10" fill="#10122a" stroke="{a}" stroke-opacity=".65"/>',
         dots3(102, 78),
         f'<text x="134" y="81" class="m" font-size="9" fill="{DIM}">infodados · segmentação</text>']
    x = 102
    for k, t in enumerate(("CNAE 6201", "UF PR", "ATIVA")):
        w = len(t) * 5.4 + 14
        o.append(f'<g class="pill" style="animation-delay:{k * .5:.1f}s"><rect x="{x:.0f}" y="92" width="{w:.0f}" height="16" rx="8" '
                 f'fill="{a}" fill-opacity=".25" stroke="{la}" stroke-opacity=".6"/>'
                 f'<text x="{x + 7:.0f}" y="103.5" class="m" font-size="9" fill="{la}">{t}</text></g>')
        x += w + 6
    for k, h in enumerate((36, 50, 30, 58, 44, 66, 40, 54, 62)):
        o.append(f'<rect class="bar" x="{104 + k * 24}" y="{186 - h}" width="14" height="{h}" rx="3" fill="url(#barg)" '
                 f'style="animation-delay:-{k * .29:.2f}s"/>')
    o.append('</g><g class="bob2">'
             f'<rect x="290" y="58" width="100" height="46" rx="11" fill="#16183a" stroke="{la}" stroke-opacity=".75"/>'
             '<text x="340" y="82" class="t" font-size="18" font-weight="800" fill="#fff" text-anchor="middle">72 mi</text>'
             f'<text x="340" y="96" class="m" font-size="8" fill="{la}" text-anchor="middle">empresas/mês</text></g>')
    css = (".bar{transform-box:fill-box;transform-origin:50% 100%;animation:bar 2.6s ease-in-out infinite alternate}"
           "@keyframes bar{from{transform:scaleY(.35)}to{transform:scaleY(1)}}"
           ".pill{animation:pill 3s ease-in-out infinite}@keyframes pill{0%,100%{opacity:.5}30%{opacity:1}}")
    return "".join(o), css


def cyl(cx, top, rx, h, body, lid, stroke):
    ry = rx * .32
    bands = "".join(f'<path d="M{cx - rx} {top + h * k / 3:.1f}a{rx} {ry:.1f} 0 0 0 {2 * rx} 0" fill="none" '
                    f'stroke="{stroke}" stroke-opacity=".35"/>' for k in (1, 2))
    return (f'<path d="M{cx - rx} {top}v{h}a{rx} {ry:.1f} 0 0 0 {2 * rx} 0v-{h}" fill="{body}" stroke="{stroke}" stroke-opacity=".7"/>'
            f'{bands}<ellipse cx="{cx}" cy="{top}" rx="{rx}" ry="{ry:.1f}" fill="{lid}" stroke="{stroke}" stroke-opacity=".8"/>')


def art_pipeline(a, la):
    base = 172
    dbs = ((70, 30, 46, "MYSQL", "GERAÇÃO 1"), (176, 44, 74, "POSTGRESQL", "GERAÇÃO 2"), (284, 22, 28, "CLICKHOUSE", "GERAÇÃO 3"))
    o = [f'<defs><radialGradient id="chg"><stop offset="0" stop-color="{a}" stop-opacity=".55"/>'
         f'<stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient></defs>',
         f'<ellipse class="glw" cx="284" cy="158" rx="60" ry="44" fill="url(#chg)"/>']
    # fluxo entre as gerações
    for x1, x2, y in ((102, 130, 156), (222, 260, 160)):
        o.append(f'<path class="flow" d="M{x1} {y}H{x2}" stroke="{la}" stroke-width="2" stroke-dasharray="2 6" stroke-linecap="round"/>')
        for d in (0, 1):
            o.append(f'<circle class="mv" cx="{x1}" cy="{y}" r="2.6" fill="{la}" style="--d:{x2 - x1}px;animation-delay:-{d * .7:.1f}s"/>')
    for k, (cx, rx, h, name, gen) in enumerate(dbs):
        last = k == 2
        o.append(cyl(cx, base - h, rx, h, a if last else "#1b1d33", la if last else "#262947", la if last else "#8b8ba7"))
        o.append(f'<text x="{cx}" y="196" class="m" font-size="8.5" letter-spacing=".6" fill="{la if last else DIM}" '
                 f'text-anchor="middle">{name}</text>')
        o.append(f'<text x="{cx}" y="{base - h - rx * .32 - (22 if last else 8):.0f}" class="m" font-size="7.5" letter-spacing=".5" '
                 f'fill="{DIM}" text-anchor="middle">{gen}</text>')
    o.append(f'<text x="176" y="140" class="m" font-size="10" font-weight="700" fill="#fff" text-anchor="middle">100+ GB</text>')
    o.append(f'<text x="284" y="131" class="m" font-size="10" font-weight="700" fill="{la}" text-anchor="middle">5,7 GB</text>')
    o.append(f'<g class="bob2"><rect x="318" y="58" width="76" height="46" rx="11" fill="#1d1a0c" stroke="{la}" stroke-opacity=".7"/>'
             f'<text x="356" y="83" class="t" font-size="19" font-weight="800" fill="{la}" text-anchor="middle">−94%</text>'
             f'<text x="356" y="96" class="m" font-size="7.5" fill="{DIM}" text-anchor="middle">de espaço</text></g>')
    css = (".flow{animation:flow 1s linear infinite}@keyframes flow{to{stroke-dashoffset:-8}}"
           ".mv{animation:mv 1.4s linear infinite}@keyframes mv{0%{transform:translateX(0);opacity:0}"
           "20%,80%{opacity:1}100%{transform:translateX(var(--d));opacity:0}}"
           ".glw{animation:glw 2.4s ease-in-out infinite alternate}@keyframes glw{from{opacity:.35}to{opacity:1}}")
    return "".join(o), css


def art_anonimo(a, la):
    T, PAPER, y0, y1, scan_end = 7, "#e9edf5", 58, 206, .35
    o = [f'<path d="M150 66q0-8 8-8h92l20 20v120q0 8-8 8h-104q-8 0-8-8z" fill="{PAPER}"/>',
         '<path d="M250 58v12q0 8 8 8h12z" fill="#c3cad8"/>',
         '<rect x="162" y="84" width="58" height="7" rx="3.5" fill="#6b7280"/>']
    widths = (92, 70, 96, 88, 60, 94, 80, 90, 50)
    for k, w in enumerate(widths):
        o.append(f'<rect x="162" y="{100 + k * 11}" width="{w}" height="5" rx="2.5" fill="#b8c0cf"/>')
    css = []
    for n, (line, dx, w) in enumerate(((1, 30, 40), (3, 0, 46), (6, 38, 42))):
        x, y = 162 + dx, 100 + line * 11
        tp = (y - y0) / (y1 - y0) * scan_end
        o.append(f'<rect class="gn{n}" x="{x - 1}" y="{y - 3}" width="{w + 2}" height="11" fill="{PAPER}"/>'
                 f'<rect class="rmh hl{n}" x="{x - 2}" y="{y - 3}" width="{w + 4}" height="11" rx="2" fill="#facc15" fill-opacity=".6"/>'
                 f'<rect class="rmh rd{n}" x="{x - 1}" y="{y - 3}" width="{w + 2}" height="11" rx="1.5" fill="#0b0c16"/>')
        css.append(f".hl{n}{{animation:hl{n} {T}s infinite}}@keyframes hl{n}{{0%,{pct(tp)}{{opacity:0}}{pct(tp + .02)},45%{{opacity:1}}47%,100%{{opacity:0}}}}"
                   f".rd{n}{{animation:rd{n} {T}s infinite}}@keyframes rd{n}{{0%,45%{{opacity:0}}47%,62%{{opacity:1}}68%,100%{{opacity:0}}}}"
                   f".gn{n}{{animation:gn{n} {T}s infinite}}@keyframes gn{n}{{0%,62%{{opacity:0}}64%,94%{{opacity:1}}98%,100%{{opacity:0}}}}")
    o.append(f'<g class="rmh scan"><rect x="146" y="{y0}" width="128" height="2" fill="{la}"/>'
             f'<rect x="146" y="{y0 - 14}" width="128" height="14" fill="{a}" fill-opacity=".18"/></g>')
    css.append(f".scan{{animation:scan {T}s linear infinite}}@keyframes scan{{0%{{transform:translateY(0);opacity:1}}"
               f"{pct(scan_end)}{{transform:translateY({y1 - y0}px);opacity:1}}{pct(scan_end + .01)},100%{{opacity:0}}}}")
    steps = (("OCR", "acha os dados"), ("REVISÃO", "a equipe confere"), ("REMOÇÃO", "sai do arquivo"))
    windows = ((0, .40), (.40, .62), (.62, .95))
    for k, ((t, sub), (s, e)) in enumerate(zip(steps, windows)):
        y = 96 + k * 34
        o.append(f'<circle cx="44" cy="{y}" r="9" fill="#1f2133" stroke="{la}" stroke-opacity=".4"/>'
                 f'<circle class="st{k}" cx="44" cy="{y}" r="9" fill="{a}"/>'
                 f'<text x="44" y="{y + 3.5}" class="m" font-size="9" font-weight="700" fill="#fff" text-anchor="middle">{k + 1}</text>'
                 f'<text x="60" y="{y - 1}" class="m" font-size="9" font-weight="700" fill="{TEXT}">{t}</text>'
                 f'<text x="60" y="{y + 10}" class="m" font-size="7.5" fill="{DIM}">{sub}</text>')
        on = f"{pct(s)}{{opacity:1}}" if s == 0 else f"0%,{pct(s)}{{opacity:.12}}{pct(s + .03)}{{opacity:1}}"
        css.append(f".st{k}{{animation:st{k} {T}s infinite}}@keyframes st{k}{{{on}{pct(e)}{{opacity:1}}{pct(e + .03)},100%{{opacity:.12}}}}")
    for k, t in enumerate(("CPF", "NOME", "ENDEREÇO")):
        y = 100 + k * 24
        o.append(f'<g class="it{k}"><circle cx="294" cy="{y}" r="7" fill="{GREEN}"/>{check(294, y, s=.85)}'
                 f'<text x="307" y="{y + 3}" class="m" font-size="9" fill="{TEXT}">{t}</text></g>')
        css.append(f".it{k}{{animation:it{k} {T}s infinite}}@keyframes it{k}{{0%,{pct(.64 + k * .04)}{{opacity:0}}"
                   f"{pct(.66 + k * .04)},94%{{opacity:1}}98%,100%{{opacity:0}}}}")
    o.append(f'<g class="it3"><text x="287" y="186" class="m" font-size="8" fill="{la}">conferido:</text>'
             f'<text x="287" y="197" class="m" font-size="8" fill="{la}">nada sobrou</text></g>')
    css.append(f".it3{{animation:it3 {T}s infinite}}@keyframes it3{{0%,78%{{opacity:0}}80%,94%{{opacity:1}}98%,100%{{opacity:0}}}}")
    return "".join(o), "".join(css)


def iso_cube(x, y, s, top, left, right):
    h = s / 2
    return (f'<path d="M{x} {y}l{s} {h}l-{s} {h}l-{s}-{h}z" fill="{top}"/>'
            f'<path d="M{x - s} {y + h}l{s} {h}v{s}l-{s}-{h}z" fill="{left}"/>'
            f'<path d="M{x + s} {y + h}l-{s} {h}v{s}l{s}-{h}z" fill="{right}"/>')


def art_polar(a, la):
    rng = random.Random(11)
    cx, cy, r = 210, 112, 78
    o = ['<defs><linearGradient id="aur" x1="0" x2="1"><stop offset="0" stop-color="#34d399"/>'
         '<stop offset=".5" stop-color="#38bdf8"/><stop offset="1" stop-color="#a78bfa"/></linearGradient>'
         f'<radialGradient id="glass" cx=".38" cy=".32"><stop offset="0" stop-color="#e0f2fe" stop-opacity=".22"/>'
         f'<stop offset=".7" stop-color="{a}" stop-opacity=".06"/><stop offset="1" stop-color="{la}" stop-opacity=".22"/></radialGradient>'
         f'<clipPath id="globe"><circle cx="{cx}" cy="{cy}" r="{r - 2}"/></clipPath></defs>',
         '<path class="aur" d="M-10 74C70 40 150 104 230 64S360 44 430 76" stroke="url(#aur)" stroke-width="22" '
         'stroke-linecap="round" fill="none" opacity=".35"/>',
         '<path class="aur2" d="M-10 98C80 70 160 120 250 90S370 74 430 100" stroke="url(#aur)" stroke-width="10" '
         'stroke-linecap="round" fill="none" opacity=".25"/>']
    for _ in range(16):
        x, y = rng.uniform(20, 400), rng.uniform(20, 200)
        if (x - cx) ** 2 + (y - cy) ** 2 < (r + 8) ** 2:
            continue
        o.append(f'<circle class="tw" cx="{x:.0f}" cy="{y:.0f}" r="{rng.choice((.8, 1, 1.3))}" fill="#fff" '
                 f'style="animation-delay:-{rng.uniform(0, 3):.1f}s"/>')
    # ilha de blocos dentro do globo
    s = 13
    isl = []
    snow, dirt_l, dirt_r = "#eef2f7", "#8a5a3b", "#6b4329"
    stone = ("#9ca3af", "#6b7280", "#4b5563")
    y0 = 84
    def pos(i, j, k):
        return cx + (i - j) * s, y0 + (i + j) * s / 2 - k * s
    for i, j in ((1, 1), (2, 1), (1, 2), (2, 2)):
        isl.append(iso_cube(*pos(i, j, -1), s, *stone))
    for i in range(4):
        for j in range(4):
            isl.append(iso_cube(*pos(i, j, 0), s, snow, dirt_l, dirt_r))
    for i, j, k in ((0, 0, 1), (1, 0, 1), (0, 1, 1), (0, 0, 2)):
        isl.append(iso_cube(*pos(i, j, k), s, snow, "#cbd5e1", "#94a3b8"))
    tx, ty = pos(3, 1, 0)
    ty += s / 2
    isl.append(f'<rect x="{tx - 2}" y="{ty - 12}" width="4" height="12" fill="#5b3a24"/>')
    for k, (w, h) in enumerate(((14, 14), (11, 12), (8, 10))):
        yy = ty - 10 - k * 9
        isl.append(f'<path d="M{tx - w} {yy}L{tx} {yy - h}L{tx + w} {yy}z" fill="#14532d"/>'
                   f'<path d="M{tx - w * .45:.1f} {yy - h * .55:.1f}L{tx} {yy - h}L{tx + w * .45:.1f} {yy - h * .55:.1f}z" fill="{snow}"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#0b1328"/>')
    o.append(f'<g clip-path="url(#globe)"><g class="bob">{"".join(isl)}</g>')
    for _ in range(26):
        x, y = rng.uniform(cx - r, cx + r), rng.uniform(cy - r, cy - 20)
        o.append(f'<circle class="sn" cx="{x:.0f}" cy="{y:.0f}" r="{rng.choice((1, 1.3, 1.7))}" fill="#fff" '
                 f'style="--dx:{rng.uniform(-14, 14):.0f}px;animation-duration:{rng.uniform(5, 9):.1f}s;'
                 f'animation-delay:-{rng.uniform(0, 9):.1f}s"/>')
    o.append('</g>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#glass)" stroke="{la}" stroke-opacity=".55" stroke-width="1.5"/>'
             f'<path d="M{cx - 52} {cy - 40}a{r - 14} {r - 14} 0 0 1 34-26" stroke="#fff" stroke-opacity=".5" stroke-width="3" '
             'stroke-linecap="round" fill="none"/>'
             f'<path d="M{cx - 58} {cy + 66}h116l10 22h-136z" fill="#1e1b2e" stroke="url(#brand)" stroke-width="1.5"/>'
             f'<rect x="{cx - 40}" y="{cy + 75}" width="80" height="3" rx="1.5" fill="url(#brand)" opacity=".8"/>')
    css = (".sn{animation-name:sn;animation-timing-function:linear;animation-iteration-count:infinite}"
           "@keyframes sn{0%{transform:translate(0,0);opacity:0}10%{opacity:.9}85%{opacity:.9}100%{transform:translate(var(--dx),150px);opacity:0}}"
           ".aur{animation:aur 8s ease-in-out infinite alternate}@keyframes aur{to{transform:translateX(-30px);opacity:.6}}"
           ".aur2{animation:aur 11s ease-in-out -4s infinite alternate}")
    return "".join(o), css


def art_indica(a, la):
    T = 6
    o = [f'<rect x="92" y="58" width="232" height="146" rx="10" fill="#121320" stroke="{a}" stroke-opacity=".5"/>',
         f'<circle cx="108" cy="73" r="4.5" fill="none" stroke="{DIM}" stroke-width="1.5"/>'
         f'<path d="M111.5 76.5l3.5 3.5" stroke="{DIM}" stroke-width="1.5" stroke-linecap="round"/>',
         f'<text x="122" y="77" class="m" font-size="8.5" fill="{DIM}">busca: eletricista</text>']
    rows = (("1º", "ANÚNCIO", 74, 48, a), ("2º", "ANÚNCIO", 62, 56, "#a78bfa"), ("—", "CNPJ", 68, 40, "#64748b"))
    css = [f".rw{{animation:rw {T}s cubic-bezier(.2,.8,.2,1) infinite}}"
           "@keyframes rw{0%{opacity:0;transform:translateX(-14px)}12%{opacity:1;transform:none}90%{opacity:1}100%{opacity:0}}"]
    for k, (rank, tag, w1, w2, col) in enumerate(rows):
        y = 88 + k * 38
        first = k == 0
        o.append(f'<g class="rw" style="animation-delay:{k * .3:.1f}s">'
                 f'<rect x="102" y="{y}" width="212" height="32" rx="8" fill="#181a2c"'
                 f'{f" stroke={chr(34)}{la}{chr(34)} stroke-opacity={chr(34)}.55{chr(34)}" if first else ""}/>'
                 f'<text x="118" y="{y + 21}" class="t" font-size="12" font-weight="700" fill="{la if first else MUTED}" '
                 f'text-anchor="middle">{rank}</text>'
                 f'<circle cx="146" cy="{y + 16}" r="10" fill="{col}" fill-opacity=".85"/>'
                 f'<circle cx="146" cy="{y + 13}" r="3.5" fill="#fff" fill-opacity=".85"/>'
                 f'<path d="M139.5 {y + 22.5}a6.5 5 0 0 1 13 0z" fill="#fff" fill-opacity=".85"/>'
                 f'<rect x="164" y="{y + 9}" width="{w1}" height="6" rx="3" fill="#e5e7eb" fill-opacity=".85"/>'
                 f'<rect x="164" y="{y + 20}" width="{w2}" height="5" rx="2.5" fill="{DIM}"/>'
                 f'<rect x="{304 - len(tag) * 5.1 - 10:.0f}" y="{y + 9}" width="{len(tag) * 5.1 + 10:.0f}" height="14" rx="4" '
                 f'fill="{a if tag != "CNPJ" else "#334155"}" fill-opacity="{".25" if tag != "CNPJ" else ".6"}"/>'
                 f'<text x="{304 - 5}" y="{y + 19}" class="m" font-size="7.5" fill="{la if tag != "CNPJ" else MUTED}" '
                 f'text-anchor="end">{tag}</text></g>')
    o.append('<circle class="pulse" cx="118" cy="104" r="9" fill="none" stroke="' + la + '" stroke-width="1.5"/>')
    o.append(f'<g class="bob2"><rect x="292" y="56" width="96" height="28" rx="9" fill="#1f1410" stroke="{la}" stroke-opacity=".7"/>'
             f'<path d="M307 64a5 5 0 0 1 5 5c0 4-5 8-5 8s-5-4-5-8a5 5 0 0 1 5-5z" fill="{la}"/>'
             f'<circle cx="307" cy="69" r="1.8" fill="#1f1410"/>'
             f'<text x="318" y="74" class="m" font-size="9" fill="{TEXT}">Londrina</text></g>')
    return "".join(o), "".join(css)


def art_combinado(a, la):
    T = 7
    o = [f'<rect x="78" y="56" width="264" height="148" rx="10" fill="#111827" stroke="{a}" stroke-opacity=".55"/>',
         f'<text x="92" y="74" class="m" font-size="9" fill="{DIM}">ORDEM #128</text>',
         f'<g class="sa"><rect x="252" y="63" width="78" height="15" rx="7.5" fill="#f59e0b" fill-opacity=".18"/>'
         f'<text x="291" y="73.5" class="m" font-size="7.5" fill="#fbbf24" text-anchor="middle">EM ANDAMENTO</text></g>',
         f'<g class="rmh sb"><rect x="252" y="63" width="78" height="15" rx="7.5" fill="{GREEN}" fill-opacity=".2"/>'
         f'<text x="291" y="73.5" class="m" font-size="7.5" fill="#4ade80" text-anchor="middle">CONCLUÍDA</text></g>',
         '<path d="M78 84h264" stroke="#fff" stroke-opacity=".07"/>',
         '<g class="b0"><rect x="92" y="92" width="118" height="24" rx="12" fill="#1f2937"/>'
         f'<text x="104" y="108" class="i" font-size="10.5" fill="{TEXT}">Começa na segunda?</text></g>',
         f'<g class="b1"><rect x="236" y="120" width="92" height="24" rx="12" fill="{a}"/>'
         '<text x="282" y="136" class="i" font-size="10.5" font-weight="600" fill="#fff" text-anchor="middle">Combinado!</text></g>',
         '<g class="b2"><rect x="92" y="148" width="124" height="22" rx="8" fill="#0b1220" stroke="#fff" stroke-opacity=".12"/>'
         f'<path d="M104 155v7a3 3 0 0 0 6 0v-8a2 2 0 0 0-4 0v7" stroke="{la}" stroke-width="1.4" fill="none" stroke-linecap="round"/>'
         f'<text x="116" y="162.5" class="m" font-size="9" fill="{TEXT}">orcamento.pdf</text></g>']
    css = [f".sa{{animation:sa {T}s infinite}}@keyframes sa{{0%,66%{{opacity:1}}68%,100%{{opacity:0}}}}",
           f".sb{{animation:sb {T}s infinite}}@keyframes sb{{0%,66%{{opacity:0}}68%,94%{{opacity:1}}98%,100%{{opacity:0}}}}"]
    for k, start in enumerate((.04, .18, .32)):
        css.append(f".b{k}{{animation:b{k} {T}s cubic-bezier(.2,.8,.2,1) infinite}}@keyframes b{k}{{0%,{pct(start)}"
                   f"{{opacity:0;transform:translateY(8px)}}{pct(start + .05)},94%{{opacity:1;transform:none}}98%,100%{{opacity:0}}}}")
    for k, (t, x, start) in enumerate((("CLIENTE", 92, .46), ("PRESTADOR", 186, .56))):
        w = len(t) * 5.4 + 30
        o.append(f'<rect x="{x}" y="178" width="{w:.0f}" height="18" rx="9" fill="#1f2937"/>'
                 f'<g class="c{k}"><rect x="{x}" y="178" width="{w:.0f}" height="18" rx="9" fill="{GREEN}" fill-opacity=".22" '
                 f'stroke="{GREEN}" stroke-opacity=".7"/><circle cx="{x + 10}" cy="187" r="5.5" fill="{GREEN}"/>'
                 f'{check(x + 10, 187, s=.7)}</g>'
                 f'<text x="{x + 20}" y="190.5" class="m" font-size="8.5" fill="{TEXT}">{t}</text>')
        css.append(f".c{k}{{animation:c{k} {T}s infinite}}@keyframes c{k}{{0%,{pct(start)}{{opacity:0}}"
                   f"{pct(start + .03)},94%{{opacity:1}}98%,100%{{opacity:0}}}}")
    return "".join(o), "".join(css)


def art_finanly(a, la):
    T = 6
    pts = ((48, 178), (75, 170), (102, 174), (129, 152), (156, 158), (183, 140), (210, 146), (237, 124), (264, 128))
    line = "M" + " L".join(f"{x} {y}" for x, y in pts)
    o = ['<defs><linearGradient id="area" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="{a}" stop-opacity=".45"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></linearGradient></defs>',
         f'<rect x="34" y="58" width="244" height="146" rx="10" fill="#121228" stroke="{a}" stroke-opacity=".55"/>',
         f'<text x="48" y="78" class="m" font-size="8" letter-spacing=".6" fill="{DIM}">SALDO DO MÊS</text>',
         '<text x="48" y="100" class="t" font-size="18" font-weight="700" fill="#fff">R$ 4.280,00</text>',
         f'<rect x="178" y="86" width="40" height="16" rx="8" fill="{GREEN}" fill-opacity=".16"/>'
         '<text x="198" y="97.5" class="m" font-size="9" fill="#4ade80" text-anchor="middle">+12%</text>']
    o += [f'<path d="M48 {y}H264" stroke="#fff" stroke-opacity=".05"/>' for y in (130, 150, 170, 190)]
    o.append(f'<path class="ar" d="{line} L264 194 L48 194z" fill="url(#area)"/>')
    o.append(f'<path class="dr" d="{line}" pathLength="1" stroke="{la}" stroke-width="2.5" fill="none" stroke-linejoin="round" stroke-linecap="round"/>')
    o.append(f'<g class="ed"><circle cx="264" cy="128" r="4" fill="#fff" stroke="{a}" stroke-width="2"/>'
             f'<circle class="pulse" cx="264" cy="128" r="4" fill="none" stroke="{la}" stroke-width="1.5"/></g>')
    o.append(f'<rect x="290" y="58" width="102" height="146" rx="10" fill="#121228" stroke="{a}" stroke-opacity=".55"/>')
    segs = ((40, la, "mercado"), (25, "#f472b6", "casa"), (15, "#fb923c", "lazer"))
    o.append(f'<g transform="rotate(-90 341 108)"><circle cx="341" cy="108" r="26" fill="none" stroke="#2a2b45" stroke-width="10"/>')
    off = 0
    for k, (v, c, _) in enumerate(segs):
        o.append(f'<circle class="{"sg" if k == 0 else ""}" cx="341" cy="108" r="26" fill="none" stroke="{c}" stroke-width="10" '
                 f'pathLength="100" stroke-dasharray="{v - 1} {101 - v}" stroke-dashoffset="{-off}"/>')
        off += v
    o.append('</g>')
    for k, (v, c, t) in enumerate(segs):
        y = 160 + k * 14
        o.append(f'<rect x="302" y="{y - 6}" width="7" height="7" rx="2" fill="{c}"/>'
                 f'<text x="314" y="{y}" class="m" font-size="8" fill="{MUTED}">{t} {v}%</text>')
    css = (f".dr{{stroke-dasharray:1;animation:dr {T}s ease-in-out infinite}}@keyframes dr{{0%{{stroke-dashoffset:1}}55%,92%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}"
           f".ar{{animation:ar {T}s ease-in-out infinite}}@keyframes ar{{0%,20%{{opacity:0}}60%,92%{{opacity:1}}100%{{opacity:0}}}}"
           f".ed{{animation:ed {T}s infinite}}@keyframes ed{{0%,54%{{opacity:0}}57%,92%{{opacity:1}}100%{{opacity:0}}}}"
           ".sg{animation:sg 2s ease-in-out infinite alternate}@keyframes sg{to{stroke-width:13}}")
    return "".join(o), css


def art_naturalorg(a, la):
    T, rng = 6, random.Random(5)
    n, m, qx, qy = 21, 4, 48, 66
    o = [f'<rect x="{qx - 8}" y="{qy - 8}" width="{n * m + 16}" height="{n * m + 16}" rx="10" fill="#f8fafc"/>']
    finder = {(r, c) for r0, c0 in ((0, 0), (0, 14), (14, 0)) for r in range(r0, r0 + 7) for c in range(c0, c0 + 7)}
    cells = []
    for r in range(n):
        for c in range(n):
            if (r, c) in finder:
                rr, cc = r % 7 if r < 7 else r - 14, c % 7 if c < 7 else c - 14
                on = rr in (0, 6) or cc in (0, 6) or (2 <= rr <= 4 and 2 <= cc <= 4)
            elif r == 6 or c == 6:
                on = (r + c) % 2 == 0
            else:
                on = rng.random() < .48
            if on:
                cells.append(f'M{qx + c * m} {qy + r * m}h{m}v{m}h-{m}z')
    o.append(f'<path d="{"".join(cells)}" fill="#0f172a"/>')
    o.append(f'<clipPath id="qc"><rect x="{qx - 8}" y="{qy - 8}" width="{n * m + 16}" height="{n * m + 16}" rx="10"/></clipPath>'
             f'<g clip-path="url(#qc)" class="rmh"><g class="scan"><rect x="{qx - 8}" y="{qy - 6}" width="{n * m + 16}" height="2.5" fill="{a}"/>'
             f'<rect x="{qx - 8}" y="{qy - 22}" width="{n * m + 16}" height="16" fill="{a}" fill-opacity=".25"/></g></g>')
    o.append(f'<text x="{qx + n * m / 2:.0f}" y="178" class="m" font-size="9" font-weight="700" fill="{TEXT}" text-anchor="middle">NFC-e</text>'
             f'<text x="{qx + n * m / 2:.0f}" y="190" class="m" font-size="7.5" fill="{DIM}" text-anchor="middle">nota do mercado</text>')
    o.append(f'<path class="flow" d="M146 108H212" stroke="{la}" stroke-width="2" stroke-dasharray="3 6" stroke-linecap="round"/>'
             f'<path d="M210 102l7 6-7 6" stroke="{la}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(f'<rect x="228" y="58" width="164" height="146" rx="10" fill="#0f1a17" stroke="{a}" stroke-opacity=".5"/>'
             f'<text x="240" y="74" class="m" font-size="8" letter-spacing=".8" fill="{la}">DESPENSA</text>'
             '<rect x="232" y="128" width="156" height="4" rx="2" fill="#2a3a35"/><rect x="232" y="192" width="156" height="4" rx="2" fill="#2a3a35"/>')
    items = ((240, 128, "jar", 22, 30, "#f472b6"), (270, 128, "box", 26, 40, "#fb923c"), (304, 128, "bottle", 14, 44, "#60a5fa"),
             (326, 128, "jar", 22, 26, "#facc15"), (356, 128, "box", 22, 32, la),
             (240, 192, "box", 30, 34, "#a78bfa"), (278, 192, "jar", 22, 28, la), (308, 192, "bottle", 14, 40, "#f87171"),
             (330, 192, "box", 22, 30, "#38bdf8"), (360, 192, "jar", 20, 24, "#fb923c"))
    css = [f".scan{{animation:scan {T}s ease-in-out infinite}}@keyframes scan{{0%{{transform:translateY(0)}}"
           f"15%{{transform:translateY({n * m + 4}px)}}30%{{transform:translateY(0)}}31%,100%{{opacity:0}}}}",
           ".flow{animation:flow 1s linear infinite}@keyframes flow{to{stroke-dashoffset:-9}}"]
    for k, (x, base, kind, w, h, c) in enumerate(items):
        y = base - h
        if kind == "jar":
            shape = (f'<rect x="{x}" y="{y + 5}" width="{w}" height="{h - 5}" rx="5" fill="{c}" fill-opacity=".85"/>'
                     f'<rect x="{x + 2}" y="{y}" width="{w - 4}" height="6" rx="2" fill="#fbbf24"/>'
                     f'<rect x="{x + 4}" y="{y + 12}" width="{w - 8}" height="7" rx="2" fill="#fff" fill-opacity=".7"/>')
        elif kind == "bottle":
            shape = (f'<rect x="{x + w / 2 - 3:.0f}" y="{y}" width="6" height="10" rx="2" fill="{c}"/>'
                     f'<rect x="{x}" y="{y + 9}" width="{w}" height="{h - 9}" rx="5" fill="{c}" fill-opacity=".85"/>')
        else:
            shape = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{c}" fill-opacity=".85"/>'
                     f'<rect x="{x + 4}" y="{y + 8}" width="{w - 8}" height="6" rx="2" fill="#fff" fill-opacity=".6"/>')
        o.append(f'<g class="p{k}">{shape}</g>')
        s = .32 + k * .04
        css.append(f".p{k}{{transform-box:fill-box;transform-origin:50% 100%;animation:p{k} {T}s cubic-bezier(.3,1.5,.5,1) infinite}}"
                   f"@keyframes p{k}{{0%,{pct(s)}{{transform:scale(0)}}{pct(s + .06)},92%{{transform:scale(1);opacity:1}}100%{{transform:scale(1);opacity:0}}}}")
    return "".join(o), "".join(css)


PROJECTS = [
    dict(slug="infodados", label="PRODUTO / 01", status="NO AR", title="InfoDados", kind="LARAVEL · CLICKHOUSE · PYSPARK",
         desc=("Segmentação e prospecção B2B sobre", "72 milhões de empresas da Receita."),
         tags=("LARAVEL", "LIVEWIRE", "CLICKHOUSE", "PYSPARK"), url="https://infodados.donatoti.com.br",
         accent="#4f46e5", art=art_infodados),
    dict(slug="pipeline-receita", label="ENGENHARIA / 02", status="TODO MÊS", title="Pipeline da Receita",
         kind="PYSPARK · PREFECT · CLICKHOUSE", desc=("Três gerações de arquitetura até 5,7 GB:", "cerca de 94% menos armazenamento."),
         tags=("PYSPARK", "PREFECT", "MINIO", "JENKINS"), url="https://cadmiel.donatoti.com.br",
         accent="#eab308", art=art_pipeline),
    dict(slug="anonimo", label="PRODUTO / 03", status="NO AR", title="Anônimo", kind="LARAVEL · PYTHON · OCR",
         desc=("Acha dados pessoais no PDF, até escaneado,", "e tira o dado de dentro do arquivo."),
         tags=("LARAVEL", "FASTAPI", "OCR", "POSTGRESQL"), url="https://anonimo.donatoti.com.br",
         accent="#2563eb", art=art_anonimo),
    dict(slug="polar-craft", label="PROJETO / 04", status="ONLINE", title="Polar Craft", kind="MINECRAFT · JAVA + BEDROCK",
         desc=("Rede de Minecraft que construo e opero:", "plugins próprios, eventos e loja."),
         tags=("VELOCITY", "PAPER", "JAVA", "LARAVEL"), url="https://polarcraft.donatoti.com.br",
         accent="#0ea5e9", art=art_polar),
    dict(slug="indica", label="PRODUTO / 05", status="NO AR", title="Indica", kind="LARAVEL · POSTGRESQL",
         desc=("Prestadores de serviço por categoria e", "cidade, com ranking pago e declarado."),
         tags=("LARAVEL", "LIVEWIRE", "POSTGRESQL", "DOCKER"), url="https://indica.donatoti.com.br",
         accent="#ea580c", art=art_indica),
    dict(slug="combinado", label="PRODUTO / 06", status="NO AR", title="Combinado", kind="LARAVEL · POSTGRESQL",
         desc=("Ordens de serviço do pedido à entrega,", "fechadas só quando os dois confirmam."),
         tags=("LARAVEL", "LIVEWIRE", "POSTGRESQL", "TAILWIND"), url="https://combinado.donatoti.com.br",
         accent="#0284c7", art=art_combinado),
    dict(slug="finanly", label="PRODUTO / 07", status="NO AR", title="Finanly", kind="NESTJS · REACT · POSTGRESQL",
         desc=("Controle financeiro com importação de", "extrato e categorias que aprendem."),
         tags=("NESTJS", "REACT", "POSTGRESQL", "ASAAS"), url="https://finanly.donatoti.com.br",
         accent="#4f39f6", art=art_finanly),
    dict(slug="naturalorg", label="PRODUTO / 08", status="NO AR", title="NaturalOrg", kind="LARAVEL · REACT · PWA",
         desc=("Do cardápio à despensa: a nota do", "mercado entra pelo QR Code."),
         tags=("LARAVEL", "REACT", "TYPESCRIPT", "PWA"), url="https://naturalorg.donatoti.com.br",
         accent="#10b981", art=art_naturalorg),
]


def card(n, p):
    W, H, a = 420, 440, p["accent"]
    la = mix(a, "#ffffff", .45)
    art, css = p["art"](a, la)
    lw = len(p["label"]) * 6.7 + 19
    sw = len(p["status"]) * 6.7 + 33
    o = [f'<defs>{BRAND_DEFS}<radialGradient id="acc"><stop offset="0" stop-color="{a}" stop-opacity=".55"/>'
         f'<stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>'
         '<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".9" fill="#fff" fill-opacity=".07"/></pattern>'
         '<clipPath id="pc"><rect x="14" y="14" width="392" height="196" rx="12"/></clipPath>'
         '<clipPath id="bc"><rect x="28" y="378" width="128" height="36" rx="10"/></clipPath></defs>',
         f'<rect width="{W}" height="{H}" rx="20" fill="{BG}"/>',
         f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="19.25" fill="none" stroke="#fff" stroke-opacity=".09" stroke-width="1.5"/>',
         f'<rect class="run" x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="19.25" fill="none" stroke="url(#brand)" '
         f'stroke-width="2" pathLength="100" stroke-dasharray="16 84" style="animation-delay:-{n * .9:.1f}s"/>',
         f'<g clip-path="url(#pc)"><rect x="14" y="14" width="392" height="196" fill="{PANEL}"/>'
         '<g class="drift"><ellipse cx="110" cy="40" rx="230" ry="150" fill="url(#acc)"/></g>'
         '<rect x="14" y="14" width="392" height="196" fill="url(#dots)"/>', art, '</g>',
         '<rect x="14.5" y="14.5" width="391" height="195" rx="11.5" fill="none" stroke="#fff" stroke-opacity=".08"/>',
         f'<rect x="28" y="28" width="{lw:.0f}" height="22" rx="7" fill="{BG}" fill-opacity=".78" stroke="#fff" stroke-opacity=".14"/>'
         f'<text x="38" y="43" class="m" font-size="9.5" letter-spacing="1" fill="{MUTED}">{p["label"]}</text>',
         f'<rect x="{392 - sw:.0f}" y="28" width="{sw:.0f}" height="22" rx="7" fill="{BG}" fill-opacity=".78" stroke="#fff" stroke-opacity=".14"/>'
         f'<circle cx="{392 - sw + 13:.0f}" cy="39" r="3.5" fill="{GREEN}"/>'
         f'<circle class="pulse" cx="{392 - sw + 13:.0f}" cy="39" r="3.5" fill="none" stroke="{GREEN}"/>'
         f'<text x="{392 - sw + 23:.0f}" y="43" class="m" font-size="9.5" letter-spacing="1" fill="{TEXT}">{p["status"]}</text>',
         f'<text x="28" y="250" class="t" font-size="24" font-weight="800" letter-spacing="-.5" fill="{TEXT}">{escape(p["title"])}</text>',
         f'<text x="28" y="272" class="m" font-size="10" font-weight="600" letter-spacing="1.2" fill="{la}">{p["kind"]}</text>']
    for k, line in enumerate(p["desc"]):
        o.append(f'<text x="28" y="{300 + k * 20}" class="i" font-size="13.5" fill="{MUTED}">{escape(line)}</text>')
    x = 28
    for t in p["tags"]:
        w = len(t) * 6.5 + 18
        o.append(f'<rect x="{x:.0f}" y="338" width="{w:.0f}" height="22" rx="6" fill="{a}" fill-opacity=".14" stroke="{la}" stroke-opacity=".45"/>'
                 f'<text x="{x + 9:.0f}" y="353" class="m" font-size="9.5" letter-spacing=".8" fill="#e5e7eb">{t}</text>')
        x += w + 8
    assert x - 8 <= 392, f"tags de {p['slug']} passam da borda"
    o.append('<rect x="28" y="378" width="128" height="36" rx="10" fill="url(#brand)"/>'
             '<g clip-path="url(#bc)"><rect class="shn" x="28" y="378" width="60" height="36" fill="url(#shine)"/></g>'
             '<text x="84" y="400.5" class="i" font-size="12" font-weight="700" letter-spacing="1.2" fill="#fff" text-anchor="middle">ACESSAR</text>'
             '<path d="M126 404l8-8m-6 0h6v6" stroke="#fff" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<text x="392" y="400" class="m" font-size="10" fill="{DIM}" text-anchor="end">{p["url"].split("//")[1]}</text>')
    return svg(W, H, "".join(o), f'{p["title"]}: {" ".join(p["desc"])}', css)


# ------------------------------------------------------------------ estatísticas (dados públicos do GitHub)
LANG_COLORS = {"PHP": "#8b5cf6", "JavaScript": "#facc15", "HTML": "#f97316", "Python": "#38bdf8", "TypeScript": "#60a5fa",
               "Java": "#fb7185", "C#": "#a3e635", "CSS": "#f472b6", "Elixir": "#c084fc", "Shell": "#4ade80"}
LANG_ALIAS = {"Blade": "PHP", "Hack": "PHP", "Jupyter Notebook": "Python", "SCSS": "CSS", "Less": "CSS"}
LANG_IGNORE = {"Objective-C", "Ruby", "Starlark", "Makefile", "Batchfile", "Dockerfile", "Procfile", "Kotlin", "Swift"}
MONTHS = ("JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ")


def get(url, raw=False):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-card-generator"})
    token = os.environ.get("GITHUB_TOKEN")
    if token and "api.github.com" in url:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read().decode("utf-8")
    return data if raw else json.loads(data)


def parse_calendar(html):
    days = {}
    for m in re.finditer(r'<td[^>]*data-date="([\d-]+)"[^>]*id="([^"]+)"[^>]*data-level="(\d)"', html):
        days[m.group(2)] = [m.group(1), int(m.group(3)), 0]
    for m in re.finditer(r'for="([^"]+)"[^>]*>(\d+) contributions? on', html):
        if m.group(1) in days:
            days[m.group(1)][2] = int(m.group(2))
    return sorted(days.values())


def longest_streak(counts):
    best = cur = 0
    for c in counts:
        cur = cur + 1 if c else 0
        best = max(best, cur)
    return best


def fetch():
    repos = [r for r in get(f"https://api.github.com/users/{USER}/repos?per_page=100")
             if not r["fork"] and r["name"] != USER]
    weights = {}
    for r in repos:
        langs = get(r["languages_url"])
        total = sum(b for l, b in langs.items() if l not in LANG_IGNORE) or 1
        for lang, b in langs.items():  # cada repositório pesa igual
            if lang not in LANG_IGNORE:
                lang = LANG_ALIAS.get(lang, lang)
                weights[lang] = weights.get(lang, 0) + b / total
    wsum = sum(weights.values()) or 1
    cal = parse_calendar(get(f"https://github.com/users/{USER}/contributions", raw=True))
    if len(cal) < 300:  # o GitHub mudou o HTML: falha alta e o card antigo continua no ar
        raise SystemExit(f"calendário de contribuições não lido ({len(cal)} dias)")
    months = {}
    for ds, _, c in cal:
        months[ds[:7]] = months.get(ds[:7], 0) + c
    best = max(months, key=months.get)
    return dict(langs=sorted(((l, w / wsum) for l, w in weights.items()), key=lambda x: -x[1]), cal=cal,
                total=sum(c for _, _, c in cal), active=sum(1 for *_, c in cal if c),
                streak=longest_streak([c for *_, c in cal]), best=(best, months[best]))


def num(n):
    return f"{n:,}".replace(",", ".")


def stats(d):
    W, H = 900, 440
    o = [f'<defs>{BRAND_DEFS}'
         '<radialGradient id="gv"><stop offset="0" stop-color="#7c3aed" stop-opacity=".45"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="go"><stop offset="0" stop-color="#f97316" stop-opacity=".28"/><stop offset="1" stop-color="#f97316" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="sw"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
         '<mask id="hm"><ellipse class="hsw" cx="0" cy="344" rx="80" ry="110" fill="url(#sw)"/></mask>'
         f'<clipPath id="lb"><rect x="40" y="194" width="{W - 80}" height="10" rx="5"/></clipPath></defs>',
         f'<rect width="{W}" height="{H}" rx="20" fill="{BG}"/>',
         '<g class="drift"><ellipse cx="120" cy="20" rx="380" ry="200" fill="url(#gv)"/></g>',
         '<g class="drift" style="animation-delay:-5s"><ellipse cx="820" cy="420" rx="360" ry="200" fill="url(#go)"/></g>',
         f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="19.25" fill="none" stroke="#fff" stroke-opacity=".09" stroke-width="1.5"/>',
         f'<rect class="run" x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="19.25" fill="none" stroke="url(#brand)" '
         'stroke-width="2" pathLength="100" stroke-dasharray="12 88"/>',
         f'<text x="40" y="50" class="m" font-size="15" font-weight="700" fill="{TEXT}"><tspan fill="#f9a8d4">&gt;</tspan> github'
         '<tspan fill="#fb923c">.stats</tspan>()<tspan class="blink" fill="#f9a8d4">_</tspan></text>',
         f'<text x="{W - 40}" y="50" class="m" font-size="10" fill="{DIM}" text-anchor="end">@{USER} · atualizado em {date.today():%d/%m/%Y}</text>']
    bm, bv = d["best"]
    kpis = ((num(d["total"]), "CONTRIBUIÇÕES · 12 MESES"), (num(d["active"]), "DIAS COM CONTRIBUIÇÃO"),
            (f'{d["streak"]} dias', "MAIOR SEQUÊNCIA"), (num(bv), f"MELHOR MÊS · {MONTHS[int(bm[5:]) - 1]}/{bm[2:4]}"))
    bw = (W - 80 - 3 * 14) / 4
    for k, (v, label) in enumerate(kpis):
        x = 40 + k * (bw + 14)
        o.append(f'<rect x="{x:.1f}" y="70" width="{bw:.1f}" height="80" rx="12" fill="#0e0f1d" stroke="#fff" stroke-opacity=".08"/>'
                 f'<rect x="{x + 16:.1f}" y="84" width="22" height="3" rx="1.5" fill="url(#brand)"/>'
                 f'<text x="{x + 16:.1f}" y="120" class="t" font-size="28" font-weight="800" fill="url(#brandH)">{v}</text>'
                 f'<text x="{x + 16:.1f}" y="139" class="m" font-size="8.5" letter-spacing=".8" fill="{MUTED}">{label}</text>')
    # linguagens
    o.append(f'<text x="40" y="182" class="m" font-size="9.5" letter-spacing="1" fill="#c4b5fd">LINGUAGENS · REPOSITÓRIOS PÚBLICOS</text>')
    shown = [lp for lp in d["langs"] if lp[1] >= .02][:6]
    rest = 1 - sum(p for _, p in shown)
    parts = shown + ([("Outras", rest)] if rest > .005 else [])
    x, segs = 40.0, []
    for lang, p in parts:
        w = p * (W - 80)
        segs.append(f'<rect x="{x:.1f}" y="194" width="{max(w - 2, 1):.1f}" height="10" fill="{LANG_COLORS.get(lang, "#4b5563")}"/>')
        x += w
    o.append(f'<g clip-path="url(#lb)">{"".join(segs)}</g>')
    x = 40
    for lang, p in parts:
        t = f"{lang} {p * 100:.0f}%"
        o.append(f'<rect x="{x}" y="219" width="8" height="8" rx="2" fill="{LANG_COLORS.get(lang, "#4b5563")}"/>'
                 f'<text x="{x + 14}" y="227" class="m" font-size="9.5" fill="{TEXT}">{escape(lang)} <tspan fill="{DIM}">{p * 100:.0f}%</tspan></text>')
        x += len(t) * 5.7 + 32
    # atividade
    o.append(f'<text x="40" y="262" class="m" font-size="9.5" letter-spacing="1" fill="#c4b5fd">ATIVIDADE · ÚLTIMOS 12 MESES</text>')
    levels = ("#15162a", "#4c1d95", "#7c3aed", "#db2777", "#f97316")
    cal, cs, gap = d["cal"], 12, 3.5
    off = (date.fromisoformat(cal[0][0]).weekday() + 1) % 7
    gx, gy = 40, 290
    cells, lit, last_label = [], [], -9
    for k, (ds, lvl, cnt) in enumerate(cal):
        col, row = (k + off) // 7, (k + off) % 7
        x, y = gx + col * (cs + gap), gy + row * (cs + gap)
        day = date.fromisoformat(ds)
        if day.day == 1 and col - last_label >= 3:
            o.append(f'<text x="{x}" y="{gy - 8}" class="m" font-size="8" fill="{DIM}">{MONTHS[day.month - 1]}</text>')
            last_label = col
        tw = f' class="tw" style="animation-delay:-{(k * 7) % 30 / 10:.1f}s"' if lvl >= 3 else ""
        cells.append(f'<rect x="{x}" y="{y}" width="{cs}" height="{cs}" rx="2.5" fill="{levels[lvl]}"{tw}><title>{ds}: {cnt}</title></rect>')
        lit.append(f'<rect x="{x}" y="{y}" width="{cs}" height="{cs}" rx="2.5"/>')
    o.append("".join(cells))
    o.append(f'<g class="rmh" mask="url(#hm)" fill="#fff" fill-opacity=".35">{"".join(lit)}</g>')
    lx = W - 40 - 5 * (cs + 3) - 34
    o.append(f'<text x="{lx - 6}" y="{gy + 7 * (cs + gap) + 14}" class="m" font-size="8" fill="{DIM}" text-anchor="end">menos</text>')
    for k, c in enumerate(levels):
        o.append(f'<rect x="{lx + k * (cs + 3)}" y="{gy + 7 * (cs + gap) + 5}" width="{cs}" height="{cs}" rx="2.5" fill="{c}"/>')
    o.append(f'<text x="{lx + 5 * (cs + 3) + 4}" y="{gy + 7 * (cs + gap) + 14}" class="m" font-size="8" fill="{DIM}">mais</text>')
    css = (".blink{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
           ".hsw{animation:hsw 6s ease-in-out infinite}@keyframes hsw{from{transform:translateX(-100px)}to{transform:translateX(1000px)}}")
    return svg(W, H, "".join(o), "Estatísticas do GitHub", css)


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"{path} ({len(content.encode()) // 1024} KB)")


def selftest():
    assert longest_streak([0, 1, 1, 0, 1, 1, 1, 0]) == 3
    assert longest_streak([0, 0]) == 0
    html = ('<td data-date="2026-01-01" id="d1" data-level="2"></td><td data-date="2026-01-02" id="d2" data-level="0"></td>'
            '<tool-tip for="d1" class="x">5 contributions on January 1st.</tool-tip><tool-tip for="d2">No contributions on</tool-tip>')
    assert parse_calendar(html) == [["2026-01-01", 2, 5], ["2026-01-02", 0, 0]]
    assert num(1129) == "1.129" and mix("#000000", "#ffffff", .5) == "#808080"
    print("ok")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "cards":
        for n, p in enumerate(PROJECTS):
            write(ROOT / "assets" / "projects" / f'{p["slug"]}.svg', card(n, p))
    elif cmd == "stats":
        write(Path(sys.argv[2]) / "stats.svg", stats(fetch()))
    elif cmd == "selftest":
        selftest()
    else:
        sys.exit(__doc__)
