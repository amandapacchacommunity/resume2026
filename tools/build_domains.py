"""Build the domain-specific portfolio pages from data/portfolio.json.

Each project is described once in data/portfolio.json and linked from every
domain page that lists it; the dashboards themselves stay in their own
repositories. Run from the repository root:

    python3 tools/build_domains.py

Writes <slug>/index.html for each domain. Standard library only.
"""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MONTHS = {m: i for i, m in enumerate(
    "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), start=1)}


def _start(time: str) -> tuple[int, int]:
    """Sort key: (year, month) of the start of a "Mon YYYY – ..." range."""
    m = re.match(r"([A-Z][a-z]{2}) (\d{4})", time)
    return (int(m.group(2)), MONTHS[m.group(1)]) if m else (0, 0)


def _t(s: str) -> str:
    return escape(s, quote=False)


def _a(s: str) -> str:
    return escape(s, quote=True)


def head(site: dict, d: dict) -> str:
    base = site["base_url"]
    url = f"{base}{d['slug']}/"
    return f"""<!doctype html><html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{_t(d['title'])}</title>
<meta name="description" content="{_a(d['description'])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Amanda Paccha">
<meta property="og:title" content="{_a(d['title'])}">
<meta property="og:description" content="{_a(d['description'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{base}{d['image']}">
<meta property="og:image:alt" content="{_a(d['image_alt'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{_a(d['title'])}">
<meta name="twitter:description" content="{_a(d['description'])}">
<meta name="twitter:image" content="{base}{d['image']}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Fraunces:opsz,wght@9..144,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../style.css?v={site['css_version']}"><script src="../script.js" defer></script></head><body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"><nav class="nav wrap" aria-label="Primary navigation"><a class="brand" href="../index.html"><span>AP</span>Amanda Paccha</a><button class="menu-button" aria-expanded="false" aria-controls="nav-links">Menu</button><div class="nav-links" id="nav-links"><a href="../portfolio.html">Work</a><a href="../experience.html">Experience</a><a href="../about.html">About</a><a class="nav-cta" href="../contact.html">Let’s talk</a></div></nav></header>
"""


def project_row(p: dict) -> str:
    media = ""
    if p.get("video"):
        media = (f'<video data-loop-demo autoplay muted loop playsinline preload="metadata" '
                 f'poster="../{p["image"]}" aria-hidden="true"><source src="../{p["video"]}" '
                 f'type="video/mp4"></video>')
    elif p.get("image"):
        media = f'<img src="../{p["image"]}" alt="{_a(p["alt"])}" loading="lazy">'
    body = (f'<div><p class="project-type">{_t(p["type"])}</p><h3>{_t(p["title"])}</h3>'
            f'<p>{_t(p["summary"])}</p><p class="data-note">{_t(p["data"])}</p></div>')
    if p.get("url"):
        return (f'<a class="project-row reveal" href="{_a(p["url"])}" target="_blank" '
                f'rel="noopener">{media}{body}<span>Open ↗</span></a>')
    return f'<article class="project-row project-row--text reveal">{body}</article>'


def page(site: dict, projects: dict, d: dict, domains: list[dict]) -> str:
    out = [head(site, d), '<main id="main">']
    out.append(f'<section class="page-hero wrap reveal"><p class="kicker">{_t(d["name"])}</p>'
               f'<h1>{d["h1"]}</h1><p class="lede">{_t(d["lede"])}</p>'
               '<div class="actions"><a class="button primary" href="#projects">Selected projects '
               '<span>↓</span></a><a class="button text" href="#experience">Relevant experience</a>'
               '</div></section>')
    if d.get("stats"):
        cells = "".join(f"<div><strong>{_t(n)}</strong><span>{_t(lbl)}</span></div>"
                        for n, lbl in d["stats"])
        out.append(f'<section class="proof-band"><div class="wrap proof-grid proof-grid--{len(d["stats"])} '
                   f'reveal">{cells}</div></section>')
    roles = sorted(d["experience"], key=lambda r: _start(r["time"]), reverse=True)
    items = "".join(
        f'<article class="role reveal"><time>{_t(r["time"])}</time><div><h2>{_t(r["org"])}</h2>'
        f'<h3>{_t(r["title"])}</h3><ul>' + "".join(f"<li>{_t(b)}</li>" for b in r["bullets"])
        + "</ul></div></article>" for r in roles)
    out.append(f'<section class="page-section wrap" id="experience"><p class="kicker">Professional experience</p>'
               f'<h2>Relevant <em>experience.</em></h2><p class="group-lede">Roles I have held at these institutions.</p><div class="timeline">{items}</div>'
               '<p class="more-link"><a href="../experience.html">Full experience →</a></p></section>')
    caps = "".join(f"<div><span>{i:02d}</span><h3>{_t(h)}</h3><p>{_t(t)}</p></div>"
                   for i, (h, t) in enumerate(d["capabilities"], start=1))
    out.append('<section class="section capabilities"><div class="wrap split"><div class="reveal">'
               '<p class="kicker">Capabilities</p><h2>What I bring <em>to the team.</em></h2></div>'
               f'<div class="capability-list reveal">{caps}</div></div></section>')
    rows = "".join(project_row(projects[k]) for k in d["projects"])
    out.append('<section class="page-section wrap" id="projects"><p class="kicker">Independent projects</p>'
               f'<h2>{d["projects_heading"]}</h2><p class="group-lede">Independent portfolio projects, separate from '
               'the professional experience above, that show this work in practice. Each one is labelled '
               'with its data source: synthetic, simulated or public records.</p>'
               f'<div class="project-list">{rows}</div><p class="method-note">I designed and directed these '
               'projects through AI-assisted development: I defined the requirements and reviewed and '
               'tested the results.</p></section>')
    if d.get("education"):
        creds = "".join(f'<article class="credential reveal"><h3>{_t(h)}</h3><p>{_t(t)}</p></article>'
                        for h, t in d["education"])
        out.append('<section class="page-section wrap"><p class="kicker">Education</p>'
                   f'<div class="credentials">{creds}</div></section>')
    others = " · ".join(f'<a href="../{o["slug"]}/">{_t(o["name"])}</a>'
                        for o in domains if o["slug"] != d["slug"])
    out.append('<section class="section wrap closing reveal"><p class="kicker">Contact</p>'
               f'<h2>Let’s <em>talk.</em></h2><p>{_t(d["close"])}</p><div class="actions actions--center">'
               f'<a class="button primary" href="mailto:{site["email"]}">Email Amanda <span>→</span></a>'
               f'<a class="button text" href="{site["linkedin"]}" target="_blank" rel="noopener">LinkedIn</a>'
               '<a class="button text" href="../portfolio.html">Full portfolio</a></div>'
               f'<p class="other-fields">Other areas: {others}</p></section></main>')
    out.append(f'<footer><div class="wrap footer-inner"><a class="brand" href="../index.html"><span>AP</span>'
               'Amanda Paccha</a><p>© 2026 Amanda Paccha</p><div>'
               f'<a href="mailto:{site["email"]}">Email</a>'
               f'<a href="{site["linkedin"]}" target="_blank" rel="noopener">LinkedIn</a>'
               f'<a href="{site["github"]}" target="_blank" rel="noopener">GitHub</a></div></div></footer>'
               '<script>if(window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches)'
               '{document.querySelectorAll("video[data-loop-demo]").forEach(function(v)'
               '{v.removeAttribute("autoplay");v.pause()})}</script></body></html>\n')
    return "".join(out)


def main() -> None:
    data = json.loads((ROOT / "data" / "portfolio.json").read_text(encoding="utf-8"))
    for d in data["domains"]:
        missing = [k for k in d["projects"] if k not in data["projects"]]
        if missing:
            raise SystemExit(f"{d['slug']}: unknown projects {missing}")
        target = ROOT / d["slug"] / "index.html"
        target.parent.mkdir(exist_ok=True)
        target.write_text(page(data["site"], data["projects"], d, data["domains"]), encoding="utf-8")
        print("wrote", target.relative_to(ROOT))


if __name__ == "__main__":
    main()
