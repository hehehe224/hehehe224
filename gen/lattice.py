#!/usr/bin/env python3
"""Daily lattice banner. Seeded by date + HEAD so it changes every day.
Story: bad basis -> wrong closest point; Gauss reduction -> short basis -> found;
dimension climbs to 768 (ML-KEM-768) and the lattice drowns in noise."""
import hashlib, math, os, random, subprocess, sys, datetime

W, H, T = 1200, 500, 16.0
OX, OY = 600, 392
INK, DIM, CY = "#e8ebef", "#3b424b", "#5ff0ff"

def head():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return "0"

today = os.environ.get("LATTICE_DATE") or datetime.date.today().isoformat()
seed = hashlib.sha256((today + head()).encode()).hexdigest()
R = random.Random(seed)

# good basis (short, near orthogonal), slightly rotated
th = math.radians(R.uniform(-14, 14))
def rot(v):
    return (v[0]*math.cos(th) - v[1]*math.sin(th), v[0]*math.sin(th) + v[1]*math.cos(th))
g1 = rot((R.uniform(96, 104), 0.0))
g2 = rot((R.uniform(24, 38), -R.uniform(88, 96)))
add = lambda a, b: (a[0]+b[0], a[1]+b[1])
sub = lambda a, b: (a[0]-b[0], a[1]-b[1])
mul = lambda k, a: (k*a[0], k*a[1])
dot = lambda a, b: a[0]*b[0] + a[1]*b[1]
nrm = lambda a: math.sqrt(dot(a, a))

def comb(a, b):
    return add(mul(a, g1), mul(b, g2))

def gauss(p, q):
    steps = [(p, q)]
    while True:
        if nrm(p) <= nrm(q):
            m = round(dot(p, q)/dot(p, p))
            if m == 0: break
            q = sub(q, mul(m, p))
        else:
            m = round(dot(p, q)/dot(q, q))
            if m == 0: break
            p = sub(p, mul(m, q))
        steps.append((p, q))
    return steps

def up(v):
    return v if v[1] <= 0 else (-v[0], -v[1])

def fits(v):
    return abs(v[0]) < 540 and -335 < v[1] <= 0 and nrm(v) > 230

# bad unimodular basis: long, nearly parallel vectors that still fit on screen
cands = []
for a in range(-9, 10):
    for b in range(-9, 10):
        for c in range(-9, 10):
            for d in range(-9, 10):
                if a*d - b*c not in (1, -1): continue
                p, q = up(comb(a, b)), up(comb(c, d))
                if not (fits(p) and fits(q)): continue
                sm = add(p, q)
                if abs(sm[0]) > 580 or sm[1] < -372: continue
                ang = math.degrees(math.acos(max(-1, min(1, dot(p, q)/(nrm(p)*nrm(q))))))
                if ang < 2.5 or ang > 177.5: continue
                st = gauss(p, q)
                if 3 <= len(st) <= 6 and max(nrm(st[-1][0]), nrm(st[-1][1])) < 160:
                    cands.append((min(ang, 180-ang), st))
if not cands:
    sys.exit("no basis")
cands.sort(key=lambda c: -c[0])
deep = [c for c in cands if len(c[1]) >= 4] or cands
steps = R.choice(deep[:8])[1]
b_bad, b_good = steps[0], steps[-1]

def babai(B, t):
    (a, c), (b, d) = B[0], B[1]
    det = a*d - b*c
    x = (d*t[0] - b*t[1])/det
    y = (-c*t[0] + a*t[1])/det
    return add(mul(round(x), B[0]), mul(round(y), B[1]))

# target: bad basis rounding lands far away, good basis gets the true nearest point
for _ in range(5000):
    t = (R.uniform(-430, 470), R.uniform(-330, -70))
    wrong, right = babai(b_bad, t), babai(b_good, t)
    if nrm(sub(wrong, t)) > 240 and 26 < nrm(sub(right, t)) < 46 \
       and abs(wrong[0]) < 540 and -360 < wrong[1] < -20:
        break

P = lambda v: (OX + v[0], OY + v[1])
_sp = [P((0, 0)), P(t), P(b_bad[0]), P(b_bad[1]), P(right)]
SX = sum(p[0] for p in _sp)/len(_sp); SY = sum(p[1] for p in _sp)/len(_sp)
def shade(x, y):
    k = math.exp(-((x-SX)**2 + (y-SY)**2)/(400**2))
    lo, hi = (0x3a, 0x41, 0x4a), (0xc2, 0xcb, 0xd4)
    return "#%02x%02x%02x" % tuple(int(l + (h-l)*k) for l, h in zip(lo, hi))
