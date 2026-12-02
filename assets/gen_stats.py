"""Builds GitHub stats SVGs for the profile README from the GitHub GraphQL API.

Replaces third-party widgets (github-readme-stats, streak-stats, activity graph)
that frequently go down. Runs in GitHub Actions with the default GITHUB_TOKEN.

Usage:  GITHUB_TOKEN=... python assets/gen_stats.py TITANBGG assets/stats
        python assets/gen_stats.py --demo assets/stats      (fake data, layout check)
"""
import datetime as dt
import json
import os
import random
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Fira Code', Consolas, 'DejaVu Sans Mono', Menlo, monospace"
C = dict(bg="#0d1117", border="#30363d", text="#e6edf3", muted="#9ca3af", grid="#1f2937",
         cyan="#22d3ee", violet="#a78bfa", pink="#f472b6", green="#34d399", amber="#fbbf24")


# --------------------------------------------------------------------------- #
# Data
# --------------------------------------------------------------------------- #
def gql(query, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}",
                 "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        out = json.load(r)
    if out.get("errors"):
        raise SystemExit(f"GraphQL error: {out['errors']}")
    return out["data"]


Q_USER = """query($login:String!){ user(login:$login){ createdAt followers{totalCount} } }"""
Q_REPOS = """query($login:String!,$after:String){ user(login:$login){
  repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100,after:$after){
    totalCount pageInfo{hasNextPage endCursor}
    nodes{ stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){ edges{ size node{name color} } } } } } }"""
Q_YEAR = """query($login:String!,$from:DateTime!,$to:DateTime!){ user(login:$login){
  contributionsCollection(from:$from,to:$to){
    totalCommitContributions totalPullRequestContributions totalIssueContributions restrictedContributionsCount
    contributionCalendar{ weeks{ contributionDays{ date contributionCount } } } } } }"""


