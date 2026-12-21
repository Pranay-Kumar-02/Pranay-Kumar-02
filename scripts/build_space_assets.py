"""Build the space-themed SVGs for the profile README.

Writes assets/galaxy-map.svg (repos as planets, sized by stars, linked when they share a
language or a topic), assets/header.svg and assets/footer.svg. Standard library only.

    python scripts/build_space_assets.py [username]

Set GITHUB_TOKEN to raise the API rate limit.
"""

from __future__ import annotations

import base64
import json
import math
import os
import random
import sys
import urllib.request
from html import escape
from pathlib import Path

USER = sys.argv[1] if len(sys.argv) > 1 else "Pranay-Kumar-02"
OUT = Path(__file__).resolve().parent.parent / "assets"

LANG_COLORS = {
    "Python": ("#3572A5", "#7FB2E5", "PY"),
    "JavaScript": ("#C9A400", "#F7E36B", "JS"),
    "TypeScript": ("#2F74C0", "#7FB0EA", "TS"),
    "HTML": ("#C2410C", "#F59E6B", "</>"),
    "C#": ("#178600", "#6CCF5A", "C#"),
}
DEFAULT_LANG = ("#6D28D9", "#C4B5FD", "✦")


def api(path: str) -> object:
    request = urllib.request.Request(f"https://api.github.com{path}")
    request.add_header("Accept", "application/vnd.github+json")
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def avatar_data_uri(url: str) -> str:
    with urllib.request.urlopen(f"{url}&s=160" if "?" in url else f"{url}?s=160", timeout=30) as response:
        kind = response.headers.get_content_type() or "image/png"
        return f"data:{kind};base64,{base64.b64encode(response.read()).decode()}"


def starfield(width: int, height: int, count: int, seed: int) -> str:
    """Twinkling background stars, deterministic so the SVG only changes when the data does."""
    rng = random.Random(seed)
    parts = []
    for i in range(count):
        x, y = rng.uniform(0, width), rng.uniform(0, height)
        r = rng.choice((0.5, 0.6, 0.8, 0.8, 1.0, 1.2, 1.6))
        colour = rng.choice(("#FFFFFF", "#FFFFFF", "#E9D5FF", "#BFDBFE", "#FDE68A"))
        cls = f"tw{i % 3}"
        delay = rng.uniform(0, 4)
        parts.append(
            f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{colour}" '
            f'style="animation-delay:{delay:.2f}s"/>'
        )
    return "\n".join(parts)


STYLE = """
<style>
  .tw0{animation:tw 3.2s ease-in-out infinite}
  .tw1{animation:tw 4.6s ease-in-out infinite}
  .tw2{animation:tw 6.1s ease-in-out infinite}
  @keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}
  .pulse{animation:pulse 4s ease-in-out infinite}
  @keyframes pulse{0%,100%{opacity:.55}50%{opacity:1}}
  .shoot{animation:shoot 9s linear infinite;opacity:0}
  .shoot.b{animation-delay:4.5s}
  @keyframes shoot{0%{transform:translate(0,0);opacity:0}3%{opacity:1}12%{transform:translate(-420px,210px);opacity:0}100%{opacity:0}}
  .flow{stroke-dasharray:4 7;animation:flow 6s linear infinite}
  @keyframes flow{to{stroke-dashoffset:-110}}
  text{font-family:'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif}
  .mono{font-family:'JetBrains Mono',Consolas,'Courier New',monospace}
</style>
"""

NEBULA_DEFS = """
<radialGradient id="space" cx="50%" cy="45%" r="75%">
  <stop offset="0" stop-color="#140B2E"/><stop offset=".55" stop-color="#0A0A1F"/><stop offset="1" stop-color="#05050F"/>
</radialGradient>
<radialGradient id="neb1"><stop offset="0" stop-color="#7C3AED" stop-opacity=".55"/><stop offset="1" stop-color="#7C3AED" stop-opacity="0"/></radialGradient>
<radialGradient id="neb2"><stop offset="0" stop-color="#2563EB" stop-opacity=".45"/><stop offset="1" stop-color="#2563EB" stop-opacity="0"/></radialGradient>
<radialGradient id="neb3"><stop offset="0" stop-color="#DB2777" stop-opacity=".35"/><stop offset="1" stop-color="#DB2777" stop-opacity="0"/></radialGradient>
<linearGradient id="trail" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
"""


