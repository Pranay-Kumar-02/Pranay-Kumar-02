"""Animated project cards (one planet system per repository) and the open-source missions panel."""

from __future__ import annotations

from html import escape

import space_scene as sc

# Curated copy for each project. A repository missing here falls back to its description and topics.
PROJECTS: dict[str, dict] = {
    "sentinel-ai": {
        "title": "Sentinel AI",
        "tagline": "AI-native cyber threat intelligence",
        "points": [
            "LLM reasoning and OSINT (VirusTotal, WHOIS, Safe Browsing) reconciled by severity",
            "Forensics for screenshots, QR codes, PDF/DOCX and raw email (SPF, DKIM, DMARC)",
            "3D live threat globe, breach monitor and MITRE ATT&CK mapping",
        ],
        "tech": ["React", "Three.js", "FastAPI", "Python", "OpenRouter"],
    },
    "textora-engine": {
        "title": "Textora Engine",
        "tagline": "Video to clean, reproducible AI datasets",
        "points": [
            "Caption-first ingestion with a faster-whisper fallback and quality gates",
            "Durable SQLite-WAL job queue, lineage manifests, dataset versioning, RAG chunker",
            "SSRF-hardened, 97 automated tests, CLI + REST API + Python SDK",
        ],
        "tech": ["Python", "FastAPI", "Whisper", "FFmpeg", "Docker"],
    },
    "flux-v2x": {
        "palette": (0.18, 0.03, 0.72, 0.12, 0.7, 0.16),
        "title": "FluxV2X",
        "tagline": "Context-aware network security for vehicular networks",
        "points": [
            "Tells benign V2X traffic surges apart from malicious flooding (ACAFDM)",
            "SUMO + NS-3 co-simulation with a Three.js digital twin of the road network",
            "Reproducible ML experiments, policy evaluation and CI security regressions",
        ],
        "tech": ["Python", "FastAPI", "scikit-learn", "SUMO", "TypeScript", "Three.js"],
    },
    "elucis-ai": {
        "palette": (0.88, 0.12, 0.36, 0.05, 0.72, 0.18),
        "title": "Elucis AI",
        "tagline": "Evidence-led customer intelligence",
        "points": [
            "Turns reviews, tickets and call transcripts into themes and RICE/ICE rankings",
            "Drafts PRDs and a Now/Next/Later roadmap, every figure traced to its source",
            "Masks personal data and runs its models locally through Ollama",
        ],
        "tech": ["FastAPI", "React", "PostgreSQL", "pgvector", "Ollama"],
    },
    "supportflow-ai": {
        "palette": (0.58, 0.08, 0.4, 0.05, 0.98, 0.25),
        "title": "SupportFlow AI",
        "tagline": "Agentic customer support automation",
        "points": [
            "Supervisor agent routes intent to Sales, Technical, Billing and Account agents",
            "RAG knowledge retrieval with persistent conversation memory",
            "Human-in-the-loop approvals, running on local models through Ollama",
        ],
        "tech": ["LangGraph", "LangChain", "Ollama", "RAG", "SQLite"],
    },
    "veyra-visual-compiler": {
        "palette": (0.55, 0.22, 0.82, 0.27, 0.95, 0.36),
        "title": "Veyra Visual Compiler",
        "tagline": "Watch a program compile, stage by stage",
        "points": [
            "Source flows live through tokens, AST, symbol table and semantic analysis",
            "Recursive-descent parser with diagnostics that update as you type",
            "Interpreted output rendered alongside every compiler stage",
        ],
        "tech": ["Python", "Lexer", "Parser", "AST", "D3.js", "CodeMirror"],
    },
    "trafiora": {
        "title": "Trafiora",
        "tagline": "Database workload intelligence and reliability",
        "points": [
            "Observe, diagnose, reproduce, compare, protect: one loop for SQL performance",
            "Replays real, skewed load in disposable environments to prove each fix",
            "Circuit breakers, pool caps and CI gates that stop query regressions",
        ],
        "tech": ["TypeScript", "SQL", "PostgreSQL", "Docker", "CI"],
    },
    "spendly": {
        "palette": (0.72, 0.1, 0.88, 0.14, 0.38, 0.05),
        "title": "Spendly",
        "tagline": "AI-powered personal finance",
        "points": [
            "Budgeting, expense analytics and goal tracking with visual insights",
            "AI financial advisor and chatbot with Indian-language support",
            "Designed for Indian families, students and senior citizens",
        ],
        "tech": ["React", "Framer Motion", "Recharts", "Firebase", "OpenRouter"],
    },
    "pranay-portfolio": {
        "title": "Engineering Portfolio",
        "tagline": "Interactive case studies of my work",
        "points": [
            "Editorial dark interface with Swiss typography and hairline detail",
            "Ctrl+K command palette across projects, skills and quick actions",
            "Recruiter fast-track drawer with a one-click candidate snapshot",
        ],
        "tech": ["HTML", "CSS", "JavaScript", "Vercel"],
    },
}

