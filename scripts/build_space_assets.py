"""Build the space-themed SVGs for the profile README.

Writes assets/galaxy-map.svg (repos as planets around the owner, sized by stars, linked when
they share a language or a topic), assets/header.svg and assets/footer.svg. Standard library only.

    python scripts/build_space_assets.py [username]

Set GITHUB_TOKEN to raise the API rate limit.
"""

from __future__ import annotations

import base64
import json
import math
import os
import sys
import urllib.request
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cards  # noqa: E402
import scenes  # noqa: E402
import space_scene as sc  # noqa: E402

USER = sys.argv[1] if len(sys.argv) > 1 else "Pranay-Kumar-02"
OUT = Path(__file__).resolve().parent.parent / "assets"

# Language -> (legend colour, surface palette for space_scene.planet)
LANGUAGES = {
    "Python": ("#5B8FD6", (0.30, 0.06, 0.50, 0.10, 0.85, 0.22)),
    "JavaScript": ("#E8C547", (0.95, 0.16, 0.72, 0.08, 0.32, 0.03)),
    "TypeScript": ("#3FA4E8", (0.22, 0.04, 0.62, 0.14, 0.92, 0.26)),
    "HTML": ("#E8784A", (0.95, 0.16, 0.48, 0.05, 0.30, 0.04)),
    "C#": ("#5FBF6A", (0.30, 0.04, 0.80, 0.10, 0.40, 0.06)),
}
OTHER = ("#A78BFA", (0.62, 0.06, 0.50, 0.04, 0.85, 0.18))


def api(path: str) -> object:
    request = urllib.request.Request(f"https://api.github.com{path}")
    request.add_header("Accept", "application/vnd.github+json")
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def avatar_data_uri(url: str) -> str:
    with urllib.request.urlopen(f"{url}&s=200" if "?" in url else f"{url}?s=200", timeout=30) as response:
        kind = response.headers.get_content_type() or "image/png"
        return f"data:{kind};base64,{base64.b64encode(response.read()).decode()}"


