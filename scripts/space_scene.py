"""Reusable deep-space scenery for the profile SVGs.

Nebulae and star dust are procedural (feTurbulence), so they read as gas and dust rather than
flat blobs. Every function returns SVG markup; ids are prefixed so several scenes can share a file.
"""

from __future__ import annotations

import math
import random

FONT_SANS = "'Segoe UI Variable Display','Segoe UI','SF Pro Display','Helvetica Neue',Helvetica,Arial,sans-serif"
FONT_MONO = "'JetBrains Mono','SF Mono','Cascadia Code',Consolas,'Courier New',monospace"

STYLE = f"""<style>
  .tw{{animation:tw 5s ease-in-out infinite}}
  @keyframes tw{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
  .meteor{{animation:meteor 14s cubic-bezier(.3,.1,.6,1) infinite;opacity:0}}
  @keyframes meteor{{0%,82%{{opacity:0;transform:translate(0,0)}}84%{{opacity:1}}92%{{opacity:0;transform:translate(-360px,150px)}}100%{{opacity:0}}}}
  .flow{{stroke-dasharray:3 8;animation:flow 7s linear infinite}}
  @keyframes flow{{to{{stroke-dashoffset:-110}}}}
  .breathe{{animation:breathe 6s ease-in-out infinite}}
  @keyframes breathe{{0%,100%{{opacity:.7}}50%{{opacity:1}}}}
  text{{font-family:{FONT_SANS}}}
  .mono{{font-family:{FONT_MONO}}}
</style>"""


def _nebula_filter(fid: str, w: int, h: int, freq: str, seed: int, rgb: tuple[float, float, float],
                   gain: float, bias: float, octaves: int = 5) -> str:
    r, g, b = rgb
    return (
        f'<filter id="{fid}" x="0" y="0" width="{w}" height="{h}" filterUnits="userSpaceOnUse" '
        f'color-interpolation-filters="sRGB">'
        f'<feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="{octaves}" seed="{seed}"/>'
        f'<feColorMatrix type="matrix" values="0 0 0 0 {r} 0 0 0 0 {g} 0 0 0 0 {b} {gain} 0 0 0 {bias}"/>'
        f"</filter>"
    )


def background(p: str, w: int, h: int, seed: int = 4, band: tuple[float, float, float, float] = (0, 1, 1, 0),
               radius: int = 20, density: float = 1.0) -> tuple[str, str]:
    """Return (defs, body) for a deep-space backdrop with a diagonal Milky-Way-like band."""
    x1, y1, x2, y2 = band
    defs = f"""
<clipPath id="{p}frame"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>
<radialGradient id="{p}bg" cx="28%" cy="18%" r="110%">
  <stop offset="0" stop-color="#0F0C29"/><stop offset=".45" stop-color="#08071A"/><stop offset="1" stop-color="#020209"/>
</radialGradient>
<linearGradient id="{p}bandg" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">
  <stop offset="0" stop-color="#000"/><stop offset=".28" stop-color="#3a3a3a"/><stop offset=".5" stop-color="#fff"/>
  <stop offset=".72" stop-color="#3a3a3a"/><stop offset="1" stop-color="#000"/>
</linearGradient>
<mask id="{p}band" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="url(#{p}bandg)"/></mask>
{_nebula_filter(p + "nA", w, h, "0.0028 0.0052", seed, (0.42, 0.20, 0.86), 2.4, -1.02)}
{_nebula_filter(p + "nB", w, h, "0.0036 0.0042", seed + 9, (0.16, 0.34, 0.92), 2.2, -0.98)}
{_nebula_filter(p + "nC", w, h, "0.006 0.009", seed + 21, (0.93, 0.33, 0.66), 2.8, -1.55)}
{_nebula_filter(p + "nD", w, h, "0.012 0.018", seed + 33, (0.85, 0.80, 1.0), 3.0, -1.72, octaves=3)}
<filter id="{p}dust" x="0" y="0" width="{w}" height="{h}" filterUnits="userSpaceOnUse">
  <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="1" seed="{seed + 2}"/>
  <feColorMatrix type="matrix" values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 34 0 0 0 -25.6"/>
</filter>
<radialGradient id="{p}vig" cx="50%" cy="50%" r="72%">
  <stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".75"/>
</radialGradient>
<radialGradient id="{p}halo"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".25" stop-color="#C7D2FE" stop-opacity=".35"/><stop offset="1" stop-color="#C7D2FE" stop-opacity="0"/></radialGradient>
<linearGradient id="{p}spkH"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="{p}spkV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="{p}trail" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset=".3" stop-color="#C7D2FE" stop-opacity=".6"/><stop offset="1" stop-color="#C7D2FE" stop-opacity="0"/></linearGradient>
"""
    body = f"""
<rect width="{w}" height="{h}" fill="url(#{p}bg)"/>
<g mask="url(#{p}band)">
  <rect width="{w}" height="{h}" filter="url(#{p}nA)" opacity=".85"/>
  <rect width="{w}" height="{h}" filter="url(#{p}nB)" opacity=".7"/>
  <rect width="{w}" height="{h}" filter="url(#{p}nC)" opacity=".55"/>
  <rect width="{w}" height="{h}" filter="url(#{p}nD)" opacity=".35"/>
  <rect width="{w}" height="{h}" filter="url(#{p}dust)" opacity=".9"/>
</g>
<rect width="{w}" height="{h}" filter="url(#{p}dust)" opacity=".18"/>
{stars(p, w, h, seed, density)}
"""
    return defs, body