LANGUAGES = {
    "Python": ("#5B8FD6", (0.30, 0.06, 0.50, 0.10, 0.85, 0.22)),
    "JavaScript": ("#E8C547", (0.95, 0.16, 0.72, 0.08, 0.32, 0.03)),
    "TypeScript": ("#3FA4E8", (0.22, 0.04, 0.62, 0.14, 0.92, 0.26)),
    "HTML": ("#E8784A", (0.95, 0.16, 0.48, 0.05, 0.30, 0.04)),
    "C#": ("#5FBF6A", (0.30, 0.04, 0.80, 0.10, 0.40, 0.06)),
}
OTHER = ("#A78BFA", (0.62, 0.06, 0.50, 0.04, 0.85, 0.18))


def _wrap(text: str, limit: int) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > limit:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return lines + [line] if line else lines


def project_card(repo: dict, index: int, total: int, max_stars: int) -> str:
    w, h = 1000, 280
    p = f"c{index}"
    info = PROJECTS.get(repo["name"]) or {
        "title": repo["name"].replace("-", " ").title(),
        "tagline": _wrap(repo.get("description") or "", 60)[0] if repo.get("description") else "",
        "points": _wrap(repo.get("description") or "", 88)[1:4],
        "tech": [t for t in (repo.get("topics") or [])][:5] or [repo.get("language") or "Code"],
    }
    lang = repo.get("language") or "Other"
    colour, palette = LANGUAGES.get(lang, OTHER)
    palette = info.get("palette", palette)
    right = index % 2 == 1
    pcx, pcy, pr = (w - 160 if right else 160), 140, 72
    tx = 70 if right else 320

    m_defs, m_back, m_front = sc.orbiting_moon(p + "m", pcx, pcy, pr * 1.62, pr * 0.42, -14, 5.5, 16 + index * 2, -index)
    bg_defs, bg = sc.background(p, w, h, seed=31 + index * 5, band=(0.0, 0.0, 1.0, 1.0) if right else (0, 1, 1, 0),
                                radius=18, density=0.7)
    pl_defs, pl = sc.planet(p + "p", pcx, pcy, pr, tilt=-18 + (index * 9) % 30, seed=4 + index, palette=palette,
                            rings=repo["stargazers_count"] >= max_stars, tint=None, spin=70 + index * 6,
                            behind=m_back, front=m_front)

    # Tech stack drawn as a constellation along the bottom of the text column.
    tech = info["tech"][:6]
    span = 610
    step = span / max(len(tech) - 1, 1) if len(tech) > 1 else 0
    pts = [(tx + 8 + i * step * 0.92, 232 + (-9 if i % 2 else 7)) for i in range(len(tech))]
    seg_len = sum(((pts[i + 1][0] - pts[i][0]) ** 2 + (pts[i + 1][1] - pts[i][1]) ** 2) ** 0.5 for i in range(len(pts) - 1))
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    const = [
        f"<style>@keyframes {p}draw{{0%{{stroke-dashoffset:{seg_len:.0f}}}35%,80%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:-{seg_len:.0f}}}}}</style>",
        f'<polyline points="{poly}" fill="none" stroke="#A5B4FC" stroke-opacity=".55" stroke-width="1" '
        f'stroke-dasharray="{seg_len:.0f}" style="animation:{p}draw 9s ease-in-out infinite"/>',
    ]
    for i, ((x, y), name) in enumerate(zip(pts, tech)):
        ly = y + 19 if i % 2 == 0 else y - 11
        const.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="url(#{p}halo)"/>'
            f'<circle class="tw" style="animation-delay:{i * 0.6:.1f}s" cx="{x:.1f}" cy="{y:.1f}" r="2" fill="#fff"/>'
            f'<text x="{x:.1f}" y="{ly:.1f}" text-anchor="middle" class="mono" font-size="11" fill="#C7D2FE" '
            f'letter-spacing=".5">{escape(name)}</text>'
        )

    points = "".join(
        f'<text x="{tx + 16}" y="{140 + i * 24}" font-size="14" fill="#CBD5F5">{escape(pt)}</text>'
        f'<path d="M{tx + 3},{135 + i * 24} l2.2,-5 l2.2,5 l-2.2,5z" fill="{colour}" opacity=".9"/>'
        for i, pt in enumerate(info["points"][:3])
    )
    label = f"PLANET {index + 1:02d} / {total:02d}   ·   {lang.upper()}"
    stats = f"★ {repo['stargazers_count']}" + (f"   ⑂ {repo['forks_count']}" if repo.get("forks_count") else "")
    hx = w - 40 if not right else tx + span + 10
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(info['title'])}: {escape(info['tagline'])}">
<title>{escape(info['title'])}</title>
{sc.STYLE}
<defs>{bg_defs}{pl_defs}{m_defs}
<linearGradient id="{p}title" x1="0" x2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#C4B5FD"/></linearGradient>
<linearGradient id="{p}shadow" x1="{1 if right else 0}" x2="{0 if right else 1}"><stop offset=".25" stop-color="#020209" stop-opacity="0"/><stop offset=".55" stop-color="#020209" stop-opacity=".45"/><stop offset="1" stop-color="#020209" stop-opacity=".6"/></linearGradient>
</defs>
<g clip-path="url(#{p}frame)">
{bg}
<rect width="{w}" height="{h}" fill="url(#{p}shadow)"/>
{pl}
{sc.meteor(p, w - 300 if not right else 520, 40, 3 + index * 1.7)}
{sc.vignette(p, w, h)}
<text x="{tx}" y="48" class="mono" font-size="11" letter-spacing="3.2" fill="#8B92C9">{escape(label)}</text>
<text x="{hx}" y="48" text-anchor="end" class="mono" font-size="12" fill="#FCD34D" letter-spacing="1">{escape(stats)}</text>
<text x="{tx - 2}" y="88" font-size="30" font-weight="700" letter-spacing="-.3" fill="url(#{p}title)">{escape(info['title'])}</text>
<text x="{tx}" y="113" font-size="15" fill="{colour}" opacity=".95">{escape(info['tagline'])}</text>
{points}
{"".join(const)}
</g>
{sc.frame(w, h, 18)}
</svg>
"""


# Open-source missions. PR counts and titles come from the GitHub search API at build time.
MISSIONS = [
    {
        "repo": "microsoft/PyRIT",
        "org": "MICROSOFT  ·  AI RED TEAM",
        "name": "PyRIT",
        "blurb": "Python Risk Identification Tool for generative AI red teaming",
        "focus": "Closed bypasses in its security scorers: path traversal, reverse shells, LDAP and SQL injection",
    },
    {
        "repo": "NVIDIA/garak",
        "org": "NVIDIA  ·  AI SECURITY",
        "name": "garak",
        "blurb": "The LLM vulnerability scanner",
        "focus": "Startup validation that rejects out-of-range eval_threshold and generations values",
    },
    {
        "repo": "reactiveui/ReactiveUI",
        "org": ".NET FOUNDATION",
        "name": "ReactiveUI",
        "blurb": "Cross-platform functional reactive MVVM framework for .NET",
        "focus": "WPF dispatcher scheduler fix, carried into ReactiveUI 24.3.0 with co-author credit",
        "status": ("SHIPPED", "#34D399"),
    },
    {
        "repo": "ConvoBrains/zero-cost-crm",
        "org": "CONVOBRAINS  ·  OPEN-SOURCE CRM",
        "name": "zero-cost-crm",
        "blurb": "Self-hosted CRM for small sales teams",
        "focus": "Relative timestamps with the full date on hover",
    },
    {
        "repo": "vyshnavi-999/10X-Tech",
        "org": "10X TECHNOLOGIES  ·  INTERNSHIP",
        "name": "10X Technologies web platform",
        "blurb": "Company site and in-browser AI experiences",
        "focus": "In-browser Qwen WebGPU RAG chatbot, particle image transitions, API cost calculator",
    },
]


def missions_panel(prs_by_repo: dict[str, list[dict]]) -> str:
    rows = [m for m in MISSIONS if prs_by_repo.get(m["repo"])]
    w = 1000
    row_h = 132
    top = 150
    h = top + row_h * len(rows) + 40
    p = "o"
    bg_defs, bg = sc.background(p, w, h, seed=41, band=(0, 0, 1, 1), radius=22, density=0.85)
    line_x = 86
    parts = []
    total_prs = sum(len(prs_by_repo[m["repo"]]) for m in rows)
    total_merged = sum(1 for m in rows for pr in prs_by_repo[m["repo"]] if pr["merged"])
    for i, m in enumerate(rows):
        prs = prs_by_repo[m["repo"]]
        merged = sum(pr["merged"] for pr in prs)
        open_ = sum(pr["state"] == "open" for pr in prs)
        if "status" in m:
            status, scol = m["status"]
        elif merged:
            status, scol = "MERGED", "#34D399"
        elif open_:
            status, scol = "IN REVIEW", "#60A5FA"
        else:
            status, scol = "CLOSED", "#94A3B8"
        y = top + i * row_h
        cy = y + 34
        count_label = f"{len(prs)} PR" + ("s" if len(prs) != 1 else "")
        detail = (f"{merged} merged" if merged else f"{open_} open" if open_ else "")
        chip_w = 14 + 8.2 * len(status)
        parts.append(f"""
