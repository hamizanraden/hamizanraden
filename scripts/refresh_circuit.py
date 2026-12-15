#!/usr/bin/env python3
"""Refresh Sirkuit Kontribusi + stats for hamizanraden profile. Stdlib only."""
import json, os, re, urllib.request, datetime, pathlib
USER = "hamizanraden"
BG="#22181c"; PANEL="#2e2025"; BURG="#7a2e35"; ROSE="#c98a90"; BLUSH="#e8c4c6"; CREAM="#faf3ef"; MUT="#b8a6a8"; LINE="#4a343a"
def fetch(url):
    headers = {"User-Agent": "circuit-refresh"}
    token = os.environ.get("GH_TOKEN")
    if token and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()
html = fetch(f"https://github.com/users/{USER}/contributions")
cells = re.findall(r'data-date="([\d-]+)" id="contribution-day-component-(\d+)-(\d+)" data-level="(\d)"', html)
tips = [int(n) for n in re.findall(r'(\d+) contributions? on', html)]
total = sum(tips); active = len(tips)
assert cells and total > 0, "contribution data empty"
colors = ["#2e2025", "#5a2e36", BURG, "#a34a56", ROSE]
grid = []
for date, row, col, level in cells:
    x = 24 + int(col) * 21.6; y = 96 + int(row) * 21.6; lv = int(level)
    cls = ' class="on"' if lv > 0 else ""
    style = f' style="animation-delay:{(int(col)%12)*0.18:.2f}s"' if lv > 0 else ""
    grid.append(f'<rect{cls} x="{x:.0f}" y="{y:.0f}" width="17" height="17" rx="4" fill="{colors[lv]}"{style}><title>{date}</title></rect>')
flag = "".join(f'<rect x="{1118+c*11}" y="{34+r*11}" width="11" height="11" fill="{CREAM if (r+c)%2==0 else "#140e10"}"/>' for r in range(4) for c in range(5))
legend = "".join(f'<rect x="{1002+i*24}" y="262" width="17" height="17" rx="4" fill="{colors[i]}"/>' for i in range(5))
car = ["......XXXX......","....XXXXXXXX....","..XXXXXXXXXXXX..","XXXXXXXXXXXXXXXX","XX..XXXXXXXX..XX"]
mini = "".join(f'<rect x="{c*5}" y="{r*4}" width="4" height="3.4" fill="{ROSE if r>1 else CREAM}"/>' for r,row in enumerate(car) for c,ch in enumerate(row) if ch=="X")
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="320" viewBox="0 0 1200 320" role="img" aria-label="Sirkuit kontribusi: {total} kontribusi dalam setahun terakhir">
<style>.on{{animation:glow 3.2s ease-in-out infinite}}@keyframes glow{{0%,100%{{opacity:1}}50%{{opacity:.55}}}}
.racer{{animation:race 9s linear infinite}}@keyframes race{{0%{{transform:translateX(0)}}88%{{opacity:1}}96%,100%{{transform:translateX(1040px);opacity:0}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect width="1200" height="320" rx="16" fill="{BG}" stroke="{LINE}"/>
<text x="24" y="48" font-family="Consolas,monospace" font-size="19" letter-spacing="3" fill="{ROSE}">SIRKUIT KONTRIBUSI</text>
<text x="24" y="80" font-family="Segoe UI,Arial" font-size="21" fill="{MUT}">{total} kontribusi · {active} hari aktif · setahun terakhir</text>
{flag}<rect x="1114" y="34" width="4" height="58" fill="{MUT}"/>
{"".join(grid)}
<line x1="24" y1="268" x2="940" y2="268" stroke="{LINE}" stroke-dasharray="10 8"/>
<g class="racer"><g transform="translate(24,238)">{mini}</g>
<circle cx="44" cy="262" r="7" fill="#140e10"/><circle cx="44" cy="262" r="3" fill="{CREAM}"/>
<circle cx="92" cy="262" r="7" fill="#140e10"/><circle cx="92" cy="262" r="3" fill="{CREAM}"/></g>
<text x="950" y="276" font-family="Segoe UI,Arial" font-size="15" fill="{MUT}">sedikit</text>{legend}
<text x="1132" y="276" font-family="Segoe UI,Arial" font-size="15" fill="{MUT}">banyak</text></svg>'''
pathlib.Path("contribution.svg").write_text(svg)
# stats
try:
    u = json.loads(fetch(f"https://api.github.com/users/{USER}"))
except Exception as e:
    print("stats skipped:", e); u = None
if u:
    stats = [(str(total), "kontribusi", "setahun terakhir"), (str(u["public_repos"]), "repo publik", "termasuk repo profil"),
             ("5", "project dipin", "pilihan terbaik"), (str(u["followers"]), "pengikut", f'{u["following"]} mengikuti')]
    cells2 = []
    for i, (n, l, sub) in enumerate(stats):
        x = 30 + i * 292
        cells2.append(f'<text x="{x}" y="86" font-family="Segoe UI,Arial" font-size="56" font-weight="bold" fill="{CREAM}">{n}</text><text x="{x}" y="122" font-family="Segoe UI,Arial" font-size="21" font-weight="bold" fill="{ROSE}">{l}</text><text x="{x}" y="150" font-family="Segoe UI,Arial" font-size="17" fill="{MUT}">{sub}</text>')
        if i < 3: cells2.append(f'<line x1="{x+262}" y1="36" x2="{x+262}" y2="150" stroke="{LINE}"/>')
    strip = "".join(f'<rect x="{i*40}" y="176" width="34" height="14" fill="{[BURG,ROSE,BLUSH,LINE][i%4]}"/>' for i in range(30))
    pathlib.Path("stats.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="200" viewBox="0 0 1200 200" role="img" aria-label="GitHub dalam angka"><rect width="1200" height="200" rx="16" fill="{BG}" stroke="{LINE}"/>{"".join(cells2)}{strip}</svg>')
# README date + alt
months = ["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7)))
readme = pathlib.Path("README.md")
if readme.exists():
    s = readme.read_text()
    s = re.sub(r'Per \d+ \w+ \d+', f'Per {now.day} {months[now.month-1]} {now.year}', s)
    s = re.sub(r'Sirkuit kontribusi — \d+ kontribusi', f'Sirkuit kontribusi — {total} kontribusi', s)
    if u:
        s = re.sub(r'\d+ kontribusi setahun terakhir · \d+ repo publik · 5 project dipin · \d+ pengikut',
                   f'{total} kontribusi setahun terakhir · {u["public_repos"]} repo publik · 5 project dipin · {u["followers"]} pengikut', s)
    readme.write_text(s)
print(f"total={total} active={active} stats={'ok' if u else 'skipped'}")
