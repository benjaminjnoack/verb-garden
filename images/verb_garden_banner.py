#!/usr/bin/env python3
"""Draw images/verb-garden.svg, the README banner: a cosy little herb garden
of three overgrown herbs in decorative planters, one in each of LED2's
colours in SW1's order: blue rosemary (hall), green basil (plate) and red
thyme (spring). Crayon picture-book style, after flowerbox's banner (see
flowerbox/docs/banners.md).

Usage: python3 images/verb_garden_banner.py images/verb-garden.svg"""
import math, random, sys

random.seed(11)
W, H = 1200, 400
INK = "#5b4170"      # outline colour (plum, not black)
out = []
a = out.append

def f1(v):
    return f"{v:.1f}"

def bez(p0, p1, p2, p3, t):
    u = 1 - t
    x = u*u*u*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t*t*t*p3[0]
    y = u*u*u*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t*t*t*p3[1]
    return x, y

def bez_tan(p0, p1, p2, p3, t):
    u = 1 - t
    dx = 3*u*u*(p1[0]-p0[0]) + 6*u*t*(p2[0]-p1[0]) + 3*t*t*(p3[0]-p2[0])
    dy = 3*u*u*(p1[1]-p0[1]) + 6*u*t*(p2[1]-p1[1]) + 3*t*t*(p3[1]-p2[1])
    return math.degrees(math.atan2(dy, dx))

def cpath(p0, p1, p2, p3):
    return f"M{f1(p0[0])} {f1(p0[1])} C{f1(p1[0])} {f1(p1[1])} {f1(p2[0])} {f1(p2[1])} {f1(p3[0])} {f1(p3[1])}"

