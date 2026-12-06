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

dt = 0.25      # detik per kolom (kecepatan jalan)
FUSE = 0.8     # lama sumbu bom sebelum meledak

X = lambda w: PAD + w * P
Y = lambda r: TOP + r * P
ts = lambda w: (w + 3) * dt          # bom dipasang
te = lambda w: ts(w) + FUSE          # bom meledak

cols = [w for w, wk in enumerate(weeks) if any(d["contributionCount"] > 0 for d in wk["contributionDays"])]
travel = (n + 6) * dt
last = max([te(w) for w in cols] or [0])
D = max(travel, last + 0.6) + 2.4    # durasi satu loop


def tl(ev):
    ev = sorted(ev, key=lambda e: e[0])
    if ev[0][0] > 0:
        ev.insert(0, (0, ev[0][1]))
    if ev[-1][0] < D:
        ev.append((D, ev[-1][1]))
    vals, kts, prev = [], [], -1.0
    for t, v in ev:
        f = max(0.0, min(t / D, 1.0))
        if f <= prev:
            f = prev + 0.0001
        vals.append(v)
        kts.append(f)
        prev = f
    return ";".join(vals), ";".join(f"{x:.4f}" for x in kts)


def A(attr, ev, ease=False, tag="animate", typ=None):
    v, k = tl(list(ev))
    seg = v.count(";")
    spl = (' calcMode="spline" keySplines="' + ";".join(["0.4 0 0.2 1"] * seg) + '"') if ease else ""
    ty = f' type="{typ}"' if typ else ""
    return (f'<{tag} attributeName="{attr}"{ty} dur="{D:.2f}s" repeatCount="indefinite" '
            f'values="{v}" keyTimes="{k}"{spl}/>')


def SC(ev):
    return A("transform", ev, True, "animateTransform", "scale")


out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
       '<style>text{font-family:"DejaVu Sans Mono",Consolas,Menlo,monospace;fill:#c9d1d9}</style>',
       f'<rect width="{W}" height="{H}" rx="10" fill="#0d1117" stroke="#30363d"/>',
       f'<text x="{PAD}" y="24" font-size="13">💣 Bomberman · {total} contributions</text>']

# lantai
for w in range(n):
    for r in range(8):
        fill = "#1c2128" if r == LANE else "#161b22"
        out.append(f'<rect x="{X(w)}" y="{Y(r)}" width="{C}" height="{C}" rx="2" fill="{fill}"/>')

# blok kontribusi: pecah berurutan dari bawah ke atas, lalu muncul lagi saat loop
for w, wk in enumerate(weeks):
    for d in wk["contributionDays"]:
        if d["contributionCount"] <= 0:
            continue
        r = d["weekday"]
        tb = te(w) + 0.02 * (7 - r)
        col = LV.get(d["contributionLevel"], "#26a641")
        cx, cy = X(w) + C / 2, Y(r) + C / 2
        out.append(
            f'<g transform="translate({cx:.1f},{cy:.1f})"><g>'
            + SC([(tb, "1 1"), (tb + 0.1, "1.3 1.3"), (tb + 0.35, "0.01 0.01"),
                  (D - 1.2, "0.01 0.01"), (D - 0.4, "1 1")])
            + f'<rect x="{-C/2}" y="{-C/2}" width="{C}" height="{C}" rx="2" fill="{col}"/>'
            '</g></g>')

