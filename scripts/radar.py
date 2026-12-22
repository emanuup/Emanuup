#!/usr/bin/env python3
"""
radar.py - Genera gráficos radar SVG estilo Cyberpunk: Edgerunners / Terminal.
Solo usa la biblioteca estándar de Python.

Uso:
  python3 scripts/radar.py --data assets/skills.json -o assets/radar-skills
  python3 scripts/radar.py --data assets/langmix.json -o assets/radar-langs --accent cyan

También soporta estadísticas reales desde la API de GitHub:
  python3 scripts/radar.py --github emanuup -o assets/radar-langs --accent cyan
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
        "bg": "#0b0b12",
        "panel": "#10101b",
        "border": "#26263d",
        "grid": "#242842",
        "spoke": "#1c2036",
        "label": "#e6e8f2",
        "value": "#fcee0a",
        "title": "#fcee0a",
        "subtitle": "#7c84a3",
        "scanline": "#ffffff",
        "scan_op": "0.025",
        "accents": {
            "yellow": {
                "fill": "#fcee0a",
                "stroke": "#fcee0a",
                "vertex": "#00f0ff",
                "corner": "#00f0ff",
                "glow": "#fcee0a",
                "badge_bg": "#fcee0a",
                "badge_fg": "#09090f",
            },
            "cyan": {
                "fill": "#00f0ff",
                "stroke": "#00f0ff",
                "vertex": "#ff0055",
                "corner": "#fcee0a",
                "glow": "#00f0ff",
                "badge_bg": "#00f0ff",
                "badge_fg": "#09090f",
            },
        },
    },
    "light": {
        "bg": "#f5f3e6",
        "panel": "#fffef7",
        "border": "#1b1b29",
        "grid": "#c9c6b4",
        "spoke": "#dad7c5",
        "label": "#11111c",
        "value": "#b8003c",
        "title": "#11111c",
        "subtitle": "#4e536b",
        "scanline": "#000000",
        "scan_op": "0.022",
        "accents": {
            "yellow": {
                "fill": "#e5c800",
                "stroke": "#9c7e00",
                "vertex": "#d60049",
                "corner": "#007c91",
                "glow": "#e5c800",
                "badge_bg": "#fcee0a",
                "badge_fg": "#0b0b12",
            },
            "cyan": {
                "fill": "#008da3",
                "stroke": "#00697a",
                "vertex": "#d60049",
                "corner": "#b89600",
                "glow": "#008da3",
                "badge_bg": "#00f0ff",
                "badge_fg": "#0b0b12",
            },
        },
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
    return f"{user.upper()} // LANG MIX", axes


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
    a = c["accents"][accent]
    n = len(axes)

    w, h = 520, 460
    cx, cy = w / 2, 232.0
    r = 104.0
    label_r = r + 24.0
    cut = 22

    outer = ring(r, n)
    vals = [max(0.0, min(100.0, v)) for _, v in axes]

    uid = f"{theme}-{accent}-{tag.lower()}"
    frame_pts = f"{cut},2 {w-2},2 {w-2},{h-cut} {w-cut},{h-2} 2,{h-2} 2,{cut}"
    inner_pts = f"{cut+2},10 {w-10},10 {w-10},{h-cut-2} {w-cut-2},{h-10} 10,{h-10} 10,{cut+2}"

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">',
        "<defs>",
        f'<filter id="glow-{uid}" x="-30%" y="-30%" width="160%" height="160%">'
        f'<feGaussianBlur stdDeviation="3.2" result="blur"/>'
        f'<feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>'
        f"</filter>",
        f'<pattern id="scan-{uid}" width="4" height="4" patternUnits="userSpaceOnUse">'
        f'<rect width="4" height="1" fill="{c["scanline"]}" fill-opacity="{c["scan_op"]}"/>'
        f"</pattern>",
        f'<linearGradient id="fill-{uid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{a["fill"]}" stop-opacity="0.34"/>'
        f'<stop offset="100%" stop-color="{a["corner"]}" stop-opacity="0.14"/>'
        f"</linearGradient>",
        "</defs>",
        # Chamfered outer container
        f'<polygon points="{frame_pts}" fill="{c["bg"]}" stroke="{c["border"]}" stroke-width="2"/>',
        f'<polygon points="{inner_pts}" fill="{c["panel"]}" stroke="{a["corner"]}" stroke-width="1" stroke-opacity="0.35"/>',
        # Corner HUD accents (Edgerunners brackets)
        f'<polyline points="2,{cut+14} 2,{cut} {cut},2 {cut+28},2" fill="none" stroke="{a["stroke"]}" stroke-width="2.5"/>',
        f'<polyline points="{w-cut-28},{h-2} {w-cut},{h-2} {w-2},{h-cut} {w-2},{h-cut-14}" fill="none" stroke="{a["corner"]}" stroke-width="2.5"/>',
        # Header bar
        f'<rect x="24" y="20" width="6" height="22" fill="{a["stroke"]}"/>',
        f'<text x="38" y="36" font-family="{FONT}" font-size="14" font-weight="700" '
        f'letter-spacing="1.4" fill="{c["title"]}">{esc(title)}</text>',
        # HUD tag pill
        f'<polygon points="{w-96},20 {w-22},20 {w-22},36 {w-28},42 {w-96},42" fill="{a["badge_bg"]}"/>',
        f'<text x="{w-59}" y="35" text-anchor="middle" font-family="{FONT}" font-size="10.5" '
        f'font-weight="800" letter-spacing="1" fill="{a["badge_fg"]}">{esc(tag)}</text>',
        f'<line x1="22" y1="54" x2="{w-22}" y2="54" stroke="{c["border"]}" stroke-width="1"/>',
        f'<line x1="22" y1="54" x2="118" y2="54" stroke="{a["corner"]}" stroke-width="2"/>',
        # Subtle scanline overlay
        f'<polygon points="{inner_pts}" fill="url(#scan-{uid})" pointer-events="none"/>',
        # Chart origin group
        f'<g transform="translate({cx:.1f},{cy:.1f})">',
    ]

    # Concentric grid polygons
    for k in range(rings, 0, -1):
        rr = r * k / rings
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in ring(rr, n))
        dash = ' stroke-dasharray="4 3"' if k % 2 == 1 else ""
        parts.append(
            f'<polygon points="{pts}" fill="none" stroke="{c["grid"]}" '
            f'stroke-width="{1.2 if k == rings else 0.9}"{dash}/>'
        )
        # Numeric ring tick on top spoke
        pct = int(round(100 * k / rings))
        parts.append(
            f'<text x="5" y="{-rr + 11:.1f}" font-family="{FONT}" font-size="8.5" '
            f'fill="{c["subtitle"]}" opacity="0.8">{pct}</text>'
        )

    # Spokes
    for x, y in outer:
        parts.append(
            f'<line x1="0" y1="0" x2="{x:.1f}" y2="{y:.1f}" '
            f'stroke="{c["spoke"]}" stroke-width="1"/>'
        )

    # Center crosshair
    parts.append(
        f'<circle cx="0" cy="0" r="3" fill="none" stroke="{a["corner"]}" stroke-width="1.2"/>'
        f'<line x1="-8" y1="0" x2="8" y2="0" stroke="{a["corner"]}" stroke-width="0.9" opacity="0.6"/>'
        f'<line x1="0" y1="-8" x2="0" y2="8" stroke="{a["corner"]}" stroke-width="0.9" opacity="0.6"/>'
    )

    # Data polygon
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
        f'<polygon points="{shape_pts}" fill="url(#fill-{uid})" '
        f'stroke="{a["stroke"]}" stroke-width="2.4" stroke-linejoin="miter" '
        f'filter="url(#glow-{uid})"/>'
    )
    for x, y in shape:
        parts.append(
            f'<rect x="{x-3.3:.1f}" y="{y-3.3:.1f}" width="6.6" height="6.6" '
            f'transform="rotate(45 {x:.1f} {y:.1f})" fill="{a["vertex"]}" '
            f'stroke="{c["bg"]}" stroke-width="1.2"/>'
        )
    parts.append("</g>")

    # Axis labels
    for i, ((label, val), (ox_u, oy_u)) in enumerate(zip(axes, ring(1.0, n))):
        lx = ox_u * label_r
        ly = oy_u * label_r
        if abs(ox_u) < 0.2:
            anchor = "middle"
            if oy_u < 0:
                ly -= 6
            else:
                ly += 10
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
                f'<text x="{lx:.1f}" y="{ly + 13.5:.1f}" text-anchor="{anchor}" '
                f'font-family="{FONT}" font-size="10" font-weight="700" '
                f'fill="{c["value"]}">[{val:g}%]</text>'
            )

    parts.append("</g>")

    # Footer telemetry line
    parts.append(
        f'<line x1="22" y1="{h-36}" x2="{w-22}" y2="{h-36}" stroke="{c["border"]}" stroke-width="1"/>'
        f'<text x="24" y="{h-19}" font-family="{FONT}" font-size="10" '
        f'fill="{c["subtitle"]}">SYS://EMANUUP · AXES:{n} · MODE:{theme.upper()}</text>'
        f'<circle cx="{w-30}" cy="{h-22}" r="3.5" fill="#00ff9c">'
        f'<animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<text x="{w-42}" y="{h-19}" text-anchor="end" font-family="{FONT}" font-size="10" '
        f'font-weight="700" fill="#00c77b">LIVE</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    src = p.add_mutually_exclusive_group()
    src.add_argument("--data", type=Path, default=Path("assets/skills.json"))
    src.add_argument("--github", metavar="USER")
    p.add_argument("-o", "--out", type=Path, default=Path("assets/radar-skills"))
    p.add_argument("--accent", choices=("yellow", "cyan"), default="yellow")
    p.add_argument("--tag", default="SYS_01")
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
