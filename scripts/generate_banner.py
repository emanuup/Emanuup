#!/usr/bin/env python3
"""
generate_banner.py - Genera los banners animados estilo terminal Vim + nube de
partículas morfando (inspirado en macu-dev, estética Cyberpunk: Edgerunners).

Requisitos locales:
  - Python 3 (solo stdlib)
  - rsvg-convert y magick (ImageMagick) para rasterizar los SVG fuente a PGM

Uso:
  python3 scripts/generate_banner.py
"""

from __future__ import annotations

import html
import math
import random
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ICONS_DIR = ROOT / "scripts" / "banner" / "icons"

W, H = 1180, 610
N_POINTS = 520
HOLD_SEC = 2.6
TRANS_SEC = 1.0
STEP_SEC = HOLD_SEC + TRANS_SEC
SEED = 2077

# Orden de la secuencia animada: (archivo, etiqueta, color_key)
SEQUENCE = [
    ("linux.svg", "linux", "yellow"),
    ("terminal.svg", "terminal", "cyan"),
    ("hyprland.svg", "hyprland", "cyan"),
    ("arch.svg", "arch / cachyos", "yellow"),
    ("python.svg", "python", "magenta"),
    ("bash.svg", "bash / shell", "green"),
]

# Contenido del editor Vim / Neovim (100% basado en el repo de emanuup)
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
        "bg": "#08080f",
        "panel": "#0d0e1a",
        "panel2": "#111222",
        "bar": "#0a0b15",
        "line": "#242642",
        "muted": "#7e86a8",
        "text": "#e6e8f2",
        "key": "#00f0ff",
        "section": "#fcee0a",
        "badge_bg": "#fcee0a",
        "badge_fg": "#08080f",
        "normal_bg": "#fcee0a",
        "normal_fg": "#08080f",
        "accent_corner1": "#fcee0a",
        "accent_corner2": "#00f0ff",
        "scan": "#ffffff",
        "scan_op": "0.025",
        "grid": "#1c2038",
        "colors": {
            "yellow": "#fcee0a",
            "cyan": "#00f0ff",
            "magenta": "#ff0055",
            "green": "#00ff9c",
        },
        "shadow": "#000000",
    },
    "light": {
        "bg": "#f3f0e0",
        "panel": "#fffef7",
        "panel2": "#f8f6eb",
        "bar": "#ece8d5",
        "line": "#1d1d2e",
        "muted": "#4d546d",
        "text": "#12121d",
        "key": "#007387",
        "section": "#b8003c",
        "badge_bg": "#12121d",
        "badge_fg": "#fcee0a",
        "normal_bg": "#12121d",
        "normal_fg": "#fcee0a",
        "accent_corner1": "#d60049",
        "accent_corner2": "#007c91",
        "scan": "#000000",
        "scan_op": "0.018",
        "grid": "#dcd8c6",
        "colors": {
            "yellow": "#b89600",
            "cyan": "#007c91",
            "magenta": "#d60049",
            "green": "#007f55",
        },
        "shadow": "#8f8c7a",
    },
}

FONT = "ui-monospace,'JetBrains Mono','Fira Code',SFMono-Regular,Menlo,Consolas,monospace"


def rasterize_to_pgm(svg_path: Path, size: int = 160) -> tuple[int, int, bytes]:
    """Convierte un SVG negro-sobre-transparente en máscara PGM binaria (P5)."""
    with tempfile.TemporaryDirectory() as td:
        png = Path(td) / "mask.png"
        pgm = Path(td) / "mask.pgm"
        subprocess.run(
            ["rsvg-convert", "-w", str(size), "-h", str(size), str(svg_path), "-o", str(png)],
            check=True,
        )
        # Pone fondo blanco, convierte a escala de grises 8-bit PGM P5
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
        # Formato P2 (plain ASCII): P2, w, h, maxval, pixels...
        assert tokens[0] == "P2", f"Unexpected PGM header: {tokens[0]}"
        w, h, _maxv = int(tokens[1]), int(tokens[2]), int(tokens[3])
        pixels = bytes(int(v) for v in tokens[4:])
        return w, h, pixels


