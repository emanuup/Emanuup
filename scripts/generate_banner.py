#!/usr/bin/env python3
"""
generate_banner.py - Genera los banners animados estilo manga monocromático
en tinta y trama halftone + terminal Vim (VISUAL.MAP 1-bit + vim profile.yml).

Requisitos locales:
  - Python 3 (solo stdlib)
  - rsvg-convert y magick (ImageMagick) para rasterizar los SVG fuente a PGM

Uso:
  python3 scripts/generate_banner.py
"""

from __future__ import annotations

import html
import random
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ICONS_DIR = ROOT / "scripts" / "banner" / "icons"

W, H = 1180, 610
N_POINTS = 760
HOLD_SEC = 2.6
TRANS_SEC = 1.0
STEP_SEC = HOLD_SEC + TRANS_SEC
SEED = 2026

# Secuencia de iconos (archivo, etiqueta, tono monocromático)
SEQUENCE = [
    ("linux.svg", "linux", "ink1"),
    ("terminal.svg", "terminal", "ink2"),
    ("hyprland.svg", "hyprland", "ink1"),
    ("arch.svg", "arch / cachyos", "ink2"),
    ("python.svg", "python", "ink1"),
    ("bash.svg", "bash / shell", "ink2"),
]

# Contenido YAML del editor vim profile.yml (exactamente la misma información)
YAML_ROWS = [
    (0, "profile", ""),
    (1, "subject", "Emmanuel Martínez"),
    (1, "role", "Estudiante de Ing. de Software (2026)"),
    (1, "origin", "Colombia [CO]"),
    (1, "focus", "Linux Ricing · Software Engineer | Cybersecurity · Web"),
    (1, "goal", "vivir y trabajar en el extranjero"),
    (0, "system", ""),
    (1, "os", "CachyOS · Ubuntu · Fedora"),
    (1, "desktop", "Hyprland · GNOME · KDE"),
    (1, "shell", "bash · linux tty"),
    (1, "protocol", "la conciencia también es un protocolo"),
    (0, "stack", ""),
    (1, "core", "Linux · Terminal · Bash"),
    (1, "languages", "Python · JavaScript"),
    (1, "web_cloud", "HTML · CSS · Git · AWS"),
    (1, "dotfiles", "emanuup/Copland-EH-dotfiles"),
    (0, "status", "conectado · señal estable — nodo activo"),
]

THEMES = {
    "dark": {
        "bg": "#060606",
        "panel": "#0b0b0b",
        "panel2": "#0e0e0e",
        "bar": "#131313",
        "border": "#e8e8e8",
        "line": "#323232",
        "tick": "#bcbcbc",
        "muted": "#8a8a8a",
        "text": "#f2f2f2",
        "section": "#ffffff",
        "key": "#c7c7c7",
        "badge_bg": "#f2f2f2",
        "badge_fg": "#080808",
        "normal_bg": "#f2f2f2",
        "normal_fg": "#080808",
        "tone": "#ffffff",
        "tone_op": "0.065",
        "doodle": "#d8d8d8",
        "shadow": "#ffffff",
        "shadow_op": "0.14",
        "colors": {
            "ink1": "#ffffff",
            "ink2": "#d4d4d4",
        },
    },
    "light": {
        "bg": "#fbfaf6",
        "panel": "#f4f2ec",
        "panel2": "#fdfcf9",
        "bar": "#eceae2",
        "border": "#121212",
        "line": "#bdbab0",
        "tick": "#3a3a3a",
        "muted": "#66645e",
        "text": "#141414",
        "section": "#000000",
        "key": "#424242",
        "badge_bg": "#121212",
        "badge_fg": "#fbfaf6",
        "normal_bg": "#121212",
        "normal_fg": "#fbfaf6",
        "tone": "#000000",
        "tone_op": "0.06",
        "doodle": "#262626",
        "shadow": "#000000",
        "shadow_op": "0.16",
        "colors": {
            "ink1": "#0d0d0d",
            "ink2": "#383838",
        },
    },
}

FONT = "ui-monospace,'JetBrains Mono','Fira Code',SFMono-Regular,Menlo,Consolas,monospace"


