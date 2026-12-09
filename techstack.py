import re, urllib.request

# (label, slug simple-icons, warna brand)
ITEMS = [
    ("HTML", "html5", "#E34F26"), ("CSS", "css3", "#1E90E0"),
    ("JavaScript", "javascript", "#F7DF1E"), ("Flutter", "flutter", "#54C5F8"),
    ("Dart", "dart", "#2CB7F6"), ("Python", "python", "#5A9FD4"),
    ("Vercel", "vercel", "#FFFFFF"), ("Git", "git", "#F05032"),
    ("PHP", "php", "#8993BE"), ("Bootstrap", "bootstrap", "#A77BDB"),
    ("Tailwind", "tailwindcss", "#06B6D4"), ("MySQL", "mysql", "#5D9CC4"),
    ("TypeScript", "typescript", "#3178C6"), ("Next.js", "nextdotjs", "#FFFFFF"),
    ("Node.js", "nodedotjs", "#5FA04E"), ("Arduino", "arduino", "#00B8BF"),
]

COLS, CW, CH, GAP = 8, 96, 82, 8
ICON = 32
W = COLS * CW + (COLS - 1) * GAP
rows = -(-len(ITEMS) // COLS)
H = rows * CH + (rows - 1) * GAP
EASE = "0.22 1 0.36 1"
SOFT = "0.45 0 0.55 1"


def icon_path(slug):
    url = f"https://cdn.jsdelivr.net/npm/simple-icons@11/icons/{slug}.svg"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        svg = urllib.request.urlopen(req, timeout=20).read().decode()
        return " ".join(re.findall(r'<path[^>]*\sd="([^"]+)"', svg))
    except Exception as e:
        print("gagal:", slug, e)
        return ""


out = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
    '<style>'
    'text{font-family:"JetBrains Mono","DejaVu Sans Mono",Consolas,Menlo,monospace;'
    'font-size:11px;fill:#c9d1d9;text-anchor:middle}'
    '.card{fill:#12141a}'
    '</style>',
]

for i, (label, slug, color) in enumerate(ITEMS):
    x = (i % COLS) * (CW + GAP)
    y = (i // COLS) * (CH + GAP)
    d = icon_path(slug)
    t0 = i * 0.07
    out.append(f'<g opacity="0">')
    # masuk: fade + naik dengan easing halus
    out.append(f'<animate attributeName="opacity" values="0;1" keyTimes="0;1" calcMode="spline" '
               f'keySplines="{EASE}" begin="{t0:.2f}s" dur="0.7s" fill="freeze"/>')
    out.append(f'<animateTransform attributeName="transform" type="translate" values="0 14;0 0" '
               f'keyTimes="0;1" calcMode="spline" keySplines="{EASE}" begin="{t0:.2f}s" dur="0.7s" fill="freeze"/>')
    # kartu + garis tepi berdenyut ke warna brand
    out.append(f'<rect class="card" x="{x}" y="{y}" width="{CW}" height="{CH}" rx="12" '
               f'stroke="#262a33" stroke-width="1">'
               f'<animate attributeName="stroke" values="#262a33;{color};#262a33" keyTimes="0;0.5;1" '
               f'calcMode="spline" keySplines="{SOFT};{SOFT}" dur="5s" begin="{t0 + 1:.2f}s" '
               f'repeatCount="indefinite"/></rect>')
    # ikon melayang pelan
    out.append(f'<g>'
               f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -3;0 0" '
               f'keyTimes="0;0.5;1" calcMode="spline" keySplines="{SOFT};{SOFT}" dur="3.2s" '
               f'begin="{t0 + 0.8:.2f}s" repeatCount="indefinite"/>')
    if d:
        s = ICON / 24
        out.append(f'<g transform="translate({x + CW / 2 - ICON / 2},{y + 14}) scale({s})">'
                   f'<path fill="{color}" d="{d}"/></g>')
    out.append('</g>')
    out.append(f'<text x="{x + CW / 2}" y="{y + 68}">{label}</text>')
    out.append('</g>')

out.append("</svg>")
open("techstack2.svg", "w", encoding="utf-8").write("\n".join(out))
print("OK", len(ITEMS), "icons")