<a href="https://github.com/{m['repo']}/pulls?q=is%3Apr+author%3APranay-Kumar-02" target="_blank"><g>
  <circle cx="{line_x}" cy="{cy}" r="20" fill="{scol}" opacity=".08"/>
  <circle cx="{line_x}" cy="{cy}" r="11" fill="none" stroke="{scol}" stroke-opacity=".7" stroke-width="1.2">
    <animate attributeName="r" values="9;22;9" dur="4s" begin="{i * 0.7}s" repeatCount="indefinite"/>
    <animate attributeName="stroke-opacity" values=".8;0;.8" dur="4s" begin="{i * 0.7}s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{line_x}" cy="{cy}" r="9" fill="url(#{p}halo)"/>
  <circle cx="{line_x}" cy="{cy}" r="3.2" fill="#fff"/>
  <text x="128" y="{y + 20}" class="mono" font-size="11" letter-spacing="3" fill="#8B92C9">{escape(m['org'])}</text>
  <text x="127" y="{y + 50}" font-size="24" font-weight="700" fill="url(#{p}title)">{escape(m['name'])}</text>
  <text x="128" y="{y + 72}" font-size="13.5" fill="#A5B4FC">{escape(m['blurb'])}</text>
  <text x="128" y="{y + 97}" font-size="14" fill="#CBD5F5">{escape(m['focus'])}</text>
  <rect x="{w - 48 - chip_w:.0f}" y="{y + 8}" width="{chip_w:.0f}" height="22" rx="11" fill="{scol}" fill-opacity=".12" stroke="{scol}" stroke-opacity=".55"/>
  <text x="{w - 48 - chip_w / 2:.0f}" y="{y + 23}" text-anchor="middle" class="mono" font-size="11" font-weight="700" letter-spacing="1.5" fill="{scol}">{status}</text>
  <text x="{w - 48}" y="{y + 60}" text-anchor="end" font-size="26" font-weight="300" fill="#F1F0FF">{escape(count_label)}</text>
  <text x="{w - 48}" y="{y + 80}" text-anchor="end" class="mono" font-size="11" letter-spacing="1" fill="#8B92C9">{escape(detail.upper())}</text>
  <rect x="128" y="{y + row_h - 14}" width="{w - 176}" height="1" fill="#C7D2FE" opacity="{0 if i == len(rows) - 1 else 0.07}"/>
