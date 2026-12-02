"""Generates the animated SVGs for the TITANBGG profile README.

All animation is SMIL/CSS inside the SVG, so it plays when GitHub serves the
file through an <img> tag (no JavaScript involved).
"""
import sys
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "assets")
OUT.mkdir(parents=True, exist_ok=True)

SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Fira Code', Consolas, 'DejaVu Sans Mono', Menlo, monospace"

C = dict(
    bg="#0d1117", panel="#111827", line="#1f2937", border="#30363d",
    text="#e6edf3", muted="#9ca3af", cyan="#22d3ee", violet="#a78bfa",
    pink="#f472b6", green="#34d399", amber="#fbbf24", orange="#fb923c",
    red="#ef4444",
)


def write(name, body):
    (OUT / name).write_text(body, encoding="utf-8")
    print("wrote", OUT / name)


# --------------------------------------------------------------------------- #
# Header banner
# --------------------------------------------------------------------------- #
def header():
    W, H = 1000, 270
    layers = [
        (650, [75, 125, 175, 225]),
        (745, [55, 100, 145, 190, 235]),
        (840, [75, 125, 175, 225]),
        (930, [120, 180]),
    ]
    edges, flows, nodes = [], [], []
    k = 0
    for (x1, ys1), (x2, ys2) in zip(layers, layers[1:]):
        for y1 in ys1:
            for y2 in ys2:
                edges.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')
                dur = 1.6 + (k * 0.37) % 1.6
                delay = (k * 0.29) % 2.5
                col = C["cyan"] if k % 3 else C["violet"]
                flows.append(
                    f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" '
                    f'pathLength="100" stroke-dasharray="8 92" stroke-dashoffset="100">'
                    f'<animate attributeName="stroke-dashoffset" values="100;0" dur="{dur:.2f}s" '
                    f'begin="{delay:.2f}s" repeatCount="indefinite"/></line>'
                )
                k += 1
    j = 0
    for x, ys in layers:
        for y in ys:
            d = (j * 0.41) % 2.4
            nodes.append(
                f'<circle cx="{x}" cy="{y}" r="7" fill="{C["bg"]}" stroke="{C["cyan"]}" stroke-width="1.6"/>'
                f'<circle cx="{x}" cy="{y}" r="3.2" fill="{C["cyan"]}">'
                f'<animate attributeName="opacity" values="0.25;1;0.25" dur="2.4s" begin="{d:.2f}s" repeatCount="indefinite"/></circle>'
                f'<circle cx="{x}" cy="{y}" r="7" fill="none" stroke="{C["cyan"]}">'
                f'<animate attributeName="r" values="7;15" dur="2.4s" begin="{d:.2f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0.6;0" dur="2.4s" begin="{d:.2f}s" repeatCount="indefinite"/></circle>'
            )
            j += 1

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Ali Nebi ER - Applied AI engineer">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0b1020"/><stop offset="0.6" stop-color="#0f172a"/><stop offset="1" stop-color="#140f2a"/>
    </linearGradient>
    <linearGradient id="name" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{C["cyan"]}"/><stop offset="1" stop-color="{C["violet"]}"/>
    </linearGradient>
    <linearGradient id="scan" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{C["cyan"]}" stop-opacity="0"/>
      <stop offset="0.5" stop-color="{C["cyan"]}" stop-opacity="0.16"/>
      <stop offset="1" stop-color="{C["cyan"]}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="#1e293b" stroke-width="1"/>
    </pattern>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <rect width="{W}" height="{H}" fill="url(#grid)" opacity="0.55"/>

    <!-- neural network -->
    <g stroke="#1e293b" stroke-width="1.2">{''.join(edges)}</g>
    <g stroke-width="2" stroke-linecap="round" fill="none">{''.join(flows)}</g>
    <g>{''.join(nodes)}</g>

    <!-- text -->
    <text x="56" y="58" font-family="{MONO}" font-size="16" fill="{C["cyan"]}">&gt; hello world, I'm</text>
    <text x="56" y="140" font-family="{SANS}" font-size="56" font-weight="800" fill="url(#name)">Ali Nebi ER</text>
    <text x="58" y="184" font-family="{SANS}" font-size="20" fill="{C["text"]}">Applied AI · Computer Vision · Multimodal Deep Learning</text>
    <text x="58" y="218" font-family="{MONO}" font-size="13.5" fill="{C["muted"]}">CompEng @ Fırat University  ·  Best Thesis Award  ·  TEKNOFEST finalist</text>

    <!-- YOLO-style detection box around the name -->
    <g fill="none" stroke="{C["green"]}" stroke-width="2">
      <rect x="44" y="92" width="340" height="64" rx="3" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100">
        <animate attributeName="stroke-dashoffset" values="100;0;0;100" keyTimes="0;0.2;0.85;1" dur="7s" begin="0.4s" repeatCount="indefinite"/>
      </rect>
    </g>
    <g opacity="0">
      <animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.18;0.24;0.85;1" dur="7s" begin="0.4s" repeatCount="indefinite"/>
      <rect x="44" y="72" width="156" height="20" fill="{C["green"]}"/>
      <text x="52" y="86.5" font-family="{MONO}" font-size="12.5" font-weight="700" fill="#052e1c">ai_engineer 0.98</text>
    </g>

    <!-- scanning sweep -->
    <rect x="-160" y="0" width="160" height="{H}" fill="url(#scan)">
      <animate attributeName="x" values="-160;{W}" dur="5.5s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="{C["border"]}"/>