def sample_points(svg_path: Path, n: int, rng: random.Random) -> list[tuple[float, float]]:
    """Muestrea n puntos dentro de la silueta del SVG y los ordena en espiral/serpentina."""
    gw, gh, px = rasterize_to_pgm(svg_path, size=150)
    dark: list[tuple[int, int]] = []
    for y in range(gh):
        row = y * gw
        for x in range(gw):
            if px[row + x] < 160:
                dark.append((x, y))

    if not dark:
        raise ValueError(f"No dark pixels found in {svg_path}")

    # Calcular bounding box para centrar y escalar bien la silueta
    xs = [p[0] for p in dark]
    ys = [p[1] for p in dark]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)
    span = max(maxx - minx, maxy - miny, 1)
    cx_raw = (minx + maxx) / 2
    cy_raw = (miny + maxy) / 2

    # Canvas destino (izquierda): centrado en (243, 294), diámetro ~268 px
    dst_cx, dst_cy, dst_size = 243.0, 292.0, 268.0
    scale = dst_size / span

    # Tomar muestra uniforme y reproducible
    chosen = [rng.choice(dark) for _ in range(n)] if len(dark) < n else rng.sample(dark, n)
    pts = [
        (
            dst_cx + (x - cx_raw + rng.uniform(-0.35, 0.35)) * scale,
            dst_cy + (y - cy_raw + rng.uniform(-0.35, 0.35)) * scale,
        )
        for x, y in chosen
    ]

    # Ordenamiento tipo serpentina por bandas horizontales para que el morph sea fluido
    pts.sort(key=lambda p: (int(p[1] // 14), p[0] if (int(p[1] // 14) % 2 == 0) else -p[0]))
    return pts


def fmt(v: float) -> str:
    return f"{v:.1f}"


def build_key_times(count: int) -> tuple[str, str]:
    """Construye keyTimes y total_dur para hold -> morph -> hold -> ... -> loop."""
    total = count * STEP_SEC
    times: list[float] = []
    for i in range(count):
        t_start = i * STEP_SEC
        t_hold_end = t_start + HOLD_SEC
        times.append(t_start / total)
        times.append(t_hold_end / total)
    times.append(1.0)
    kt = ";".join(f"{t:.4f}" for t in times)
    # spline: linear en hold, ease-in-out en transición
    splines = []
    for _ in range(count):
        splines.append("0 0 1 1")
        splines.append("0.42 0 0.22 1")
    sp = ";".join(splines)
    return kt, sp


def render_svg(theme: str, clouds: list[list[tuple[float, float]]]) -> str:
    t = THEMES[theme]
    count = len(SEQUENCE)
    total_dur = count * STEP_SEC
    kt, sp = build_key_times(count)
    cut = 22

    outer_pts = f"{cut},2 {W-2},2 {W-2},{H-cut} {W-cut},{H-2} 2,{H-2} 2,{cut}"

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">',
        '<title id="title">emanuup — Animated Cyberpunk Edgerunners Terminal Profile</title>',
        '<desc id="desc">Terminal estilo Vim con nube de partículas animada que cambia entre Linux, Terminal, Hyprland, Arch/CachyOS, Python y Bash.</desc>',
        "<defs>",
        f'<pattern id="bscan-{theme}" width="4" height="4" patternUnits="userSpaceOnUse">'
        f'<rect width="4" height="1" fill="{t["scan"]}" fill-opacity="{t["scan_op"]}"/>'
        f"</pattern>",
        f'<pattern id="hgrid-{theme}" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t["grid"]}" stroke-width="0.6"/>'
        f"</pattern>",
        f'<filter id="pglow-{theme}" x="-30%" y="-30%" width="160%" height="160%">'
        f'<feGaussianBlur stdDeviation="2.0" result="b"/>'
        f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>'
        f"</filter>",
        f'<linearGradient id="accentbar-{theme}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{t["accent_corner1"]}"/>'
        f'<stop offset="55%" stop-color="{t["accent_corner2"]}"/>'
        f'<stop offset="100%" stop-color="{t["colors"]["magenta"]}"/>'
        f"</linearGradient>",
        "</defs>",
        # Outer window shell
        f'<polygon points="{outer_pts}" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="2"/>',
        f'<rect x="18" y="16" width="{W-36}" height="46" fill="{t["bar"]}" rx="4" stroke="{t["line"]}" stroke-width="1"/>',
        f'<rect x="18" y="16" width="220" height="3" fill="url(#accentbar-{theme})"/>',
        # Corner brackets (Edgerunners HUD)
        f'<polyline points="2,{cut+26} 2,{cut} {cut},2 {cut+52},2" fill="none" stroke="{t["accent_corner1"]}" stroke-width="3.5"/>',
        f'<polyline points="{W-cut-52},{H-2} {W-cut},{H-2} {W-2},{H-cut} {W-2},{H-cut-26}" fill="none" stroke="{t["accent_corner2"]}" stroke-width="3.5"/>',
        # Top window controls (sharp Edgerunners squares)
        f'<rect x="36" y="33" width="12" height="12" fill="{t["colors"]["magenta"]}"/>',
        f'<rect x="55" y="33" width="12" height="12" fill="{t["colors"]["yellow"]}"/>',
        f'<rect x="74" y="33" width="12" height="12" fill="{t["colors"]["green"]}"/>',
        f'<text x="104" y="44" font-family="{FONT}" font-size="14" font-weight="700" fill="{t["muted"]}">'
        f'root@emanuup  ·  nvim profile.yml  ·  tty0</text>',
        # Online pill top right
        f'<polygon points="1038,26 1144,26 1144,46 1136,52 1038,52" fill="{t["badge_bg"]}"/>',
        f'<circle cx="1056" cy="39" r="3.5" fill="{t["colors"]["green"]}">'
        f'<animate attributeName="opacity" values="1;0.3;1" dur="1.7s" repeatCount="indefinite"/>'
        f'</circle>',
        f'<text x="1098" y="43" text-anchor="middle" font-family="{FONT}" font-size="11.5" '
        f'font-weight="800" letter-spacing="1" fill="{t["badge_fg"]}">ONLINE</text>',
        # LEFT PANEL: animated particle morph hologram canvas
        f'<polygon points="34,86 452,86 452,554 434,572 34,572" fill="{t["bg"]}" stroke="{t["accent_corner2"]}" stroke-width="1.5" stroke-opacity="0.75"/>',
        f'<rect x="36" y="88" width="414" height="464" fill="url(#hgrid-{theme})" opacity="0.55"/>',
        f'<rect x="34" y="86" width="418" height="3" fill="{t["accent_corner1"]}"/>',
        # Canvas top HUD bar
        f'<text x="52" y="114" font-family="{FONT}" font-size="11.5" font-weight="700" letter-spacing="1.2" fill="{t["key"]}">HOLO_MORPH // TTY0</text>',
        f'<text x="434" y="114" text-anchor="end" font-family="{FONT}" font-size="10.5" fill="{t["muted"]}">FS/SERPENTINE</text>',
        f'<line x1="50" y1="126" x2="436" y2="126" stroke="{t["line"]}" stroke-width="1"/>',
        # Targeting reticle behind particles
        f'<circle cx="243" cy="292" r="152" fill="none" stroke="{t["line"]}" stroke-width="1" stroke-dasharray="5 6"/>',
        f'<circle cx="243" cy="292" r="118" fill="none" stroke="{t["accent_corner2"]}" stroke-width="0.8" opacity="0.28">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 243 292" to="360 243 292" dur="28s" repeatCount="indefinite"/>'
        f'</circle>',
        # Particle cloud group
        f'<g filter="url(#pglow-{theme})">',
    ]

    # Precompute color sequences per icon
    icon_colors = [t["colors"][ckey] for _, _, ckey in SEQUENCE]

    for i in range(N_POINTS):
        # Coordenadas: hold + morph + ... + back to 0
        cxs = []
        cys = []
        fills = []
        for s_idx in range(count):
            px, py = clouds[s_idx][i]
            col = icon_colors[s_idx]
            cxs.extend([fmt(px), fmt(px)])
            cys.extend([fmt(py), fmt(py)])
            fills.extend([col, col])
        # Loop back to first icon
        p0x, p0y = clouds[0][i]
        cxs.append(fmt(p0x))
        cys.append(fmt(p0y))
        fills.append(icon_colors[0])

        rad = 1.95 if (i % 5 == 0) else 1.55
        parts.append(
            f'<circle cx="{cxs[0]}" cy="{cys[0]}" r="{rad:.2f}" fill="{fills[0]}" opacity="0.92">'
            f'<animate attributeName="cx" values="{";".join(cxs)}" keyTimes="{kt}" '
            f'calcMode="spline" keySplines="{sp}" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="{";".join(cys)}" keyTimes="{kt}" '
            f'calcMode="spline" keySplines="{sp}" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="fill" values="{";".join(fills)}" keyTimes="{kt}" '
            f'calcMode="linear" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
            f"</circle>"
        )

    parts.append("</g>")

    # Bottom canvas status caption switching with each icon
    parts.append(f'<line x1="50" y1="490" x2="436" y2="490" stroke="{t["line"]}" stroke-width="1"/>')
    for s_idx, (_, label, ckey) in enumerate(SEQUENCE):
        col = t["colors"][ckey]
        t0 = s_idx * STEP_SEC / total_dur
        t1 = (s_idx * STEP_SEC + 0.18) / total_dur
        t2 = (s_idx * STEP_SEC + HOLD_SEC) / total_dur
        t3 = min((s_idx * STEP_SEC + HOLD_SEC + 0.25) / total_dur, 1.0)
        if s_idx == 0:
            init_op = "1"
            op_vals = "1;1;0;0"
            op_kt = f"0;{t2:.4f};{t3:.4f};1"
        else:
            init_op = "0"
            op_vals = "0;0;1;1;0;0"
            op_kt = f"0;{t0:.4f};{t1:.4f};{t2:.4f};{t3:.4f};1"
        parts.append(
            f'<text x="52" y="518" font-family="{FONT}" font-size="14" font-weight="800" fill="{col}" opacity="{init_op}">'
            f'&gt; [{s_idx + 1:02d}/{count:02d}] {html.escape(label)}'
            f'<animate attributeName="opacity" values="{op_vals}" keyTimes="{op_kt}" dur="{total_dur:.1f}s" repeatCount="indefinite"/>'
            f"</text>"
        )

    # Progress bar sweeping across each icon cycle
    parts.extend(
        [
            f'<rect x="52" y="532" width="384" height="5" fill="{t["line"]}"/>',
            f'<rect x="52" y="532" width="10" height="5" fill="{t["accent_corner1"]}">'
            f'<animate attributeName="width" values="0;384;0" keyTimes="0;0.96;1" '
            f'dur="{STEP_SEC:.1f}s" repeatCount="indefinite"/>'
            f"</rect>",
            f'<text x="52" y="558" font-family="{FONT}" font-size="10.5" fill="{t["muted"]}">'
            f'PTS {N_POINTS:05d} · LOOP {total_dur:.1f}s · CYBER_SWARM</text>',
        ]
    )

    # RIGHT PANEL: Vim / Neovim YAML editor view (inspired directly by macu-dev)
    parts.extend(
        [
            f'<polygon points="474,86 1146,86 1146,554 1128,572 474,572" fill="{t["panel2"]}" stroke="{t["line"]}" stroke-width="1.5"/>',
            f'<rect x="474" y="86" width="672" height="40" fill="{t["bar"]}"/>',
            f'<line x1="474" y1="126" x2="1146" y2="126" stroke="{t["line"]}" stroke-width="1"/>',
            f'<rect x="474" y="86" width="150" height="3" fill="{t["accent_corner2"]}"/>',
            f'<text x="494" y="111" font-family="{FONT}" font-size="13.5" font-weight="800" fill="{t["section"]}">profile.yml</text>',
            f'<text x="598" y="111" font-family="{FONT}" font-size="11.5" fill="{t["muted"]}">[YAML]</text>',
            f'<text x="658" y="111" font-family="{FONT}" font-size="11" fill="{t["colors"]["green"]}">● saved</text>',
            # @emanuup pill badge
            f'<polygon points="1008,94 1128,94 1128,112 1120,118 1008,118" fill="{t["badge_bg"]}"/>',
            f'<text x="1068" y="110" text-anchor="middle" font-family="{FONT}" font-size="12" '
            f'font-weight="800" fill="{t["badge_fg"]}">@emanuup</text>',
        ]
    )

    row_y = 156.0
    row_step = 21.0
    for idx, (indent, key, value) in enumerate(YAML_ROWS, 1):
        line_num = f"{idx:2d}"
        if indent == 0 and value == "":
            content = f'<tspan fill="{t["section"]}" font-weight="800">{html.escape(key)}:</tspan>'
            text_x = 528.0
        elif indent == 0:
            content = (
                f'<tspan fill="{t["section"]}" font-weight="800">{html.escape(key)}:</tspan>'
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

    # Blinking Vim block cursor at end of last line
    last_y = 156.0 + (len(YAML_ROWS) - 1) * row_step
    parts.append(
        f'<rect x="914" y="{fmt(last_y - 12)}" width="8.5" height="15" fill="{t["accent_corner1"]}">'
        f'<animate attributeName="opacity" values="1;0;1" dur="1.05s" repeatCount="indefinite"/>'
        f"</rect>"
    )

    # Subtle status bar footer (Vim airline / lualine style)
    total_lines = len(YAML_ROWS)
    parts.extend(
        [
            f'<line x1="474" y1="538" x2="1146" y2="538" stroke="{t["line"]}" stroke-width="1"/>',
            f'<polygon points="475,539 1145,539 1145,553 1127,571 475,571" fill="{t["bar"]}"/>',
            f'<polygon points="484,545 560,545 560,565 484,565" fill="{t["normal_bg"]}"/>',
            f'<text x="522" y="559" text-anchor="middle" font-family="{FONT}" font-size="11.5" '
            f'font-weight="800" fill="{t["normal_fg"]}">NORMAL</text>',
            f'<text x="574" y="559" font-family="{FONT}" font-size="12" font-weight="700" fill="{t["text"]}">profile.yml</text>',
            f'<text x="684" y="559" font-family="{FONT}" font-size="11" fill="{t["muted"]}">[utf-8] · yaml · unix</text>',
            f'<text x="1116" y="559" text-anchor="end" font-family="{FONT}" font-size="11" fill="{t["key"]}">'
            f'{total_lines}L · 100%  {total_lines}:1</text>',
            # Subtle CRT scanlines across whole card
            f'<polygon points="{outer_pts}" fill="url(#bscan-{theme})" pointer-events="none"/>',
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