</g></a>""")
    first, last = top + 34, top + (len(rows) - 1) * row_h + 34
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Open-source contributions">
<title>Open-source missions</title>
{sc.STYLE}
<defs>{bg_defs}
<linearGradient id="{p}title" x1="0" x2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#C4B5FD"/></linearGradient>
<linearGradient id="{p}beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A5B4FC" stop-opacity="0"/><stop offset=".1" stop-color="#A5B4FC" stop-opacity=".5"/><stop offset=".9" stop-color="#A5B4FC" stop-opacity=".5"/><stop offset="1" stop-color="#A5B4FC" stop-opacity="0"/></linearGradient>
<linearGradient id="{p}shade" x1="0" x2="1"><stop offset="0" stop-color="#020209" stop-opacity=".55"/><stop offset="1" stop-color="#020209" stop-opacity=".25"/></linearGradient>
</defs>
<g clip-path="url(#{p}frame)">
{bg}
<rect width="{w}" height="{h}" fill="url(#{p}shade)"/>
{sc.meteor(p, w - 160, 50, 4)}
{sc.vignette(p, w, h)}
<text x="48" y="62" class="mono" font-size="12" letter-spacing="4.5" fill="#A5B4FC">✦  OPEN-SOURCE MISSIONS</text>
<text x="46" y="102" font-size="30" font-weight="300" letter-spacing="-.3" fill="url(#{p}title)">Where I've shipped <tspan font-weight="700">beyond my own orbit</tspan></text>
<text x="{w - 48}" y="62" text-anchor="end" class="mono" font-size="11" letter-spacing="2" fill="#8B92C9">{total_prs} PULL REQUESTS  ·  {total_merged} MERGED  ·  {len(rows)} PROJECTS</text>
<rect x="{line_x - 0.5}" y="{first - 30}" width="1" height="{last - first + 60}" fill="url(#{p}beam)"/>
<circle r="3" fill="#E0E7FF"><animateMotion dur="7s" repeatCount="indefinite" path="M{line_x},{first - 30} L{line_x},{last + 30}"/>
  <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.9;1" dur="7s" repeatCount="indefinite"/></circle>
{"".join(parts)}
</g>
{sc.frame(w, h, 22)}
</svg>
"""