</svg>
'''
    write("header.svg", svg)


# --------------------------------------------------------------------------- #
# Terminal "about me"
# --------------------------------------------------------------------------- #
def terminal():
    W = 1000
    CH = 9.0           # approx monospace advance at 15px
    LH = 27
    x0, y = 40, 86
    t = 0.6
    script = [
        ("cmd", "whoami"),
        ("out", [("Ali Nebi ER", C["text"]), ("  ·  final-year Computer Engineering @ Fırat University", C["muted"])]),
        ("cmd", "cat focus.txt"),
        ("out", [("applied AI · computer vision · multimodal deep learning", C["text"])]),
        ("out", [("medical imaging · autonomous systems · agricultural tech", C["muted"])]),
        ("cmd", "./now_building.sh"),
        ("out", [("[+] ", C["green"]), ("open-source LLM gateway with a Turkish semantic cache", C["text"])]),
        ("out", [("[+] ", C["green"]), ("open-sourcing SağlıkCebim, my graduation thesis", C["text"])]),
        ("out", [("[+] ", C["green"]), ("YTU YODA autonomous vehicle team · TEKNOFEST Robotaksi", C["text"])]),
        ("cmd", "history | head -1"),
        ("out", [("built my first computer from discarded parts. 17 TÜBİTAK projects later, still tinkering.", C["violet"])]),
    ]
    parts, clips = [], []
    for i, (kind, val) in enumerate(script):
        if kind == "cmd":
            parts.append(
                f'<text x="{x0}" y="{y}" fill="{C["green"]}" opacity="0">$<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></text>'
            )
            cx = x0 + 18
            n = len(val)
            widths = ";".join(str(round(c * CH, 1)) for c in range(n + 1)) + ";900"
            dur = 0.07 * (n + 1)
            clips.append(
                f'<clipPath id="c{i}"><rect x="{cx - 1}" y="{y - 18}" height="26" width="0">'
                f'<animate attributeName="width" values="{widths}" calcMode="discrete" dur="{dur:.2f}s" begin="{t:.2f}s" fill="freeze"/></rect></clipPath>'
            )
            parts.append(f'<text x="{cx}" y="{y}" fill="{C["cyan"]}" clip-path="url(#c{i})">{escape(val)}</text>')
            t += dur + 0.35
        else:
            spans = "".join(f'<tspan fill="{col}">{escape(s)}</tspan>' for s, col in val)
            parts.append(
                f'<text x="{x0}" y="{y}" opacity="0">{spans}<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></text>'
            )
            t += 0.22
        y += LH
    t += 0.2
    parts.append(
        f'<text x="{x0}" y="{y}" fill="{C["green"]}" opacity="0">$<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></text>'
        f'<rect x="{x0 + 18}" y="{y - 15}" width="9" height="18" fill="{C["cyan"]}" opacity="0">'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" begin="{t:.2f}s" repeatCount="indefinite"/></rect>'
    )
    H = y + 34
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="About me terminal">
  <defs>{''.join(clips)}</defs>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="#0b0f17" stroke="{C["border"]}"/>
  <path d="M0.5 14.5a14 14 0 0 1 14-14h{W-29}a14 14 0 0 1 14 14v25h-{W-1}z" fill="#161b22"/>
  <line x1="1" y1="40" x2="{W-1}" y2="40" stroke="{C["border"]}"/>
  <circle cx="24" cy="20" r="6.5" fill="#ff5f57"/><circle cx="46" cy="20" r="6.5" fill="#febc2e"/><circle cx="68" cy="20" r="6.5" fill="#28c840"/>
  <text x="{W/2}" y="25" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{C["muted"]}">ali@titan: ~</text>
  <g font-family="{MONO}" font-size="15" xml:space="preserve">{''.join(parts)}</g>
</svg>
'''
    write("terminal.svg", svg)