# ---------------------------------------------------------------- defs
a(f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Three smiling planters of overgrown herbs in a cosy garden corner: blue-flowered rosemary, green basil and red thyme">
<title>verb-garden</title>
<defs>
  <filter id="crayon" x="-5%" y="-5%" width="110%" height="110%">
    <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="3" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="3.5" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <filter id="grain" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="1" seed="9" result="g"/>
    <feColorMatrix in="g" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 -1.2 0.9" result="m"/>
    <feComposite in="SourceGraphic" in2="m" operator="in"/>
  </filter>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#bfe6f7"/>
    <stop offset="0.6" stop-color="#e3f4f2"/>
    <stop offset="1" stop-color="#fbf6d8"/>
  </linearGradient>
  <pattern id="dotsBack" width="34" height="30" patternUnits="userSpaceOnUse">
    <ellipse cx="8" cy="8" rx="5" ry="4" fill="#c4e6b0"/>
    <ellipse cx="25" cy="23" rx="4" ry="3.5" fill="#c4e6b0"/>
  </pattern>
  <pattern id="hedgeDots" width="40" height="34" patternUnits="userSpaceOnUse">
    <ellipse cx="10" cy="9" rx="6" ry="5" fill="#9fd486"/>
    <ellipse cx="30" cy="25" rx="5" ry="4" fill="#9fd486"/>
  </pattern>
  <pattern id="stripes" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(-35)">
    <rect width="10" height="22" fill="#fde9a6"/>
  </pattern>
  <pattern id="blueDots" width="26" height="24" patternUnits="userSpaceOnUse">
    <circle cx="6" cy="6" r="3.2" fill="#d9e8ff"/>
    <circle cx="19" cy="18" r="3.2" fill="#d9e8ff"/>
  </pattern>
  <pattern id="greenDots" width="28" height="26" patternUnits="userSpaceOnUse">
    <circle cx="7" cy="7" r="3.6" fill="#e6f8c9"/>
    <circle cx="21" cy="20" r="3.6" fill="#e6f8c9"/>
  </pattern>
  <radialGradient id="center" cx="0.4" cy="0.35" r="0.7">
    <stop offset="0" stop-color="#ffe97a"/>
    <stop offset="0.7" stop-color="#ffc93c"/>
    <stop offset="1" stop-color="#f7a72c"/>
  </radialGradient>
  <linearGradient id="potBlue" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#8fbaff"/>
    <stop offset="0.45" stop-color="#5d93f5"/>
    <stop offset="1" stop-color="#3f6fd8"/>
  </linearGradient>
  <linearGradient id="potGreen" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#9be38a"/>
    <stop offset="0.45" stop-color="#5cc25a"/>
    <stop offset="1" stop-color="#3e9d45"/>
  </linearGradient>
  <linearGradient id="potRed" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#ff9a92"/>
    <stop offset="0.45" stop-color="#f2575a"/>
    <stop offset="1" stop-color="#cf3a48"/>
  </linearGradient>
  <g id="petal">
    <ellipse cx="0" cy="-31" rx="11.5" ry="24" fill="#fff" stroke="{INK}" stroke-width="2.6"/>
    <path d="M0 -14 Q-3 -31 0 -47" fill="none" stroke="#e5e0f2" stroke-width="2.4" stroke-linecap="round"/>
  </g>
  <g id="daisy">
''')
for i in range(12):
    a(f'    <use xlink:href="#petal" transform="rotate({i*30+8})"/>\n')
a(f'''    <circle r="25" fill="url(#center)" stroke="{INK}" stroke-width="3"/>
    <ellipse cx="-12" cy="5" rx="6" ry="4" fill="#ff8fa3" opacity="0.75"/>
    <ellipse cx="12" cy="5" rx="6" ry="4" fill="#ff8fa3" opacity="0.75"/>
  </g>
  <g id="faceOpen">
    <ellipse cx="-7.5" cy="-5" rx="3.4" ry="6" fill="{INK}"/>
    <ellipse cx="7.5" cy="-5" rx="3.4" ry="6" fill="{INK}"/>
    <circle cx="-6.6" cy="-7.5" r="1.4" fill="#fff"/>
    <circle cx="8.4" cy="-7.5" r="1.4" fill="#fff"/>
    <path d="M-8 4 Q0 14 8 4 Z" fill="#e0475f" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>
  </g>
  <g id="faceSmile">
    <ellipse cx="-7.5" cy="-5" rx="3.4" ry="6" fill="{INK}"/>
    <ellipse cx="7.5" cy="-5" rx="3.4" ry="6" fill="{INK}"/>
    <circle cx="-6.6" cy="-7.5" r="1.4" fill="#fff"/>
    <circle cx="8.4" cy="-7.5" r="1.4" fill="#fff"/>
    <path d="M-9 4 Q0 13 9 4" fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>
  </g>
  <g id="faceHappy">
    <path d="M-11 -4 Q-7.5 -10 -4 -4" fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>
    <path d="M4 -4 Q7.5 -10 11 -4" fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>
    <path d="M-8 3 Q0 15 8 3 Z" fill="#e0475f" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>
  </g>
  <g id="faceWink">
    <ellipse cx="-7.5" cy="-5" rx="3.4" ry="6" fill="{INK}"/>
    <circle cx="-6.6" cy="-7.5" r="1.4" fill="#fff"/>
    <path d="M4 -4 Q7.5 -9 11 -4" fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>
    <path d="M-9 4 Q0 13 9 4" fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>
  </g>
  <g id="cloud">
    <path d="M-60 18 Q-78 18 -74 2 Q-70 -14 -50 -10 Q-46 -34 -20 -30 Q-6 -48 18 -36 Q40 -44 50 -20 Q76 -20 72 2 Q70 18 52 18 Z"
      fill="#fff" stroke="#9cc9e6" stroke-width="3" stroke-linejoin="round"/>
    <path d="M-50 8 Q-20 14 30 8" fill="none" stroke="#e0f0fa" stroke-width="5" stroke-linecap="round"/>
  </g>
</defs>

<rect width="{W}" height="{H}" fill="url(#sky)"/>
''')

# ---------------------------------------------------------------- sky
a('<g filter="url(#crayon)" transform="translate(1110 58)">\n')
for i in range(12):
    a(f'  <rect x="-5" y="-58" width="10" height="18" rx="5" fill="#ffd95a" stroke="#f2a93b" stroke-width="2.5" transform="rotate({i*30})"/>\n')
a('''  <circle r="32" fill="#ffe680" stroke="#f2a93b" stroke-width="3.5"/>
  <circle r="32" fill="url(#stripes)" opacity="0.6"/>
</g>
''')
for x, y, s in [(90, 52, 0.8), (440, 40, 0.6), (800, 60, 0.7)]:
    a(f'<use xlink:href="#cloud" transform="translate({x} {y}) scale({s})" filter="url(#crayon)"/>\n')

# a rounded hedge behind the fence: the garden is a small closed corner
a(f'''<g filter="url(#crayon)">
  <path d="M-20 200 Q-10 120 60 128 Q90 84 150 104 Q200 76 250 108 Q300 90 330 124 Q380 104 420 130 Q470 100 520 126
    Q580 96 630 122 Q680 92 730 120 Q790 98 830 128 Q880 100 930 124 Q980 96 1030 118 Q1090 100 1130 130 Q1200 120 1220 170
    L1220 320 L-20 320 Z" fill="#b5e09e" stroke="#5f9a52" stroke-width="3.5" stroke-linejoin="round"/>
  <path d="M-20 200 Q-10 120 60 128 Q90 84 150 104 Q200 76 250 108 Q300 90 330 124 Q380 104 420 130 Q470 100 520 126
    Q580 96 630 122 Q680 92 730 120 Q790 98 830 128 Q880 100 930 124 Q980 96 1030 118 Q1090 100 1130 130 Q1200 120 1220 170
    L1220 320 L-20 320 Z" fill="url(#hedgeDots)"/>
</g>
''')

# ---------------------------------------------------------------- fence
FT, FB = 168, 312
a('<g filter="url(#crayon)">\n')
for y in (FT + 34, FB - 40):
    a(f'  <rect x="-20" y="{y}" width="{W+40}" height="16" rx="6" fill="#f3e2c2" stroke="{INK}" stroke-width="3"/>\n')
for i in range(25):
    x = -14 + i * 52
    top = FT + random.uniform(-5, 5)
    a(f'  <path d="M{x} {FB} L{x} {f1(top+16)} Q{x+19} {f1(top-12)} {x+38} {f1(top+16)} L{x+38} {FB} Z" '
      f'fill="#fff6e4" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>\n')
    a(f'  <path d="M{x+8} {f1(top+24)} L{x+8} {FB-8}" stroke="#ffffff" stroke-width="4" stroke-linecap="round"/>\n')
    a(f'  <path d="M{x+31} {f1(top+28)} L{x+31} {FB-6}" stroke="#ecdcbd" stroke-width="4" stroke-linecap="round"/>\n')
a('</g>\n')

# a few daisies peeking over the fence, the flowerbox family visiting
a('<g filter="url(#crayon)">\n')
for x, hy, s, face, rot in [(38, 150, 0.62, "faceSmile", -8), (420, 140, 0.55, "faceHappy", 10),
                            (782, 146, 0.58, "faceWink", -10), (1168, 150, 0.6, "faceOpen", 8)]:
    p0, p3 = (x + 6, FT + 60), (x, hy)
    p1, p2 = (x + 10, FT + 30), (x - 4, hy + 20)
    pth = cpath(p0, p1, p2, p3)
    a(f'  <path d="{pth}" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>\n')
    a(f'  <path d="{pth}" fill="none" stroke="#5cc24a" stroke-width="5" stroke-linecap="round"/>\n')
    a(f'  <g transform="translate({x} {hy}) rotate({rot}) scale({s})"><use xlink:href="#daisy"/><use xlink:href="#{face}"/></g>\n')
a('</g>\n')

# ---------------------------------------------------------------- ground
GT = 318
a(f'<rect x="0" y="{GT+10}" width="{W}" height="{H-GT-10}" fill="#f2dfc2"/>\n')
a(f'''<g filter="url(#crayon)">
  <path d="M-10 {GT} Q300 {GT-6} 600 {GT} Q900 {GT+6} 1210 {GT-2} L1210 410 L-10 410 Z" fill="#f2dfc2" stroke="{INK}" stroke-width="3"/>
''')
# flagstones
for row, (y0, h, n) in enumerate([(GT + 8, 26, 9), (GT + 40, 32, 8)]):
    off = 0 if row == 0 else 70
    wdt = W / n
    for i in range(n + 1):
        x = -40 + off + i * wdt + random.uniform(-8, 8)
        a(f'  <rect x="{f1(x)}" y="{y0}" width="{f1(wdt-14)}" height="{h}" rx="12" fill="#e8cfa9" stroke="#c9a57c" stroke-width="2.5"/>\n')
a('</g>\n')

# ---------------------------------------------------------------- herbs
POT_TOP = 238            # top of the planters' rims

def rosemary_back(cx):
    """Upright woody rosemary, overgrown: branches fan out wide and high."""
    branches = []
    for i in range(17):
        f = i / 16
        bx = cx + (f - 0.5) * 120
        tip_x = cx + (f - 0.5) * 330 + random.uniform(-14, 14)
        tip_y = 30 + abs(f - 0.5) * 170 + random.uniform(-14, 14)
        p0 = (bx, POT_TOP + 10)
        p1 = (bx + (tip_x - bx) * 0.15, POT_TOP - 60)
        p2 = (tip_x - (tip_x - bx) * 0.15, tip_y + 60)
        p3 = (tip_x, tip_y)
        branches.append((p0, p1, p2, p3))
    random.shuffle(branches)
    s = ['<g filter="url(#crayon)">\n']
    for b in branches:
        p = cpath(*b)
        s.append(f'  <path d="{p}" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>\n')
        s.append(f'  <path d="{p}" fill="none" stroke="#9b7a5c" stroke-width="3.5" stroke-linecap="round"/>\n')
        # needles along both sides
        n = 22
        for k in range(3, n + 1):
            t = k / n
            x, y = bez(*b, t)
            ang = bez_tan(*b, t)
            ln = 13 - 5 * t
            for side in (-1, 1):
                ra = ang + side * 55
                col = random.choice(["#6fae8c", "#5f9f80", "#7fbf98"])
                s.append(f'  <ellipse cx="{f1(x)}" cy="{f1(y)}" rx="{f1(ln/2+1)}" ry="2.6" fill="{col}" stroke="{INK}" stroke-width="1.3" '
                         f'transform="rotate({f1(ra)} {f1(x)} {f1(y)}) translate({f1(ln/2)} 0)"/>\n')
        # blue flowers clustered on the upper half
        for k in range(9):
            t = random.uniform(0.3, 1.0)
            x, y = bez(*b, t)
            x += random.uniform(-9, 9)
            y += random.uniform(-7, 7)
            r = random.uniform(5.5, 7.5)
            col = random.choice(["#4a85ff", "#3a78ff", "#6fa0ff", "#2f6bf0"])
            for j in range(3):
                pa = math.radians(random.uniform(0, 360) + j * 120)
                s.append(f'  <circle cx="{f1(x+r*0.6*math.cos(pa))}" cy="{f1(y+r*0.6*math.sin(pa))}" r="{f1(r*0.75)}" fill="{col}" stroke="{INK}" stroke-width="1.4"/>\n')
            s.append(f'  <circle cx="{f1(x)}" cy="{f1(y)}" r="1.8" fill="#eaf1ff"/>\n')
    s.append('</g>\n')
    return "".join(s)

def basil_leaf(x, y, ang, ln, col, vein):
    w = ln * 0.42
    return (f'<g transform="translate({f1(x)} {f1(y)}) rotate({f1(ang)})">'
            f'<path d="M0 0 Q{f1(ln*0.25)} {f1(-w)} {f1(ln*0.7)} {f1(-w*0.75)} Q{f1(ln*1.0)} {f1(-w*0.35)} {f1(ln)} 0 '
            f'Q{f1(ln*0.95)} {f1(w*0.55)} {f1(ln*0.6)} {f1(w*0.8)} Q{f1(ln*0.2)} {f1(w*0.9)} 0 0 Z" '
            f'fill="{col}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<path d="M{f1(ln*0.08)} 0 Q{f1(ln*0.5)} {f1(-w*0.12)} {f1(ln*0.88)} {f1(-w*0.05)}" fill="none" stroke="{vein}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M{f1(ln*0.2)} {f1(-w*0.45)} Q{f1(ln*0.45)} {f1(-w*0.62)} {f1(ln*0.7)} {f1(-w*0.55)}" fill="none" stroke="#c9f5b4" stroke-width="2.4" stroke-linecap="round" opacity="0.8"/>'
            f'</g>')

def basil(cx, front):
    """A great bushy dome of glossy basil leaves spilling over the rim."""
    s = ['<g filter="url(#crayon)">\n']
    leaves = []
    if not front:
        # stems, mostly hidden
        for i in range(9):
            f = i / 8
            p0 = (cx + (f - 0.5) * 100, POT_TOP + 8)
            p3 = (cx + (f - 0.5) * 240, 70 + abs(f - 0.5) * 120)
            p = cpath(p0, (p0[0], POT_TOP - 50), (p3[0], p3[1] + 50), p3)
            s.append(f'  <path d="{p}" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>\n')
            s.append(f'  <path d="{p}" fill="none" stroke="#4fae48" stroke-width="4.5" stroke-linecap="round"/>\n')
        s.append(f'  <path d="M{cx-150} {POT_TOP+10} Q{cx-175} {POT_TOP-120} {cx} {POT_TOP-170} Q{cx+175} {POT_TOP-120} {cx+150} {POT_TOP+10} Z" fill="#3f9a43" stroke="{INK}" stroke-width="3"/>\n')
        for i in range(240):
            ang = random.uniform(math.pi * 1.0, math.pi * 2.0)
            rr = math.sqrt(random.uniform(0.05, 1.0))
            x = cx + math.cos(ang) * 165 * rr
            y = POT_TOP - 10 + math.sin(ang) * 185 * rr
            out_ang = math.degrees(math.atan2(y - (POT_TOP + 20), x - cx)) + random.uniform(-30, 30)
            leaves.append((y, x, out_ang, random.uniform(30, 46)))
        for i in range(90):
            x = cx + random.uniform(-135, 135) * (0.4 if i % 3 == 0 else 1.0)
            y = POT_TOP - random.uniform(5, 80)
            out_ang = math.degrees(math.atan2(y - (POT_TOP + 20), x - cx)) + random.uniform(-30, 30)
            leaves.append((y, x, out_ang, random.uniform(30, 42)))
    else:
        # leaves drooping over the front of the rim
        for i in range(16):
            x = cx - 150 + i * 20 + random.uniform(-6, 6)
            y = POT_TOP + random.uniform(-6, 6)
            out_ang = 90 + (x - cx) * 0.45 + random.uniform(-15, 15)
            leaves.append((y, x, out_ang, random.uniform(30, 42)))
    leaves.sort()
    for y, x, ang, ln in leaves:
        depth = (y - 40) / (POT_TOP - 40)
        if front:
            col = random.choice(["#6fd65c", "#62cc52", "#7ee36b"])
        elif depth < 0.5:
            col = random.choice(["#8fe876", "#7ee36b", "#9cf07e"])
        else:
            col = random.choice(["#62cc52", "#6fd65c", "#57c04c"])
        s.append('  ' + basil_leaf(x, y, ang, ln, col, "#3e9d45") + '\n')
    s.append('</g>\n')
    return "".join(s)

def thyme_sprig(p, flowers, leafcols, fcols):
    s = []
    pth = cpath(*p)
    s.append(f'  <path d="{pth}" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>\n')
    s.append(f'  <path d="{pth}" fill="none" stroke="#b5655e" stroke-width="2.2" stroke-linecap="round"/>\n')
    n = 14
    for k in range(1, n + 1):
        t = k / n
        x, y = bez(*p, t)
        ang = bez_tan(*p, t)
        for side in (-1, 1):
            ra = math.radians(ang + side * 70)
            lx, ly = x + 5 * math.cos(ra), y + 5 * math.sin(ra)
            s.append(f'  <ellipse cx="{f1(lx)}" cy="{f1(ly)}" rx="4.2" ry="3" fill="{random.choice(leafcols)}" stroke="{INK}" stroke-width="1.2" '
                     f'transform="rotate({f1(ang + side*70)} {f1(lx)} {f1(ly)})"/>\n')
    if flowers:
        x, y = p[3]
        for j in range(11):
            fa = random.uniform(0, 2 * math.pi)
            fr = random.uniform(0, 9)
            fx, fy = x + fr * math.cos(fa), y + fr * math.sin(fa) - 2
            s.append(f'  <circle cx="{f1(fx)}" cy="{f1(fy)}" r="{f1(random.uniform(4.2,6))}" '
                     f'fill="{random.choice(fcols)}" stroke="{INK}" stroke-width="1.3"/>\n')
            s.append(f'  <circle cx="{f1(fx)}" cy="{f1(fy)}" r="1.4" fill="#ffc2c8"/>\n')
        s.append(f'  <circle cx="{f1(x-2)}" cy="{f1(y-5)}" r="1.6" fill="#ffe1e4"/>\n')
    return "".join(s)

THYME_LEAF = ["#6fb862", "#82c873", "#93cf7c", "#a7b46a"]
THYME_FLOWER = ["#ff4d5e", "#f23a52", "#ff6b74", "#e8314b"]

def thyme_back(cx):
    """A dense mound of red creeping thyme, crowded with crimson flowers."""
    s = ['<g filter="url(#crayon)">\n']
    sprigs = []
    s.append(f'  <path d="M{cx-125} {POT_TOP+10} Q{cx-150} {POT_TOP-60} {cx} {POT_TOP-80} Q{cx+150} {POT_TOP-60} {cx+125} {POT_TOP+10} Z" fill="#4f9a4a" stroke="{INK}" stroke-width="3"/>\n')
    for i in range(80):
        f = random.uniform(0, 1)
        bx = cx + (f - 0.5) * 130
        ang = math.pi + f * math.pi + random.uniform(-0.25, 0.25)
        ln = random.uniform(55, 115) * (1 - 0.3 * abs(f - 0.5))
        tip = (bx + math.cos(ang) * ln * 1.25, POT_TOP + 4 + math.sin(ang) * ln)
        p0 = (bx, POT_TOP + 8)
        sprigs.append((tip[1], (p0, (bx, POT_TOP - 20), (tip[0], tip[1] + 25), tip)))
    sprigs.sort(key=lambda q: q[0])
    for _, p in sprigs:
        s.append(thyme_sprig(p, True, THYME_LEAF, THYME_FLOWER))
    s.append('</g>\n')
    return "".join(s)

def thyme_front(cx, half):
    """Sprigs that tumble over the rim and down the planter's sides."""
    s = ['<g filter="url(#crayon)">\n']
    for i in range(14):
        f = i / 13
        f = f * 0.32 if f < 0.5 else 0.68 + (f - 0.5) * 0.64
        x0 = cx + (f - 0.5) * 2 * (half - 10)
        side = -1 if f < 0.5 else 1
        edge = abs(f - 0.5) * 2
        drop = 40 + edge * 70 + random.uniform(-10, 15)
        x3 = x0 + side * (12 + edge * 40)
        p = ((x0, POT_TOP - 6), (x0 + side * 14, POT_TOP - 20), (x3 + side * 10, POT_TOP + drop * 0.4), (x3, POT_TOP + drop))
        s.append(thyme_sprig(p, random.random() < 0.8, THYME_LEAF, THYME_FLOWER))
    s.append('</g>\n')
    return "".join(s)

# ---------------------------------------------------------------- planters
def face(x, y, kind, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<ellipse cx="-24" cy="8" rx="10" ry="6" fill="#ff8fa3" opacity="0.8"/>'
            f'<ellipse cx="24" cy="8" rx="10" ry="6" fill="#ff8fa3" opacity="0.8"/>'
            f'<use xlink:href="#{kind}" transform="scale(1.35)"/></g>')

def shadow(cx, rx):
    return f'<ellipse cx="{cx}" cy="384" rx="{rx}" ry="11" fill="#c9a57c" opacity="0.55"/>\n'

def pot_blue(cx):
    """A round-bellied glazed urn with a scalloped rim and dots."""
    L, R = cx - 112, cx + 112
    body = (f"M{cx-96} {POT_TOP+22} Q{cx-150} {POT_TOP+70} {cx-118} {POT_TOP+112} Q{cx-96} {POT_TOP+140} {cx-60} {POT_TOP+142} "
            f"L{cx+60} {POT_TOP+142} Q{cx+96} {POT_TOP+140} {cx+118} {POT_TOP+112} Q{cx+150} {POT_TOP+70} {cx+96} {POT_TOP+22} Z")
    s = ['<g filter="url(#crayon)">\n', '  ' + shadow(cx, 120)]
    s.append(f'  <path d="{body}" fill="url(#potBlue)" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>\n')
    s.append(f'  <path d="{body}" fill="url(#blueDots)" opacity="0.8"/>\n')
    s.append(f'  <path d="M{cx-128} {POT_TOP+100} Q{cx} {POT_TOP+112} {cx+128} {POT_TOP+100}" fill="none" stroke="#2f5cc0" stroke-width="3" stroke-linecap="round" opacity="0.6"/>\n')
    s.append(f'  <path d="M{cx-112} {POT_TOP+60} Q{cx-118} {POT_TOP+90} {cx-100} {POT_TOP+116}" fill="none" stroke="#ffffff" stroke-width="7" stroke-linecap="round" opacity="0.85"/>\n')
    s.append(f'  <rect x="{L}" y="{POT_TOP}" width="{R-L}" height="26" rx="12" fill="#7aa8ff" stroke="{INK}" stroke-width="4"/>\n')
    for i in range(9):
        x = L + 14 + i * 24.5
        s.append(f'  <path d="M{f1(x-10)} {POT_TOP+9} Q{f1(x)} {POT_TOP+23} {f1(x+10)} {POT_TOP+9}" fill="none" stroke="#ffffff" stroke-width="3" stroke-linecap="round"/>\n')
    s.append('  ' + face(cx, POT_TOP + 72, "faceHappy") + '\n')
    s.append('</g>\n')
    return "".join(s)

def pot_green(cx):
    """A classic tapered pot with a thick rim, a dotted band and leaf motifs."""
    L, R = cx - 118, cx + 118
    body = f"M{cx-104} {POT_TOP+26} L{cx+104} {POT_TOP+26} L{cx+80} {POT_TOP+138} Q{cx} {POT_TOP+146} {cx-80} {POT_TOP+138} Z"
    s = ['<g filter="url(#crayon)">\n', '  ' + shadow(cx, 112)]
    s.append(f'  <path d="{body}" fill="url(#potGreen)" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>\n')
    s.append(f'  <path d="M{cx-94} {POT_TOP+40} L{cx-78} {POT_TOP+124}" stroke="#ffffff" stroke-width="7" stroke-linecap="round" opacity="0.8"/>\n')
    # painted leaf sprigs either side of the face
    for sx in (-1, 1):
        x0 = cx + sx * 62
        s.append(f'  <path d="M{x0} {POT_TOP+122} Q{x0+sx*4} {POT_TOP+92} {x0+sx*2} {POT_TOP+64}" fill="none" stroke="#2f7d38" stroke-width="3" stroke-linecap="round"/>\n')
        for k, yy in enumerate((POT_TOP + 112, POT_TOP + 96, POT_TOP + 80)):
            for d in (-1, 1):
                s.append(f'  <ellipse cx="{x0+sx*3+d*8}" cy="{yy}" rx="8" ry="4.2" fill="#e6f8c9" stroke="#2f7d38" stroke-width="1.6" transform="rotate({-d*30} {x0+sx*3+d*8} {yy})"/>\n')
    s.append(f'  <rect x="{L}" y="{POT_TOP}" width="{R-L}" height="32" rx="12" fill="url(#potGreen)" stroke="{INK}" stroke-width="4"/>\n')
    s.append(f'  <rect x="{L}" y="{POT_TOP}" width="{R-L}" height="32" rx="12" fill="url(#greenDots)"/>\n')
    s.append(f'  <path d="M{L+10} {POT_TOP+9} L{R-10} {POT_TOP+9}" stroke="#ffffff" stroke-width="4" stroke-linecap="round" opacity="0.6"/>\n')
    s.append('  ' + face(cx, POT_TOP + 82, "faceOpen") + '\n')
    s.append('</g>\n')
    return "".join(s)

def pot_red(cx):
    """A wide round bowl with a cream zigzag band and a little foot."""
    L, R = cx - 118, cx + 118
    body = (f"M{cx-110} {POT_TOP+20} Q{cx-124} {POT_TOP+104} {cx-50} {POT_TOP+128} L{cx+50} {POT_TOP+128} "
            f"Q{cx+124} {POT_TOP+104} {cx+110} {POT_TOP+20} Z")
    s = ['<g filter="url(#crayon)">\n', '  ' + shadow(cx, 116)]
    s.append(f'  <path d="M{cx-56} {POT_TOP+122} L{cx+56} {POT_TOP+122} L{cx+64} {POT_TOP+144} L{cx-64} {POT_TOP+144} Z" fill="#cf3a48" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>\n')
    s.append(f'  <path d="{body}" fill="url(#potRed)" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>\n')
    zz = f"M{cx-114} {POT_TOP+40}"
    for i in range(16):
        x = cx - 114 + (i + 1) * 14.25
        y = POT_TOP + (52 if i % 2 == 0 else 40)
        zz += f" L{f1(x)} {y}"
    s.append(f'  <path d="{zz}" fill="none" stroke="#fff0d9" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>\n')
    s.append(f'  <path d="M{cx-100} {POT_TOP+66} Q{cx-104} {POT_TOP+96} {cx-78} {POT_TOP+112}" fill="none" stroke="#ffffff" stroke-width="7" stroke-linecap="round" opacity="0.8"/>\n')
    s.append(f'  <rect x="{L}" y="{POT_TOP}" width="{R-L}" height="24" rx="12" fill="#ff7b7f" stroke="{INK}" stroke-width="4"/>\n')
    for i in range(11):
        x = L + 14 + i * 20.8
        s.append(f'  <circle cx="{f1(x)}" cy="{POT_TOP+12}" r="3.5" fill="#fff0d9"/>\n')
    s.append('  ' + face(cx, POT_TOP + 88, "faceWink") + '\n')
    s.append('</g>\n')
    return "".join(s)

RX, BX, TX = 215, 600, 985     # rosemary (hall), basil (plate), thyme (spring)

a(rosemary_back(RX))
a(basil(BX, front=False))
a(thyme_back(TX))
a(pot_blue(RX))
a(pot_green(BX))
a(pot_red(TX))
a(basil(BX, front=True))
a(thyme_front(TX, 118))

# a couple of rosemary sprigs leaning out over the rim
a('<g filter="url(#crayon)">\n')
for sx in (-1, 1):
    b = ((RX + sx * 70, POT_TOP + 6), (RX + sx * 110, POT_TOP - 30), (RX + sx * 160, POT_TOP - 40), (RX + sx * 190, POT_TOP - 10))
    p = cpath(*b)
    a(f'  <path d="{p}" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>\n')
    a(f'  <path d="{p}" fill="none" stroke="#9b7a5c" stroke-width="3.5" stroke-linecap="round"/>\n')
    for k in range(2, 17):
        t = k / 16
        x, y = bez(*b, t)
        ang = bez_tan(*b, t)
        for side in (-1, 1):
            a(f'  <ellipse cx="{f1(x)}" cy="{f1(y)}" rx="6" ry="2.6" fill="#6fae8c" stroke="{INK}" stroke-width="1.3" '
              f'transform="rotate({f1(ang + side*55)} {f1(x)} {f1(y)}) translate(5 0)"/>\n')
    for t in (0.6, 0.8, 1.0):
        x, y = bez(*b, t)
        for j in range(3):
            pa = math.radians(j * 120 + 30)
            a(f'  <circle cx="{f1(x+3.5*math.cos(pa))}" cy="{f1(y-6+3.5*math.sin(pa))}" r="4.4" fill="#4f86ff" stroke="{INK}" stroke-width="1.4"/>\n')
a('</g>\n')

# ---------------------------------------------------------------- props
# a little watering can between rosemary and basil
WX, WY = 405, 372
a(f'''<g filter="url(#crayon)">
  <ellipse cx="{WX}" cy="{WY+6}" rx="46" ry="7" fill="#c9a57c" opacity="0.55"/>
  <path d="M{WX+28} {WY-30} L{WX+66} {WY-62}" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>
  <path d="M{WX+28} {WY-30} L{WX+66} {WY-62}" stroke="#ffd36b" stroke-width="6" stroke-linecap="round"/>
  <ellipse cx="{WX+68}" cy="{WY-64}" rx="8" ry="5" fill="#ffd36b" stroke="{INK}" stroke-width="2.6" transform="rotate(-40 {WX+68} {WY-64})"/>
  <path d="M{WX-30} {WY-46} Q{WX-46} {WY-46} {WX-48} {WY-28} Q{WX-50} {WY-12} {WX-32} {WY-12}" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>
  <path d="M{WX-30} {WY-46} Q{WX-46} {WY-46} {WX-48} {WY-28} Q{WX-50} {WY-12} {WX-32} {WY-12}" fill="none" stroke="#ffd36b" stroke-width="5" stroke-linecap="round"/>
  <path d="M{WX-32} {WY-52} L{WX+32} {WY-52} L{WX+34} {WY} Q{WX} {WY+6} {WX-34} {WY} Z" fill="#ffd36b" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
  <path d="M{WX-24} {WY-60} Q{WX} {WY-84} {WX+24} {WY-60}" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>
  <path d="M{WX-24} {WY-60} Q{WX} {WY-84} {WX+24} {WY-60}" fill="none" stroke="#ffd36b" stroke-width="4.5" stroke-linecap="round"/>
  <rect x="{WX-36}" y="{WY-58}" width="72" height="10" rx="5" fill="#ffe08f" stroke="{INK}" stroke-width="3"/>
  <path d="M{WX-24} {WY-40} L{WX-24} {WY-8}" stroke="#fff6c9" stroke-width="5" stroke-linecap="round"/>
  <circle cx="{WX+4}" cy="{WY-26}" r="7" fill="#fff6c9" stroke="#e0a93a" stroke-width="2"/>
</g>
''')

# a small terracotta seedling pot between basil and thyme
SX, SY = 793, 372
a(f'''<g filter="url(#crayon)">
  <ellipse cx="{SX}" cy="{SY+6}" rx="34" ry="6" fill="#c9a57c" opacity="0.55"/>
  <path d="M{SX} {SY-40} Q{SX-2} {SY-56} {SX-4} {SY-64}" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>
  <path d="M{SX} {SY-40} Q{SX-2} {SY-56} {SX-4} {SY-64}" fill="none" stroke="#5cc24a" stroke-width="3.5" stroke-linecap="round"/>
  {basil_leaf(SX-4, SY-64, -150, 24, "#7ee36b", "#3e9d45")}
  {basil_leaf(SX-4, SY-64, -30, 24, "#8fe876", "#3e9d45")}
  <path d="M{SX-24} {SY-36} L{SX+24} {SY-36} L{SX+18} {SY} L{SX-18} {SY} Z" fill="#f0a073" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
  <rect x="{SX-28}" y="{SY-44}" width="56" height="12" rx="5" fill="#f5b388" stroke="{INK}" stroke-width="3.5"/>
</g>
''')

# a butterfly and some sparkles
a(f'''<g filter="url(#crayon)" transform="translate(800 92) rotate(-12)">
  <ellipse cx="-12" cy="-8" rx="13" ry="10" fill="#ffd1e8" stroke="{INK}" stroke-width="2.5" transform="rotate(-25 -12 -8)"/>
  <ellipse cx="12" cy="-8" rx="13" ry="10" fill="#ffd1e8" stroke="{INK}" stroke-width="2.5" transform="rotate(25 12 -8)"/>
  <ellipse cx="-9" cy="8" rx="8" ry="7" fill="#fff0a8" stroke="{INK}" stroke-width="2.5"/>
  <ellipse cx="9" cy="8" rx="8" ry="7" fill="#fff0a8" stroke="{INK}" stroke-width="2.5"/>
  <ellipse cx="0" cy="0" rx="3.5" ry="13" fill="{INK}"/>
  <path d="M-2 -12 Q-6 -22 -10 -24 M2 -12 Q6 -22 10 -24" fill="none" stroke="{INK}" stroke-width="2" stroke-linecap="round"/>
</g>
''')
for x, y, s in [(392, 70, 0.8), (1060, 140, 0.7), (540, 30, 0.6), (30, 260, 0.6)]:
    a(f'<path transform="translate({x} {y}) scale({s})" d="M0 -14 Q2 -2 14 0 Q2 2 0 14 Q-2 2 -14 0 Q-2 -2 0 -14 Z" fill="#fff6b0" stroke="#e8b84a" stroke-width="2.2" stroke-linejoin="round"/>\n')

# crayon paper grain over everything
a(f'<rect width="{W}" height="{H}" fill="#fff" filter="url(#grain)" opacity="0.18"/>\n')
a('</svg>\n')

open(sys.argv[1], "w").write("".join(out))
