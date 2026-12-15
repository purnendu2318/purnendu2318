"""Build a public, static GitHub profile card. No tracking or external image service."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree
from datetime import date, timedelta

OWNER = 'purnendu2318'
PROJECTS = ['Banking-Management-System', 'MediFlow-Healthcare-Management-System',
            'SixWorlds.js', 'Beyond-Portfolio-Template', 'Beyond-The-Ordinary']


def get(path, query=None):
    headers = {'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
               'User-Agent': 'profile-card'}
    body = json.dumps({'query': query}).encode() if query else None
    request = Request('https://api.github.com/' + path, data=body, headers=headers)
    with urlopen(request, timeout=25) as response:
        return json.load(response)


def render(repos, days):
    assert days and len(repos) == len(PROJECTS)
    end = max(days)
    start = end - timedelta(days=25*7 + (end.weekday()+1)%7)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="340" viewBox="0 0 1120 340">',
           '<style>text{font-family:system-ui,sans-serif;fill:#fcf6ea;font-size:19px} .label{fill:#99d6ce;font-size:16px;letter-spacing:1px} @media(prefers-reduced-motion:reduce){.snake{display:none}}</style>',
           '<rect width="1120" height="340" rx="20" fill="#102131"/>']

    def label(x, y, value, small=False):
        style = 'label' if small else 'value'
        svg.append(f'<text x="{x}" y="{y}" class="{style}">{value}</text>')

    label(30, 44, 'PROJECTS', True)
    label(375, 44, 'STARS', True)
    label(468, 44, 'FORKS', True)
    for index, (name, repo) in enumerate(zip(PROJECTS, repos)):
        y = 91 + 47 * index
        label(30, y, name.replace('-Healthcare-Management-System','').replace('-Management-System',''))
        label(390, y, int(repo['stargazers_count']))
        label(488, y, int(repo['forks_count']))
    label(585, 44, 'CONTRIBUTIONS  /  26 WEEKS', True)
    path = []
    total = 0
    for w in range(26):
        for d in (range(7) if w%2 == 0 else reversed(range(7))):
            day = start + timedelta(days=7*w+d)
            if day > end:
                continue
            count = days[day]
            total += count
            color = ['#233d4d','#356564','#459b91','#75d1b7','#baf8d1'][sum(count>=n for n in (1,3,6,10))]
            x, y = 585+19*w, 81+22*d
            svg.append(f'<rect x="{x}" y="{y}" width="15" height="17" rx="3" fill="{color}"/>')
            path.append(f'{x+7} {y+8}')
    route = 'M'+' L'.join(path)
    svg.append(f'<path class="snake" d="{route}" pathLength="1000" fill="none" stroke="#ffa669" stroke-width="7" stroke-linecap="round" stroke-dasharray="34 1000"><animate attributeName="stroke-dashoffset" from="34" to="-1000" dur="24s" repeatCount="indefinite"/></path>')
    label(585, 266, f'{total} contributions')
    label(585, 300, f'{start}  /  {end}', True)
    svg.append('</svg>')
    result = '\n'.join(svg)
    ElementTree.fromstring(result)
    return result


if __name__ == '__main__':
    query = '{user(login:"purnendu2318"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    data = get('graphql', query)['data']['user']['contributionsCollection']
    days = {date.fromisoformat(d['date']):d['contributionCount']
            for week in data['contributionCalendar']['weeks'] for d in week['contributionDays']}
    repos = [get(f'repos/{OWNER}/{name}') for name in PROJECTS]
    Path('assets/activity.svg').write_text(render(repos, days))