# --------------------------------------------------------------------------- #
# Project cards
# --------------------------------------------------------------------------- #
def card(slug, title, accent, accent2, lines, badge, tags, visual):
    W, H = 480, 220
    desc = "".join(
        f'<text x="168" y="{80 + i * 19}" font-family="{SANS}" font-size="12.5" fill="{C["muted"]}">{escape(l)}</text>'
        for i, l in enumerate(lines)
    )
    bw = len(badge) * 7.2 + 18
    tx, pills = 168, []
    for tg in tags:
        w = len(tg) * 6.7 + 16
        pills.append(
            f'<rect x="{tx}" y="172" width="{w:.0f}" height="22" rx="11" fill="#0b1220" stroke="{C["border"]}"/>'
            f'<text x="{tx + w / 2:.1f}" y="187" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{C["text"]}">{escape(tg)}</text>'
        )
        tx += w + 6
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}">
  <defs>
    <linearGradient id="cbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#111827"/><stop offset="1" stop-color="#0b1020"/></linearGradient>
    <linearGradient id="acc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{accent}"/><stop offset="1" stop-color="{accent2}"/></linearGradient>
    <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{accent}" stop-opacity="0.22"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
    <clipPath id="vis"><rect x="12" y="12" width="140" height="196" rx="10"/></clipPath>
  </defs>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="url(#cbg)" stroke="{C["border"]}"/>
  <rect x="0.5" y="18" width="3" height="{H-36}" rx="1.5" fill="url(#acc)"/>
  <rect x="12" y="12" width="140" height="196" rx="10" fill="#0a0f1a" stroke="#1f2937"/>
  <circle cx="82" cy="110" r="80" fill="url(#glow)"/>
  <g clip-path="url(#vis)">{visual}</g>
  <text x="168" y="48" font-family="{SANS}" font-size="20" font-weight="700" fill="{C["text"]}">{escape(title)}</text>
  {desc}
  <rect x="168" y="{80 + len(lines) * 19 - 6}" width="{bw:.0f}" height="20" rx="4" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-opacity="0.6"/>
  <text x="{168 + 9}" y="{80 + len(lines) * 19 + 8}" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{accent}">{escape(badge)}</text>
  {''.join(pills)}
</svg>
'''
    write(f"card-{slug}.svg", svg)


def v_saglik():
    ecg = "M14 118 H48 L54 118 L60 104 L66 118 L74 118 L80 64 L88 160 L95 98 L101 118 L112 118 L118 110 L126 118 H152"
    return f'''
    <g fill="none" stroke-linejoin="round" stroke-linecap="round">
      <path d="{ecg}" stroke="#3b1d2e" stroke-width="2"/>
      <path d="{ecg}" stroke="{C["pink"]}" stroke-width="2.6" pathLength="100" stroke-dasharray="34 66" stroke-dashoffset="100">
        <animate attributeName="stroke-dashoffset" values="100;0" dur="1.8s" repeatCount="indefinite"/>
      </path>
    </g>
    <circle r="4" fill="#fff"><animateMotion dur="1.8s" repeatCount="indefinite" path="{ecg}"/></circle>
    <g transform="translate(66 34)" fill="{C["pink"]}">
      <rect x="6" y="0" width="8" height="20" rx="2"/><rect x="0" y="6" width="20" height="8" rx="2"/>
      <animateTransform attributeName="transform" type="scale" additive="sum" values="1;1.12;1" dur="0.9s" repeatCount="indefinite"/>
    </g>
    <text x="82" y="190" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{C["muted"]}">clinical · TR</text>'''