def shooting_stars(x: float, y: float) -> str:
    return (
        f'<g class="shoot"><line x1="{x}" y1="{y}" x2="{x + 90}" y2="{y - 45}" stroke="url(#trail)" stroke-width="1.6"/>'
        f'<circle cx="{x}" cy="{y}" r="1.8" fill="#fff"/></g>'
        f'<g class="shoot b"><line x1="{x - 200}" y1="{y + 30}" x2="{x - 130}" y2="{y - 5}" stroke="url(#trail)" '
        f'stroke-width="1.3"/><circle cx="{x - 200}" cy="{y + 30}" r="1.5" fill="#fff"/></g>'
    )


def build_map(user: dict, repos: list[dict]) -> str:
    width, height = 960, 800
    cx, cy = width / 2, 440
    repos = sorted(repos, key=lambda r: (-r["stargazers_count"], r["name"]))
    max_stars = max((r["stargazers_count"] for r in repos), default=1) or 1

    inner, outer = repos[: min(5, len(repos))], repos[5:]
    nodes = []
    for ring, radius, offset, ry_scale in ((inner, 180, -90, 0.86), (outer, 335, -45, 0.70)):
        for i, repo in enumerate(ring):
            angle = math.radians(offset + 360 * i / max(len(ring), 1))
            size = 20 + 16 * math.sqrt(repo["stargazers_count"] / max_stars)
            nodes.append(
                {
                    "repo": repo,
                    "x": cx + radius * math.cos(angle),
                    "y": cy + radius * ry_scale * math.sin(angle),
                    "r": size,
                }
            )

    def tags(repo: dict) -> set[str]:
        found = set(repo.get("topics") or [])
        if repo.get("language"):
            found.add(f"lang:{repo['language']}")
        return found

    links = []
    for a in range(len(nodes)):
        for b in range(a + 1, len(nodes)):
            shared = tags(nodes[a]["repo"]) & tags(nodes[b]["repo"])
            if shared:
                links.append((nodes[a], nodes[b], len(shared)))

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" '
        f'height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Galaxy map of {escape(USER)}\'s projects">',
        STYLE,
        "<defs>",
        NEBULA_DEFS,
        '<clipPath id="avatar"><circle cx="0" cy="0" r="46"/></clipPath>',
        '<radialGradient id="sun"><stop offset="0" stop-color="#FDE68A" stop-opacity=".9"/>'
        '<stop offset=".45" stop-color="#F59E0B" stop-opacity=".35"/><stop offset="1" stop-color="#7C3AED" stop-opacity="0"/></radialGradient>',
    ]
    for lang, (dark, light, _) in {**LANG_COLORS, "_": DEFAULT_LANG}.items():
        key = "lang-" + "".join(ch for ch in lang if ch.isalnum()).lower() if lang != "_" else "lang-default"
        svg.append(
            f'<radialGradient id="{key}" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="{light}"/>'
            f'<stop offset=".6" stop-color="{dark}"/><stop offset="1" stop-color="#0B0B1A"/></radialGradient>'
        )
    svg.append("</defs>")

    svg.append(f'<rect width="{width}" height="{height}" rx="18" fill="url(#space)"/>')
    svg.append(f'<ellipse cx="{cx - 220}" cy="{cy - 60}" rx="300" ry="170" fill="url(#neb1)"/>')
    svg.append(f'<ellipse cx="{cx + 250}" cy="{cy + 90}" rx="280" ry="160" fill="url(#neb2)"/>')
    svg.append(f'<ellipse cx="{cx + 120}" cy="{cy - 170}" rx="200" ry="110" fill="url(#neb3)"/>')
    svg.append(starfield(width, height, 190, seed=7))
    svg.append(shooting_stars(width - 80, 70))

    svg.append(
        '<text x="40" y="52" class="mono" font-size="13" letter-spacing="3" fill="#A78BFA">✦ GALAXY MAP</text>'
        '<text x="40" y="86" font-size="26" font-weight="700" fill="#F5F3FF">Everything I build, and how it connects</text>'
        '<text x="40" y="110" font-size="14" fill="#A5A3C7">Planet size is stars. Constellation lines join projects '
        "that share a language or a topic.</text>"
    )

    # Orbits
    for radius, ry_scale in ((180, 0.86), (335, 0.70)):
        svg.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="{radius}" ry="{radius * ry_scale}" fill="none" stroke="#8B5CF6" '
            f'stroke-opacity=".28" stroke-width="1" stroke-dasharray="2 6"/>'
        )

    # Constellation lines
    for a, b, weight in links:
        mx, my = (a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2
        qx, qy = mx + (cx - mx) * 0.35, my + (cy - my) * 0.35
        opacity = min(0.18 + 0.12 * weight, 0.6)
        svg.append(
            f'<path class="flow" d="M{a["x"]:.1f},{a["y"]:.1f} Q{qx:.1f},{qy:.1f} {b["x"]:.1f},{b["y"]:.1f}" '
            f'fill="none" stroke="#93C5FD" stroke-opacity="{opacity:.2f}" stroke-width="1.1"/>'
        )

    # Sun: the avatar
    svg.append(f'<circle class="pulse" cx="{cx}" cy="{cy}" r="95" fill="url(#sun)"/>')
    svg.append(
        f'<g transform="translate({cx},{cy})"><circle r="50" fill="#0B0B1A" stroke="#FCD34D" stroke-width="2.5" '
        f'filter="url(#glow)"/><image href="{user["avatar"]}" xlink:href="{user["avatar"]}" x="-46" y="-46" '
        'width="92" height="92" clip-path="url(#avatar)"/></g>'
    )

    # Planets
    for node in nodes:
        repo, x, y, r = node["repo"], node["x"], node["y"], node["r"]
        lang = repo.get("language")
        _, _, abbrev = LANG_COLORS.get(lang, DEFAULT_LANG)
        key = "lang-" + "".join(ch for ch in lang if ch.isalnum()).lower() if lang in LANG_COLORS else "lang-default"
        name = repo["name"] if len(repo["name"]) <= 22 else repo["name"][:20] + "…"
        svg.append(f'<a href="{escape(repo["html_url"])}" target="_blank"><g>')
        svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 7:.1f}" fill="#A78BFA" opacity=".12"/>')
        svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#{key})" stroke="#E9D5FF" stroke-opacity=".35"/>')
        if repo["stargazers_count"] == max_stars:
            svg.append(
                f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r * 1.55:.1f}" ry="{r * 0.38:.1f}" fill="none" '
                f'stroke="#FDE68A" stroke-opacity=".55" stroke-width="2" transform="rotate(-18 {x:.1f} {y:.1f})"/>'
            )
        svg.append(
            f'<text x="{x:.1f}" y="{y + 4.5:.1f}" text-anchor="middle" font-size="{max(11, r * 0.5):.0f}" '
            f'font-weight="800" fill="#fff" class="mono">{escape(abbrev)}</text>'
        )
        svg.append(
            f'<text x="{x:.1f}" y="{y + r + 18:.1f}" text-anchor="middle" font-size="13" font-weight="600" '
            f'fill="#F5F3FF">{escape(name)}</text>'
            f'<text x="{x:.1f}" y="{y + r + 33:.1f}" text-anchor="middle" font-size="11" fill="#FCD34D" class="mono">'
            f'★ {repo["stargazers_count"]}</text>'
        )
        svg.append("</g></a>")

    # Legend
    counts: dict[str, int] = {}
    for node in nodes:
        lang = node["repo"].get("language") or "Other"
        counts[lang] = counts.get(lang, 0) + 1
    lx = 40
    for lang, count in sorted(counts.items(), key=lambda kv: -kv[1]):
        dark, light, _ = LANG_COLORS.get(lang, DEFAULT_LANG)
        svg.append(
            f'<circle cx="{lx + 6}" cy="{height - 30}" r="6" fill="{dark}" stroke="{light}"/>'
            f'<text x="{lx + 18}" y="{height - 25.5}" font-size="13" fill="#C4B5FD" class="mono">{escape(lang)} · {count}</text>'
        )
        lx += 36 + 9 * len(f"{lang} · {count}")
    svg.append(
        f'<text x="{width - 40}" y="{height - 25.5}" text-anchor="end" font-size="11" fill="#6B6990" class="mono">'
        f"{len(nodes)} planets · {sum(n['repo']['stargazers_count'] for n in nodes)} ★</text>"
    )
    svg.append("</svg>")
    return "\n".join(svg)


