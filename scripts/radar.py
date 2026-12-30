#!/usr/bin/env python3
"""
radar.py - Genera gráficos radar SVG estilo manga monocromático en tinta y
trama halftone. Solo usa la biblioteca estándar de Python.

Uso:
  python3 scripts/radar.py --data assets/skills.json -o assets/radar-skills --tag skills
  python3 scripts/radar.py --data assets/langmix.json -o assets/radar-langs --tag runtime --accent tone2
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

THEMES = {
    "dark": {
        "bg": "#090909",
        "panel": "#0e0e0e",
        "border": "#e8e8e8",
        "grid": "#383838",
        "spoke": "#282828",
        "label": "#f2f2f2",
        "value": "#bdbdbd",
        "title": "#ffffff",
        "subtitle": "#8c8c8c",
        "badge_bg": "#f2f2f2",
        "badge_fg": "#090909",
        "stroke": "#ffffff",
        "vertex_fill": "#090909",
        "vertex_stroke": "#ffffff",
        "tone": "#ffffff",
        "shadow": "#ffffff",
        "shadow_op": "0.14",
    },
    "light": {
        "bg": "#f4f2ec",
        "panel": "#fbfaf6",
        "border": "#121212",
        "grid": "#c6c3b8",
        "spoke": "#dad7cd",
        "label": "#111111",
        "value": "#4a4a4a",
        "title": "#000000",
        "subtitle": "#66645e",
        "badge_bg": "#121212",
        "badge_fg": "#fbfaf6",
        "stroke": "#111111",
        "vertex_fill": "#fbfaf6",
        "vertex_stroke": "#111111",
        "tone": "#111111",
        "shadow": "#000000",
        "shadow_op": "0.16",
    },
}

FONT = "ui-monospace,'JetBrains Mono','Fira Code',SFMono-Regular,Menlo,Consolas,monospace"
UA = {"User-Agent": "emanuup-radar.py"}


def esc(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def from_json(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    axes = [(a["label"], float(a["value"])) for a in data["axes"]]
    return data.get("title", "SKILL RADAR"), axes


def _api(url: str, token: str | None):
    req = urllib.request.Request(url, headers=dict(UA))
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def from_github(user: str, token: str | None, limit: int, exclude: set[str], curve: float):
    totals: dict[str, int] = {}
    page = 1
    while True:
        repos = _api(
            f"https://api.github.com/users/{user}/repos"
            f"?per_page=100&page={page}&type=owner&sort=pushed",
            token,
        )
        if not repos:
            break
        for repo in repos:
            if repo.get("fork") or repo.get("archived"):
                continue
            try:
                langs = _api(repo["languages_url"], token)
            except urllib.error.HTTPError:
                continue
            for name, count in langs.items():
                if name.lower() in exclude:
                    continue
                totals[name] = totals.get(name, 0) + count
        if len(repos) < 100:
            break
        page += 1

    if not totals:
        sys.exit(f"no language data found for '{user}'")

    top = sorted(totals.items(), key=lambda kv: -kv[1])[:limit]
    peak = top[0][1]
    axes = [(n, round(100 * (c / peak) ** curve, 1)) for n, c in top]
    return f"{user} · lang mix", axes


def ring(radius: float, n: int, start: float = -math.pi / 2):
    return [
        (
            radius * math.cos(start + i * 2 * math.pi / n),
            radius * math.sin(start + i * 2 * math.pi / n),
        )
        for i in range(n)
    ]


def render(
    title: str,
    tag: str,
    axes: list[tuple[str, float]],
    theme: str,
    accent: str,
    rings: int = 4,
    show_values: bool = True,
    animate: bool = True,
) -> str:
    c = THEMES[theme]
    n = len(axes)
    w, h = 520, 456
    cx, cy = w / 2, 232.0
    r = 104.0
    label_r = r + 24.0
    uid = f"{theme}-{accent}-{tag.lower()}"

    outer = ring(r, n)
    vals = [max(0.0, min(100.0, v)) for _, v in axes]

    # Pattern fill for the data polygon: dots (screentone) vs diagonal manga hatch
    if accent == "tone2":
        poly_pat = (
            f'<pattern id="poly-{uid}" width="7" height="7" patternUnits="userSpaceOnUse">'
            f'<path d="M-2,2 l4,-4 M0,7 l7,-7 M5,9 l4,-4" stroke="{c["tone"]}" stroke-opacity="0.34" stroke-width="1.2"/>'
            f"</pattern>"
        )
    else:
        poly_pat = (
            f'<pattern id="poly-{uid}" width="6" height="6" patternUnits="userSpaceOnUse">'
            f'<circle cx="1.6" cy="1.6" r="1.25" fill="{c["tone"]}" fill-opacity="0.34"/>'
            f'<circle cx="4.6" cy="4.6" r="1.25" fill="{c["tone"]}" fill-opacity="0.34"/>'
            f"</pattern>"
        )

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">',
        "<defs>",
        f'<filter id="rink-{uid}" x="-4%" y="-4%" width="108%" height="108%">'
        f'<feTurbulence type="fractalNoise" baseFrequency="0.036" numOctaves="2" seed="11" result="n"/>'
        f'<feDisplacementMap in="SourceGraphic" in2="n" scale="1.5" xChannelSelector="R" yChannelSelector="G"/>'
        f"</filter>",
        f'<pattern id="rtone-{uid}" width="6" height="6" patternUnits="userSpaceOnUse">'
        f'<circle cx="1.5" cy="1.5" r="0.9" fill="{c["tone"]}" fill-opacity="0.065"/>'
        f'<circle cx="4.5" cy="4.5" r="0.9" fill="{c["tone"]}" fill-opacity="0.065"/>'
        f"</pattern>",
        poly_pat,
        "</defs>",
        # Manga panel card + offset shadow
        f'<rect x="7" y="7" width="{w - 11}" height="{h - 11}" rx="5" fill="{c["shadow"]}" fill-opacity="{c["shadow_op"]}"/>',
        f'<rect x="3" y="3" width="{w - 10}" height="{h - 10}" rx="5" fill="{c["bg"]}"/>',
        f'<rect x="11" y="11" width="{w - 26}" height="{h - 26}" rx="3" fill="{c["panel"]}"/>',
        f'<rect x="11" y="11" width="{w - 26}" height="44" fill="url(#rtone-{uid})"/>',
        f'<rect x="3" y="3" width="{w - 10}" height="{h - 10}" rx="5" fill="none" stroke="{c["border"]}" stroke-width="2" filter="url(#rink-{uid})"/>',
        f'<rect x="11" y="11" width="{w - 26}" height="{h - 26}" rx="3" fill="none" stroke="{c["grid"]}" stroke-width="1"/>',
        # Header bar
        f'<text x="28" y="38" font-family="{FONT}" font-size="13.5" font-weight="800" '
        f'letter-spacing="0.6" fill="{c["title"]}">{esc(title.lower())}</text>',
        f'<rect x="{w - 106}" y="22" width="80" height="22" rx="2" fill="{c["badge_bg"]}"/>',
        f'<text x="{w - 66}" y="37" text-anchor="middle" font-family="{FONT}" font-size="10.5" '
        f'font-weight="800" letter-spacing="0.8" fill="{c["badge_fg"]}">{esc(tag.upper())}</text>',
        f'<line x1="11" y1="55" x2="{w - 15}" y2="55" stroke="{c["border"]}" stroke-width="1.4" filter="url(#rink-{uid})"/>',
        # Subtle manga corner star doodles
        f'<g stroke="{c["subtitle"]}" fill="none" stroke-linecap="round" opacity="0.55" filter="url(#rink-{uid})">'
        f'<path d="M36 74 L36 86 M30 80 L42 80" stroke-width="1.2"/>'
        f'<path d="M478 74 L480 80 L486 80 L481 84 L483 90 L478 86 L473 90 L475 84 L470 80 L476 80 Z" stroke-width="1.1"/>'
        f"</g>",
        # Chart origin group
        f'<g transform="translate({cx:.1f},{cy:.1f})">',
    ]

    for k in range(rings, 0, -1):
        rr = r * k / rings
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in ring(rr, n))
        dash = ' stroke-dasharray="3 3"' if k % 2 == 1 else ""
        parts.append(
            f'<polygon points="{pts}" fill="none" stroke="{c["grid"]}" '
            f'stroke-width="1"{dash}/>'
        )
        pct = int(round(100 * k / rings))
        parts.append(
            f'<text x="5" y="{-rr + 11:.1f}" font-family="{FONT}" font-size="8.5" '
            f'fill="{c["subtitle"]}" opacity="0.85">{pct}</text>'
        )

    for x, y in outer:
        parts.append(
            f'<line x1="0" y1="0" x2="{x:.1f}" y2="{y:.1f}" '
            f'stroke="{c["spoke"]}" stroke-width="1"/>'
        )

    shape = [(px * v / 100.0, py * v / 100.0) for (px, py), v in zip(outer, vals)]
    shape_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in shape)

    parts.append("<g>")
    if animate:
        parts.append(
            '<animateTransform attributeName="transform" type="scale" '
            'values="0.06;1" dur="1.0s" calcMode="spline" keyTimes="0;1" '
            'keySplines="0.22 1 0.36 1" fill="freeze"/>'
        )
    parts.append(
        f'<polygon points="{shape_pts}" fill="url(#poly-{uid})" '
        f'stroke="{c["stroke"]}" stroke-width="2.2" stroke-linejoin="round" filter="url(#rink-{uid})"/>'
    )
    for x, y in shape:
        parts.append(
            f'<rect x="{x - 3.2:.1f}" y="{y - 3.2:.1f}" width="6.4" height="6.4" '
            f'transform="rotate(45 {x:.1f} {y:.1f})" fill="{c["vertex_fill"]}" '
            f'stroke="{c["vertex_stroke"]}" stroke-width="1.6"/>'
        )
    parts.append("</g>")

    for (label, val), (ox_u, oy_u) in zip(axes, ring(1.0, n)):
        lx = ox_u * label_r
        ly = oy_u * label_r
        if abs(ox_u) < 0.2:
            anchor = "middle"
            ly += -6 if oy_u < 0 else 10
        elif ox_u > 0:
            anchor = "start"
            lx += 2
        else:
            anchor = "end"
            lx -= 2

        parts.append(
            f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" '
            f'font-family="{FONT}" font-size="11.5" font-weight="700" '
            f'fill="{c["label"]}">{esc(label)}</text>'
        )
        if show_values:
            parts.append(
                f'<text x="{lx:.1f}" y="{ly + 14:.1f}" text-anchor="{anchor}" '
                f'font-family="{FONT}" font-size="10" fill="{c["value"]}">[{val:g}%]</text>'
            )

    parts.append("</g>")

    # Footer
    parts.append(
        f'<line x1="11" y1="{h - 40}" x2="{w - 15}" y2="{h - 40}" stroke="{c["border"]}" stroke-width="1.3" filter="url(#rink-{uid})"/>'
        f'<rect x="11" y="{h - 39}" width="{w - 26}" height="24" fill="url(#rtone-{uid})"/>'
        f'<text x="26" y="{h - 23}" font-family="{FONT}" font-size="10.5" '
        f'fill="{c["subtitle"]}">emanuup · axes: {n} · 1-bit ink</text>'
        f'<circle cx="{w - 30}" cy="{h - 26.5}" r="3.2" fill="{c["border"]}"/>'
        f'<text x="{w - 42}" y="{h - 23}" text-anchor="end" font-family="{FONT}" font-size="10.5" '
        f'font-weight="700" fill="{c["label"]}">healthy</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    src = p.add_mutually_exclusive_group()
    src.add_argument("--data", type=Path, default=Path("assets/skills.json"))
    src.add_argument("--github", metavar="USER")
    p.add_argument("-o", "--out", type=Path, default=Path("assets/radar-skills"))
    p.add_argument("--accent", choices=("tone1", "tone2"), default="tone1")
    p.add_argument("--tag", default="skills")
    p.add_argument("--rings", type=int, default=4)
    p.add_argument("--limit", type=int, default=6)
    p.add_argument("--exclude", default="makefile,dockerfile,batchfile,powershell")
    p.add_argument("--curve", type=float, default=0.5)
    p.add_argument("--no-values", dest="show_values", action="store_false")
    p.add_argument("--no-animate", dest="animate", action="store_false")
    args = p.parse_args()

    if args.github:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        excl = {s.strip().lower() for s in args.exclude.split(",") if s.strip()}
        title, axes = from_github(args.github, token, args.limit, excl, args.curve)
    else:
        title, axes = from_json(args.data)

    if len(axes) < 3:
        sys.exit("a radar chart needs at least 3 axes")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        svg = render(
            title=title,
            tag=args.tag,
            axes=axes,
            theme=theme,
            accent=args.accent,
            rings=args.rings,
            show_values=args.show_values,
            animate=args.animate,
        )
        dest = args.out.with_name(f"{args.out.name}-{theme}.svg")
        dest.write_text(svg, encoding="utf-8")
        print(f"wrote {dest}")


if __name__ == "__main__":
    main()
