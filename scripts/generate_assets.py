#!/usr/bin/env python3
"""
generate_assets.py - Genera los SVGs personalizados estilo Cyberpunk: Edgerunners
y Linux Terminal para el perfil de GitHub de emanuup.
Solo usa la biblioteca estándar de Python.

Genera:
  - assets/banner-dark.svg & assets/banner-light.svg
  - assets/whoami-dark.svg & assets/whoami-light.svg
  - assets/icon-terminal.svg
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONT = "ui-monospace,'JetBrains Mono','Fira Code',SFMono-Regular,Menlo,Consolas,monospace"


def banner_svg(theme: str) -> str:
    if theme == "dark":
        c = {
            "bg1": "#07070d",
            "bg2": "#130f26",
            "bg3": "#0a1724",
            "frame": "#292942",
            "slash": "#fcee0a",
            "slash_sub": "#00f0ff",
            "title": "#fcee0a",
            "glitch_c": "#00f0ff",
            "glitch_m": "#ff0055",
            "sub": "#e6e8f2",
            "muted": "#8b92b2",
            "city_back": "#0f1021",
            "city_mid": "#15162d",
            "city_front": "#0a0a14",
            "win_y": "#fcee0a",
            "win_c": "#00f0ff",
            "win_m": "#ff0055",
            "grid": "#00f0ff",
            "grid_op": "0.18",
            "hud_bg": "#0b0c16",
            "hud_stroke": "#00f0ff",
            "prompt": "#00ff9c",
            "scan": "#ffffff",
            "scan_op": "0.035",
            "pill_bg": "#fcee0a",
            "pill_fg": "#07070d",
            "pill2_bg": "#ff0055",
            "pill2_fg": "#ffffff",
            "moon": "#ff0055",
            "moon2": "#fcee0a",
            "rain": "#00f0ff",
            "rain_op": "0.22",
        }
    else:
        c = {
            "bg1": "#f6f3e2",
            "bg2": "#efe8c5",
            "bg3": "#dceef2",
            "frame": "#141422",
            "slash": "#fcee0a",
            "slash_sub": "#008ca3",
            "title": "#0d0d17",
            "glitch_c": "#009eb8",
            "glitch_m": "#e0004d",
            "sub": "#171726",
            "muted": "#4b5169",
            "city_back": "#d4d0be",
            "city_mid": "#c2bdd1",
            "city_front": "#19192b",
            "win_y": "#fcee0a",
            "win_c": "#00f0ff",
            "win_m": "#ff2a70",
            "grid": "#007c91",
            "grid_op": "0.22",
            "hud_bg": "#fffef7",
            "hud_stroke": "#141422",
            "prompt": "#008055",
            "scan": "#000000",
            "scan_op": "0.02",
            "pill_bg": "#0d0d17",
            "pill_fg": "#fcee0a",
            "pill2_bg": "#d60049",
            "pill2_fg": "#ffffff",
            "moon": "#ff0055",
            "moon2": "#fcee0a",
            "rain": "#007c91",
            "rain_op": "0.18",
        }

    w, h = 960, 310
    cut = 28

    # Night City skyline rectangles (x, y, width, height)
    back_towers = [
        (420, 120, 44, 155),
        (472, 88, 52, 187),
        (536, 134, 38, 141),
        (586, 68, 60, 207),
        (658, 110, 46, 165),
        (716, 76, 58, 199),
        (786, 124, 42, 151),
        (840, 92, 54, 183),
        (902, 136, 48, 139),
    ]
    mid_towers = [
        (390, 165, 52, 110),
        (456, 138, 44, 137),
        (514, 150, 62, 125),
        (596, 122, 48, 153),
        (664, 146, 56, 129),
        (742, 116, 48, 159),
        (806, 152, 60, 123),
        (878, 128, 62, 147),
    ]

    city_elems = []
    for bx, by, bw, bh in back_towers:
        city_elems.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="{c["city_back"]}"/>')
    for mx, my, mw, mh in mid_towers:
        city_elems.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" fill="{c["city_mid"]}"/>')
        # Antennas / spires on taller towers
        if mh >= 135:
            ax = mx + mw // 2
            city_elems.append(f'<line x1="{ax}" y1="{my-18}" x2="{ax}" y2="{my}" stroke="{c["glitch_m"]}" stroke-width="1.5"/>')
            city_elems.append(f'<circle cx="{ax}" cy="{my-19}" r="2.2" fill="{c["win_m"]}"/>')

    # Neon windows & signs
    windows = [
        (478, 108, 14, 3, c["win_c"]), (498, 108, 10, 3, c["win_y"]),
        (478, 120, 22, 3, c["win_m"]), (596, 86, 18, 4, c["win_y"]),
        (620, 86, 12, 4, c["win_c"]), (602, 102, 26, 3, c["win_m"]),
        (728, 94, 24, 4, c["win_c"]), (728, 108, 12, 3, c["win_y"]),
        (750, 108, 14, 3, c["win_m"]), (852, 110, 22, 3, c["win_y"]),
        (526, 168, 18, 3, c["win_c"]), (550, 168, 14, 3, c["win_y"]),
        (606, 142, 26, 3, c["win_y"]), (676, 166, 20, 3, c["win_m"]),
        (754, 138, 18, 3, c["win_c"]), (820, 170, 26, 3, c["win_y"]),
        (892, 148, 22, 3, c["win_c"]), (892, 160, 14, 3, c["win_m"]),
        # Vertical neon sign strips
        (588, 118, 3, 28, c["win_m"]),
        (739, 124, 3, 34, c["win_c"]),
        (875, 134, 3, 24, c["win_y"]),
    ]
    for wx, wy, ww, wh, wc in windows:
        city_elems.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="{wc}" opacity="0.88"/>')

    # Perspective cyber floor grid
    grid_elems = []
    horizon = 248
    for gx in range(-120, 1120, 64):
        grid_elems.append(
            f'<line x1="{480 + (gx - 480) * 0.28:.1f}" y1="{horizon}" '
            f'x2="{gx}" y2="{h}" stroke="{c["grid"]}" stroke-width="1" opacity="{c["grid_op"]}"/>'
        )
    for gy in (256, 266, 279, 294):
        grid_elems.append(
            f'<line x1="0" y1="{gy}" x2="{w}" y2="{gy}" '
            f'stroke="{c["grid"]}" stroke-width="1" opacity="{c["grid_op"]}"/>'
        )

    # Diagonal neon rain streaks (subtle)
    rain_elems = []
    rain_coords = [
        (460, 18, 60), (540, 42, 74), (625, 12, 66), (705, 50, 56),
        (780, 24, 72), (860, 10, 64), (920, 45, 52),
    ]
    for idx, (rx, ry, rl) in enumerate(rain_coords):
        dur = 1.6 + (idx % 3) * 0.55
        rain_elems.append(
            f'<line x1="{rx}" y1="{ry}" x2="{rx - 14}" y2="{ry + rl}" '
            f'stroke="{c["rain"]}" stroke-width="1.2" opacity="{c["rain_op"]}">'
            f'<animate attributeName="opacity" values="{c["rain_op"]};0.04;{c["rain_op"]}" '
            f'dur="{dur:.2f}s" repeatCount="indefinite"/>'
            f'</line>'
        )

    frame_pts = f"{cut},2 {w-2},2 {w-2},{h-cut} {w-cut},{h-2} 2,{h-2} 2,{cut}"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
  <title id="title">emanuup — Cyberpunk Edgerunners Linux Terminal Banner</title>
  <desc id="desc">Banner estilo Cyberpunk Edgerunners con skyline nocturno, grid cibernético y telemetría Linux de Emmanuel.</desc>
  <defs>
    <clipPath id="clip-{theme}">
      <polygon points="{frame_pts}"/>
    </clipPath>
    <linearGradient id="sky-{theme}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{c['bg1']}"/>
      <stop offset="55%" stop-color="{c['bg2']}"/>
      <stop offset="100%" stop-color="{c['bg3']}"/>
    </linearGradient>
    <linearGradient id="sun-{theme}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{c['moon2']}"/>
      <stop offset="100%" stop-color="{c['moon']}"/>
    </linearGradient>
    <linearGradient id="scanbar-{theme}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{c['glitch_c']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{c['glitch_c']}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{c['glitch_c']}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="scanlines-{theme}" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="{c['scan']}" fill-opacity="{c['scan_op']}"/>
    </pattern>
    <filter id="neon-{theme}" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="2.6" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <g clip-path="url(#clip-{theme})">
    <!-- Background gradient -->
    <rect width="{w}" height="{h}" fill="url(#sky-{theme})"/>

    <!-- Edgerunners segmented cyber sun behind skyline -->
    <g opacity="{'0.88' if theme == 'dark' else '0.68'}">
      <circle cx="718" cy="142" r="76" fill="url(#sun-{theme})"/>
      <rect x="630" y="136" width="176" height="5" fill="{c['bg2']}"/>
      <rect x="630" y="150" width="176" height="6" fill="{c['bg2']}"/>
      <rect x="630" y="166" width="176" height="7" fill="{c['bg2']}"/>
      <rect x="630" y="184" width="176" height="9" fill="{c['bg2']}"/>
    </g>

    <!-- Diagonal neon rain -->
    {''.join(rain_elems)}

    <!-- Night City skyline -->
    {''.join(city_elems)}

    <!-- Foreground dark base + cyber floor grid -->
    <rect x="0" y="{horizon}" width="{w}" height="{h - horizon}" fill="{c['city_front']}" opacity="{'0.92' if theme == 'dark' else '0.16'}"/>
    {''.join(grid_elems)}
    <line x1="0" y1="{horizon}" x2="{w}" y2="{horizon}" stroke="{c['glitch_m']}" stroke-width="1.5" opacity="0.65"/>

    <!-- Signature Edgerunners diagonal hazard slash -->
    <polygon points="0,0 500,0 388,310 0,310" fill="{c['bg1']}" opacity="{'0.9' if theme == 'dark' else '0.88'}"/>
    <polygon points="494,0 508,0 396,310 382,310" fill="{c['slash']}"/>
    <polygon points="512,0 518,0 406,310 400,310" fill="{c['slash_sub']}"/>

    <!-- Hazard stripes top-left -->
    <g fill="{c['slash']}" opacity="0.9">
      <polygon points="34,18 46,18 38,30 26,30"/>
      <polygon points="52,18 64,18 56,30 44,30"/>
      <polygon points="70,18 82,18 74,30 62,30"/>
    </g>
    <text x="94" y="29" font-family="{FONT}" font-size="11.5" font-weight="700" letter-spacing="1.8" fill="{c['muted']}">NIGHT_CITY // NODE_CO-01</text>

    <!-- Top status pills -->
    <polygon points="738,16 846,16 846,34 838,40 738,40" fill="{c['pill_bg']}"/>
    <text x="792" y="32" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="800" letter-spacing="1" fill="{c['pill_fg']}">LINUX_RICER</text>
    <polygon points="854,16 942,16 942,34 934,40 854,40" fill="{c['pill2_bg']}"/>
    <text x="898" y="32" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="800" letter-spacing="1" fill="{c['pill2_fg']}">NET_ON</text>

    <!-- Terminal prompt line -->
    <text x="38" y="76" font-family="{FONT}" font-size="14" font-weight="700" fill="{c['prompt']}">root@emanuup:~#</text>
    <text x="172" y="76" font-family="{FONT}" font-size="14" fill="{c['sub']}">./boot_profile --edgerunners</text>
    <rect x="411" y="62" width="9" height="16" fill="{c['glitch_c']}">
      <animate attributeName="opacity" values="1;0;1" dur="1.05s" repeatCount="indefinite"/>
    </rect>

    <!-- Chromatic aberration glitch title -->
    <text x="41" y="156" font-family="{FONT}" font-size="76" font-weight="900" letter-spacing="6" fill="{c['glitch_m']}" opacity="0.72">EMANUUP</text>
    <text x="35" y="150" font-family="{FONT}" font-size="76" font-weight="900" letter-spacing="6" fill="{c['glitch_c']}" opacity="0.78">EMANUUP</text>
    <text x="38" y="153" font-family="{FONT}" font-size="76" font-weight="900" letter-spacing="6" fill="{c['title']}">EMANUUP</text>

    <!-- Glitch accent bars -->
    <rect x="38" y="166" width="212" height="4" fill="{c['slash']}"/>
    <rect x="256" y="166" width="68" height="4" fill="{c['glitch_c']}"/>
    <rect x="330" y="166" width="20" height="4" fill="{c['glitch_m']}"/>

    <!-- Subtitle -->
    <text x="38" y="198" font-family="{FONT}" font-size="14" font-weight="700" fill="{c['sub']}">Emmanuel Martínez · Software Eng.</text>
    <text x="38" y="220" font-family="{FONT}" font-size="12" fill="{c['muted']}">CachyOS/Hyprland · Ubuntu/GNOME · IT</text>

    <!-- Bottom-left quote / protocol status -->
    <rect x="38" y="246" width="322" height="40" fill="{c['hud_bg']}" stroke="{c['hud_stroke']}" stroke-width="1.2" opacity="0.92"/>
    <rect x="38" y="246" width="5" height="40" fill="{c['glitch_m']}"/>
    <circle cx="57" cy="266" r="4" fill="#00ff9c">
      <animate attributeName="opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite"/>
    </circle>
    <text x="70" y="263" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{c['glitch_c']}">SIGNAL: STABLE  ·  NODE: ACTIVE</text>
    <text x="70" y="278" font-family="{FONT}" font-size="10.5" fill="{c['muted']}">la conciencia también es un protocolo</text>

    <!-- Right-side compact neofetch-style HUD card -->
    <g transform="translate(690, 178)">
      <polygon points="14,0 246,0 246,102 232,116 0,116 0,14" fill="{c['hud_bg']}" fill-opacity="0.92" stroke="{c['hud_stroke']}" stroke-width="1.4"/>
      <rect x="14" y="0" width="90" height="3" fill="{c['slash']}"/>
      <text x="16" y="24" font-family="{FONT}" font-size="11" font-weight="800" fill="{c['slash'] if theme == 'dark' else c['glitch_m']}">fastfetch // sys</text>
      <line x1="16" y1="32" x2="230" y2="32" stroke="{c['frame']}" stroke-width="1"/>
      <text x="16" y="51" font-family="{FONT}" font-size="11" fill="{c['glitch_c']}">OS:</text>
      <text x="64" y="51" font-family="{FONT}" font-size="11" fill="{c['sub']}">CachyOS / Ubuntu</text>
      <text x="16" y="69" font-family="{FONT}" font-size="11" fill="{c['glitch_c']}">WM:</text>
      <text x="64" y="69" font-family="{FONT}" font-size="11" fill="{c['sub']}">Hyprland / GNOME</text>
      <text x="16" y="87" font-family="{FONT}" font-size="11" fill="{c['glitch_c']}">SH:</text>
      <text x="64" y="87" font-family="{FONT}" font-size="11" fill="{c['sub']}">bash / linux tty</text>
      <text x="16" y="105" font-family="{FONT}" font-size="11" fill="{c['glitch_c']}">LOC:</text>
      <text x="64" y="105" font-family="{FONT}" font-size="11" fill="{c['sub']}">Colombia [CO]</text>
    </g>

    <!-- Animated subtle HUD scanner bar -->
    <rect x="0" y="-40" width="{w}" height="32" fill="url(#scanbar-{theme})" pointer-events="none">
      <animate attributeName="y" values="-40;{h + 40}" dur="5.8s" repeatCount="indefinite"/>
    </rect>

    <!-- CRT scanlines -->
    <rect width="{w}" height="{h}" fill="url(#scanlines-{theme})" pointer-events="none"/>
  </g>

  <!-- Outer chamfered border -->
  <polygon points="{frame_pts}" fill="none" stroke="{c['frame']}" stroke-width="2.5"/>
  <polyline points="2,{cut+22} 2,{cut} {cut},2 {cut+48},2" fill="none" stroke="{c['slash']}" stroke-width="3.5"/>
  <polyline points="{w-cut-48},{h-2} {w-cut},{h-2} {w-2},{h-cut} {w-2},{h-cut-22}" fill="none" stroke="{c['glitch_c']}" stroke-width="3.5"/>
</svg>
"""


