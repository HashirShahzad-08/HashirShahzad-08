"""Fills the auto sections of README.md: latest projects and recent activity."""
import json, os, re, urllib.request

USER = os.environ["USERNAME"]
HDR = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HDR)) as r:
        return json.load(r)

def replace(text, name, content):
    pat = re.compile(rf"(<!--{name}:START-->).*?(<!--{name}:END-->)", re.S)
    return pat.sub(lambda m: f"{m.group(1)}\n{content}\n{m.group(2)}", text)

repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed")
norm = lambda n: re.sub(r"[^a-z0-9]", "", n.lower())
# Fixed showcase order: (match key, display name, one-line description or None to use the repo's own)
SHOWCASE = [
    ("astrolens", "AstroLens",
     "AI astronomy research assistant that answers from real NASA & SIMBAD data and shows its sources · [Live demo](https://astrolens-alhy.vercel.app)"),
    ("hisaabkitaab", "HisaabKitaab AI",
     "Urdu-first money app for Pakistani households: tracks spending, checks electricity bills and flags scam SMS"),
    ("gravity", "Gravity Simulation (C++)",
     "Real-time 3D solar-system simulation with Newtonian orbits and gravity wells, built in C++ with Raylib"),
    ("budgetbrain", "BudgetBrain", None),
    ("tictactoe", "Tic-Tac-Toe GUI",
     "Python Tkinter game with Human vs Human, Human vs Computer and score tracking"),
]
picked = []
for key, name, desc in SHOWCASE:
    for r in repos:
        if key in norm(r["name"]) and r not in [x[0] for x in picked]:
            picked.append((r, name, desc or r["description"]))
            break
rows = ["| Project | What it is | Language | ⭐ |", "|---|---|---|---|"]
for r, name, desc in picked:
    desc = (desc or "—").replace("|", "/")
    rows.append(f"| [**{name}**]({r['html_url']}) | {desc} | {r['language'] or '—'} | {r['stargazers_count']} |")
projects = "\n".join(rows)

icons = {"PushEvent": "⬆️", "CreateEvent": "✨", "PullRequestEvent": "🔀", "IssuesEvent": "📝",
         "WatchEvent": "⭐", "ForkEvent": "🍴", "ReleaseEvent": "🚀", "IssueCommentEvent": "💬"}
lines = []
for e in get(f"https://api.github.com/users/{USER}/events/public?per_page=50"):
    repo = e["repo"]["name"]; link = f"[{repo}](https://github.com/{repo})"; p = e.get("payload", {})
    t = e["type"]
    if t == "PushEvent":
        n = p.get("size") or len(p.get("commits", [])) or 1
        msg = f"Pushed {n} commit{'s' if n != 1 else ''} to {link}"
    elif t == "CreateEvent":
        msg = f"Created {p.get('ref_type', 'repository')} {('`'+p['ref']+'` in ') if p.get('ref') else ''}{link}"
    elif t == "PullRequestEvent":
        msg = f"{p.get('action', 'Opened').capitalize()} a pull request in {link}"
    elif t == "IssuesEvent":
        msg = f"{p.get('action', 'Opened').capitalize()} an issue in {link}"
    elif t == "ForkEvent":
        msg = f"Forked {link}"
    elif t == "ReleaseEvent":
        msg = f"Published a release in {link}"
    elif t == "IssueCommentEvent":
        msg = f"Commented on an issue in {link}"
    else:
        continue
    if repo.lower() == f"{USER}/{USER}".lower() and t == "PushEvent":
        continue  # skip profile auto-updates
    line = f"{icons.get(t, '•')} {msg}  "
    if line not in lines:
        lines.append(line)
    if len(lines) == 6:
        break
activity = "\n".join(lines) or "🛠️ Building quietly — new work coming soon!"

with open("README.md", encoding="utf-8") as f:
    text = f.read()
text = replace(replace(text, "PROJECTS", projects), "ACTIVITY", activity)
with open("README.md", "w", encoding="utf-8") as f:
    f.write(text)
