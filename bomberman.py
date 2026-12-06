import os, json, urllib.request

USER = os.environ.get("GH_USER") or os.environ["GITHUB_REPOSITORY_OWNER"]
TOKEN = os.environ["GH_TOKEN"]

QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{contributionCount contributionLevel weekday}}}}}}"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
    headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
)
cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks, total = cal["weeks"], cal["totalContributions"]

LV = {"FIRST_QUARTILE": "#0e6b32", "SECOND_QUARTILE": "#26a641",
      "THIRD_QUARTILE": "#39d353", "FOURTH_QUARTILE": "#7ee787"}

C, P, PAD, TOP = 12, 15, 20, 38
n = len(weeks)
W = PAD * 2 + n * P
H = TOP + 8 * P + PAD
LANE = 7
dt, s0 = 0.35, 0.5
D = s0 + (n + 1) * dt + 2.5

X = lambda w: PAD + w * P
Y = lambda r: TOP + r * P
k = lambda t: f"{min(t / D, 1):.4f}"
te = lambda w: s0 + w * dt + 2 * dt      # waktu ledakan kolom w
ts = lambda w: s0 + w * dt               # waktu bom dipasang


def disc(vals, times):
    return (f'<animate attributeName="opacity" calcMode="discrete" dur="{D:.2f}s" '
            f'repeatCount="indefinite" values="{vals}" keyTimes="{times}"/>')


out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
       '<style>text{font-family:"DejaVu Sans Mono",Consolas,Menlo,monospace;fill:#c9d1d9}</style>',
       f'<rect width="{W}" height="{H}" rx="10" fill="#0d1117" stroke="#30363d"/>',
       f'<text x="{PAD}" y="24" font-size="13">💣 Bomberman · {total} contributions</text>']

# lantai
for w in range(n):
    for r in range(8):
        out.append(f'<rect x="{X(w)}" y="{Y(r)}" width="{C}" height="{C}" rx="2" fill="#161b22"/>')

# blok kontribusi
for w, wk in enumerate(weeks):
    for d in wk["contributionDays"]:
        if d["contributionCount"] > 0:
            col = LV.get(d["contributionLevel"], "#26a641")
            out.append(
                f'<rect x="{X(w)}" y="{Y(d["weekday"])}" width="{C}" height="{C}" rx="2" '
                f'fill="{col}" stroke="#0d1117">{disc("1;0", f"0;{k(te(w))}")}</rect>')

# bom + ledakan
for w in range(n):
    cx, cy = X(w) + C / 2, Y(LANE) + C / 2
    out.append(f'<g opacity="0"><circle cx="{cx}" cy="{cy}" r="4.8" fill="#222" stroke="#999"/>'
               f'<rect x="{cx-0.8}" y="{cy-8}" width="1.6" height="3.5" fill="#ff9f1c"/>'
               f'{disc("0;1;0", f"0;{k(ts(w))};{k(te(w))}")}</g>')
    t0, t1 = te(w), te(w) + 0.4
    out.append(f'<g opacity="0">'
               f'<rect x="{X(w)}" y="{Y(0)}" width="{C}" height="{Y(LANE)+C-Y(0)}" fill="#ff9f1c"/>'
               f'<rect x="{X(w-1)}" y="{Y(LANE)}" width="{3*P-3}" height="{C}" fill="#ff9f1c"/>'
               f'<rect x="{X(w)+3}" y="{Y(0)}" width="{C-6}" height="{Y(LANE)+C-Y(0)}" fill="#fff3b0"/>'
               f'{disc("0;1;0", f"0;{k(t0)};{k(t1)}")}</g>')

# karakter
span = (n - 1) * P
out.append(
    f'<g transform="translate({X(0)},{Y(LANE)})"><g>'
    f'<animateTransform attributeName="transform" type="translate" dur="{D:.2f}s" repeatCount="indefinite" '
    f'values="0 0;0 0;{span} 0;{span} 0" keyTimes="0;{k(s0)};{k(s0+(n-1)*dt)};1"/>'
    '<rect x="2" y="6" width="8" height="6" rx="1.5" fill="#3b82f6"/>'
    '<circle cx="6" cy="5.5" r="4.3" fill="#ffe0bd"/>'
    '<rect x="1.5" y="0.5" width="9" height="4" rx="2" fill="#fff"/>'
    '<circle cx="6" cy="-0.8" r="1.7" fill="#ff4d6d"/>'
    '</g></g>')

out.append("</svg>")
open("bomberman.svg", "w", encoding="utf-8").write("\n".join(out))
print("OK", n, "weeks")