f = lambda x: f"{x:.1f}"

# lattice points covering the canvas
pts = set()
for i in range(-40, 41):
    for j in range(-40, 41):
        x, y = P(comb(i, j))
        if -10 < x < W+10 and -10 < y < H+10:
            pts.add((round(x, 1), round(y, 1)))

out = []
o = out.append
o(f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="lattice reduction, seed {seed[:8]}">')
o('<defs>')
o(f'<radialGradient id="vg" cx="50%" cy="47%" r="62%"><stop offset="0" stop-color="#fff"/><stop offset=".62" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')
o(f'<mask id="m"><rect width="{W}" height="{H}" fill="url(#vg)"/></mask>')
o(f'<linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#07080a" stop-opacity=".98"/><stop offset=".13" stop-color="#07080a" stop-opacity=".9"/><stop offset=".24" stop-color="#07080a" stop-opacity="0"/><stop offset=".62" stop-color="#07080a" stop-opacity="0"/><stop offset="1" stop-color="#07080a" stop-opacity=".95"/></linearGradient>')
o(f'<marker id="ah" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="14" markerHeight="14" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 1L9 5L0 9z" fill="{INK}"/></marker>')
o(f'<marker id="ahc" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="14" markerHeight="14" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 1L9 5L0 9z" fill="{CY}"/></marker>')
o('<filter id="gl" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
o(f'<radialGradient id="sg" cx="{SX/W:.3f}" cy="{SY/H:.3f}" r="45%"><stop offset="0" stop-color="{CY}" stop-opacity=".09"/><stop offset="1" stop-color="{CY}" stop-opacity="0"/></radialGradient>')
o('<style>')
o('text{font-family:ui-monospace,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;white-space:pre}')
o(f'.d{{animation:dz {T}s linear infinite}}')
# noise ramps up as the dimension counter climbs (55% -> 80%)
SW = ('translate(var(--x),var(--y))', 'translate(calc(var(--y)*-1),var(--x))',
      'translate(calc(var(--x)*-1),calc(var(--y)*-1))', 'translate(var(--y),calc(var(--x)*-1))')
o('@keyframes dz{0%,55%{transform:translate(0,0);opacity:1}'
  f'80%{{transform:{SW[0]};opacity:.8}}83%{{transform:{SW[1]}}}86%{{transform:{SW[2]}}}89%{{transform:{SW[3]}}}92%,94%{{transform:{SW[0]};opacity:.8}}'
  '97%,100%{transform:translate(0,0);opacity:1}}')
o(f'.z{{opacity:0;animation:zz {T}s linear infinite}}')
o('@keyframes zz{0%,58%{opacity:0;transform:translate(0,0)}'
  f'80%{{opacity:.7;transform:{SW[0]}}}83%{{transform:{SW[1]}}}86%{{transform:{SW[2]}}}89%{{transform:{SW[3]}}}92%,94%{{opacity:.7;transform:{SW[0]}}}97%,100%{{opacity:0;transform:translate(0,0)}}}}')
o(f'.lbl{{fill:#6b737d;font-size:15px;letter-spacing:1.5px}}')
o(f'.st{{fill:{INK};font-size:19px;opacity:0;animation:{T}s steps(1) infinite}}')
o(f'.n{{fill:{INK};font-size:34px;font-weight:600;opacity:0;animation:{T}s steps(1) infinite}}')
o(f'.in{{animation:fi {T}s linear infinite}}@keyframes fi{{0%,100%{{opacity:1}}}}')
o(f'.cur{{fill:{CY};animation:bl 1.1s steps(1) infinite}}@keyframes bl{{50%{{opacity:0}}}}')
o('</style></defs>')
o(f'<rect width="{W}" height="{H}" rx="14" fill="#07080a"/>')
o(f'<rect width="{W}" height="{H}" rx="14" fill="url(#sg)"/>')

# lattice + noise
o('<g mask="url(#m)" class="in">')
for (x, y) in sorted(pts):
    dx, dy = R.gauss(0, 30), R.gauss(0, 30)
    o(f'<circle class="d" cx="{x}" cy="{y}" r="3.3" style="fill:{shade(x, y)};--x:{dx:.1f}px;--y:{dy:.1f}px"/>')
for _ in range(int(len(pts)*3.2)):
    zx, zy = R.uniform(0, W), R.uniform(0, H)
    o(f'<circle class="z" cx="{zx:.1f}" cy="{zy:.1f}" r="2.6" style="fill:{shade(zx, zy)};--x:{R.gauss(0, 9):.1f}px;--y:{R.gauss(0, 9):.1f}px"/>')
o('</g>')

# timeline (seconds)
t_badguess = (0.9, 2.6)
t_red0, t_red1 = 2.9, 6.9
t_found = 7.1
t_fade = 8.8

def kt(sec):
    return max(0.0, min(1.0, sec/T))

# arrows + fundamental parallelogram, SMIL keyed through every reduction step
n = len(steps)
times = [0.0, 0.8] + [t_red0 + (t_red1-t_red0)*k/(n-1) for k in range(n)] + [T]
seqs = [((0.0, 0.0), (0.0, 0.0)), steps[0]] + steps + [steps[-1]]
# hold, then move, hold between steps
kts, vals = [], []
for k, (tm, st) in enumerate(zip(times, seqs)):
    if 0 < k < len(times)-1 and k > 2:
        kts.append(kt(tm - (t_red1-t_red0)/(n-1)*0.45)); vals.append(seqs[k-1])
    kts.append(kt(tm)); vals.append(st)
# dedupe monotonic
clean = []
for a, b in zip(kts, vals):
    if clean and a <= clean[-1][0]:
        a = clean[-1][0] + 1e-4
    clean.append((a, b))
kts = ";".join(f"{a:.4f}" for a, _ in clean)
def series(fn):
    return ";".join(fn(v) for _, v in clean)
spl = ";".join(["0.6 0 0.2 1"]*(len(clean)-1))

fade = f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" values="1;1;0;0" keyTimes="0;{kt(t_fade):.4f};{kt(t_fade+0.9):.4f};1"/>'
o(f'<g>{fade}')
o(f'<polygon fill="{INK}" fill-opacity=".05" stroke="{INK}" stroke-opacity=".22" stroke-width="1">'
  f'<animate attributeName="points" dur="{T}s" repeatCount="indefinite" calcMode="spline" keySplines="{spl}" keyTimes="{kts}" values="'
  + series(lambda v: " ".join(f"{f(a)},{f(b)}" for a, b in [P((0, 0)), P(v[0]), P(add(v[0], v[1])), P(v[1])]))
  + '"/></polygon>')
for idx in (0, 1):
    x2 = series(lambda v: f(P(v[idx])[0])); y2 = series(lambda v: f(P(v[idx])[1]))
    o(f'<line x1="{OX}" y1="{OY}" stroke="{INK}" stroke-width="2.6" stroke-linecap="round" marker-end="url(#ah)">'
      f'<animate attributeName="x2" dur="{T}s" repeatCount="indefinite" calcMode="spline" keySplines="{spl}" keyTimes="{kts}" values="{x2}"/>'
      f'<animate attributeName="y2" dur="{T}s" repeatCount="indefinite" calcMode="spline" keySplines="{spl}" keyTimes="{kts}" values="{y2}"/></line>')
for k, st in enumerate(steps[:-1]):
    ts = t_red0 + (t_red1 - t_red0)*(k+1)/(n-1) - (t_red1-t_red0)/(n-1)*0.45
    g0 = kt(ts)
    for v in st:
        x, y = P(v)
        o(f'<line x1="{OX}" y1="{OY}" x2="{f(x)}" y2="{f(y)}" stroke="{CY}" stroke-opacity=".38" stroke-width="1.2" stroke-dasharray="3 5" opacity="0">'
          f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" values="0;0;1;1;0" keyTimes="0;{g0:.4f};{g0+0.01:.4f};{kt(t_fade):.4f};1"/></line>')
o(f'<circle cx="{OX}" cy="{OY}" r="4.5" fill="none" stroke="{CY}" stroke-width="1.5"><animate attributeName="r" dur="{T}s" repeatCount="indefinite" values="4;90;90" keyTimes="0;{kt(1.3):.4f};1"/><animate attributeName="stroke-opacity" dur="{T}s" repeatCount="indefinite" values=".9;0;0" keyTimes="0;{kt(1.3):.4f};1"/></circle>')
o(f'<circle cx="{OX}" cy="{OY}" r="5" fill="{INK}"/>')

# wrong guess (bad basis): dashed line + crossed ring
tx, ty = P(t); wx, wy = P(wrong); rx, ry = P(right)
a0, a1 = kt(t_badguess[0]), kt(t_badguess[1])
op = f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" values="0;0;1;1;0;0" keyTimes="0;{a0:.4f};{a0+0.02:.4f};{a1:.4f};{a1+0.03:.4f};1"/>'
o(f'<g opacity="0">{op}<line x1="{f(tx)}" y1="{f(ty)}" x2="{f(wx)}" y2="{f(wy)}" stroke="#8a929c" stroke-width="1.4" stroke-dasharray="5 5"/>'
  f'<circle cx="{f(wx)}" cy="{f(wy)}" r="9" fill="none" stroke="#8a929c" stroke-width="1.4"/>'
  f'<path d="M{f(wx-5)} {f(wy-5)}l10 10m0 -10l-10 10" stroke="#8a929c" stroke-width="1.4"/></g>')
# right guess (short basis)
b0 = kt(t_found)
op = f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" values="0;0;1;1;0" keyTimes="0;{b0:.4f};{b0+0.02:.4f};{kt(t_fade):.4f};1"/>'
o(f'<g opacity="0">{op}<line x1="{f(tx)}" y1="{f(ty)}" x2="{f(rx)}" y2="{f(ry)}" stroke="{CY}" stroke-width="2"/>'
  f'<circle cx="{f(rx)}" cy="{f(ry)}" r="7" fill="none" stroke="{CY}" stroke-width="2.4" filter="url(#gl)"/>'
  f'<circle cx="{f(rx)}" cy="{f(ry)}" r="8" fill="none" stroke="{CY}" stroke-width="1.5">'
  f'<animate attributeName="r" dur="{T}s" repeatCount="indefinite" values="8;8;30;30" keyTimes="0;{b0:.4f};{b0+0.07:.4f};1"/>'
  f'<animate attributeName="stroke-opacity" dur="{T}s" repeatCount="indefinite" values="1;1;0;0" keyTimes="0;{b0:.4f};{b0+0.07:.4f};1"/></circle></g>')
# target
o(f'<g filter="url(#gl)"><circle cx="{f(tx)}" cy="{f(ty)}" r="5.5" fill="{CY}"/></g>')
o('</g>')

# legibility floor
o(f'<rect width="{W}" height="{H}" rx="14" fill="url(#fl)"/>')

# HUD
o(f'<text x="44" y="52" class="lbl" style="fill:{INK};font-size:17px">x_x</text>')
o(f'<text x="{W-44}" y="52" class="lbl" text-anchor="end">ML-KEM-768 · FIPS 203</text>')
o(f'<text x="{W-44}" y="{H-40}" class="lbl" text-anchor="end">seed {seed[:12]} · {today}</text>')

def window(cls, x, y, txt, s, e, extra=""):
    name = "w" + hashlib.md5((cls + txt).encode()).hexdigest()[:8]
    s, e = kt(s)*100, kt(e)*100
    if e >= 100:
        kf = f"@keyframes {name}{{0%{{opacity:0}}{s:.2f}%,100%{{opacity:1}}}}"
    else:
        kf = f"@keyframes {name}{{0%{{opacity:0}}{s:.2f}%{{opacity:1}}{e:.2f}%,100%{{opacity:0}}}}"
    o(f'<style>{kf}</style><text x="{x}" y="{y}" class="{cls}" style="animation-name:{name}{extra}">{txt}</text>')

dims = [2, 4, 8, 16, 32, 64, 128, 256, 512, 768]
ds, de = t_fade + 0.2, 12.9
bounds = [0.0, ds] + [ds + (de-ds)*k/(len(dims)-1) for k in range(1, len(dims)-1)] + [de, T]
for k, dm in enumerate(dims):
    window("n", 44, H-80, f"dim {dm}", bounds[k] if k else 0.0, bounds[k+1] if k < len(dims)-1 else T)
lines = [
    (0.0, t_red0 - 0.1, "long basis. wrong answer."),
    (t_red0 - 0.1, t_found, "reducing…"),
    (t_found, t_fade + 0.2, "short basis. found it."),
    (t_fade + 0.2, de, "adding dimensions…"),
    (de, T, "768 dims, noisy. Shor doesn't help."),
]
for s, e, txt in lines:
    window("st", 44, H-42, txt, s, e)
o('</svg>')

dst = sys.argv[1] if len(sys.argv) > 1 else "assets/lattice.svg"
with open(dst, "w") as fh:
    fh.write("\n".join(out))
print(dst, len(steps)-1, "reduction steps", f"{os.path.getsize(dst)//1024}KB", seed[:12])
