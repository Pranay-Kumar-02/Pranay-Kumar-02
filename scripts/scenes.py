"""Header and footer artwork for the profile README."""

from __future__ import annotations

from html import escape

import space_scene as sc


def header(name: str, roles: list[str], tagline: str, meta: str) -> str:
    w, h = 1280, 380
    p = "h"
    bg_defs, bg = sc.background(p, w, h, seed=4, band=(0.05, 1, 0.95, 0), radius=22, density=1.0)
    pl_defs, pl = sc.planet(p + "p", 1085, 236, 122, tilt=-18, seed=3)
    mo_defs, mo = sc.moon(p + "m", 868, 82, 13)
    first, _, last = name.rpartition(" ")
    role_line = "   ·   ".join(r.upper() for r in roles)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(name)}: {escape(", ".join(roles))}">
<title>{escape(name)}</title>
{sc.STYLE}
<defs>
{bg_defs}{pl_defs}{mo_defs}
<linearGradient id="hname" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="#E0E7FF"/><stop offset="1" stop-color="#C4B5FD"/>
</linearGradient>
<linearGradient id="hrule" x1="0" x2="1"><stop offset="0" stop-color="#A5B4FC" stop-opacity=".9"/><stop offset="1" stop-color="#A5B4FC" stop-opacity="0"/></linearGradient>
<linearGradient id="hshadow" x1="0" x2="1"><stop offset="0" stop-color="#020209" stop-opacity=".55"/><stop offset=".55" stop-color="#020209" stop-opacity=".15"/><stop offset="1" stop-color="#020209" stop-opacity="0"/></linearGradient>
</defs>
<g clip-path="url(#{p}frame)">
{bg}
{mo}
{pl}
<rect width="{w * 0.7:.0f}" height="{h}" fill="url(#hshadow)"/>
{sc.meteor(p, 760, 60, 2)}
{sc.meteor(p, 1180, 40, 9)}
{sc.vignette(p, w, h)}

<g transform="translate(88 0)">
  <text x="0" y="104" class="mono" font-size="12.5" letter-spacing="4.2" fill="#A5B4FC" opacity=".9">{escape(role_line)}</text>
  <text x="-3" y="186" font-size="66" font-weight="300" letter-spacing="-.8" fill="url(#hname)">{escape(first)} <tspan font-weight="700">{escape(last)}</tspan></text>
  <rect x="0" y="216" width="420" height="1" fill="url(#hrule)"/>
  <circle cx="0" cy="216.5" r="2.2" fill="#E0E7FF"/>
  <text x="0" y="256" font-size="18.5" font-weight="400" fill="#CBD5F5" opacity=".92">{escape(tagline)}</text>
  <text x="0" y="300" class="mono" font-size="11.5" letter-spacing="2.6" fill="#7C83B8">{escape(meta)}</text>
</g>
</g>
{sc.frame(w, h, 22)}
</svg>
"""


def footer(line: str) -> str:
    w, h = 1280, 200
    p = "f"
    bg_defs, bg = sc.background(p, w, h, seed=12, band=(0, 0.1, 1, 0.9), radius=22, density=0.85)
    R = 2600
    cx, cy = w / 2, 150 + R
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(line)}">
{sc.STYLE}
<defs>{bg_defs}
<linearGradient id="fatm" x1="0" x2="1">
  <stop offset="0" stop-color="#6366F1" stop-opacity="0"/><stop offset=".3" stop-color="#93C5FD" stop-opacity=".55"/>
  <stop offset=".5" stop-color="#FFFFFF" stop-opacity="1"/><stop offset=".7" stop-color="#C4B5FD" stop-opacity=".55"/>
  <stop offset="1" stop-color="#6366F1" stop-opacity="0"/>
</linearGradient>
<radialGradient id="fglow" cx="{w / 2}" cy="150" r="520" gradientTransform="translate(0 150) scale(1 .28) translate(0 -150)" gradientUnits="userSpaceOnUse">
  <stop offset="0" stop-color="#A5B4FC" stop-opacity=".55"/><stop offset=".4" stop-color="#818CF8" stop-opacity=".18"/><stop offset="1" stop-color="#6366F1" stop-opacity="0"/>
</radialGradient>
<linearGradient id="fground" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B0A22"/><stop offset=".25" stop-color="#05050F"/><stop offset="1" stop-color="#020208"/></linearGradient>
<filter id="fblur" x="-10%" y="-200%" width="120%" height="500%"><feGaussianBlur stdDeviation="5"/></filter>
<filter id="fsurf" x="0" y="140" width="{w}" height="60" filterUnits="userSpaceOnUse">
  <feTurbulence type="fractalNoise" baseFrequency="0.004 0.06" numOctaves="4" seed="21"/>
  <feColorMatrix type="matrix" values="0 0 0 0 .55 0 0 0 0 .55 0 0 0 0 1 .9 0 0 0 -.35"/>
</filter>
<clipPath id="fplanet"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>
</defs>
<g clip-path="url(#{p}frame)">
{bg}
<rect width="{w}" height="{h}" fill="url(#fglow)"/>
<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#fground)"/>
<g clip-path="url(#fplanet)"><rect x="0" y="140" width="{w}" height="60" filter="url(#fsurf)" opacity=".18"/></g>
<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="url(#fatm)" stroke-width="7" filter="url(#fblur)" opacity=".9"/>
<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="url(#fatm)" stroke-width="1.3"/>
{sc.meteor(p, 980, 40, 5)}
{sc.vignette(p, w, h)}
<text x="{w / 2}" y="84" text-anchor="middle" class="mono" font-size="12.5" letter-spacing="5" fill="#C7D2FE" opacity=".85">{escape(line.upper())}</text>
</g>
{sc.frame(w, h, 22)}
</svg>
"""


if __name__ == "__main__":
    import sys
    from pathlib import Path

    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    (out / "header.svg").write_text(
        header(
            "Pranay Kumar Vonamala",
            ["AI Engineering", "Cybersecurity", "Full-Stack"],
            "Building AI-native security tools: LLM red teaming, threat intelligence and agentic systems.",
            "17.38°N  78.48°E   ·   HYDERABAD, IN   ·   VIT VELLORE '28",
        ),
        encoding="utf-8",
    )
    (out / "footer.svg").write_text(footer("Thanks for stopping by · Let's build something intelligent and secure"), encoding="utf-8")