def fetch(login):
    u = gql(Q_USER, {"login": login})["user"]
    stars, langs, repo_count, after = 0, {}, 0, None
    while True:
        r = gql(Q_REPOS, {"login": login, "after": after})["user"]["repositories"]
        repo_count = r["totalCount"]
        for n in r["nodes"]:
            stars += n["stargazerCount"]
            for e in n["languages"]["edges"]:
                name = e["node"]["name"]
                size, color = langs.get(name, (0, None))
                langs[name] = (size + e["size"], e["node"]["color"] or color or "#8b949e")
        if not r["pageInfo"]["hasNextPage"]:
            break
        after = r["pageInfo"]["endCursor"]

    now = dt.datetime.now(dt.timezone.utc)
    start = dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
    days, last_year = {}, {}
    t = start
    while t < now:
        t2 = min(t + dt.timedelta(days=365), now)
        cc = gql(Q_YEAR, {"login": login, "from": t.isoformat(), "to": t2.isoformat()})["user"]["contributionsCollection"]
        for w in cc["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = d["contributionCount"]
        if t2 == now:
            last_year = cc
        t = t2
    return dict(
        followers=u["followers"]["totalCount"], stars=stars, repos=repo_count, langs=langs,
        days=days, since=start.year,
        commits=last_year.get("totalCommitContributions", 0),
        prs=last_year.get("totalPullRequestContributions", 0),
        issues=last_year.get("totalIssueContributions", 0),
    )


def demo():
    random.seed(7)
    today = dt.date.today()
    days = {(today - dt.timedelta(days=i)).isoformat(): (random.choice([0, 0, 1, 2, 3, 5, 8, 13]) if i > 3 else 4)
            for i in range(900)}
    return dict(followers=13, stars=9, repos=58, since=2022, commits=412, prs=17, issues=6, days=days,
                langs={"Python": (900000, "#3572A5"), "Jupyter Notebook": (600000, "#DA5B0B"),
                       "TypeScript": (250000, "#3178c6"), "Java": (120000, "#b07219"), "C#": (90000, "#178600"),
                       "Go": (40000, "#00ADD8"), "HTML": (30000, "#e34c26"), "CSS": (12000, "#563d7c")})


# --------------------------------------------------------------------------- #
# Derived numbers
# --------------------------------------------------------------------------- #
def streaks(days):
    ds = sorted(days)
    today = dt.date.today().isoformat()
    longest = cur = 0
    for d in ds:
        cur = cur + 1 if days[d] > 0 else 0
        longest = max(longest, cur)
    current = 0
    for d in reversed(ds):
        if days[d] > 0:
            current += 1
        elif d == today:      # today not over yet
            continue
        else:
            break
    return current, longest


def frame(w, h, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">'
            f'<defs><linearGradient id="cbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#111827"/><stop offset="1" stop-color="#0b1020"/></linearGradient>'
            f'<linearGradient id="acc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{C["cyan"]}"/><stop offset="1" stop-color="{C["violet"]}"/></linearGradient></defs>'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="url(#cbg)" stroke="{C["border"]}"/>')


def fade(i, base=0.15, step=0.08):
    return (f'opacity="0"><animate attributeName="opacity" values="0;1" dur="0.5s" begin="{base + i * step:.2f}s" fill="freeze"/')


# --------------------------------------------------------------------------- #
# Cards
# --------------------------------------------------------------------------- #
def stats_card(d):
    W, H = 480, 220
    total = sum(d["days"].values())
    year = sum(v for k, v in d["days"].items() if k >= (dt.date.today() - dt.timedelta(days=365)).isoformat())
    cur, longest = streaks(d["days"])
    rows = [
        ("Contributions · last 12 months", f"{year:,}", C["cyan"]),
        (f"Contributions · since {d['since']}", f"{total:,}", C["violet"]),
        ("Commits · last 12 months", f"{d['commits']:,}", C["green"]),
        ("Pull requests · issues", f"{d['prs']} · {d['issues']}", C["pink"]),
        ("Repos · stars · followers", f"{d['repos']} · {d['stars']} · {d['followers']}", C["amber"]),
    ]
    body = [f'<text x="24" y="40" font-family="{SANS}" font-size="17" font-weight="700" fill="{C["text"]}">GitHub stats</text>']
    for i, (label, val, col) in enumerate(rows):
        y = 74 + i * 27
        body.append(f'<g {fade(i)}><circle cx="30" cy="{y - 4}" r="4" fill="{col}"/>'
                    f'<text x="44" y="{y}" font-family="{SANS}" font-size="13" fill="{C["muted"]}">{escape(label)}</text>'
                    f'<text x="300" y="{y}" text-anchor="end" font-family="{MONO}" font-size="13.5" font-weight="700" fill="{C["text"]}">{escape(val)}</text></g>')
    # streak ring
    cx, cy, r = 390, 118, 52
    body.append(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{C["grid"]}" stroke-width="8"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#acc)" stroke-width="8" stroke-linecap="round" '
        f'transform="rotate(-90 {cx} {cy})" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100">'
        f'<animate attributeName="stroke-dashoffset" values="100;{100 - 100 * cur / max(longest, 1):.1f}" dur="1.4s" begin="0.2s" fill="freeze"/></circle>'
        f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-family="{SANS}" font-size="34" font-weight="800" fill="{C["text"]}" {fade(0, 0.6)}>{cur}</text>'
        f'<text x="{cx}" y="{cy + 24}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{C["muted"]}">day streak</text>'
        f'<text x="{cx}" y="{cy + 82}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{C["muted"]}">longest: <tspan fill="{C["cyan"]}" font-weight="700">{longest}</tspan> days</text>'
    )
    return frame(W, H, "GitHub stats") + "".join(body) + "</svg>"


def langs_card(d):
    W, H = 480, 220
    langs = sorted(d["langs"].items(), key=lambda kv: -kv[1][0])[:8]
    tot = sum(v[0] for _, v in langs) or 1
    body = [f'<text x="24" y="40" font-family="{SANS}" font-size="17" font-weight="700" fill="{C["text"]}">Most used languages</text>']
    # stacked bar
    x, bw = 24, W - 48
    body.append(f'<clipPath id="bar"><rect x="24" y="56" width="{bw}" height="10" rx="5"/></clipPath><g clip-path="url(#bar)">')
    for i, (name, (size, col)) in enumerate(langs):
        w = bw * size / tot
        body.append(f'<rect x="{x:.1f}" y="56" width="0" height="10" fill="{col}">'
                    f'<animate attributeName="width" values="0;{w + 0.6:.1f}" dur="0.6s" begin="{0.1 + i * 0.12:.2f}s" fill="freeze"/></rect>')
        x += w
    body.append("</g>")
    for i, (name, (size, col)) in enumerate(langs):
        cx = 24 + (i % 2) * 220
        y = 98 + (i // 2) * 30
        body.append(f'<g {fade(i, 0.3)}><circle cx="{cx + 6}" cy="{y - 4}" r="6" fill="{col}"/>'
                    f'<text x="{cx + 20}" y="{y}" font-family="{SANS}" font-size="13" fill="{C["text"]}">{escape(name)}</text>'
                    f'<text x="{cx + 205}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{C["muted"]}">{100 * size / tot:.1f}%</text></g>')
    return frame(W, H, "Most used languages") + "".join(body) + "</svg>"


def activity_card(d):
    W, H = 1000, 260
    L, R, T, B = 56, 24, 58, 214
    today = dt.date.today()
    span = [(today - dt.timedelta(days=i)) for i in range(59, -1, -1)]
    vals = [d["days"].get(x.isoformat(), 0) for x in span]
    top = max(max(vals), 4)
    step = (W - L - R) / (len(vals) - 1)
    pts = [(L + i * step, B - (B - T) * v / top) for i, v in enumerate(vals)]
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    area = line + f" L{pts[-1][0]:.1f} {B} L{L} {B} Z"
    body = [f'<text x="24" y="38" font-family="{SANS}" font-size="17" font-weight="700" fill="{C["text"]}">Contribution activity · last 60 days</text>',
            f'<text x="{W - 24}" y="38" text-anchor="end" font-family="{MONO}" font-size="12" fill="{C["muted"]}">{sum(vals)} contributions</text>',
            f'<defs><linearGradient id="fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["cyan"]}" stop-opacity="0.35"/>'
            f'<stop offset="1" stop-color="{C["cyan"]}" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="reveal"><rect x="{L - 6}" y="0" width="0" height="{H}"><animate attributeName="width" values="0;{W}" dur="2s" begin="0.2s" fill="freeze"/></rect></clipPath></defs>']
    for k in range(5):
        y = B - (B - T) * k / 4
        body.append(f'<line x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}" stroke="{C["grid"]}"/>'
                    f'<text x="{L - 10}" y="{y + 4:.1f}" text-anchor="end" font-family="{MONO}" font-size="10" fill="{C["muted"]}">{round(top * k / 4)}</text>')
    for i in range(0, len(span), 10):
        body.append(f'<text x="{pts[i][0]:.1f}" y="{B + 20}" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{C["muted"]}">{span[i].strftime("%d %b")}</text>')
    body.append(f'<g clip-path="url(#reveal)"><path d="{area}" fill="url(#fill)"/>'
                f'<path d="{line}" fill="none" stroke="url(#acc)" stroke-width="2.4" stroke-linejoin="round"/>')
    for x, y in pts:
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="{C["bg"]}" stroke="{C["cyan"]}" stroke-width="1.4"/>')
    body.append("</g>")
    lx, ly = pts[-1]
    body.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="4" fill="{C["pink"]}"/>'
                f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="4" fill="none" stroke="{C["pink"]}">'
                f'<animate attributeName="r" values="4;14" dur="1.6s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0.9;0" dur="1.6s" repeatCount="indefinite"/></circle>')
    return frame(W, H, "Contribution activity") + "".join(body) + "</svg>"


def main():
    args = sys.argv[1:]
    data = demo() if args[0] == "--demo" else fetch(args[0])
    out = Path(args[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, svg in [("stats.svg", stats_card(data)), ("languages.svg", langs_card(data)), ("activity.svg", activity_card(data))]:
        (out / name).write_text(svg, encoding="utf-8")
        print("wrote", out / name)


if __name__ == "__main__":
    main()