def v_xray():
    return f'''
    <defs><radialGradient id="cam" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#ef4444" stop-opacity="0.95"/><stop offset="0.45" stop-color="#f59e0b" stop-opacity="0.6"/>
      <stop offset="1" stop-color="#f59e0b" stop-opacity="0"/></radialGradient></defs>
    <line x1="82" y1="40" x2="82" y2="180" stroke="#1e3a4a" stroke-width="5" stroke-dasharray="6 3"/>
    <path d="M76 52 C46 54 36 100 38 150 C40 172 62 176 76 164 Z" fill="#0e2a35" stroke="{C["cyan"]}" stroke-opacity="0.7" stroke-width="1.6"/>
    <path d="M88 52 C118 54 128 100 126 150 C124 172 102 176 88 164 Z" fill="#0e2a35" stroke="{C["cyan"]}" stroke-opacity="0.7" stroke-width="1.6"/>
    <circle cx="106" cy="128" r="24" fill="url(#cam)">
      <animate attributeName="opacity" values="0.15;0.95;0.15" dur="2.6s" repeatCount="indefinite"/>
    </circle>
    <rect x="20" y="40" width="124" height="2" fill="{C["cyan"]}" opacity="0.9">
      <animate attributeName="y" values="40;178;40" dur="3.2s" repeatCount="indefinite"/>
    </rect>
    <text x="82" y="200" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{C["muted"]}">Grad-CAM</text>'''


def v_agro():
    return f'''
    <path d="M26 176 Q24 76 136 46 Q144 158 26 176 Z" fill="#0f2e22" stroke="{C["green"]}" stroke-width="1.8"/>
    <path d="M26 176 Q78 116 136 46" fill="none" stroke="{C["green"]}" stroke-opacity="0.6" stroke-width="1.4"/>
    <path d="M60 140 L52 112 M78 120 L74 88 M96 100 L98 72 M70 130 L96 136 M88 112 L114 112" stroke="{C["green"]}" stroke-opacity="0.35" stroke-width="1.1"/>
    <circle cx="92" cy="128" r="6" fill="#a16207"/><circle cx="80" cy="140" r="4" fill="#854d0e"/><circle cx="102" cy="140" r="3" fill="#a16207"/>
    <rect x="68" y="114" width="44" height="38" fill="none" stroke="{C["amber"]}" stroke-width="2" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100">
      <animate attributeName="stroke-dashoffset" values="100;100;0;0;100" keyTimes="0;0.1;0.35;0.9;1" dur="3.6s" repeatCount="indefinite"/>
    </rect>
    <g opacity="0">
      <animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.33;0.4;0.9;1" dur="3.6s" repeatCount="indefinite"/>
      <rect x="62" y="100" width="80" height="14" fill="{C["amber"]}"/>
      <text x="66" y="110.5" font-family="{MONO}" font-size="9.5" font-weight="700" fill="#1c1303">disease 0.91</text>
    </g>'''