def stars(p: str, w: int, h: int, seed: int, density: float = 1.0) -> str:
    rng = random.Random(seed)
    out = []
    tints = ("#FFFFFF", "#FFFFFF", "#FFFFFF", "#E0E7FF", "#DBEAFE", "#FEF3C7", "#FCE7F3")
    for _ in range(int(w * h / 2600 * density)):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        r = rng.choice((0.35, 0.45, 0.55, 0.65, 0.8, 0.95, 1.15))
        op = rng.uniform(0.35, 0.95)
        cls = ' class="tw"' if rng.random() < 0.12 else ""
        delay = f' style="animation-delay:{rng.uniform(0, 5):.2f}s"' if cls else ""
        out.append(f'<circle{cls}{delay} cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{rng.choice(tints)}" opacity="{op:.2f}"/>')
    # A few bright stars with soft halos and diffraction spikes.
    for _ in range(max(3, int(w * h / 90000 * density))):
        x, y = rng.uniform(20, w - 20), rng.uniform(15, h - 15)
        out.append(bright_star(p, x, y, rng.uniform(0.7, 1.25), rng.uniform(0, 5)))
    return "\n".join(out)


def bright_star(p: str, x: float, y: float, s: float = 1.0, delay: float = 0.0) -> str:
    L, t = 15 * s, 0.7 * s
    return (
        f'<g class="tw" style="animation-delay:{delay:.2f}s" transform="translate({x:.1f} {y:.1f})">'
        f'<circle r="{9 * s:.1f}" fill="url(#{p}halo)"/>'
        f'<rect x="{-L:.1f}" y="{-t / 2:.2f}" width="{2 * L:.1f}" height="{t:.2f}" fill="url(#{p}spkH)"/>'
        f'<rect x="{-t / 2:.2f}" y="{-L:.1f}" width="{t:.2f}" height="{2 * L:.1f}" fill="url(#{p}spkV)"/>'
        f'<circle r="{1.3 * s:.2f}" fill="#fff"/></g>'
    )


def meteor(p: str, x: float, y: float, delay: float = 0.0) -> str:
    return (
        f'<g class="meteor" style="animation-delay:{delay:.1f}s">'
        f'<line x1="{x}" y1="{y}" x2="{x + 120}" y2="{y - 50}" stroke="url(#{p}trail)" stroke-width="1.2" stroke-linecap="round"/>'
        f'<circle cx="{x}" cy="{y}" r="1.4" fill="#fff"/></g>'
    )


def vignette(p: str, w: int, h: int) -> str:
    return f'<rect width="{w}" height="{h}" fill="url(#{p}vig)"/>'


def frame(w: int, h: int, radius: int = 20) -> str:
    return (
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{radius}" fill="none" '
        f'stroke="#C7D2FE" stroke-opacity=".12"/>'
    )


