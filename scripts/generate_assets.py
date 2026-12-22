#!/usr/bin/env python3
"""
generate_assets.py - Genera los SVGs estilo terminal Linux limpia para el perfil
de GitHub de emanuup (whoami con assets/source/penguin.jpg + icono terminal).
Solo usa la biblioteca estándar de Python.

Genera:
  - assets/whoami-dark.svg & assets/whoami-light.svg
  - assets/icon-terminal.svg
"""

from __future__ import annotations

import base64
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
PENGUIN = ASSETS / "source" / "penguin.jpg"
FONT = "ui-monospace,'JetBrains Mono','Fira Code',SFMono-Regular,Menlo,Consolas,monospace"


def load_penguin_data_uri(size: int = 380) -> str:
    """Devuelve penguin.jpg optimizado como data URI base64 para incrustar en SVG."""
    if not PENGUIN.exists():
        raise FileNotFoundError(f"No se encontró la imagen: {PENGUIN}")
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "penguin.jpg"
        try:
            subprocess.run(
                [
                    "magick",
                    str(PENGUIN),
                    "-resize",
                    f"{size}x{size}^",
                    "-gravity",
                    "center",
                    "-extent",
                    f"{size}x{size}",
                    "-quality",
                    "82",
                    str(out),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            raw = out.read_bytes()
        except (FileNotFoundError, subprocess.CalledProcessError):
            raw = PENGUIN.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def whoami_svg(theme: str, penguin_uri: str) -> str:
    if theme == "dark":
        c = {
            "bg": "#0f141e",
            "panel": "#131926",
            "frame": "#2b3548",
            "border_accent": "#79c0ff",
            "border_soft": "#3a4a68",
            "dot_r": "#ff6b6b",
            "dot_y": "#f2cc60",
            "dot_g": "#56d364",
            "muted": "#8b949e",
            "text": "#c9d1d9",
            "bright": "#e6edf3",
            "prompt": "#7ee787",
            "key": "#79c0ff",
            "accent": "#a5b4fc",
            "warn": "#e3b341",
            "folder": "#79c0ff",
            "img_border": "#303b52",
        }
    else:
        c = {
            "bg": "#f6f8fa",
            "panel": "#ffffff",
            "frame": "#d0d7de",
            "border_accent": "#0969da",
            "border_soft": "#c8d1da",
            "dot_r": "#cf222e",
            "dot_y": "#bf8700",
            "dot_g": "#1a7f37",
            "muted": "#57606a",
            "text": "#24292f",
            "bright": "#1f2328",
            "prompt": "#1a7f37",
            "key": "#0969da",
            "accent": "#6639ba",
            "warn": "#9a6700",
            "folder": "#0969da",
            "img_border": "#d0d7de",
        }

    w, h = 960, 404
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
  <title id="title">Emmanuel — Software Engineering Student &amp; Linux Ricer</title>
  <desc id="desc">Tarjeta terminal limpia con la información whoami de Emmanuel e ilustración penguin.jpg.</desc>
  <defs>
    <linearGradient id="term-border-{theme}" x1="0" x2="1" y1="0" y2="1">
      <stop offset="0%" stop-color="{c['accent']}" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="{c['border_accent']}" stop-opacity="0.7"/>
    </linearGradient>
    <clipPath id="penguin-clip-{theme}">
      <rect x="691" y="132" width="200" height="200" rx="12"/>
    </clipPath>
  </defs>

  <!-- Outer rounded terminal window -->
  <rect width="{w}" height="{h}" rx="18" fill="{c['bg']}"/>
  <rect x="7" y="7" width="{w - 14}" height="{h - 14}" rx="14" fill="none" stroke="url(#term-border-{theme})" stroke-width="1.8"/>

  <!-- Top window bar -->
  <circle cx="34" cy="34" r="5.5" fill="{c['dot_r']}"/>
  <circle cx="53" cy="34" r="5.5" fill="{c['dot_y']}"/>
  <circle cx="72" cy="34" r="5.5" fill="{c['dot_g']}"/>
  <text x="98" y="39" fill="{c['muted']}" font-family="{FONT}" font-size="14.5">emanuup  ·  profile shell  ·  online</text>
  <path d="M28 57H932" stroke="{c['frame']}" stroke-width="1"/>

  <!-- Left terminal panel -->
  <rect x="28" y="76" width="596" height="296" rx="10" fill="{c['panel']}" stroke="{c['border_soft']}" stroke-width="1.4"/>

  <text x="48" y="110" fill="{c['prompt']}" font-family="{FONT}" font-size="19" font-weight="700">❯ whoami</text>
  <text x="48" y="142" font-family="{FONT}" font-size="17">
    <tspan fill="{c['bright']}" font-weight="700">emmanuel</tspan>
    <tspan dx="6" fill="{c['muted']}">—</tspan>
    <tspan dx="6" fill="{c['warn']}">Estudiante de Ing. de Software (2026)</tspan>
  </text>

  <path d="M48 160H604" stroke="{c['frame']}" stroke-width="1"/>

  <text x="48" y="188" font-family="{FONT}" font-size="14.5">
    <tspan fill="{c['muted']}">location:</tspan>
    <tspan dx="14" fill="{c['accent']}" font-weight="600">Colombia</tspan>
    <tspan dx="10" fill="{c['muted']}">·</tspan>
    <tspan dx="10" fill="{c['text']}">meta: trabajar en el extranjero</tspan>
  </text>
  <text x="48" y="214" font-family="{FONT}" font-size="14.5">
    <tspan fill="{c['muted']}">routine:</tspan>
    <tspan dx="22" fill="{c['text']}">trabajo entre semana · estudio findes</tspan>
  </text>
  <text x="48" y="240" font-family="{FONT}" font-size="14.5">
    <tspan fill="{c['muted']}">mission:</tspan>
    <tspan dx="22" fill="{c['prompt']}">absorber todo — sin límite de stack</tspan>
  </text>

  <text x="48" y="279" fill="{c['prompt']}" font-family="{FONT}" font-size="18.5" font-weight="700">❯ ls expertise/</text>
  <text x="48" y="308" font-family="{FONT}" font-size="14.5">
    <tspan fill="{c['folder']}" font-weight="600">linux-rice/</tspan>
    <tspan dx="16" fill="{c['text']}">Ubuntu + GNOME · CachyOS + Hyprland</tspan>
  </text>
  <text x="48" y="333" font-family="{FONT}" font-size="14.5">
    <tspan fill="{c['folder']}" font-weight="600">core-stack/</tspan>
    <tspan dx="16" fill="{c['text']}">Linux · Terminal · Bash · Python · Web</tspan>
  </text>
  <text x="48" y="358" font-family="{FONT}" font-size="14.5">
    <tspan fill="{c['folder']}" font-weight="600">target-role/</tspan>
    <tspan dx="8" fill="{c['text']}">IT Support · SysAdmin · Software Dev</tspan>
  </text>

  <!-- Right runtime panel with penguin.jpg -->
  <rect x="650" y="76" width="282" height="296" rx="10" fill="{c['panel']}" stroke="{c['border_soft']}" stroke-width="1.4"/>
  <text x="674" y="110" fill="{c['warn']}" font-family="{FONT}" font-size="15.5" font-weight="600">linux runtime</text>
  <circle cx="905" cy="105" r="4" fill="{c['dot_g']}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>
  </circle>

  <!-- Embedded penguin.jpg replacing the illustrated sun -->
  <rect x="687" y="128" width="208" height="208" rx="14" fill="none" stroke="{c['img_border']}" stroke-width="1.6"/>
  <image href="{penguin_uri}" x="691" y="132" width="200" height="200" preserveAspectRatio="xMidYMid slice" clip-path="url(#penguin-clip-{theme})"/>

  <text x="791" y="359" text-anchor="middle" fill="{c['muted']}" font-family="{FONT}" font-size="12.5">status: aprendiendo siempre</text>
</svg>
"""


def terminal_icon_svg() -> str:
    """Icono 48x48 limpio estilo terminal Linux para tech-stack.yaml."""
    return """<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48" role="img" aria-label="Terminal">
  <title>Terminal</title>
  <rect x="1" y="1" width="46" height="46" rx="11" fill="#161b22" stroke="#30363d" stroke-width="1.5"/>
  <path d="M13 17 L22 24 L13 31" fill="none" stroke="#7ee787" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="25" y1="31" x2="35" y2="31" stroke="#79c0ff" stroke-width="3.2" stroke-linecap="round"/>
</svg>
"""


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    penguin_uri = load_penguin_data_uri(size=400)
    for theme in ("dark", "light"):
        out = ASSETS / f"whoami-{theme}.svg"
        out.write_text(whoami_svg(theme, penguin_uri), encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size:,} bytes)")
    icon_out = ASSETS / "icon-terminal.svg"
    icon_out.write_text(terminal_icon_svg(), encoding="utf-8")
    print(f"wrote {icon_out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