def rasterize_to_pgm(svg_path: Path, size: int = 160) -> tuple[int, int, bytes]:
    with tempfile.TemporaryDirectory() as td:
        png = Path(td) / "mask.png"
        pgm = Path(td) / "mask.pgm"
        subprocess.run(
            ["rsvg-convert", "-w", str(size), "-h", str(size), str(svg_path), "-o", str(png)],
            check=True,
        )
        subprocess.run(
            [
                "magick",
                str(png),
                "-background",
                "white",
                "-alpha",
                "remove",
                "-alpha",
                "off",
                "-colorspace",
                "Gray",
                "-depth",
                "8",
                "-compress",
                "none",
                str(pgm),
            ],
            check=True,
        )
        tokens = pgm.read_text(encoding="ascii").split()
        assert tokens[0] == "P2", f"Unexpected PGM header: {tokens[0]}"
        w, h, _maxv = int(tokens[1]), int(tokens[2]), int(tokens[3])
        pixels = bytes(int(v) for v in tokens[4:])
        return w, h, pixels


def sample_points(svg_path: Path, n: int, rng: random.Random) -> list[tuple[float, float]]:
    gw, gh, px = rasterize_to_pgm(svg_path, size=150)
    dark: list[tuple[int, int]] = []
    for y in range(gh):
        row = y * gw
        for x in range(gw):
            if px[row + x] < 160:
                dark.append((x, y))
    if not dark:
        raise ValueError(f"No dark pixels found in {svg_path}")

    xs = [p[0] for p in dark]
    ys = [p[1] for p in dark]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)
    span = max(maxx - minx, maxy - miny, 1)
    cx_raw = (minx + maxx) / 2
    cy_raw = (miny + maxy) / 2

    dst_cx, dst_cy, dst_size = 243.0, 326.0, 260.0
    scale = dst_size / span

    chosen = [rng.choice(dark) for _ in range(n)] if len(dark) < n else rng.sample(dark, n)
    pts = [
        (
            dst_cx + (x - cx_raw + rng.uniform(-0.35, 0.35)) * scale,
            dst_cy + (y - cy_raw + rng.uniform(-0.35, 0.35)) * scale,
        )
        for x, y in chosen
    ]
    pts.sort(key=lambda p: (int(p[1] // 14), p[0] if (int(p[1] // 14) % 2 == 0) else -p[0]))
    return pts


def fmt(v: float) -> str:
    return f"{v:.1f}"


def build_key_times(count: int) -> tuple[str, str]:
    total = count * STEP_SEC
    times: list[float] = []
    for i in range(count):
        t_start = i * STEP_SEC
        t_hold_end = t_start + HOLD_SEC
        times.append(t_start / total)
        times.append(t_hold_end / total)
    times.append(1.0)
    kt = ";".join(f"{t:.4f}" for t in times)
    splines = []
    for _ in range(count):
        splines.append("0 0 1 1")
        splines.append("0.42 0 0.22 1")
    return kt, ";".join(splines)


def render_svg(theme: str, clouds: list[list[tuple[float, float]]]) -> str:
    t = THEMES[theme]
    count = len(SEQUENCE)
    total_dur = count * STEP_SEC
    kt, sp = build_key_times(count)

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">',
        '<title id="title">emanuup — vim profile.yml (manga ink)</title>',
        '<desc id="desc">Terminal estilo manga monocromático en tinta y trama halftone con nube de partículas 1-bit y vim profile.yml.</desc>',
        "<defs>",
        # Hand-drawn manga ink edge filter (applied ONLY to borders & doodles, never text)
        f'<filter id="ink-{theme}" x="-3%" y="-3%" width="106%" height="106%">'
        f'<feTurbulence type="fractalNoise" baseFrequency="0.032" numOctaves="2" seed="7" result="n"/>'
        f'<feDisplacementMap in="SourceGraphic" in2="n" scale="1.6" xChannelSelector="R" yChannelSelector="G"/>'
        f"</filter>",
        # Classic manga screentone halftone dot pattern
        f'<pattern id="tone-{theme}" width="6" height="6" patternUnits="userSpaceOnUse">'
        f'<circle cx="1.5" cy="1.5" r="0.95" fill="{t["tone"]}" fill-opacity="{t["tone_op"]}"/>'
        f'<circle cx="4.5" cy="4.5" r="0.95" fill="{t["tone"]}" fill-opacity="{t["tone_op"]}"/>'
        f"</pattern>",
        # Fine diagonal crosshatch ink strip
        f'<pattern id="hatch-{theme}" width="8" height="8" patternUnits="userSpaceOnUse">'
        f'<path d="M-2,2 l4,-4 M0,8 l8,-8 M6,10 l4,-4" stroke="{t["tone"]}" stroke-opacity="0.09" stroke-width="1"/>'
        f"</pattern>",
        "</defs>",
        # Outer manga page frame + subtle ink drop offset
        f'<rect x="8" y="8" width="{W - 12}" height="{H - 12}" rx="6" fill="{t["shadow"]}" fill-opacity="{t["shadow_op"]}"/>',
        f'<rect x="3" y="3" width="{W - 10}" height="{H - 10}" rx="6" fill="{t["panel"]}"/>',
        f'<rect x="3" y="3" width="{W - 10}" height="62" rx="6" fill="url(#tone-{theme})"/>',
        f'<rect x="3" y="3" width="{W - 10}" height="{H - 10}" rx="6" fill="none" stroke="{t["border"]}" stroke-width="2.2" filter="url(#ink-{theme})"/>',
        # Monochrome manga window controls (filled, halftone, hollow)
        f'<circle cx="38" cy="36" r="5.5" fill="{t["border"]}"/>',
        f'<circle cx="58" cy="36" r="5.5" fill="{t["muted"]}" stroke="{t["border"]}" stroke-width="1.2"/>',
        f'<circle cx="78" cy="36" r="5.5" fill="none" stroke="{t["border"]}" stroke-width="1.6"/>',
        f'<text x="{W / 2:.0f}" y="41" text-anchor="middle" font-family="{FONT}" font-size="14" '
        f'font-weight="700" letter-spacing="1" fill="{t["text"]}">vim profile.yml</text>',
        # Small manga page/chapter stamp on top right
        f'<text x="{W - 34}" y="40" text-anchor="end" font-family="{FONT}" font-size="11" '
        f'letter-spacing="1.2" fill="{t["muted"]}">VOL.01 // 1-BIT INK</text>',
        f'<line x1="20" y1="65" x2="{W - 24}" y2="65" stroke="{t["border"]}" stroke-width="1.6" filter="url(#ink-{theme})"/>',
        # LEFT MANGA PANEL: VISUAL.MAP
        f'<rect x="38" y="92" width="414" height="474" rx="4" fill="{t["shadow"]}" fill-opacity="{t["shadow_op"]}"/>',
        f'<rect x="34" y="88" width="414" height="474" rx="4" fill="{t["bg"]}"/>',
        f'<rect x="34" y="88" width="414" height="38" fill="url(#hatch-{theme})"/>',
        f'<rect x="34" y="88" width="414" height="474" rx="4" fill="none" stroke="{t["border"]}" stroke-width="2" filter="url(#ink-{theme})"/>',
        f'<text x="52" y="112" font-family="{FONT}" font-size="12" font-weight="800" '
        f'letter-spacing="1.2" fill="{t["section"]}">VISUAL.MAP</text>',
        f'<text x="430" y="112" text-anchor="end" font-family="{FONT}" font-size="10.5" '
        f'fill="{t["muted"]}">150×150 / 1-BIT</text>',
        f'<line x1="34" y1="126" x2="448" y2="126" stroke="{t["border"]}" stroke-width="1.4" filter="url(#ink-{theme})"/>',
        # Sketchy corner viewfinder ticks
        f'<g stroke="{t["tick"]}" stroke-width="1.5" fill="none" filter="url(#ink-{theme})">'
        f'<path d="M52 158 V142 H68"/>'
        f'<path d="M414 142 H430 V158"/>'
        f'<path d="M52 504 V520 H68"/>'
        f'<path d="M414 520 H430 V504"/>'
        f"</g>",
        # Subtle Tsukumizu-inspired hand-drawn corner doodles (tiny stars + little fish outline)
        f'<g stroke="{t["doodle"]}" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0.52" filter="url(#ink-{theme})">'
        # Tiny hand-drawn 5-point star (top-left inside canvas)
        f'<path d="M78 166 L81 175 L90 175 L83 180 L86 189 L78 184 L70 189 L73 180 L66 175 L75 175 Z" stroke-width="1.3"/>'
        # Tiny sparkle (top-right inside canvas)
        f'<path d="M402 166 L402 180 M395 173 L409 173 M397 168 L407 178 M407 168 L397 178" stroke-width="1.1"/>'
        f'<circle cx="384" cy="184" r="1.8" fill="{t["doodle"]}"/>'
        # Minimalist doodle fish (bottom-left inside canvas, inspired by Pinterest top-left pin)
        f'<path d="M74 494 C84 484, 102 484, 112 494 C102 504, 84 504, 74 494 Z M112 494 L122 486 L121 502 Z" stroke-width="1.35"/>'
        f'<circle cx="83" cy="493" r="1.4" fill="{t["doodle"]}"/>'
        f'<circle cx="64" cy="488" r="2.1" stroke-width="1.1"/>'
        f'<circle cx="58" cy="481" r="1.3" stroke-width="1"/>'
        f"</g>",
        # 1-bit stippled particle morph cloud
        "<g>",
    ]

    icon_colors = [t["colors"][ckey] for _, _, ckey in SEQUENCE]
    for i in range(N_POINTS):
        cxs, cys, fills = [], [], []
        for s_idx in range(count):
            px, py = clouds[s_idx][i]
            col = icon_colors[s_idx]
            cxs.extend([fmt(px), fmt(px)])
            cys.extend([fmt(py), fmt(py)])
            fills.extend([col, col])
        p0x, p0y = clouds[0][i]
        cxs.append(fmt(p0x))
        cys.append(fmt(p0y))
        fills.append(icon_colors[0])

        rad = 1.55 if (i % 5 == 0) else 1.2
        parts.append(
            f'<circle cx="{cxs[0]}" cy="{cys[0]}" r="{rad:.2f}" fill="{fills[0]}" opacity="0.95">'
            f'<animate attributeName="cx" values="{";".join(cxs)}" keyTimes="{kt}" '
            f'calcMode="spline" keySplines="{sp}" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="{";".join(cys)}" keyTimes="{kt}" '
            f'calcMode="spline" keySplines="{sp}" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="fill" values="{";".join(fills)}" keyTimes="{kt}" '
            f'calcMode="linear" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
            f"</circle>"
        )

    parts.append("</g>")

    # Bottom telemetry inside VISUAL.MAP
    parts.append(
        f'<text x="52" y="546" font-family="{FONT}" font-size="10.5" fill="{t["muted"]}">'
        f'PTS {N_POINTS:05d} · FS/SERPENTINE</text>'
    )
    for s_idx, (_, label, ckey) in enumerate(SEQUENCE):
        col = t["colors"][ckey]
        t0 = s_idx * STEP_SEC / total_dur
        t1 = (s_idx * STEP_SEC + 0.16) / total_dur
        t2 = (s_idx * STEP_SEC + HOLD_SEC) / total_dur
        t3 = min((s_idx * STEP_SEC + HOLD_SEC + 0.22) / total_dur, 1.0)
        if s_idx == 0:
            init_op, op_vals, op_kt = "1", "1;1;0;0", f"0;{t2:.4f};{t3:.4f};1"
        else:
            init_op, op_vals, op_kt = "0", "0;0;1;1;0;0", f"0;{t0:.4f};{t1:.4f};{t2:.4f};{t3:.4f};1"
        parts.append(
            f'<text x="430" y="546" text-anchor="end" font-family="{FONT}" font-size="11" '
            f'font-weight="700" fill="{col}" opacity="{init_op}">'
            f'[{html.escape(label)}]'
            f'<animate attributeName="opacity" values="{op_vals}" keyTimes="{op_kt}" '
            f'dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
            f"</text>"
        )

    # RIGHT MANGA PANEL: Vim YAML editor
    parts.extend(
        [
            f'<rect x="476" y="92" width="670" height="474" rx="4" fill="{t["shadow"]}" fill-opacity="{t["shadow_op"]}"/>',
            f'<rect x="472" y="88" width="670" height="474" rx="4" fill="{t["panel2"]}"/>',
            f'<rect x="472" y="88" width="670" height="38" fill="url(#tone-{theme})"/>',
            f'<rect x="472" y="88" width="670" height="474" rx="4" fill="none" stroke="{t["border"]}" stroke-width="2" filter="url(#ink-{theme})"/>',
            f'<line x1="472" y1="126" x2="1142" y2="126" stroke="{t["border"]}" stroke-width="1.4" filter="url(#ink-{theme})"/>',
            f'<text x="492" y="112" font-family="{FONT}" font-size="13.5" font-weight="800" fill="{t["section"]}">profile.yml</text>',
            f'<text x="594" y="112" font-family="{FONT}" font-size="11.5" fill="{t["muted"]}">[YAML]</text>',
            # Inverted manga stamp @emanuup
            f'<rect x="1010" y="95" width="114" height="24" rx="3" fill="{t["badge_bg"]}"/>',
            f'<text x="1067" y="111.5" text-anchor="middle" font-family="{FONT}" font-size="12" '
            f'font-weight="800" fill="{t["badge_fg"]}">@emanuup</text>',
            # Subtle vertical gutter rule for line numbers
            f'<line x1="518" y1="126" x2="518" y2="526" stroke="{t["line"]}" stroke-width="1" stroke-dasharray="3 3"/>',
        ]
    )

    row_y = 156.0
    row_step = 21.2
    for idx, (indent, key, value) in enumerate(YAML_ROWS, 1):
        line_num = f"{idx:2d}"
        if indent == 0 and value == "":
            content = f'<tspan fill="{t["section"]}" font-weight="800" text-decoration="underline">{html.escape(key)}:</tspan>'
            text_x = 532.0
        elif indent == 0:
            content = (
                f'<tspan fill="{t["section"]}" font-weight="800">{html.escape(key)}:</tspan>'
                f'<tspan dx="8" fill="{t["text"]}" font-weight="700">{html.escape(value)}</tspan>'
            )
            text_x = 532.0
        else:
            content = (
                f'<tspan fill="{t["key"]}" font-weight="700">{html.escape(key)}:</tspan>'
                f'<tspan dx="8" fill="{t["text"]}">{html.escape(value)}</tspan>'
            )
            text_x = 552.0

        parts.extend(
            [
                f'<text x="506" y="{fmt(row_y)}" text-anchor="end" font-family="{FONT}" '
                f'font-size="12.5" fill="{t["muted"]}">{line_num}</text>',
                f'<text x="{fmt(text_x)}" y="{fmt(row_y)}" font-family="{FONT}" font-size="13.5">{content}</text>',
            ]
        )
        row_y += row_step

    # Blinking monochrome block cursor
    last_y = 156.0 + (len(YAML_ROWS) - 1) * row_step
    parts.append(
        f'<rect x="918" y="{fmt(last_y - 12)}" width="8" height="15" fill="{t["border"]}">'
        f'<animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/>'
        f"</rect>"
    )

    # Bottom Vim status line in manga inverted ink style
    total_lines = len(YAML_ROWS)
    parts.extend(
        [
            f'<line x1="472" y1="526" x2="1142" y2="526" stroke="{t["border"]}" stroke-width="1.4" filter="url(#ink-{theme})"/>',
            f'<rect x="473" y="527" width="668" height="34" fill="{t["bar"]}"/>',
            f'<rect x="473" y="527" width="668" height="34" fill="url(#tone-{theme})"/>',
            f'<rect x="486" y="534" width="74" height="21" rx="2" fill="{t["normal_bg"]}"/>',
            f'<text x="523" y="548.5" text-anchor="middle" font-family="{FONT}" font-size="11" '
            f'font-weight="800" letter-spacing="0.8" fill="{t["normal_fg"]}">NORMAL</text>',
            f'<text x="574" y="548.5" font-family="{FONT}" font-size="12" font-weight="700" fill="{t["text"]}">profile.yml</text>',
            f'<text x="720" y="548.5" font-family="{FONT}" font-size="11" fill="{t["muted"]}">[utf-8 · manga-1bit]</text>',
            f'<text x="1128" y="548.5" text-anchor="end" font-family="{FONT}" font-size="11" '
            f'fill="{t["muted"]}">{total_lines}L · 100%  {total_lines}:1</text>',
            "</svg>",
        ]
    )
    return "\n".join(parts) + "\n"


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        rng = random.Random(SEED + (0 if theme == "dark" else 42))
        clouds = [
            sample_points(ICONS_DIR / fname, N_POINTS, rng)
            for fname, _, _ in SEQUENCE
        ]
        svg = render_svg(theme, clouds)
        out = ASSETS / f"banner-{theme}.svg"
        out.write_text(svg, encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)} ({len(svg):,} bytes, {N_POINTS} particles × {len(SEQUENCE)} icons)")


if __name__ == "__main__":
    main()