def v_gateway():
    p_cache = "M20 112 L62 112 L118 56"
    p_small = "M20 112 L62 112 L112 112"
    p_large = "M20 112 L62 112 L118 168"
    def packets(path, color, begins):
        return "".join(
            f'<circle r="4" fill="{color}" opacity="0"><set attributeName="opacity" to="1" begin="{b}s"/>'
            f'<animateMotion dur="2.4s" begin="{b}s" repeatCount="indefinite" path="{path}"/></circle>'
            for b in begins
        )
    return f'''
    <g fill="none" stroke="#2e2a4f" stroke-width="2"><path d="{p_cache}"/><path d="{p_small}"/><path d="{p_large}"/></g>
    <circle cx="20" cy="112" r="7" fill="{C["bg"]}" stroke="{C["muted"]}"/>
    <rect x="52" y="102" width="20" height="20" transform="rotate(45 62 112)" fill="{C["bg"]}" stroke="{C["violet"]}" stroke-width="1.8"/>
    <g transform="translate(110 40)">
      <ellipse cx="14" cy="4" rx="14" ry="5" fill="#0b2530" stroke="{C["cyan"]}"/>
      <path d="M0 4 V26 A14 5 0 0 0 28 26 V4" fill="#0b2530" stroke="{C["cyan"]}"/>
      <ellipse cx="14" cy="4" rx="14" ry="5" fill="#0b2530" stroke="{C["cyan"]}"/>
    </g>
    <rect x="112" y="100" width="28" height="24" rx="5" fill="#0f2a22" stroke="{C["green"]}"/>
    <rect x="110" y="154" width="32" height="30" rx="5" fill="#2a1630" stroke="{C["pink"]}"/>
    <g font-family="{MONO}" font-size="9" text-anchor="middle" fill="{C["muted"]}">
      <text x="124" y="84">cache</text><text x="126" y="116" fill="{C["green"]}">SLM</text>
      <text x="126" y="173" fill="{C["pink"]}">LLM</text><text x="20" y="134">req</text>
    </g>
    {packets(p_cache, C["cyan"], [0, 1.2])}
    {packets(p_small, C["green"], [0.4, 1.6])}
    {packets(p_large, C["pink"], [0.8])}'''


def v_safety():
    hand = (
        '<g stroke="currentColor" stroke-width="2" stroke-linecap="round" fill="currentColor">'
        '<path d="M0 30 L-14 0 L-16 -24 M0 30 L-5 -4 L-6 -30 M0 30 L4 -4 L4 -29 M0 30 L13 0 L14 -22 M0 30 L-18 18 L-28 4" fill="none"/>'
        + "".join(f'<circle cx="{x}" cy="{y}" r="2.6" stroke="none"/>' for x, y in
                  [(0, 30), (-14, 0), (-16, -24), (-5, -4), (-6, -30), (4, -4), (4, -29), (13, 0), (14, -22), (-18, 18), (-28, 4)])
        + '</g>'
    )
    kt = "0;0.25;0.5;0.7;0.85"
    colors = f'{C["green"]};{C["amber"]};{C["orange"]};{C["red"]};{C["green"]}'
    def label(txt, col, vals, kts):
        return (f'<text x="22" y="34" font-family="{MONO}" font-size="12" font-weight="700" fill="{col}" opacity="0">{txt}'
                f'<animate attributeName="opacity" values="{vals}" keyTimes="{kts}" calcMode="discrete" dur="8s" repeatCount="indefinite"/></text>')
    return f'''
    <defs><pattern id="haz" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="5" height="10" fill="{C["amber"]}"/><rect x="5" width="5" height="10" fill="#1c1303"/></pattern></defs>
    <g fill="none" stroke="{C["red"]}" stroke-dasharray="4 4">
      <circle cx="118" cy="86" r="30" stroke-opacity="0.8"/><circle cx="118" cy="86" r="48" stroke-opacity="0.5"/><circle cx="118" cy="86" r="66" stroke-opacity="0.3"/>
      <animate attributeName="opacity" values="0.35;0.35;1;0.35" keyTimes="0;0.7;0.72;0.85" calcMode="discrete" dur="8s" repeatCount="indefinite"/>
    </g>
    <rect x="98" y="66" width="40" height="40" rx="4" fill="url(#haz)" opacity="0.9"/>
    <g color="{C["green"]}">
      <animate attributeName="color" values="{colors}" keyTimes="{kt}" calcMode="discrete" dur="8s" repeatCount="indefinite"/>
      <g transform="translate(40 170)">
        <animateTransform attributeName="transform" type="translate" values="40 170;54 152;68 136;82 120;82 120;40 170" keyTimes="0;0.25;0.5;0.7;0.85;1" dur="8s" repeatCount="indefinite"/>
        {hand}
      </g>
    </g>
    {label("SAFE", C["green"], "1;0;1", "0;0.25;0.85")}
    {label("WARNING", C["amber"], "0;1;0", "0;0.25;0.5")}
    {label("DANGER", C["orange"], "0;1;0", "0;0.5;0.7")}
    {label("CRITICAL", C["red"], "0;1;0", "0;0.7;0.85")}'''


