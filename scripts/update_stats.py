"""Generate locally hosted SVG cards from public GitHub API data."""
import json
import os
from collections import Counter
from html import escape
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

ASSETS = Path(__file__).resolve().parents[1] / "assets"
COLORS = ["#f7a8c4", "#c8a2ff", "#8fe3d8", "#8e5bd6", "#e9dcff", "#c47bd6"]


def card(title, content):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="450" height="200" viewBox="0 0 450 200" role="img" aria-label="{escape(title, quote=True)}">
<rect x="1" y="1" width="448" height="198" rx="10" fill="#1b0f2e" stroke="#8e5bd6"/>
<g font-family="Verdana, Arial, sans-serif"><text x="23" y="31" fill="#f7a8c4" font-size="17" font-weight="bold">{escape(title)}</text>{content}</g></svg>'''


def label(x, y, value, color="#e9dcff", size=12):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}">{escape(str(value))}</text>'


def render(user, repos, languages):
    stats = [("Public repositories", len(repos)), ("Stars received", sum(r["stargazers_count"] for r in repos)), ("Forks received", sum(r["forks_count"] for r in repos)), ("Followers", user["followers"])]
    body = "".join(label(25, 65 + i*28, k) + label(330, 65 + i*28, v, "#8fe3d8", 14) for i, (k,v) in enumerate(stats))
    first = card("Wisteria Mansion Records", body)
    total = sum(languages.values())
    top = languages.most_common(5)
    other = total - sum(v for _,v in top)
    if other: top.append(("Other", other))
    body = ""
    x = 25
    for i, (name, value) in enumerate(top):
        width = 400 * value / total
        color = COLORS[i]
        body += f'<rect x="{x:.3f}" y="47" width="{width:.3f}" height="9" fill="{color}"/>'
        x += width
        col, row = i%2, i//2
        lx, ly = 25+col*205, 82+row*29
        body += f'<circle cx="{lx+5}" cy="{ly-4}" r="4" fill="{color}"/>' + label(lx+16, ly, f"{name[:19]} {value/total:.1%}", size=11)
    if not top: body = label(25, 85, "No public language data available.")
    body += label(25, 181, "Language bytes in public, non-fork repositories", "#c8a2ff", 10)
    return first, card("Top Languages", body)


def api(path):
    headers = {"Accept":"application/vnd.github+json", "User-Agent":"wisteria-profile-stats", "X-GitHub-Api-Version":"2022-11-28"}
    token = os.getenv("GITHUB_TOKEN")
    if token: headers["Authorization"] = "Bearer " + token
    with urlopen(Request("https://api.github.com"+path, headers=headers), timeout=40) as response:
        return json.load(response)


def main():
    name = quote(os.environ.get("PROFILE_USERNAME", "jaimaSad23"), safe="")
    user = api(f"/users/{name}")
    repos = []
    page = 1
    while True:
        batch = api(f"/users/{name}/repos?type=owner&per_page=100&page={page}")
        repos.extend(r for r in batch if not r["private"])
        if len(batch) < 100: break
        page += 1
    langs = Counter()
    for repo in repos:
        if not repo["fork"] and repo["size"]:
            owner, repo_name = repo["full_name"].split("/", 1)
            langs.update(api(f"/repos/{quote(owner,safe='')}/{quote(repo_name,safe='')}/languages"))
    cards = render(user, repos, langs)
    for filename, svg in zip(("github-stats.svg", "top-languages.svg"), cards):
        (ASSETS / filename).write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
