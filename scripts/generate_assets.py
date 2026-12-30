#!/usr/bin/env python3
"""
generate_assets.py - Genera los SVGs estilo manga monocromático en tinta y
trama halftone para el perfil de GitHub de emanuup (whoami con
assets/source/penguin-manga.jpg + icono terminal monocromático).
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
PENGUIN = ASSETS / "source" / "penguin-manga.jpg"
FONT = "ui-monospace,'JetBrains Mono','Fira Code',SFMono-Regular,Menlo,Consolas,monospace"


def load_penguin_data_uri(size: int = 400) -> str:
    """Devuelve penguin-manga.jpg optimizado como data URI base64."""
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
                    "-colorspace",
                    "Gray",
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
            "bg": "#080808",
            "panel": "#0f0f0f",
            "border": "#e8e8e8",
            "rule": "#303030",
            "muted": "#8c8c8c",
            "text": "#dfdfdf",
            "bright": "#ffffff",
            "prompt": "#ffffff",
            "sub": "#c9c9c9",
            "folder": "#ffffff",
            "badge_bg": "#f2f2f2",
            "badge_fg": "#080808",
            "tone": "#ffffff",
            "shadow": "#ffffff",
            "shadow_op": "0.14",
        }
    else:
        c = {
            "bg": "#f4f2ec",
            "panel": "#fbfaf6",
            "border": "#121212",
            "rule": "#c8c5ba",
            "muted": "#66645e",
            "text": "#242424",
            "bright": "#000000",
            "prompt": "#000000",
            "sub": "#3b3b3b",
            "folder": "#000000",
            "badge_bg": "#121212",
            "badge_fg": "#fbfaf6",
            "tone": "#111111",
            "shadow": "#000000",
            "shadow_op": "0.16",
        }

    w, h = 960, 412
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
  <title id="title">Emmanuel — Software Engineering Student &amp; Linux Ricer</title>
  <desc id="desc">Tarjeta terminal estilo manga monocromático con la información whoami de Emmanuel e ilustración manga del pingüino.</desc>
  <defs>
    <filter id="wink-{theme}" x="-3%" y="-3%" width="106%" height="106%">
      <feTurbulence type="fractalNoise" baseFrequency="0.034" numOctaves="2" seed="13" result="n"/>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="1.6" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
    <pattern id="wtone-{theme}" width="6" height="6" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="0.95" fill="{c['tone']}" fill-opacity="0.065"/>
      <circle cx="4.5" cy="4.5" r="0.95" fill="{c['tone']}" fill-opacity="0.065"/>
    </pattern>
    <pattern id="whatch-{theme}" width="8" height="8" patternUnits="userSpaceOnUse">
      <path d="M-2,2 l4,-4 M0,8 l8,-8 M6,10 l4,-4" stroke="{c['tone']}" stroke-opacity="0.09" stroke-width="1"/>
    </pattern>
    <clipPath id="penguin-clip-{theme}">
      <rect x="687" y="132" width="208" height="208" rx="4"/>
    </clipPath>
  </defs>

  <!-- Outer manga page frame + offset shadow -->
  <rect x="8" y="8" width="{w - 12}" height="{h - 12}" rx="6" fill="{c['shadow']}" fill-opacity="{c['shadow_op']}"/>
  <rect x="3" y="3" width="{w - 10}" height="{h - 10}" rx="6" fill="{c['bg']}"/>
  <rect x="3" y="3" width="{w - 10}" height="56" rx="6" fill="url(#wtone-{theme})"/>
  <rect x="3" y="3" width="{w - 10}" height="{h - 10}" rx="6" fill="none" stroke="{c['border']}" stroke-width="2.2" filter="url(#wink-{theme})"/>

  <!-- Top monochrome manga window bar -->
  <circle cx="34" cy="33" r="5" fill="{c['border']}"/>
  <circle cx="52" cy="33" r="5" fill="{c['muted']}" stroke="{c['border']}" stroke-width="1.2"/>
  <circle cx="70" cy="33" r="5" fill="none" stroke="{c['border']}" stroke-width="1.5"/>
  <text x="94" y="38" fill="{c['text']}" font-family="{FONT}" font-size="14" font-weight="700">emanuup  ·  profile shell  ·  online</text>
  <rect x="822" y="21" width="110" height="22" rx="2" fill="{c['badge_bg']}"/>
  <text x="877" y="36" text-anchor="middle" fill="{c['badge_fg']}" font-family="{FONT}" font-size="10.5" font-weight="800" letter-spacing="0.8">CH.01 // INK</text>
  <path d="M18 59H940" stroke="{c['border']}" stroke-width="1.5" filter="url(#wink-{theme})"/>

  <!-- Left manga panel: whoami + ls expertise -->
  <rect x="32" y="82" width="594" height="302" rx="4" fill="{c['shadow']}" fill-opacity="{c['shadow_op']}"/>
  <rect x="28" y="78" width="594" height="302" rx="4" fill="{c['panel']}"/>
  <rect x="28" y="78" width="594" height="44" fill="url(#whatch-{theme})"/>
  <rect x="28" y="78" width="594" height="302" rx="4" fill="none" stroke="{c['border']}" stroke-width="1.9" filter="url(#wink-{theme})"/>

  <text x="48" y="109" fill="{c['prompt']}" font-family="{FONT}" font-size="18.5" font-weight="800">❯ whoami</text>
  <!-- Small sketchy star doodle top-right of left panel -->
  <path d="M594 94 L596 100 L602 100 L597 104 L599 110 L594 106 L589 110 L591 104 L586 100 L592 100 Z" fill="none" stroke="{c['muted']}" stroke-width="1.2" filter="url(#wink-{theme})"/>

  <text x="48" y="146" font-family="{FONT}" font-size="16.5">
    <tspan fill="{c['bright']}" font-weight="800">emmanuel</tspan>
    <tspan dx="6" fill="{c['muted']}">—</tspan>
    <tspan dx="6" fill="{c['sub']}" font-weight="700">Estudiante de Ing. de Software (2026)</tspan>
  </text>

  <path d="M48 164H602" stroke="{c['rule']}" stroke-width="1.2" stroke-dasharray="4 3"/>

  <text x="48" y="194" font-family="{FONT}" font-size="14.5">
    <tspan fill="{c['muted']}">location:</tspan>
    <tspan dx="14" fill="{c['bright']}" font-weight="700">Colombia</tspan>
    <tspan dx="10" fill="{c['muted']}">·</tspan>
    <tspan dx="10" fill="{c['text']}">meta: trabajar en el extranjero</tspan>
  </text>
  <text x="48" y="222" font-family="{FONT}" font-size="14.5">
    <tspan fill="{c['muted']}">mission:</tspan>
    <tspan dx="22" fill="{c['bright']}" font-weight="600">absorber todo — sin límite de stack</tspan>
  </text>

  <text x="48" y="266" fill="{c['prompt']}" font-family="{FONT}" font-size="18" font-weight="800">❯ ls expertise/</text>
  <text x="48" y="296" font-family="{FONT}" font-size="13.5">
    <tspan fill="{c['folder']}" font-weight="800">linux-rice/</tspan>
    <tspan dx="18" fill="{c['text']}">Ubuntu + GNOME · CachyOS + Hyprland · Fedora + KDE</tspan>
  </text>
  <text x="48" y="321" font-family="{FONT}" font-size="13.5">
    <tspan fill="{c['folder']}" font-weight="800">core-stack/</tspan>
    <tspan dx="18" fill="{c['text']}">Linux · Terminal · Bash · Python · Web</tspan>
  </text>
  <text x="48" y="346" font-family="{FONT}" font-size="13.5">
    <tspan fill="{c['folder']}" font-weight="800">target-role/</tspan>
    <tspan dx="10" fill="{c['text']}">Software Engineer | Cybersecurity</tspan>
  </text>
  <text x="162" y="366" font-family="{FONT}" font-size="13.5" fill="{c['text']}">SysAdmin · Software Dev</text>

  <!-- Right manga panel: linux runtime with monochrome manga penguin illustration -->
  <rect x="654" y="82" width="280" height="302" rx="4" fill="{c['shadow']}" fill-opacity="{c['shadow_op']}"/>
  <rect x="650" y="78" width="280" height="302" rx="4" fill="{c['panel']}"/>
  <rect x="650" y="78" width="280" height="40" fill="url(#wtone-{theme})"/>
  <rect x="650" y="78" width="280" height="302" rx="4" fill="none" stroke="{c['border']}" stroke-width="1.9" filter="url(#wink-{theme})"/>

  <text x="672" y="105" fill="{c['bright']}" font-family="{FONT}" font-size="14" font-weight="800" letter-spacing="0.6">linux runtime</text>
  <circle cx="904" cy="100" r="4" fill="{c['border']}">
    <animate attributeName="opacity" values="1;0.3;1" dur="2.2s" repeatCount="indefinite"/>
  </circle>
  <line x1="650" y1="118" x2="930" y2="118" stroke="{c['border']}" stroke-width="1.3" filter="url(#wink-{theme})"/>

  <!-- Embedded monochrome halftone manga penguin illustration -->
  <image href="{penguin_uri}" x="687" y="132" width="208" height="208" preserveAspectRatio="xMidYMid slice" clip-path="url(#penguin-clip-{theme})"/>
  <rect x="687" y="132" width="208" height="208" rx="4" fill="none" stroke="{c['border']}" stroke-width="2" filter="url(#wink-{theme})"/>

  <text x="791" y="365" text-anchor="middle" fill="{c['muted']}" font-family="{FONT}" font-size="12">status: aprendiendo siempre</text>
</svg>
"""


def terminal_icon_svg() -> str:
    """Icono 48x48 monocromático estilo manga para tech-stack.yaml."""
    return """<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48" role="img" aria-label="Terminal">
  <title>Terminal</title>
  <rect x="4" y="4" width="42" height="42" rx="5" fill="#e8e8e8" opacity="0.22"/>
  <rect x="2" y="2" width="42" height="42" rx="5" fill="#0b0b0b" stroke="#ebebeb" stroke-width="1.8"/>
  <path d="M12 16 L21 23 L12 30" fill="none" stroke="#f5f5f5" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="24" y1="30" x2="34" y2="30" stroke="#f5f5f5" stroke-width="3.2" stroke-linecap="round"/>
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
