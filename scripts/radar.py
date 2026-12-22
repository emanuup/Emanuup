#!/usr/bin/env python3
"""
radar.py - Genera gráficos radar SVG estilo terminal Linux limpia.
Solo usa la biblioteca estándar de Python.

Uso:
  python3 scripts/radar.py --data assets/skills.json -o assets/radar-skills
  python3 scripts/radar.py --data assets/langmix.json -o assets/radar-langs --accent green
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
        "bg": "#0f141e",
        "panel": "#131a29",
        "border": "#2b3548",
        "grid": "#263147",
        "spoke": "#1e273a",
        "label": "#e6edf3",
        "value": "#79c0ff",
        "title": "#e6edf3",
        "subtitle": "#7d899f",
        "accents": {
            "blue": {
                "fill": "#79c0ff",
                "stroke": "#79c0ff",
                "vertex": "#a5b4fc",
                "badge_bg": "#1d2638",
                "badge_fg": "#79c0ff",
                "badge_border": "#3a4d6d",
            },
            "green": {
                "fill": "#7ee787",
                "stroke": "#7ee787",
                "vertex": "#79c0ff",
                "badge_bg": "#162620",
                "badge_fg": "#7ee787",
                "badge_border": "#2e5a41",
            },
        },
    },
    "light": {
        "bg": "#f6f8fa",
        "panel": "#ffffff",
        "border": "#d0d7de",
        "grid": "#d8dee4",
        "spoke": "#e6eaef",
        "label": "#1f2328",
        "value": "#0969da",
        "title": "#1f2328",
        "subtitle": "#57606a",
        "accents": {
            "blue": {
                "fill": "#0969da",
                "stroke": "#0969da",
                "vertex": "#6639ba",
                "badge_bg": "#ddf4ff",
                "badge_fg": "#0969da",
                "badge_border": "#80ccff",
            },
            "green": {
                "fill": "#1a7f37",
                "stroke": "#1a7f37",
                "vertex": "#0969da",
                "badge_bg": "#dafbe1",
                "badge_fg": "#1a7f37",
                "badge_border": "#82e596",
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
    a = c["accents"][accent]
    n = len(axes)

    w, h = 520, 456
    cx, cy = w / 2, 232.0
    r = 104.0
    label_r = r + 24.0

    outer = ring(r, n)
    vals = [max(0.0, min(100.0, v)) for _, v in axes]

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">',
        # Clean rounded terminal card
        f'<rect width="{w}" height="{h}" rx="14" fill="{c["bg"]}" stroke="{c["border"]}" stroke-width="1.5"/>',
        f'<rect x="10" y="10" width="{w - 20}" height="{h - 20}" rx="10" fill="{c["panel"]}" stroke="{c["border"]}" stroke-width="1"/>',
        # Header bar
        f'<text x="28" y="38" font-family="{FONT}" font-size="13.5" font-weight="700" '
        f'fill="{c["title"]}">{esc(title.lower())}</text>',
        f'<rect x="{w - 102}" y="21" width="76" height="23" rx="11.5" fill="{a["badge_bg"]}" '
        f'stroke="{a["badge_border"]}" stroke-width="1"/>',
        f'<text x="{w - 64}" y="36.5" text-anchor="middle" font-family="{FONT}" font-size="10.5" '
        f'font-weight="600" fill="{a["badge_fg"]}">{esc(tag)}</text>',
        f'<line x1="24" y1="54" x2="{w - 24}" y2="54" stroke="{c["border"]}" stroke-width="1"/>',
        # Chart origin group
        f'<g transform="translate({cx:.1f},{cy:.1f})">',
    ]

    for k in range(rings, 0, -1):
        rr = r * k / rings
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in ring(rr, n))
        parts.append(
            f'<polygon points="{pts}" fill="none" stroke="{c["grid"]}" '
            f'stroke-width="1" opacity="{0.45 + 0.45 * k / rings:.2f}"/>'
        )
        pct = int(round(100 * k / rings))
        parts.append(
            f'<text x="5" y="{-rr + 11:.1f}" font-family="{FONT}" font-size="8.5" '
            f'fill="{c["subtitle"]}" opacity="0.8">{pct}</text>'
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
        f'<polygon points="{shape_pts}" fill="{a["fill"]}" fill-opacity="0.20" '
        f'stroke="{a["stroke"]}" stroke-width="2.2" stroke-linejoin="round"/>'
    )
    for x, y in shape:
        parts.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="{a["vertex"]}" '
            f'stroke="{c["panel"]}" stroke-width="1.3"/>'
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
            f'font-family="{FONT}" font-size="11.5" font-weight="600" '
            f'fill="{c["label"]}">{esc(label)}</text>'
        )
        if show_values:
            parts.append(
                f'<text x="{lx:.1f}" y="{ly + 14:.1f}" text-anchor="{anchor}" '
                f'font-family="{FONT}" font-size="10" fill="{c["value"]}">{val:g}%</text>'
            )

    parts.append("</g>")

    # Footer
    parts.append(
        f'<line x1="24" y1="{h - 38}" x2="{w - 24}" y2="{h - 38}" stroke="{c["border"]}" stroke-width="1"/>'
        f'<text x="28" y="{h - 20}" font-family="{FONT}" font-size="10.5" '
        f'fill="{c["subtitle"]}">emanuup · axes: {n} · theme: {theme}</text>'
        f'<circle cx="{w - 34}" cy="{h - 23}" r="3.5" fill="#56d364"/>'
        f'<text x="{w - 46}" y="{h - 20}" text-anchor="end" font-family="{FONT}" font-size="10.5" '
        f'fill="{c["subtitle"]}">healthy</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    src = p.add_mutually_exclusive_group()
    src.add_argument("--data", type=Path, default=Path("assets/skills.json"))
    src.add_argument("--github", metavar="USER")
    p.add_argument("-o", "--out", type=Path, default=Path("assets/radar-skills"))
    p.add_argument("--accent", choices=("blue", "green"), default="blue")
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