def planet(p: str, cx: float, cy: float, r: float, tilt: float = -16, seed: int = 3,
           palette: tuple[float, float, float, float, float, float] = (0.62, 0.02, 0.52, 0.02, 0.78, 0.12),
           rings: bool = True, tint: str | None = "#4338CA", spin: float | None = None,
           behind: str = "", front: str = "") -> tuple[str, str]:
    """A lit gas giant: banded procedural surface, terminator shading, atmosphere and rings.

    palette = (r_gain, r_bias, g_gain, g_bias, b_gain, b_bias) applied to the noise.
    """
    rg, rb, gg, gb, bg, bb = palette
    pad = r * (1.45 if spin else 2.4)
    fx, fy, fw, fh = cx - pad, cy - pad, 2 * pad, 2 * pad
    if spin:  # a wider strip of surface that drifts sideways, so the planet appears to turn
        sx, sw = fx - fw * 0.5, fw * 2
    else:
        sx, sw = fx, fw
    ring_rx = (1.42, 1.55, 1.68, 1.78, 1.95, 2.08)
    defs = f"""
<clipPath id="{p}pc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
<filter id="{p}surf" x="{sx:.0f}" y="{fy:.0f}" width="{sw:.0f}" height="{fh:.0f}" filterUnits="userSpaceOnUse" color-interpolation-filters="sRGB">
  <feTurbulence type="fractalNoise" baseFrequency="{0.55 / r:.5f} {9.0 / r:.5f}" numOctaves="{4 if spin else 5}" seed="{seed}"/>
  <feColorMatrix type="matrix" values="{rg} 0 0 0 {rb} {gg} 0 0 0 {gb} {bg} 0 0 0 {bb} 0 0 0 0 1"/>
</filter>
<filter id="{p}storm" x="{sx:.0f}" y="{fy:.0f}" width="{sw:.0f}" height="{fh:.0f}" filterUnits="userSpaceOnUse">
  <feTurbulence type="turbulence" baseFrequency="{1.6 / r:.5f} {7.0 / r:.5f}" numOctaves="3" seed="{seed + 5}"/>
  <feColorMatrix type="matrix" values="0 0 0 0 .85 0 0 0 0 .80 0 0 0 0 1 2.2 0 0 0 -.55"/>
</filter>
<radialGradient id="{p}shade" cx="{cx - r * 0.45}" cy="{cy - r * 0.5}" r="{r * 1.75}" gradientUnits="userSpaceOnUse">
  <stop offset="0" stop-color="#FFF7ED" stop-opacity=".28"/><stop offset=".22" stop-color="#fff" stop-opacity="0"/>
  <stop offset=".42" stop-color="#03030C" stop-opacity=".45"/><stop offset=".6" stop-color="#03030C" stop-opacity=".9"/>
  <stop offset=".8" stop-color="#03030C" stop-opacity="1"/>
</radialGradient>
<linearGradient id="{p}rim" x1="{cx - r}" y1="{cy - r}" x2="{cx + r * 0.6}" y2="{cy + r * 0.6}" gradientUnits="userSpaceOnUse">
  <stop offset="0" stop-color="#BFDBFE" stop-opacity=".95"/><stop offset=".45" stop-color="#A78BFA" stop-opacity=".45"/>
  <stop offset=".75" stop-color="#A78BFA" stop-opacity="0"/>
</linearGradient>
<radialGradient id="{p}haze" cx="{cx}" cy="{cy}" r="{r * 1.35}" gradientUnits="userSpaceOnUse">
  <stop offset=".72" stop-color="#818CF8" stop-opacity=".0"/><stop offset=".745" stop-color="#93C5FD" stop-opacity=".28"/>
  <stop offset="1" stop-color="#6366F1" stop-opacity="0"/>
</radialGradient>
<filter id="{p}soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{r * 0.035:.2f}"/></filter>
<clipPath id="{p}back"><rect x="{-r * 3}" y="{-r * 3}" width="{r * 6}" height="{r * 3}"/></clipPath>
<clipPath id="{p}front"><rect x="{-r * 3}" y="0" width="{r * 6}" height="{r * 3}"/></clipPath>
<linearGradient id="{p}ringg" x1="{-r * 2.1}" y1="0" x2="{r * 2.1}" y2="0" gradientUnits="userSpaceOnUse">
  <stop offset="0" stop-color="#E9D5FF" stop-opacity=".9"/><stop offset=".5" stop-color="#C7D2FE" stop-opacity=".55"/>
  <stop offset="1" stop-color="#6366F1" stop-opacity=".25"/>
</linearGradient>
"""

    def ring_layer(clip: str) -> str:
        if not rings:
            return ""
        parts = [f'<g transform="translate({cx} {cy}) rotate({tilt})"><g clip-path="url(#{p}{clip})">']
        widths = (1.2, 3.2, 1.0, 5.0, 0.8, 2.0)
        opac = (0.35, 0.55, 0.3, 0.42, 0.25, 0.3)
        for k, (m, sw, op) in enumerate(zip(ring_rx, widths, opac)):
            rx = r * m
            parts.append(
                f'<ellipse rx="{rx:.1f}" ry="{rx * 0.17:.1f}" fill="none" stroke="url(#{p}ringg)" '
                f'stroke-width="{sw * r / 150:.2f}" opacity="{op}"/>'
            )
        parts.append("</g></g>")
        return "".join(parts)

    spin_attr = ""
    if spin:
        drift = fw * 0.42
        defs += (f"<style>@keyframes {p}spin{{from{{transform:translateX({drift:.0f}px)}}"
                 f"to{{transform:translateX({-drift:.0f}px)}}}}</style>")
        spin_attr = f' style="animation:{p}spin {spin}s ease-in-out infinite alternate"'
    body = f"""
<circle cx="{cx}" cy="{cy}" r="{r * 1.35}" fill="url(#{p}haze)"/>
{behind}
{ring_layer("back")}
<g clip-path="url(#{p}pc)">
  <g transform="rotate({tilt} {cx} {cy})"><g{spin_attr}>
  <rect x="{sx:.0f}" y="{fy:.0f}" width="{sw:.0f}" height="{fh:.0f}" filter="url(#{p}surf)"/>
  <rect x="{sx:.0f}" y="{fy:.0f}" width="{sw:.0f}" height="{fh:.0f}" filter="url(#{p}storm)" opacity=".18"/>
  </g></g>
  {f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{tint}" opacity=".28" style="mix-blend-mode:color"/>' if tint else ""}
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}shade)"/>
</g>
<circle cx="{cx}" cy="{cy}" r="{r - 1}" fill="none" stroke="url(#{p}rim)" stroke-width="{r * 0.05:.1f}" filter="url(#{p}soft)"/>
<circle cx="{cx}" cy="{cy}" r="{r - 0.5}" fill="none" stroke="url(#{p}rim)" stroke-width="1" opacity=".8"/>
{ring_layer("front")}
{front}
"""
    return defs, body