def build_header(name: str, tagline: str) -> str:
    width, height = 1200, 300
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(name)}">
{STYLE}
<defs>{NEBULA_DEFS}
<linearGradient id="title" x1="0" x2="1"><stop offset="0" stop-color="#E9D5FF"/><stop offset=".5" stop-color="#FFFFFF"/><stop offset="1" stop-color="#BFDBFE"/></linearGradient>
<radialGradient id="planet" cx="30%" cy="30%" r="80%"><stop offset="0" stop-color="#C4B5FD"/><stop offset=".55" stop-color="#6D28D9"/><stop offset="1" stop-color="#1E1048"/></radialGradient>
<radialGradient id="moon" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#E0F2FE"/><stop offset="1" stop-color="#1E3A8A"/></radialGradient>
</defs>
<rect width="{width}" height="{height}" rx="20" fill="url(#space)"/>
<ellipse cx="260" cy="120" rx="360" ry="150" fill="url(#neb1)"/>
<ellipse cx="960" cy="200" rx="340" ry="140" fill="url(#neb2)"/>
<ellipse cx="640" cy="40" rx="260" ry="90" fill="url(#neb3)"/>
{starfield(width, height, 230, seed=11)}
{shooting_stars(width - 120, 60)}
<g transform="translate(1040 150)">
  <circle r="62" fill="url(#planet)" filter="url(#glow)"/>
  <ellipse rx="104" ry="20" fill="none" stroke="#FDE68A" stroke-opacity=".7" stroke-width="3" transform="rotate(-20)"/>
  <g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="24s" repeatCount="indefinite"/><circle cx="0" cy="-100" r="9" fill="url(#moon)"/></g>