# Experience, newest first. Keep this honest: only what the role actually covers.
EXPERIENCE = [
    {
        "org": "INFOSYS SPRINGBOARD",
        "role": "AI Intern",
        "when": "ONGOING",
        "summary": "Virtual internship program in artificial intelligence and machine learning",
        "points": [
            "Applied AI / ML project work under Infosys Springboard mentorship",
            "Building on Springboard coursework in AI, data science and generative models",
        ],
        "tech": ["Python", "Machine Learning", "Generative AI"],
        "palette": (0.20, 0.04, 0.55, 0.12, 0.95, 0.30),
    },
    {
        "org": "10X TECHNOLOGIES",
        "role": "AI/ML, Model Training & Full-Stack Engineering Intern",
        "when": "AUG 2026 — PRESENT",
        "summary": "Model training, AI data pipelines and the company's web platform",
        "points": [
            "Model training workflows, large-scale data collection, OCR and transcription",
            "LLM / RAG / ONNX / GGUF pipelines, incl. an in-browser Qwen WebGPU RAG chatbot",
            "43 merged PRs to the web platform: WebGPU runtime, particle transitions, cost calculator",
        ],
        "tech": ["LLMs", "RAG", "OCR", "ONNX", "GGUF", "WebGPU", "React"],
        "palette": (0.90, 0.14, 0.50, 0.06, 0.62, 0.16),
    },
]


