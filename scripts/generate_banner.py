#!/usr/bin/env python3
"""
generate_banner.py - Genera los banners animados estilo terminal Vim limpia
(VISUAL.MAP con nube de partículas punteada + editor vim profile.yml).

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

# Secuencia de iconos (archivo, etiqueta, color_key)
SEQUENCE = [
    ("linux.svg", "linux", "primary"),
    ("terminal.svg", "terminal", "green"),
    ("hyprland.svg", "hyprland", "blue"),
    ("arch.svg", "arch / cachyos", "blue"),
    ("python.svg", "python", "accent"),
    ("bash.svg", "bash / shell", "green"),
]

# Contenido YAML del editor vim profile.yml
YAML_ROWS = [
    (0, "profile", ""),
    (1, "subject", "Emmanuel Martínez"),
    (1, "role", "Estudiante de Ing. de Software (2026)"),
    (1, "origin", "Colombia [CO]"),
    (1, "routine", "trabajo entre semana · estudio findes"),
    (1, "focus", "Linux Ricing · IT Support · Web"),
    (1, "goal", "vivir y trabajar en el extranjero"),
    (0, "system", ""),
    (1, "os", "CachyOS · Ubuntu"),
    (1, "desktop", "Hyprland · GNOME"),
    (1, "shell", "bash · linux tty"),
    (1, "protocol", "la conciencia también es un protocolo"),
    (0, "stack", ""),
    (1, "core", "Linux · Terminal · Bash"),
    (1, "languages", "Python · JavaScript"),
    (1, "web_tools", "HTML · CSS · Git"),
    (1, "dotfiles", "emanuup/Copland-EH-dotfiles"),
    (0, "status", "conectado · señal estable — nodo activo"),
]

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "panel": "#101622",
        "panel2": "#131a29",
        "bar": "#0f141f",
        "line": "#253147",
        "tick": "#50617f",
        "muted": "#7d899f",
        "text": "#e6edf3",
        "section": "#a5b4fc",
        "key": "#79c0ff",
        "badge_bg": "#1d2638",
        "badge_border": "#445470",
        "badge_fg": "#a5b4fc",
        "normal_bg": "#7ee787",
        "normal_fg": "#0d1117",
        "dot_r": "#ff6b6b",
        "dot_y": "#f2cc60",
        "dot_g": "#56d364",
        "colors": {
            "primary": "#a5b4fc",
            "blue": "#79c0ff",
            "green": "#7ee787",
            "accent": "#d2a8ff",
        },
    },
    "light": {
        "bg": "#f6f8fa",
        "panel": "#ffffff",
        "panel2": "#f8fafc",
        "bar": "#eef2f6",
        "line": "#d0d7de",
        "tick": "#8c959f",
        "muted": "#57606a",
        "text": "#24292f",
        "section": "#6639ba",
        "key": "#0969da",
        "badge_bg": "#eaeef2",
        "badge_border": "#afb8c1",
        "badge_fg": "#6639ba",
        "normal_bg": "#1a7f37",
        "normal_fg": "#ffffff",
        "dot_r": "#cf222e",
        "dot_y": "#bf8700",
        "dot_g": "#1a7f37",
        "colors": {
            "primary": "#6639ba",
            "blue": "#0969da",
            "green": "#1a7f37",
            "accent": "#8250df",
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

    # Centrado en el panel VISUAL.MAP (x=34..452, y=88..560)
    dst_cx, dst_cy, dst_size = 243.0, 324.0, 266.0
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
        '<title id="title">emanuup — vim profile.yml</title>',
        '<desc id="desc">Terminal estilo Vim limpia con nube de partículas animada que cambia entre Linux, Terminal, Hyprland, Arch/CachyOS, Python y Bash.</desc>',
        # Outer clean rounded terminal window
        f'<rect width="{W}" height="{H}" rx="14" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="1.5"/>',
        # Window title bar
        f'<circle cx="42" cy="40" r="6" fill="{t["dot_r"]}"/>',
        f'<circle cx="64" cy="40" r="6" fill="{t["dot_y"]}"/>',
        f'<circle cx="86" cy="40" r="6" fill="{t["dot_g"]}"/>',
        f'<text x="{W / 2:.0f}" y="45" text-anchor="middle" font-family="{FONT}" font-size="14" '
        f'fill="{t["muted"]}">vim profile.yml</text>',
        f'<line x1="20" y1="68" x2="{W - 20}" y2="68" stroke="{t["line"]}" stroke-width="1"/>',
        # Left panel: VISUAL.MAP (rounded card + subtle 4 corner ticks)
        f'<rect x="34" y="88" width="418" height="476" rx="8" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="1.2"/>',
        f'<text x="52" y="114" font-family="{FONT}" font-size="12" font-weight="700" '
        f'letter-spacing="0.8" fill="{t["section"]}">VISUAL.MAP</text>',
        f'<text x="434" y="114" text-anchor="end" font-family="{FONT}" font-size="11" '
        f'fill="{t["muted"]}">150×150 / 1-BIT</text>',
        f'<line x1="48" y1="126" x2="438" y2="126" stroke="{t["line"]}" stroke-width="1"/>',
        # 4 minimalist viewfinder corner ticks
        f'<path d="M52 158 V142 H68" fill="none" stroke="{t["tick"]}" stroke-width="1.3"/>',
        f'<path d="M418 142 H434 V158" fill="none" stroke="{t["tick"]}" stroke-width="1.3"/>',
        f'<path d="M52 504 V520 H68" fill="none" stroke="{t["tick"]}" stroke-width="1.3"/>',
        f'<path d="M418 520 H434 V504" fill="none" stroke="{t["tick"]}" stroke-width="1.3"/>',
        # Delicate stippled particle morph cloud (no heavy glow)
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

        rad = 1.45 if (i % 6 == 0) else 1.15
        parts.append(
            f'<circle cx="{cxs[0]}" cy="{cys[0]}" r="{rad:.2f}" fill="{fills[0]}" opacity="0.9">'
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
        f'<text x="52" y="548" font-family="{FONT}" font-size="10.5" fill="{t["muted"]}">'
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
            f'<text x="434" y="548" text-anchor="end" font-family="{FONT}" font-size="10.5" '
            f'font-weight="600" fill="{col}" opacity="{init_op}">'
            f'{html.escape(label)}'
            f'<animate attributeName="opacity" values="{op_vals}" keyTimes="{op_kt}" '
            f'dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
            f"</text>"
        )

    # Right panel: clean Vim YAML editor
    parts.extend(
        [
            f'<rect x="474" y="88" width="672" height="476" rx="8" fill="{t["panel2"]}" stroke="{t["line"]}" stroke-width="1.2"/>',
            f'<line x1="474" y1="126" x2="1146" y2="126" stroke="{t["line"]}" stroke-width="1"/>',
            f'<text x="494" y="112" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{t["section"]}">profile.yml</text>',
            f'<text x="594" y="112" font-family="{FONT}" font-size="11.5" fill="{t["muted"]}">[YAML]</text>',
            # Rounded @emanuup pill badge
            f'<rect x="1006" y="95" width="122" height="24" rx="12" fill="{t["badge_bg"]}" stroke="{t["badge_border"]}" stroke-width="1"/>',
            f'<text x="1067" y="111" text-anchor="middle" font-family="{FONT}" font-size="12.5" '
            f'font-weight="700" fill="{t["badge_fg"]}">@emanuup</text>',
        ]
    )

    row_y = 156.0
    row_step = 21.0
    for idx, (indent, key, value) in enumerate(YAML_ROWS, 1):
        line_num = f"{idx:2d}"
        if indent == 0 and value == "":
            content = f'<tspan fill="{t["section"]}" font-weight="700">{html.escape(key)}:</tspan>'
            text_x = 528.0
        elif indent == 0:
            content = (
                f'<tspan fill="{t["section"]}" font-weight="700">{html.escape(key)}:</tspan>'
                f'<tspan dx="8" fill="{t["colors"]["green"]}">{html.escape(value)}</tspan>'
            )
            text_x = 528.0
        else:
            content = (
                f'<tspan fill="{t["key"]}" font-weight="600">{html.escape(key)}:</tspan>'
                f'<tspan dx="8" fill="{t["text"]}">{html.escape(value)}</tspan>'
            )
            text_x = 550.0

        parts.extend(
            [
                f'<text x="508" y="{fmt(row_y)}" text-anchor="end" font-family="{FONT}" '
                f'font-size="13" fill="{t["muted"]}" opacity="0.55">{line_num}</text>',
                f'<text x="{fmt(text_x)}" y="{fmt(row_y)}" font-family="{FONT}" font-size="13.5">{content}</text>',
            ]
        )
        row_y += row_step

    # Subtle blinking cursor
    last_y = 156.0 + (len(YAML_ROWS) - 1) * row_step
    parts.append(
        f'<rect x="912" y="{fmt(last_y - 12)}" width="7.5" height="15" rx="1" fill="{t["colors"]["green"]}">'
        f'<animate attributeName="opacity" values="1;0;1" dur="1.15s" repeatCount="indefinite"/>'
        f"</rect>"
    )

    # Clean rounded Vim status line at bottom
    total_lines = len(YAML_ROWS)
    parts.extend(
        [
            f'<line x1="474" y1="528" x2="1146" y2="528" stroke="{t["line"]}" stroke-width="1"/>',
            f'<path d="M475 529 H1145 V556 A7 7 0 0 1 1138 563 H482 A7 7 0 0 1 475 556 Z" fill="{t["bar"]}"/>',
            f'<rect x="486" y="536" width="72" height="20" rx="4" fill="{t["normal_bg"]}"/>',
            f'<text x="522" y="550" text-anchor="middle" font-family="{FONT}" font-size="11" '
            f'font-weight="700" fill="{t["normal_fg"]}">NORMAL</text>',
            f'<text x="572" y="550" font-family="{FONT}" font-size="12" font-weight="600" fill="{t["text"]}">profile.yml</text>',
            f'<text x="720" y="550" font-family="{FONT}" font-size="11.5" fill="{t["muted"]}">[utf-8]</text>',
            f'<text x="1132" y="550" text-anchor="end" font-family="{FONT}" font-size="11.5" '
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