def build_map(avatar: str, repos: list[dict]) -> str:
    w, h = 1000, 860
    cx, cy = w / 2, 470
    p = "g"
    repos = sorted(repos, key=lambda r: (-r["stargazers_count"], r["name"]))
    max_stars = max((r["stargazers_count"] for r in repos), default=1) or 1

    inner, outer = repos[: min(5, len(repos))], repos[5:]
    orbits = ((inner, 190, -90, 0.84), (outer, 350, -45, 0.68))
    nodes = []
    for ring, radius, offset, squash in orbits:
        for i, repo in enumerate(ring):
            x, y = sc.angle_point(cx, cy, radius, radius * squash, offset + 360 * i / max(len(ring), 1))
            nodes.append({"repo": repo, "x": x, "y": y, "r": 19 + 15 * math.sqrt(repo["stargazers_count"] / max_stars)})

    def tags(repo: dict) -> set[str]:
        found = set(repo.get("topics") or [])
        if repo.get("language"):
            found.add(f"lang:{repo['language']}")
        return found

    links = [
        (a, b, len(tags(a["repo"]) & tags(b["repo"])))
        for i, a in enumerate(nodes)
        for b in nodes[i + 1 :]
        if tags(a["repo"]) & tags(b["repo"])
    ]

    bg_defs, bg = sc.background(p, w, h, seed=17, band=(0, 0.15, 1, 0.85), radius=22, density=0.9)
    defs, bodies = [bg_defs], []
    for k, node in enumerate(nodes):
        repo = node["repo"]
        _, palette = LANGUAGES.get(repo.get("language"), OTHER)
        d, b = sc.planet(
            f"{p}{k}",
            round(node["x"], 1),
            round(node["y"], 1),
            round(node["r"], 1),
            tilt=-20 + 7 * k,
            seed=5 + k,
            palette=palette,
            rings=repo["stargazers_count"] == max_stars,
            tint=None,
        )
        defs.append(d)
        bodies.append((node, b))

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="Galaxy map of {escape(USER)}\'s projects">',
        sc.STYLE,
        "<defs>",
        *defs,
        f"""<clipPath id="ava"><circle cx="{cx}" cy="{cy}" r="52"/></clipPath>
<radialGradient id="corona" cx="{cx}" cy="{cy}" r="150" gradientUnits="userSpaceOnUse">
  <stop offset=".3" stop-color="#FDE68A" stop-opacity=".55"/><stop offset=".45" stop-color="#F59E0B" stop-opacity=".22"/>
  <stop offset=".7" stop-color="#8B5CF6" stop-opacity=".08"/><stop offset="1" stop-color="#8B5CF6" stop-opacity="0"/>
</radialGradient>
<linearGradient id="sunrim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FEF3C7"/><stop offset="1" stop-color="#F59E0B"/></linearGradient>
<linearGradient id="hname" x1="0" x2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#C4B5FD"/></linearGradient>""",
        "</defs>",
        f'<g clip-path="url(#{p}frame)">',
        bg,
        sc.meteor(p, 880, 70, 3),
        sc.vignette(p, w, h),
        # Title block
        '<text x="48" y="62" class="mono" font-size="12" letter-spacing="4.5" fill="#A5B4FC">✦  GALAXY MAP</text>',
        '<text x="46" y="104" font-size="32" font-weight="300" letter-spacing="-.4" fill="url(#hname)">Everything I build, '
        '<tspan font-weight="700">and how it connects</tspan></text>',
        '<text x="48" y="134" font-size="14.5" fill="#A3A8D4">Planet size is stars. Light trails join projects that share '
        "a language or a topic.</text>",
    ]

    for radius, squash in ((190, 0.84), (350, 0.68)):
        svg.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="{radius}" ry="{radius * squash:.1f}" fill="none" stroke="#C7D2FE" '
            f'stroke-opacity=".14" stroke-width="1"/>'
        )

    for a, b, weight in links:
        mx, my = (a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2
        qx, qy = mx + (cx - mx) * 0.35, my + (cy - my) * 0.35
        svg.append(
            f'<path class="flow" d="M{a["x"]:.1f},{a["y"]:.1f} Q{qx:.1f},{qy:.1f} {b["x"]:.1f},{b["y"]:.1f}" fill="none" '
            f'stroke="#A5B4FC" stroke-opacity="{min(0.26 + 0.12 * weight, 0.65):.2f}" stroke-width="1.2"/>'
        )

    # The owner as the system's star.
    svg.append(f'<circle class="breathe" cx="{cx}" cy="{cy}" r="150" fill="url(#corona)"/>')
    svg.append(
        f'<image href="{avatar}" xlink:href="{avatar}" x="{cx - 52}" y="{cy - 52}" width="104" height="104" '
        f'clip-path="url(#ava)" preserveAspectRatio="xMidYMid slice"/>'
        f'<circle cx="{cx}" cy="{cy}" r="53" fill="none" stroke="url(#sunrim)" stroke-width="2.5"/>'
        f'<circle cx="{cx}" cy="{cy}" r="60" fill="none" stroke="#FDE68A" stroke-opacity=".25" stroke-width="1"/>'
    )

    for node, body in bodies:
        repo, x, y, r = node["repo"], node["x"], node["y"], node["r"]
        colour, _ = LANGUAGES.get(repo.get("language"), OTHER)
        name = repo["name"] if len(repo["name"]) <= 22 else repo["name"][:20] + "…"
        svg.append(f'<a href="{escape(repo["html_url"])}" target="_blank"><g>{body}')
        svg.append(
            f'<text x="{x:.1f}" y="{y + r + 20:.1f}" text-anchor="middle" font-size="13.5" font-weight="600" '
            f'fill="#F1F0FF">{escape(name)}</text>'
            f'<text x="{x:.1f}" y="{y + r + 36:.1f}" text-anchor="middle" font-size="11" class="mono" fill="#8F94C4">'
            f'<tspan fill="{colour}">●</tspan> {escape(repo.get("language") or "Other")}  '
            f'<tspan fill="#FCD34D">★</tspan> {repo["stargazers_count"]}</text>'
        )
        svg.append("</g></a>")

    counts: dict[str, int] = {}
    for node in nodes:
        lang = node["repo"].get("language") or "Other"
        counts[lang] = counts.get(lang, 0) + 1
    lx = 48
    for lang, count in sorted(counts.items(), key=lambda kv: -kv[1]):
        colour, _ = LANGUAGES.get(lang, OTHER)
        label = f"{lang} · {count}"
        svg.append(
            f'<circle cx="{lx + 5}" cy="{h - 36}" r="4.5" fill="{colour}"/>'
            f'<text x="{lx + 16}" y="{h - 32}" font-size="12" class="mono" fill="#B4B8E0">{escape(label)}</text>'
        )
        lx += 34 + 7.6 * len(label)
    svg.append(
        f'<text x="{w - 48}" y="{h - 32}" text-anchor="end" font-size="11" class="mono" fill="#5E6390" letter-spacing="1.5">'
        f"{len(nodes)} PLANETS · {sum(n['repo']['stargazers_count'] for n in nodes)} ★</text>"
    )
    svg.append("</g>")
    svg.append(sc.frame(w, h, 22))
    svg.append("</svg>")
    return "\n".join(svg)


def main() -> None:
    profile = api(f"/users/{USER}")
    repos = [
        r
        for r in api(f"/users/{USER}/repos?per_page=100&type=owner")
        if not r["fork"] and not r["archived"] and r["name"].lower() != USER.lower()
    ]
    OUT.mkdir(exist_ok=True)
    (OUT / "galaxy-map.svg").write_text(build_map(avatar_data_uri(profile["avatar_url"]), repos), encoding="utf-8")
    (OUT / "header.svg").write_text(
        scenes.header(
            profile.get("name") or USER,
            ["AI Engineering", "Cybersecurity", "Full-Stack"],
            "Building AI-native security tools: LLM red teaming, threat intelligence and agentic systems.",
            "17.38°N  78.48°E   ·   HYDERABAD, IN   ·   VIT VELLORE '28",
        ),
        encoding="utf-8",
    )
    (OUT / "footer.svg").write_text(
        scenes.footer("Thanks for stopping by · Let's build something intelligent and secure"), encoding="utf-8"
    )
    order = list(cards.PROJECTS)  # curated order first, then any new repository by stars
    ordered = sorted(repos, key=lambda r: (order.index(r["name"]) if r["name"] in order else len(order),
                                           -r["stargazers_count"], r["name"]))
    max_stars = max((r["stargazers_count"] for r in ordered), default=0)
    for old in OUT.glob("project-*.svg"):
        old.unlink()
    for i, repo in enumerate(ordered):
        (OUT / f"project-{i + 1:02d}.svg").write_text(cards.project_card(repo, i, len(ordered), max_stars), encoding="utf-8")
    (OUT / "projects.json").write_text(
        json.dumps([{"file": f"project-{i + 1:02d}.svg", "name": r["name"], "url": r["html_url"],
                     "title": (cards.PROJECTS.get(r["name"]) or {}).get("title", r["name"])} for i, r in enumerate(ordered)],
                   indent=2) + "\n",
        encoding="utf-8",
    )

    readme = OUT.parent / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        start, end = "<!-- PROJECTS:START -->", "<!-- PROJECTS:END -->"
        if start in text and end in text:
            links = "\n".join(
                f'<a href="{r["html_url"]}"><img src="./assets/project-{i + 1:02d}.svg" width="100%" '
                f'alt="{escape((cards.PROJECTS.get(r["name"]) or {}).get("title", r["name"]))}" /></a>'
                for i, r in enumerate(ordered)
            )
            head, rest = text.split(start, 1)
            text = f'{head}{start}\n<div align="center">\n{links}\n</div>\n{end}{rest.split(end, 1)[1]}'
            readme.write_text(text, encoding="utf-8", newline="\n")

    prs: dict[str, list[dict]] = {}
    found = api(f"/search/issues?q=author:{USER}+type:pr+-user:{USER}&per_page=100")
    for item in found["items"]:
        repo = item["repository_url"].split("/repos/", 1)[1]
        prs.setdefault(repo, []).append(
            {"state": item["state"], "merged": bool((item.get("pull_request") or {}).get("merged_at")), "title": item["title"]}
        )
    (OUT / "missions.svg").write_text(cards.missions_panel(prs), encoding="utf-8")
    print(f"Wrote {len(repos)} planets, {len(ordered)} project cards and {sum(map(len, prs.values()))} PRs to {OUT}")


if __name__ == "__main__":
    main()
