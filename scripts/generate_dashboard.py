import os, json, urllib.request, html
from collections import Counter
from pathlib import Path

owner = "Manas96-afk"
def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-dashboard"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

repos = []
page = 1
while True:
    batch = get(f"https://api.github.com/users/{owner}/repos?type=owner&per_page=100&page={page}")
    repos.extend(r for r in batch if not r["private"] and not r["fork"] and r["name"].lower() != owner.lower())
    if len(batch) < 100:
        break
    page += 1

languages = Counter()
for repo in repos:
    languages.update(get(repo["languages_url"]))
total = sum(languages.values())
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="860" height="300" viewBox="0 0 860 300"><rect x="1" y="1" width="858" height="298" rx="16" fill="#111827" stroke="#38445e"/><g font-family="system-ui,sans-serif">']
def label(x,y,value,size=14,color="#cbd5e1"):
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{html.escape(str(value))}</text>')
label(30,35,"PUBLIC REPOSITORY ANALYTICS",13,"#a5b4fc")
for x, title, value in [(30,"Original public repositories",len(repos)),(320,"Stars received",sum(r["stargazers_count"] for r in repos)),(590,"Languages detected",len(languages))]:
    label(x,83,value,32,"#f8fafc")
    label(x,107,title,13)
label(30,150,"Language distribution by code bytes",15,"#f8fafc")
colors=["#a78bfa","#38bdf8","#34d399","#fbbf24","#fb7185","#64748b"]
top=languages.most_common(5)
if len(languages)>5:
    top.append(("Other",total-sum(v for _,v in top)))
x=30
for i,(name,value) in enumerate(top):
    width=800*value/total
    parts.append(f'<rect x="{x:.2f}" y="166" width="{width:.2f}" height="14" fill="{colors[i]}"/>')
    x+=width
    col=i%3
    row=i//3
    label(30+col*270,208+row*28,f"{name}  {value/total:.1%}",13,colors[i])
if not total:
    label(30,208,"No language data available")
label(30,278,"Public original repositories only / language bytes are not skill ratings",12,"#94a3b8")
parts.append("</g></svg>")
Path("assets/analytics.svg").write_text("".join(parts),encoding="utf-8")
