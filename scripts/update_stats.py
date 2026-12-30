"""Generate locally hosted SVG cards from public GitHub API data."""
import json
import datetime as dt
import re
from html.parser import HTMLParser
import os
import time
from urllib.error import HTTPError, URLError
from collections import Counter
from html import escape
from pathlib import Path
from decor import decorate
from urllib.parse import quote
from urllib.request import Request, urlopen

ASSETS = Path(__file__).resolve().parents[1] / "assets"
COLORS = ["#f7a8c4", "#c8a2ff", "#e3a6e8", "#8e5bd6", "#e9dcff", "#c47bd6"]


def card(title, content):
    # Two half-width cards that meet edge to edge on the profile's dark background.
    x = 10 if title == "Top Languages" else 32
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="264" viewBox="0 0 600 264" role="img" aria-label="{escape(title, quote=True)}">
<rect width="600" height="264" fill="#120a21"/>
<rect x="{x}" y="8" width="558" height="248" rx="18" fill="#1e1036" stroke="#8e5bd6" stroke-opacity=".45" stroke-width="1.5"/>
<g transform="translate({x + 9},12) scale(1.2)" font-family="Verdana, Arial, sans-serif"><text x="23" y="31" fill="#f7a8c4" font-size="17" font-weight="bold">{escape(title)}</text>{content}</g></svg>'''


def label(x, y, value, color="#e9dcff", size=12):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}">{escape(str(value))}</text>'


def utc_date():
    return dt.datetime.now(dt.timezone.utc).date().isoformat()


def render(user, repos, languages, initial=False):
    stats = [("Public repositories", len(repos)), ("Stars received", sum(r["stargazers_count"] for r in repos)), ("Forks received", "—" if initial else sum(r["forks_count"] for r in repos)), ("Followers", user["followers"])]
    body = "".join(label(25, 65 + i*28, k) + label(330, 65 + i*28, v, "#e3a6e8", 14) for i, (k,v) in enumerate(stats))
    body += label(25, 185, "Public profile snapshot · Dec 6, 2026" if initial else "GitHub public data · Updated " + utc_date() + " UTC", "#c8a2ff", 10)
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
    body += label(25, 176, "Primary languages by repo count (initial snapshot)" if initial else "Language bytes in public, non-fork repositories", "#c8a2ff", 10)
    if not initial: body += label(25, 190, "Updated " + utc_date() + " UTC", "#c8a2ff", 9)
    return first, card("Top Languages", body)


def fetch(request):
    """Retry temporary GitHub/network failures, without fabricating data."""
    for attempt in range(3):
        try:
            with urlopen(request, timeout=40) as response:
                return response.read()
        except HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
        time.sleep(2 ** attempt)


def api(path):
    headers = {"Accept":"application/vnd.github+json", "User-Agent":"wisteria-profile-stats", "X-GitHub-Api-Version":"2022-11-28"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        try:
            return json.loads(fetch(Request("https://api.github.com"+path, headers={**headers, "Authorization":"Bearer "+token})))
        except HTTPError as exc:
            if exc.code not in (401, 403, 404):
                raise
            print(f"Authenticated public REST request returned HTTP {exc.code}; retrying without a token.")
    return json.loads(fetch(Request("https://api.github.com"+path, headers=headers)))


def activity_card(days):
    """Render the most recent 30 dated contribution counts."""
    days = sorted(days.items())[-30:]
    if not days:
        raise ValueError("No contribution calendar data returned")
    maximum = max(1, max(v for _, v in days))
    top = max(4, ((maximum + 3) // 4) * 4)
    left, right, baseline, height = 64, 865, 215, 138
    x = lambda i: left + (right-left)*i/max(1,len(days)-1)
    y = lambda v: baseline - height*v/top
    points = [(x(i), y(v)) for i, (_,v) in enumerate(days)]
    line = ' '.join(f'{a:.1f},{b:.1f}' for a,b in points)
    area = f'{left},{baseline} {line} {right},{baseline}'
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="276" viewBox="0 0 900 276" role="img" aria-label="Daily Training Log: GitHub contributions over 30 days">', '<rect width="900" height="276" fill="#120a21"/><rect x="24" y="6" width="852" height="264" rx="14" fill="#1e1036" stroke="#8e5bd6" stroke-opacity=".45"/>', '<g transform="translate(27,8) scale(.94)" font-family="Verdana, Arial, sans-serif">', label(25,32,"Daily Training Log", "#f7a8c4", 19),label(25,54,f"Last {len(days)} days · {sum(v for _,v in days)} contributions", "#c8a2ff", 11)]
    for i in range(5):
        value=top*i//4
        yy=y(value)
        parts += [f'<path d="M{left} {yy} H{right}" stroke="#8e5bd6" stroke-opacity=".24"/>',label(30,yy+4,value,size=11)]
    parts += [f'<polygon points="{area}" fill="#8e5bd6" opacity=".25"/>',f'<polyline points="{line}" fill="none" stroke="#f7a8c4" stroke-width="2.5" stroke-linejoin="round"/>']
    for i, (day,v) in enumerate(days):
        a,b=points[i]
        parts += [f'<circle cx="{a:.1f}" cy="{b:.1f}" r="3" fill="#e3a6e8"><title>{day}: {v} contributions</title></circle>']
        if i in {0,7,14,21,len(days)-1}:
            anchor = 'start' if i==0 else 'end' if i==len(days)-1 else 'middle'
            parts += [f'<text x="{a:.1f}" y="237" text-anchor="{anchor}" fill="#e9dcff" font-size="11">{dt.date.fromisoformat(day).strftime("%b %d")}</text>']
    parts += [label(25,260,"GitHub contribution calendar · through " + days[-1][0],"#c8a2ff",10),'</g></svg>']
    return ''.join(parts)


class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}; self.tips = {}; self.direct = {}; self.tip = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('data-date') and str(a.get('data-count', '')).isdigit():
            self.direct[a['data-date']] = int(a['data-count'])
        if a.get('data-date') and a.get('id'):
            self.cells[a['id']] = a['data-date']
        if tag == 'tool-tip' and a.get('for'):
            self.tip = a['for']; self.tips[self.tip] = ''
    def handle_data(self, text):
        if self.tip: self.tips[self.tip] += text
    def handle_endtag(self, tag):
        if tag == 'tool-tip': self.tip = None
    def counts(self):
        result = dict(self.direct)
        for key, date in self.cells.items():
            match = re.search(r'(No|[0-9,]+) contributions?\b', self.tips.get(key,''), re.I)
            if match:
                value=match.group(1)
                result[date]=0 if value.lower()=='no' else int(value.replace(',',''))
        return result


def get_calendar(username):
    today = dt.datetime.now(dt.timezone.utc).date()
    start = today - dt.timedelta(days=29)
    token = os.getenv('GITHUB_TOKEN')
    if token:
        try:
            query = """query($login:String!, $from:DateTime!, $to:DateTime!) {
                user(login:$login) { contributionsCollection(from:$from,to:$to) {
                    contributionCalendar { weeks { contributionDays { date contributionCount } } }
                } } }"""
            variables = {'login':username, 'from':start.isoformat()+'T00:00:00Z', 'to':dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
            req = Request('https://api.github.com/graphql', data=json.dumps({'query':query,'variables':variables}).encode(), headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'wisteria-profile-stats'})
            data = json.loads(fetch(req))
            if data.get('errors'): raise RuntimeError(str(data['errors']))
            weeks=data['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
            days={d['date']:d['contributionCount'] for w in weeks for d in w['contributionDays'] if start.isoformat()<=d['date']<=today.isoformat()}
            if len(days)==30: return days
            raise RuntimeError('Incomplete GraphQL calendar')
        except Exception as exc:
            print('GraphQL calendar unavailable; trying public profile:', exc)
    req=Request('https://github.com/users/'+quote(username,safe='')+'/contributions',headers={'User-Agent':'Mozilla/5.0','Accept-Language':'en-US,en;q=0.9'})
    html = fetch(req).decode('utf-8')
    parser=CalendarParser(); parser.feed(html)
    days={k:v for k,v in parser.counts().items() if start.isoformat()<=k<=today.isoformat()}
    if len(days)!=30: raise RuntimeError(f'Expected 30 dated public contributions, received {len(days)}. Previous cards retained; rerun the workflow.')
    return days


def main():
    username = os.environ.get("PROFILE_USERNAME", "jaimaSad23")
    name = quote(username, safe="")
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
    # Collect all data before replacing any of the three existing cards.
    # A failure must fail the workflow instead of reporting stale data as refreshed.
    cards = (*render(user, repos, langs), activity_card(get_calendar(username)))
    for filename, svg in zip(("mansion-records.svg", "language-records.svg", "activity-graph.svg"), cards):
        (ASSETS / filename).write_text(decorate(svg, filename), encoding="utf-8")
    print(f"Refreshed all three cards for {username} using GitHub data.")


if __name__ == "__main__":
    main()