def whoami_svg(theme: str) -> str:
    if theme == "dark":
        c = {
            "bg": "#0b0b12",
            "panel": "#11121f",
            "inner": "#161728",
            "border": "#2a2b46",
            "yellow": "#fcee0a",
            "cyan": "#00f0ff",
            "magenta": "#ff0055",
            "green": "#00ff9c",
            "text": "#e6e8f2",
            "muted": "#8e95b5",
            "scan": "#ffffff",
            "scan_op": "0.024",
            "badge_fg": "#09090f",
        }
    else:
        c = {
            "bg": "#f5f3e6",
            "panel": "#fffef7",
            "inner": "#f8f6eb",
            "border": "#19192a",
            "yellow": "#9e8200",
            "cyan": "#007c91",
            "magenta": "#d60049",
            "green": "#007f55",
            "text": "#12121e",
            "muted": "#4c536b",
            "scan": "#000000",
            "scan_op": "0.018",
            "badge_fg": "#ffffff",
        }

    w, h = 960, 424
    cut = 22
    outer_pts = f"{cut},2 {w-2},2 {w-2},{h-cut} {w-cut},{h-2} 2,{h-2} 2,{cut}"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
  <title id="title">Emmanuel — Software Engineering Student &amp; Linux Ricer</title>
  <desc id="desc">Tarjeta terminal estilo Cyberpunk Edgerunners con la información de whoami de Emmanuel.</desc>
  <defs>
    <linearGradient id="edge-grad-{theme}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{'#fcee0a' if theme == 'dark' else '#b89600'}"/>
      <stop offset="50%" stop-color="{c['cyan']}"/>
      <stop offset="100%" stop-color="{c['magenta']}"/>
    </linearGradient>
    <linearGradient id="core-sun-{theme}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#fcee0a"/>
      <stop offset="100%" stop-color="#ff0055"/>
    </linearGradient>
    <pattern id="wscan-{theme}" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="{c['scan']}" fill-opacity="{c['scan_op']}"/>
    </pattern>
    <filter id="wglow-{theme}" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <!-- Outer shell -->
  <polygon points="{outer_pts}" fill="{c['bg']}" stroke="{c['border']}" stroke-width="2"/>
  <polyline points="2,{cut+20} 2,{cut} {cut},2 {cut+40},2" fill="none" stroke="{'#fcee0a' if theme == 'dark' else c['magenta']}" stroke-width="3"/>
  <polyline points="{w-cut-40},{h-2} {w-cut},{h-2} {w-2},{h-cut} {w-2},{h-cut-20}" fill="none" stroke="{c['cyan']}" stroke-width="3"/>

  <!-- Window top bar -->
  <rect x="28" y="24" width="12" height="12" fill="{c['magenta']}"/>
  <rect x="46" y="24" width="12" height="12" fill="{'#fcee0a' if theme == 'dark' else '#e0bd00'}"/>
  <rect x="64" y="24" width="12" height="12" fill="{c['green']}"/>
  <text x="92" y="34" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{c['muted']}">root@emanuup  ·  netrunner-tty0  ·  signal: stable</text>
  <polygon points="826,18 932,18 932,36 924,42 826,42" fill="{'#fcee0a' if theme == 'dark' else '#11111c'}"/>
  <text x="879" y="34" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="800" letter-spacing="1" fill="{'#09090f' if theme == 'dark' else '#fcee0a'}">UID:1000</text>
  <line x1="26" y1="54" x2="934" y2="54" stroke="{c['border']}" stroke-width="1"/>
  <line x1="26" y1="54" x2="210" y2="54" stroke="{c['cyan']}" stroke-width="2"/>

  <!-- Left panel: whoami + ls expertise -->
  <polygon points="28,74 624,74 624,376 606,394 28,394" fill="{c['panel']}" stroke="{c['cyan']}" stroke-width="1.4" stroke-opacity="0.7"/>
  <rect x="28" y="74" width="5" height="320" fill="{'#fcee0a' if theme == 'dark' else c['magenta']}"/>

  <text x="48" y="106" font-family="{FONT}" font-size="17" font-weight="800" fill="{c['green']}">❯ whoami</text>
  <text x="48" y="136" font-family="{FONT}" font-size="16" font-weight="700" fill="{c['text']}">emmanuel</text>
  <text x="136" y="136" font-family="{FONT}" font-size="16" fill="{c['muted']}">—</text>
  <text x="158" y="136" font-family="{FONT}" font-size="15.5" font-weight="700" fill="{c['yellow']}">Estudiante de Ing. de Software (técnico, 2026)</text>

  <line x1="48" y1="154" x2="604" y2="154" stroke="{c['border']}" stroke-width="1"/>

  <text x="48" y="182" font-family="{FONT}" font-size="13.5" fill="{c['cyan']}">location:</text>
  <text x="152" y="182" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{c['text']}">Colombia</text>
  <text x="236" y="182" font-family="{FONT}" font-size="13.5" fill="{c['muted']}">·</text>
  <text x="252" y="182" font-family="{FONT}" font-size="13.5" fill="{c['magenta']}">meta: vivir y trabajar en el extranjero</text>

  <text x="48" y="209" font-family="{FONT}" font-size="13.5" fill="{c['cyan']}">routine:</text>
  <text x="152" y="209" font-family="{FONT}" font-size="13.5" fill="{c['text']}">trabajo entre semana · estudio los fines de semana</text>

  <text x="48" y="236" font-family="{FONT}" font-size="13.5" fill="{c['cyan']}">mode:</text>
  <text x="152" y="236" font-family="{FONT}" font-size="13.5" fill="{c['text']}">personalización de escritorio Linux (ricing)</text>

  <text x="48" y="263" font-family="{FONT}" font-size="13.5" fill="{c['cyan']}">mission:</text>
  <text x="152" y="263" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{c['green']}">absorber todo — sin límite de stack</text>

  <text x="48" y="302" font-family="{FONT}" font-size="17" font-weight="800" fill="{c['green']}">❯ ls -1 expertise/</text>
  <text x="48" y="330" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{c['magenta']}">linux-rice/</text>
  <text x="180" y="330" font-family="{FONT}" font-size="13.5" fill="{c['text']}">Ubuntu + GNOME  ·  CachyOS + Hyprland</text>
  <text x="48" y="355" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{c['magenta']}">core-stack/</text>
  <text x="180" y="355" font-family="{FONT}" font-size="13.5" fill="{c['text']}">Linux · Terminal · Bash · Python · HTML · CSS · JS</text>
  <text x="48" y="380" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{c['magenta']}">target-role/</text>
  <text x="180" y="380" font-family="{FONT}" font-size="13.5" fill="{c['text']}">IT Support · SysAdmin · Software Dev</text>

  <!-- Right panel: Edgerunners runtime visor -->
  <polygon points="650,74 932,74 932,376 914,394 650,394" fill="{c['panel']}" stroke="{c['magenta']}" stroke-width="1.4" stroke-opacity="0.8"/>
  <rect x="650" y="74" width="282" height="4" fill="{c['cyan']}"/>
  <text x="670" y="104" font-family="{FONT}" font-size="13" font-weight="800" letter-spacing="1.2" fill="{c['yellow']}">EDGERUNNERS.SYS</text>
  <circle cx="904" cy="100" r="4.5" fill="{c['green']}">
    <animate attributeName="opacity" values="1;0.3;1" dur="1.7s" repeatCount="indefinite"/>
  </circle>

  <!-- Cyber sun + targeting reticle -->
  <circle cx="791" cy="204" r="76" fill="none" stroke="{c['cyan']}" stroke-width="1" stroke-dasharray="6 5" opacity="0.55">
    <animateTransform attributeName="transform" type="rotate" from="0 791 204" to="360 791 204" dur="22s" repeatCount="indefinite"/>
  </circle>
  <circle cx="791" cy="204" r="56" fill="url(#core-sun-{theme})" opacity="0.95"/>
  <rect x="720" y="196" width="142" height="5" fill="{c['panel']}"/>
  <rect x="720" y="210" width="142" height="6" fill="{c['panel']}"/>
  <rect x="720" y="225" width="142" height="7" fill="{c['panel']}"/>
  <rect x="720" y="242" width="142" height="9" fill="{c['panel']}"/>

  <!-- Pulse wave lines -->
  <path d="M674 282 C712 252, 746 306, 785 276 S860 250, 908 282" fill="none" stroke="{c['cyan']}" stroke-width="2.6" filter="url(#wglow-{theme})"/>
  <path d="M674 298 C716 270, 748 320, 790 292 S862 272, 908 300" fill="none" stroke="{'#fcee0a' if theme == 'dark' else c['magenta']}" stroke-width="2" opacity="0.9"/>

  <!-- Mini terminal readout inside right panel -->
  <rect x="670" y="320" width="242" height="56" fill="{c['inner']}" stroke="{c['border']}" stroke-width="1"/>
  <text x="682" y="340" font-family="{FONT}" font-size="11" font-weight="700" fill="{c['green']}">[conectando a la red...]</text>
  <text x="682" y="356" font-family="{FONT}" font-size="11" fill="{c['cyan']}">señal estable — nodo activo</text>
  <text x="682" y="370" font-family="{FONT}" font-size="9.5" fill="{c['muted']}">protocol: conscious_node_v2.6</text>

  <!-- CRT Scanlines overlay -->
  <polygon points="{outer_pts}" fill="url(#wscan-{theme})" pointer-events="none"/>