def experience_panel() -> str:
    w = 1000
    top = 140
    heights = [158 + 24 * len(j["points"]) for j in EXPERIENCE]
    starts = [top + sum(heights[:k]) for k in range(len(EXPERIENCE))]
    h = top + sum(heights) + 4
    p = "x"
    bg_defs, bg = sc.background(p, w, h, seed=53, band=(0, 1, 1, 0), radius=22, density=0.85)
    defs, rows = [bg_defs], []
    line_x = 104
    for i, job in enumerate(EXPERIENCE):
        y, row_h = starts[i], heights[i]
        pcx, pcy, pr = line_x, y + 52, 30
        m_defs, m_back, m_front = sc.orbiting_moon(f"{p}{i}m", pcx, pcy, pr * 1.75, pr * 0.5, -16, 3.2, 11 + i * 3, -i * 2)
        pl_defs, pl = sc.planet(f"{p}{i}p", pcx, pcy, pr, tilt=-15, seed=7 + i * 4, palette=job["palette"],
                                rings=False, tint=None, spin=40 + i * 9, behind=m_back, front=m_front)
        defs += [pl_defs, m_defs]
        tx = 176
        chip = job["when"]
        chip_w = 16 + 7.6 * len(chip)
        live = chip == "ONGOING" or chip.endswith("PRESENT")
        points = "".join(
            f'<path d="M{tx + 3},{y + 112 + k * 24} l2.2,-5 l2.2,5 l-2.2,5z" fill="#A5B4FC"/>'
            f'<text x="{tx + 16}" y="{y + 117 + k * 24}" font-size="14" fill="#CBD5F5">{escape(pt)}</text>'
            for k, pt in enumerate(job["points"])
        )
        tags_x, tags = tx, []
        for t in job["tech"]:
            tw = 18 + 6.9 * len(t)
            tags.append(
                f'<rect x="{tags_x:.0f}" y="{y + 108 + len(job["points"]) * 24}" width="{tw:.0f}" height="20" rx="10" '
                f'fill="#C7D2FE" fill-opacity=".06" stroke="#C7D2FE" stroke-opacity=".22"/>'
                f'<text x="{tags_x + tw / 2:.0f}" y="{y + 122 + len(job["points"]) * 24}" text-anchor="middle" class="mono" '
                f'font-size="11" fill="#C7D2FE">{escape(t)}</text>'
            )
            tags_x += tw + 8
        pulse = (
            f'<circle cx="{w - 56 - chip_w + 12:.0f}" cy="{y + 25}" r="3" fill="#34D399">'
            f'<animate attributeName="opacity" values="1;.25;1" dur="1.8s" repeatCount="indefinite"/></circle>'
            if live else ""
        )
        rows.append(f"""
{pl}
<text x="{tx}" y="{y + 30}" class="mono" font-size="11.5" letter-spacing="3.5" fill="#8B92C9">{escape(job['org'])}</text>
<text x="{tx - 1}" y="{y + 60}" font-size="23" font-weight="700" fill="url(#{p}title)">{escape(job['role'])}</text>
<text x="{tx}" y="{y + 84}" font-size="14" fill="#A5B4FC">{escape(job['summary'])}</text>
<rect x="{w - 48 - chip_w:.0f}" y="{y + 14}" width="{chip_w:.0f}" height="22" rx="11" fill="#34D399" fill-opacity="{.1 if live else 0}" stroke="{'#34D399' if live else '#8B92C9'}" stroke-opacity=".5"/>
{pulse}
<text x="{w - 48 - chip_w / 2 + (5 if live else 0):.0f}" y="{y + 29}" text-anchor="middle" class="mono" font-size="11" font-weight="700" letter-spacing="1.3" fill="{'#6EE7B7' if live else '#C7D2FE'}">{escape(chip)}</text>
{points}
{''.join(tags)}
<rect x="{tx}" y="{y + row_h - 14}" width="{w - tx - 48}" height="1" fill="#C7D2FE" opacity="{0 if i == len(EXPERIENCE) - 1 else 0.07}"/>
""")
    first, last = starts[0] + 52, starts[-1] + 52
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Experience: {escape(', '.join(j['role'] + ' at ' + j['org'].title() for j in EXPERIENCE))}">
<title>Flight log</title>
{sc.STYLE}
<defs>{''.join(defs)}
<linearGradient id="{p}title" x1="0" x2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#C4B5FD"/></linearGradient>
<linearGradient id="{p}beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A5B4FC" stop-opacity="0"/><stop offset=".15" stop-color="#A5B4FC" stop-opacity=".45"/><stop offset=".85" stop-color="#A5B4FC" stop-opacity=".45"/><stop offset="1" stop-color="#A5B4FC" stop-opacity="0"/></linearGradient>
<linearGradient id="{p}shade" x1="0" x2="1"><stop offset="0" stop-color="#020209" stop-opacity=".5"/><stop offset="1" stop-color="#020209" stop-opacity=".2"/></linearGradient>
</defs>
<g clip-path="url(#{p}frame)">
{bg}
<rect width="{w}" height="{h}" fill="url(#{p}shade)"/>
{sc.meteor(p, w - 180, 46, 6)}
{sc.vignette(p, w, h)}
<text x="48" y="62" class="mono" font-size="12" letter-spacing="4.5" fill="#A5B4FC">✦  FLIGHT LOG</text>
<text x="46" y="102" font-size="30" font-weight="300" letter-spacing="-.3" fill="url(#{p}title)">Where I'm <tspan font-weight="700">in orbit right now</tspan></text>
<rect x="{line_x - 0.5}" y="{first - 60}" width="1" height="{last - first + 140}" fill="url(#{p}beam)"/>
<circle r="2.6" fill="#E0E7FF"><animateMotion dur="6s" repeatCount="indefinite" path="M{line_x},{first + 40} L{line_x},{last - 40}"/>
  <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.15;.85;1" dur="6s" repeatCount="indefinite"/></circle>
{''.join(rows)}
</g>
{sc.frame(w, h, 22)}
</svg>
"""