</g>
<text x="80" y="150" font-size="58" font-weight="800" fill="url(#title)" filter="url(#glow)">{escape(name)}</text>
<text x="84" y="196" font-size="21" fill="#C4B5FD" class="mono" letter-spacing="1">{escape(tagline)}</text>
<text x="84" y="236" font-size="14" fill="#8B88B8" class="mono" letter-spacing="4">✦ SECURING THE AI GALAXY, ONE COMMIT AT A TIME ✦</text>
</svg>
"""


def build_footer() -> str:
    width, height = 1200, 120
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="">
{STYLE}
<defs>{NEBULA_DEFS}
<linearGradient id="horizon" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05050F" stop-opacity="0"/><stop offset="1" stop-color="#7C3AED" stop-opacity=".45"/></linearGradient>
</defs>
<rect width="{width}" height="{height}" rx="20" fill="url(#space)"/>
<rect width="{width}" height="{height}" rx="20" fill="url(#horizon)"/>
{starfield(width, height, 110, seed=23)}
{shooting_stars(width - 200, 30)}
<text x="{width / 2}" y="68" text-anchor="middle" font-size="15" fill="#C4B5FD" class="mono" letter-spacing="5">TO INFINITY AND BEYOND ✦ THANKS FOR VISITING</text>
</svg>
"""


def main() -> None:
    profile = api(f"/users/{USER}")
    repos = [
        r
        for r in api(f"/users/{USER}/repos?per_page=100&type=owner")
        if not r["fork"] and not r["archived"] and r["name"].lower() != USER.lower()
    ]
    user = {"avatar": avatar_data_uri(profile["avatar_url"])}
    OUT.mkdir(exist_ok=True)
    (OUT / "galaxy-map.svg").write_text(build_map(user, repos), encoding="utf-8")
    (OUT / "header.svg").write_text(
        build_header(profile.get("name") or USER, "AI Engineering · Cybersecurity · Full-Stack"), encoding="utf-8"
    )
    (OUT / "footer.svg").write_text(build_footer(), encoding="utf-8")
    print(f"Wrote {len(repos)} planets to {OUT}")


if __name__ == "__main__":
    main()