</svg>
"""


def terminal_icon_svg() -> str:
    """Icono 48x48 estilo skillicons.dev en estética Cyberpunk: Edgerunners."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48" role="img" aria-label="Terminal">
  <title>Terminal</title>
  <rect x="1" y="1" width="46" height="46" rx="11" fill="#0d0d16" stroke="#fcee0a" stroke-width="2"/>
  <path d="M12 16 L22 24 L12 32" fill="none" stroke="#00f0ff" stroke-width="3.6" stroke-linecap="square" stroke-linejoin="miter"/>
  <rect x="24" y="29" width="13" height="3.6" fill="#fcee0a"/>
  <circle cx="38" cy="11" r="2.2" fill="#ff0055"/>
</svg>
"""


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        (ASSETS / f"banner-{theme}.svg").write_text(banner_svg(theme), encoding="utf-8")
        print(f"wrote assets/banner-{theme}.svg")
        (ASSETS / f"whoami-{theme}.svg").write_text(whoami_svg(theme), encoding="utf-8")
        print(f"wrote assets/whoami-{theme}.svg")
    (ASSETS / "icon-terminal.svg").write_text(terminal_icon_svg(), encoding="utf-8")
    print("wrote assets/icon-terminal.svg")


if __name__ == "__main__":
    main()
