"""Generate a themed SVG from the profile owner's real GitHub contribution calendar."""
import json
import os
import urllib.request
from pathlib import Path
from html import escape

QUERY = '''query($login: String!) {
  user(login: $login) { contributionsCollection { contributionCalendar {
    totalContributions weeks { contributionDays { date contributionCount contributionLevel weekday } }
  } } }
}'''

def render(calendar):
    palette = {'NONE':'#30243e','FIRST_QUARTILE':'#5e3d79','SECOND_QUARTILE':'#8b62ad','THIRD_QUARTILE':'#b18ad7','FOURTH_QUARTILE':'#efb4d7'}
    weeks = calendar['weeks']
    width = max(840, len(weeks)*14+48)
    x0 = (width-len(weeks)*14)/2
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="172" viewBox="0 0 {width} 172">',
             f'<rect width="{width}" height="172" rx="14" fill="#160f22"/>',
             f'<text x="{width/2}" y="25" text-anchor="middle" fill="#e8c9f2" font-size="13" font-family="sans-serif">{int(calendar["totalContributions"]):,} contributions · past year</text>']
    for x, week in enumerate(weeks):
        for day in week['contributionDays']:
            color = palette[day['contributionLevel']]
            title = escape(f'{day["date"]}: {day["contributionCount"]} contributions')
            parts.append(f'<rect x="{x0+x*14}" y="{40+day["weekday"]*14}" width="11" height="11" rx="2" fill="{color}"><title>{title}</title></rect>')
    # A butterfly follows a gentle looping flight path over the actual calendar.
    end = width-42
    parts.append(f'''<g><animateMotion dur="10s" repeatCount="indefinite" path="M 34 139 Q {width*.25} 16 {width*.5} 85 T {end} 139 Q {width*.5} 165 34 139 Z"/>
    <g stroke="#fbe0ff" stroke-width=".6" fill="#e1b0fb">
    <path d="M0 0Q-10 -17 -16 -9Q-17 0 -4 2Q-15 12 -5 9Z"/>
    <path d="M0 0Q10 -17 16 -9Q17 0 4 2Q15 12 5 9Z"/>
    <animateTransform attributeName="transform" type="scale" values="1 1;.35 1;1 1" dur=".65s" repeatCount="indefinite"/>
    </g><path d="M0 -6V8" stroke="#fff1fd" stroke-width="2"/></g>
    <text x="{width/2}" y="157" text-anchor="middle" fill="#bca5cd" font-family="sans-serif" font-size="10">BUTTERFLY MANSION · CONTRIBUTION JOURNEY</text></svg>''')
    return '\n'.join(parts)

if __name__ == '__main__':
    request = urllib.request.Request('https://api.github.com/graphql', data=json.dumps({'query': QUERY, 'variables': {'login': os.environ['PROFILE_OWNER']}}).encode(), headers={'Authorization': 'Bearer '+os.environ['GH_TOKEN'], 'Content-Type':'application/json','User-Agent':'kocho-profile'})
    with urllib.request.urlopen(request, timeout=60) as response:
        result = json.load(response)
    if result.get('errors'):
        raise RuntimeError(result['errors'])
    calendar = result['data']['user']['contributionsCollection']['contributionCalendar']
    Path('assets/contributions.svg').write_text(render(calendar), encoding='utf-8')