def v_elbis():
    grid = "".join(f'<line x1="{x}" y1="12" x2="{x}" y2="208"/>' for x in range(22, 152, 22)) + \
           "".join(f'<line x1="12" y1="{y}" x2="152" y2="{y}"/>' for y in range(24, 208, 22))
    dots = [(48, 82, 0), (96, 70, 0.5), (118, 120, 1.0), (70, 140, 1.4), (104, 162, 0.8), (36, 120, 1.8)]
    d = "".join(
        f'<circle cx="{x}" cy="{y}" r="3" fill="{C["red"]}"/>'
        f'<circle cx="{x}" cy="{y}" r="3" fill="none" stroke="{C["orange"]}" stroke-width="1.5">'
        f'<animate attributeName="r" values="3;16" dur="2s" begin="{b}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.9;0" dur="2s" begin="{b}s" repeatCount="indefinite"/></circle>'
        for x, y, b in dots
    )
    return f'''
    <g stroke="#1f2937" stroke-width="1">{grid}</g>
    <path d="M20 60 Q50 40 80 56 T140 52 L146 100 Q120 96 110 112 T70 120 Q40 104 22 112 Z" fill="#1c2433" stroke="#334155"/>
    <path d="M30 132 Q60 124 90 140 T146 138 L146 190 Q100 200 60 186 T24 176 Z" fill="#1c2433" stroke="#334155"/>
    {d}
    <text x="82" y="202" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{C["muted"]}">live · PostGIS</text>'''


header()
terminal()
card("saglikcebim", "SağlıkCebim", C["pink"], C["violet"],
     ["Turkish multimodal clinical decision support:",
      "X-ray + Grad-CAM, multi-agent Llama 3, PubMed,",
      "and a lab-report parser for 9 Turkish formats."],
     "BEST THESIS AWARD", ["FastAPI", "React", "DenseNet-121", "Ollama"], v_saglik())
card("xray", "Chest X-ray Diagnosis", C["cyan"], C["violet"],
     ["Fuses the X-ray image with clinical text",
      "for multimodal diagnosis.",
      "Paper accepted at FET'26."],
     "ROC-AUC 0.9948", ["ViT-B/16", "ClinicalBERT", "PyTorch"], v_xray())
card("agroscan", "AgroScan AI", C["green"], C["cyan"],
     ["Plant disease detection from leaf images",
      "with 90%+ accuracy.",
      "My flagship competition project."],
     "TEKNOFEST FINALIST", ["PyTorch", "OpenCV", "YOLO"], v_agro())
card("gateway", "LLM Gateway", C["violet"], C["pink"],
     ["Routes each request by difficulty and serves",
      "similar Turkish queries from a semantic cache",
      "to cut latency and cost. Open source."],
     "IN PROGRESS · SAYZEK-ATP", ["FastAPI", "Embeddings", "Ollama"], v_gateway())
card("safety", "Safety Vision v2.0", C["amber"], C["red"],
     ["Real-time hand/wrist proximity detection",
      "around industrial machines, with a 4-level",
      "SAFE → CRITICAL alert state machine."],
     "REAL-TIME", ["YOLOv8", "OpenCV", "Python"], v_safety())
card("elbis", "ELBIS", C["orange"], C["red"],
     ["Live conflict monitoring map that pulls",
      "events from GDELT, ACLED and Telegram",
      "onto an interactive Leaflet map."],
     "LIVE MAP", ["FastAPI", "PostGIS", "Leaflet", "Docker"], v_elbis())