# bom + ledakan
for w in cols:
    cx, cy = X(w) + C / 2, Y(LANE) + C / 2
    t0, t1 = ts(w), te(w)

    # bom: jatuh memantul, berdenyut, membesar sebelum meledak
    sc = [(t0, "0.01 0.01"), (t0 + 0.12, "1.25 1.25"), (t0 + 0.22, "1 1")]
    t, up = t0 + 0.38, True
    while t < t1 - 0.08:
        sc.append((t, "1.18 1.18" if up else "1 1"))
        up = not up
        t += 0.16
    sc.append((t1, "1.4 1.4"))
    out.append(
        f'<g transform="translate({cx:.1f},{cy:.1f})">'
        + A("opacity", [(t0, "0"), (t0 + 0.04, "1"), (t1, "1"), (t1 + 0.04, "0")])
        + '<g>' + SC(sc)
        + '<circle r="4.8" fill="#222" stroke="#8b949e"/>'
        '<circle cx="-1.6" cy="-1.6" r="1.2" fill="#fff" opacity=".35"/>'
        '<rect x="-0.8" y="-8" width="1.6" height="3.6" fill="#c9a24d"/>'
        '<circle cy="-8.6" r="1.6" fill="#ff9f1c">'
        '<animate attributeName="r" values="1;2.3;1" dur="0.25s" repeatCount="indefinite"/></circle>'
        '</g></g>')

    # ledakan plus: tumbuh dari tengah, lalu menyusut
    ex, vh = t1, cy - Y(0)
    arm = P + C / 2
    out.append(
        f'<g transform="translate({cx:.1f},{cy:.1f})">'
        + A("opacity", [(ex, "0"), (ex + 0.02, "1"), (ex + 0.3, "1"), (ex + 0.5, "0")])
        + '<g>' + SC([(ex, "1 0.01"), (ex + 0.14, "1 1"), (ex + 0.32, "1 1"), (ex + 0.5, "0.2 1")])
        + f'<rect x="{-C/2}" y="{-vh:.1f}" width="{C}" height="{vh + C/2:.1f}" rx="3" fill="#ff9f1c"/>'
        + f'<rect x="{-C/2 + 3}" y="{-vh:.1f}" width="{C - 6}" height="{vh + C/2:.1f}" rx="2" fill="#fff3b0"/>'
        '</g><g>' + SC([(ex, "0.01 1"), (ex + 0.12, "1 1"), (ex + 0.32, "1 1"), (ex + 0.5, "1 0.2")])
        + f'<rect x="{-arm}" y="{-C/2}" width="{2*arm}" height="{C}" rx="3" fill="#ff9f1c"/>'
        + f'<rect x="{-arm + 3}" y="-3" width="{2*arm - 6}" height="6" rx="2" fill="#fff3b0"/>'
        '</g><g>' + SC([(ex, "0.01 0.01"), (ex + 0.1, "1.7 1.7"), (ex + 0.35, "0.01 0.01")])
        + f'<circle r="{C * 0.7:.1f}" fill="#ffd166"/></g></g>')

# karakter: jalan mulus dari luar kiri sampai luar kanan, ada efek naik-turun + kaki bergantian
x0, x1 = X(-3), X(n + 3)
out.append(
    f'<g transform="translate(0,{Y(LANE)})"><g>'
    + A("transform", [(0, f"{x0} 0"), (travel, f"{x1} 0")], False, "animateTransform", "translate")
    + '<ellipse cx="6" cy="13.6" rx="5" ry="1.4" fill="#000" opacity=".4"/>'
    '<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -1.6;0 0" '
    'dur="0.25s" repeatCount="indefinite"/>'
    '<rect x="2.5" y="11.5" width="3" height="2.2" rx="1" fill="#1e3a8a">'
    '<animate attributeName="y" values="11.5;10.3;11.5" dur="0.25s" repeatCount="indefinite"/></rect>'
    '<rect x="6.5" y="11.5" width="3" height="2.2" rx="1" fill="#1e3a8a">'
    '<animate attributeName="y" values="10.3;11.5;10.3" dur="0.25s" repeatCount="indefinite"/></rect>'
    '<rect x="2" y="6.5" width="8" height="6" rx="1.5" fill="#3b82f6"/>'
    '<circle cx="6" cy="5.5" r="4.3" fill="#ffe0bd"/>'
    '<circle cx="5" cy="6" r=".7" fill="#111"/><circle cx="8" cy="6" r=".7" fill="#111"/>'
    '<rect x="1.5" y="0.8" width="9" height="3.6" rx="1.8" fill="#fff"/>'
    '<circle cx="6" cy="-0.6" r="1.7" fill="#ff4d6d"/>'
    '</g></g></g>')

out.append("</svg>")
open("bomberman.svg", "w", encoding="utf-8").write("\n".join(out))
print("OK", n, "weeks,", len(cols), "bombs, loop", round(D, 1), "s")