def orbiting_moon(p: str, cx: float, cy: float, rx: float, ry: float, tilt: float, r: float,
                  period: float, begin: float = 0.0) -> tuple[str, str, str]:
    """A small moon on a tilted elliptical orbit: (defs, behind-planet layer, in-front layer)."""
    path = f"M{rx:.1f},0 A{rx:.1f},{ry:.1f} 0 1,1 {-rx:.1f},0 A{rx:.1f},{ry:.1f} 0 1,1 {rx:.1f},0"
    defs = f"""
<radialGradient id="{p}mg" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#F8FAFC"/><stop offset=".55" stop-color="#94A3B8"/><stop offset="1" stop-color="#1E293B"/></radialGradient>
<clipPath id="{p}mfront"><rect x="{-rx * 2:.0f}" y="0" width="{rx * 4:.0f}" height="{ry * 4 + r * 4:.0f}"/></clipPath>
"""

    def body(clip: str) -> str:
        motion = (f'<animateMotion dur="{period}s" begin="{begin}s" repeatCount="indefinite" '
                  f'path="{path}"/>')
        return (f'<g transform="translate({cx} {cy}) rotate({tilt})"><g{clip}>'
                f'<circle r="{r}" fill="url(#{p}mg)">{motion}</circle></g></g>')

    orbit = (f'<g transform="translate({cx} {cy}) rotate({tilt})"><ellipse rx="{rx:.1f}" ry="{ry:.1f}" fill="none" '
             f'stroke="#C7D2FE" stroke-opacity=".16" stroke-dasharray="2 5"/></g>')
    return defs, orbit + body(""), body(f' clip-path="url(#{p}mfront)"')


def moon(p: str, cx: float, cy: float, r: float, seed: int = 9) -> tuple[str, str]:
    defs = f"""
<clipPath id="{p}mc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
<filter id="{p}crater" x="{cx - r:.0f}" y="{cy - r:.0f}" width="{2 * r:.0f}" height="{2 * r:.0f}" filterUnits="userSpaceOnUse">
  <feTurbulence type="fractalNoise" baseFrequency="{3.2 / r:.4f}" numOctaves="4" seed="{seed}"/>
  <feColorMatrix type="matrix" values=".55 0 0 0 .32 .55 0 0 0 .33 .6 0 0 0 .40 0 0 0 0 1"/>
</filter>
<radialGradient id="{p}mshade" cx="{cx - r * 0.5}" cy="{cy - r * 0.45}" r="{r * 1.8}" gradientUnits="userSpaceOnUse">
  <stop offset="0" stop-color="#fff" stop-opacity=".25"/><stop offset=".4" stop-color="#000" stop-opacity="0"/>
  <stop offset=".75" stop-color="#03030C" stop-opacity=".9"/><stop offset="1" stop-color="#03030C"/>
</radialGradient>
"""
    body = f"""
<g clip-path="url(#{p}mc)">
  <rect x="{cx - r:.0f}" y="{cy - r:.0f}" width="{2 * r:.0f}" height="{2 * r:.0f}" filter="url(#{p}crater)"/>
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}mshade)"/>
</g>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#E0E7FF" stroke-opacity=".25" stroke-width=".8"/>
"""
    return defs, body


def angle_point(cx: float, cy: float, rx: float, ry: float, deg: float) -> tuple[float, float]:
    a = math.radians(deg)
    return cx + rx * math.cos(a), cy + ry * math.sin(a)
