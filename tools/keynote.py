"""Builds the short story header, in keynote style: assets/keynote.svg, assets/keynote-mobile.svg (black) and assets/keynote-light.svg (white),
and the picture of the tech stack by area for the page: assets/stack-dark.svg, stack-light.svg and the same two with -mobile.
Run: python3 -B tools/keynote.py   (the text is SCENES below; the technologies are STACK in story.py)
A paused still: python3 -B tools/keynote.py <seconds> <out_dir>
Images are resized with sips (macOS)."""
import base64, functools, math, os, subprocess, sys, tempfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from story import STACK, STACK_DIR, flag, logo

ASSETS = os.path.join(HERE, "..", "assets")
TYPE = .07                      # section titles are typed: seconds per letter
EASE = "cubic-bezier(.16,1,.3,1)"
FONT = "-apple-system,BlinkMacSystemFont,'SF Pro Display','Segoe UI',Helvetica,Arial,sans-serif"

SCENES = [      # seconds, small label, headline lines, text lines, flag, light behind it, shape
    (2.6, "", ["Hello,", "dear guest"], ["Welcome to my GitHub profile."], None, "career", "hello"),
    (4.0, "I'm", ["Elman", "Huseynov"], ["Engineering Leader, Founder", "and Senior Full Stack Engineer in Berlin."], None, "career", "portrait"),
    (6.4, "My journey", ["From Baku", "to Berlin"], ["I was born in Baku and started", "my career there in 2015.", "In 2020 I moved to Berlin."], None, "berlin", "flight"),
    (4.6, "10 years of development", ["Companies I worked for"], [("pineparks", "Pineparks"), ("scoutbee", "Scoutbee"), ("shopify", "Shopify"), ("zalando", "Zalando")], None, "career", "companies"),
    (8.0, "", ["My Working Stack"], [item for s in STACK for item in s[3]], None, "stack", "stack"),
    (4.4, "On camera and on air", ["YouTube", "and podcasts"], ["I talk about tech, careers", "and hiring."], None, "camera", "air"),
    (5.0, "Founder of Elman Group", ["My own projects"], [("learnbypractice", "LearnByPractice"), ("smarthiring", "SmartHiring"), ("wizardchess", "Wizard Chess"),
        ("wordmcpress", "WordMCPress"), ("agenticcms", "Agentic CMS"), ("adk", "Agentic Dev Kit"), ("berlinarea", "BerlinArea"), ("vocabularify", "Vocabularify")], None, "founder", "products"),
    (5.0, "", ["Let's talk"], [("linkedin", "linkedin.com/in/huseyn0w"), ("globe", "helloelman.com")], None, "open", "contact"),
]
DURATIONS = [s[0] for s in SCENES]
STARTS = [round(sum(DURATIONS[:i]), 2) for i in range(len(SCENES))]
TOTAL = round(sum(DURATIONS), 2)

# ---------- colour ----------
# the two backgrounds; build() picks one and everything below reads it from P
DARK = {"bg": "#000", "head": "#ffffff", "body": "#a1a1a6", "label": "#86868b", "card": "#161617", "line": "#2a2a2c", "name": "#f5f5f7", "logo": "-dark",
        "tile": "", "floor": ("#ffffff", .2, .05), "edge": (("#ffffff", .7), ("#8e8e93", .45), ("#ffffff", .14)), "metal": ("#8e8e93", "#48484c", "#1c1c1e"),
        "stone": ("#fbf1dc", "#e3cda6", "#b89a70", "#78624a"), "glass": "#a9dcf8", "plane": "#fff", "dots": "#48484a", "trail": "#6cbcf5",
        "shade": .55, "track": "#2c2c2e", "bar": "#f5f5f7"}
LIGHT = {"bg": "#fff", "head": "#1d1d1f", "body": "#6e6e73", "label": "#6e6e73", "card": "#f5f5f7", "line": "#e5e5ea", "name": "#1d1d1f", "logo": "",
         "tile": ' stroke="#d2d2d7" stroke-width="1.2"', "floor": ("#000000", .22, .06), "edge": (("#8e8e93", .8), ("#6e6e73", .6), ("#8e8e93", .5)),
         "metal": ("#e8e8ed", "#c7c7cc", "#98989d"), "stone": ("#ecd9b4", "#d9bd8d", "#b08f60", "#78624a"), "glass": "#4a9be0", "plane": "#1d1d1f",
         "dots": "#c7c7cc", "trail": "#2f8fe0", "shade": .14, "track": "#e5e5ea", "bar": "#1d1d1f"}
P = dict(DARK)

# the soft light behind a scene; every text is one plain colour
MOODS = {"career": "#7c8cae", "stack": "#5e5ce6", "founder": "#ff6a3d", "camera": "#ff3b30", "open": "#14b8c6", "berlin": "#4a9be0"}

# ---------- text widths (Helvetica Bold, a little wider than SF Pro, so nothing overflows) ----------
_W = {278: " ,./Iijl", 333: "!()-:;[]ft", 389: "*r", 474: '"', 500: "z", 556: "#$0123456789Jacekxsvy_", 584: "+<=>", 611: "?FLTZbdghnopqu",
      667: "EPSVXY", 722: "&ABCDHKNRU", 778: "GOQw", 833: "M", 889: "%m", 944: "W", 975: "@", 238: "'"}
WIDTH = {c: w for w, cs in _W.items() for c in cs}
def width(text, size, spacing=-.03, factor=1.0): return sum(WIDTH.get(c, 611) for c in text)*size*factor/1000+spacing*size*len(text)
def fit(lines, biggest, room, **kw): return min([biggest]+[math.floor(room/width(l, 1, **kw)*10)/10 for l in lines if l])

# ---------- images ----------
TMP = tempfile.TemporaryDirectory()

@functools.lru_cache(maxsize=None)
def jpeg(path, longest=0, quality=70, crop=None):
    out = os.path.join(TMP.name, f"{len(os.listdir(TMP.name))}.jpg")
    src = os.path.join(HERE, path)
    if crop:                    # x, y, width, height
        x, y, w, h = crop
        cut = out+".cut.jpg"
        subprocess.run(["sips", "-s", "formatOptions", "95", "-c", str(h), str(w), "--cropOffset", str(y), str(x), src, "--out", cut], check=True, capture_output=True)
        src = cut
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", str(quality), *(["-Z", str(longest)] if longest else []), src, "--out", out],
                   check=True, capture_output=True)
    return "data:image/jpeg;base64,"+base64.b64encode(open(out, "rb").read()).decode()

# ---------- animation ----------
class Sheet:
    """CSS keyframes over the whole loop. Points are (seconds inside the scene, css, easing to the next point)."""
    def __init__(self, off):
        self.frames, self.off, self.defs = {}, off, []
    def anim(self, k, points, origin=None, cls="", ident=""):
        if points[0][0] > 0: points = [(0, points[0][1]), *points]      # hold the first pose until it starts
        body, last = "", None
        for t, css, *ease in points:
            last = css
            body += f"{max(0, min(t, TOTAL))/TOTAL*100:.3f}%{{{css}{';animation-timing-function:'+ease[0] if ease else ''}}}"
        if points[-1][0] < TOTAL: body += f"100%{{{last}}}"
        name = self.frames.setdefault(body, f"kn{len(self.frames)}")
        style = f"animation-name:{name};animation-delay:{STARTS[k]-TOTAL-self.off:.2f}s"
        if origin: style += f";transform-origin:{origin[0]:.1f}px {origin[1]:.1f}px"
        return f'{ident and f"id={chr(34)}{ident}{chr(34)} "}class="a{cls and " "+cls}" style="{style}"'
    def keyframes(self): return "".join(f"@keyframes {n}{{{b}}}" for b, n in self.frames.items())

def pose(o, y=0, s=1, x=0): return f"opacity:{o};transform:translate({x:.1f}px,{y:.1f}px) scale({s:.4f})"

def rise(sheet, k, at, inner, origin, dy=46, length=.8):
    """Fade in from below."""
    pts = [(0, pose(0, dy, .94))] if at > 0 else []
    pts += [(at, pose(0, dy, .94), EASE), (at+length, pose(1), "linear")]
    return f'<g {sheet.anim(k, pts, origin)}>{inner}</g>'

# ---------- shared paint ----------
def grad(ident, stops, box='x1="0" y1="0" x2="1" y2="1"'):
    return f'<linearGradient id="{ident}" {box}>'+"".join(
        f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)+'</linearGradient>'
def radial(ident, stops, box=""):
    return f'<radialGradient id="{ident}" {box}>'+"".join(
        f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)+'</radialGradient>'
def glow_id(colour): return "kn-glow-"+colour[1:]
def glow(x, y, rx, ry, colour, opacity=1):
    return f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="url(#{glow_id(colour)})" opacity="{opacity}"/>'
def floor(y, rx, ry=13): return f'<ellipse cx="0" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#kn-floor)"/>'

# ---------- visuals: each returns (svg, width, height) in its own box, x centred on 0, y from 0 ----------
def device(sheet, k, body, top, bottom, w):
    """A drawn device with a faint mirrored reflection under it."""
    ident = f"kn-dev{k}"
    sheet.defs.append(f'<mask id="kn-rm{k}" maskUnits="userSpaceOnUse" x="{-w/2}" y="{bottom}" width="{w}" height="80">'
                      f'<rect x="{-w/2}" y="{bottom}" width="{w}" height="80" fill="url(#kn-fade)"/></mask>')
    return (f'<g mask="url(#kn-rm{k})" opacity=".28"><use href="#{ident}" transform="translate(0 {2*bottom+1}) scale(1 -1)"/></g>'
            f'{floor(bottom+3, w*.56, 12)}<g id="{ident}">{body}</g>')

def on_air(sheet, k, mobile):
    """The YouTube mark over the covers of 2 podcasts."""
    s = glow(0, 60, 250, 140, "#ff1f1f", .9)+logo("youtube", -75, -34, 150)
    for i, (name, x, y, turn) in enumerate((("podcast-berlin-elsewhere", -86, 196, -5), ("podcast-peritus", 86, 268, 4))):
        sheet.defs.append(f'<clipPath id="kn-pc{i}"><rect x="-120" y="-67" width="240" height="134" rx="14"/></clipPath>')
        s += (f'<g transform="translate({x} {y}) rotate({turn})"><rect x="-124" y="-66" width="248" height="144" rx="18" fill="#000" opacity="{P["shade"]}"/>'
              f'<image clip-path="url(#kn-pc{i})" x="-120" y="-67" width="240" height="135" preserveAspectRatio="xMidYMid slice" href="{jpeg(f"../assets/{name}.jpg", 600)}"/>'
              '<rect x="-120" y="-67" width="240" height="134" rx="14" fill="none" stroke="url(#kn-edge)" stroke-width="1.6"/></g>')
    return s, 424, 350

def framed(ident, href, w, h):
    """A plain photo with rounded corners, nothing drawn over it."""
    return (f'<clipPath id="{ident}"><rect x="{-w/2}" y="0" width="{w}" height="{h}" rx="20"/></clipPath>'
            f'<image x="{-w/2}" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" clip-path="url(#{ident})" href="{href}"/>'), w, h

def portrait(sheet, k, mobile):
    raw = open(os.path.join(HERE, "photo.jpg"), "rb").read()            # the original file, not even recompressed
    return framed("kn-me", "data:image/jpeg;base64,"+base64.b64encode(raw).decode(), 340, 340)

def berlin():
    # TV tower
    s = ('<path d="M87 224L94 96H106L113 224Z" fill="url(#kn-stone)"/><rect x="98" y="2" width="4" height="48" rx="2" fill="'+P["glass"]+'"/>'
          '<rect x="95" y="34" width="10" height="34" rx="3" fill="url(#kn-stone)"/><circle cx="100" cy="88" r="31" fill="url(#kn-gold)"/>'
          '<path d="M70 82Q100 92 130 82L130.6 91Q100 101 69.4 91Z" fill="#0d2a44" opacity=".75"/><rect x="91" y="117" width="18" height="10" rx="3" fill="'+P["glass"]+'"/>')
    # Brandenburg Gate
    s += "".join(f'<rect x="{-146+i*34}" y="136" width="15" height="80" rx="3" fill="url(#kn-stone)"/>' for i in range(6))
    s += ('<rect x="-156" y="116" width="205" height="22" rx="4" fill="url(#kn-stone)"/><rect x="-106" y="98" width="105" height="20" rx="3" fill="url(#kn-stone)"/>'
          '<path d="M-78 98L-70 80L-62 90L-54 66L-46 90L-38 80L-30 98Z" fill="url(#kn-gold)"/><circle cx="-54" cy="62" r="6" fill="url(#kn-gold)"/>'
          '<rect x="-164" y="214" width="328" height="10" rx="5" fill="url(#kn-stone)"/>')
    return s

def towers_of_baku():
    # Flame Towers, outlines traced from baku.jpg; feet at y=0
    back = "M388-388C340-380 305-350 293-300C275-220 260-130 258-60V0H400L398-280Z"
    s = f'<path d="{back}" fill="url(#kn-gold)"/><path d="{back}" fill="#0d2a44" opacity=".45"/>'
    s += "".join(f'<path d="{d}" fill="url(#kn-gold)"/>' for d in ("M33-497C75-480 130-440 143-380C155-290 175-180 215 0H8C-2-90-3-200 10-290C20-340 30-400 33-497Z",
         "M540-459C480-435 440-400 425-340C400-240 375-130 370 0H572C575-130 573-250 553-350Z"))
    s += '<path d="M33-497C75-480 130-440 143-380C155-290 175-180 215 0H190C150-180 135-290 122-378C110-430 75-470 33-497Z" fill="#0d2a44" opacity=".4"/>'
    s += '<path d="M23-372H143M430-352H553" stroke="#0d2a44" stroke-width="8" opacity=".55"/>'
    return s+'<rect x="-24" y="-12" width="620" height="28" rx="14" fill="url(#kn-stone)"/>'

PLANE = "M30 0C30-3 25-4.5 19-4.5H8L-5-25H-11L-4-4.5H-16L-21-11H-25L-22 0L-25 11H-21L-16 4.5H-4L-11 25H-5L8 4.5H19C25 4.5 30 3 30 0Z"
def flight(sheet, k, mobile):
    """The move on one picture: a plane draws the arc from the Flame Towers to the Brandenburg Gate."""
    (ax, ay), (cx, cy), (bx, by) = (-122, 84), (-70, -72), (40, 96)
    at = lambda u: ((1-u)**2*ax+2*u*(1-u)*cx+u*u*bx, (1-u)**2*ay+2*u*(1-u)*cy+u*u*by)
    n, dots = 200, [at(i/200) for i in range(201)]
    run = [0]
    for p, q in zip(dots, dots[1:]): run.append(run[-1]+math.dist(p, q))
    start, land, full = .9, 3.4, run[-1]
    fly, trail = [], []
    for i in range(25):                       # sampled, so that every browser flies the same curve
        t = i/24; e = t*t*(3-2*t)
        u = min(range(n+1), key=lambda j: abs(run[j]-e*full))/n
        x, y = at(u)
        turn = math.degrees(math.atan2((1-u)*(cy-ay)+u*(by-cy), (1-u)*(cx-ax)+u*(bx-cx)))
        size = .7+.45*math.sin(math.pi*u)
        fly.append((start+t*(land-start), f"transform:translate({x:.1f}px,{y:.1f}px) rotate({turn:.1f}deg) scale({size:.3f})"))
        trail.append((start+t*(land-start), f"stroke-dashoffset:{full-e*full:.1f}"))
    arc = f"M{ax} {ay}Q{cx} {cy} {bx} {by}"
    def city(x, code, name):
        return f'<g transform="translate({x} 258)"><g transform="translate(-52 -8) scale(.78)"><g clip-path="url(#kn-flag)">{flag(code, 0, 0)}</g>{FLAG}</g>{text(-10, 10, name, 21, P["head"], 700, -.02).replace(' text-anchor="middle"', "")}</g>'
    s = glow(0, 150, 280, 180, "#4a9be0", .7)
    s += f'<path d="{arc}" fill="none" stroke="{P["dots"]}" stroke-width="2" stroke-linecap="round" stroke-dasharray="1 9"/>'
    s += f'<path d="{arc}" fill="none" stroke="{P["trail"]}" stroke-width="3" stroke-linecap="butt" stroke-dasharray="{full:.1f} {full+20:.1f}" {sheet.anim(k, trail)}/>'
    s += f'<g transform="translate(93 82) scale(.68)">{berlin()}{floor(230, 200, 12)}</g><g transform="translate(-196 230.5) scale(.25)">{towers_of_baku()}</g><g transform="translate(-125 238)">{floor(0, 92, 8)}</g><circle cx="{ax}" cy="{ay}" r="6" fill="{P["plane"]}"/>'
    s += city(-117, "az", "Baku")+city(93, "de", "Berlin")
    s += f'<g {sheet.anim(k, fly)}><path d="{PLANE}" fill="{P["plane"]}"/></g>'
    return s, 424, 280

# how big a picture may get beside the text (desktop, mobile)
VISUALS = {"portrait": (portrait, 1.0, 1.08), "flight": (flight, 1.45, 1.0), "air": (on_air, 1.1, 1.0)}

# ---------- one scene ----------
def text(x, y, value, size, fill, weight, spacing, extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" font-size="{size:.1f}" font-weight="{weight}" letter-spacing="{spacing}em" '
            f'fill="{fill}"{extra}>{escape(value)}</text>')

FLAG = '<rect x=".6" y=".6" width="40.8" height="26.8" rx="6" fill="none" stroke="#a1a1a6" stroke-width=".9"/>'   # keeps a black band visible on black

def slide(sheet, k, at, inner, origin, dx=-90, length=.95):
    """Glide in from the left, then stand still."""
    pts = [(0, pose(0, 0, 1, dx))] if at > 0 else []
    pts += [(at, pose(0, 0, 1, dx), EASE), (at+length, pose(1), "linear")]
    return f'<g {sheet.anim(k, pts, origin)}>{inner}</g>'

def side(sheet, k, mobile, W, H):
    """Text on the left, picture on the right (below the text on a phone); all of it glides in from the left together."""
    _, label, head, lines, _, _, shape = SCENES[k]
    left = 28 if mobile else 52
    room = W-2*left if mobile else 352
    big = fit(head, 50 if mobile else 60, room)
    ls = fit([label], 16 if mobile else 17, room, spacing=0, factor=.95)
    bs = fit(lines, 18.5 if mobile else 19, room, spacing=0, factor=.95)
    lh, blh = big*1.04, bs*1.42
    height = ls+16+big*.8+lh*(len(head)-1)+big*.22+16+blh*len(lines)
    top = 34 if mobile else (H-height)/2
    say = lambda x, y, value, size, fill, weight, spacing: text(x, y, value, size, fill, weight, spacing).replace('text-anchor="middle" ', "")
    words = say(left, top+ls*.8, label, ls, P["body"], 600, 0)
    y = top+ls+16+big*.8
    words += "".join(say(left-big*.04, y+i*lh, l, big, P["head"], 700, -.03) for i, l in enumerate(head))
    y += lh*(len(head)-1)+big*.22+16
    words += "".join(say(left, y+bs*.85+i*blh, l, bs, P["body"], 500, -.01) for i, l in enumerate(lines))
    draw, *biggest = VISUALS[shape]
    svg, vw, vh = draw(sheet, k, mobile)
    if mobile: x0, x1, y0, y1 = left, W-left, top+height+24, H-28
    else: x0, x1, y0, y1 = 424, W-18, 24, H-24
    cx, s = (x0+x1)/2, min(biggest[mobile], (x1-x0)/vw, (y1-y0)/vh)
    y = y0+(y1-y0-vh*s)*(.4 if mobile else .5)
    picture = f'<g transform="translate({cx:.1f} {y:.1f}) scale({s:.3f})">{svg}</g>'
    return slide(sheet, k, .12, picture, (cx, y+vh*s/2))+slide(sheet, k, 0, words, (left, top))

# ---------- one screen that shows everything: a headline and a grid under it ----------
def stack_file(name):
    return name+P["logo"] if P["logo"] and os.path.exists(os.path.join(HERE, STACK_DIR, name+P["logo"]+".svg")) else name

SHINE = [(0, "#8cc4ff", 0), (.3, "#8cc4ff", .5), (.5, "#ffffff", .9), (.7, "#8cc4ff", .5), (1, "#8cc4ff", 0)]
BAND = 44                       # its width: narrower than a big icon, so the logo stays readable
def lit(ident, icons, x, y, w, h, moving):
    """Icons with a slanted band of light passing over them. The mask lets it show on the icons only; `moving` gives the animated attributes for a distance."""
    lean = h*.364
    return (f'<g id="{ident}">{icons}</g><mask id="{ident}-only" style="mask-type:alpha" maskUnits="userSpaceOnUse" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"><use href="#{ident}"/></mask>'
            f'<g mask="url(#{ident}-only)"><g {moving(w+BAND+2*lean)}><rect transform="translate({x:.1f} {y+h:.1f}) skewX(-20)" x="{-BAND-lean:.1f}" y="{-h:.1f}" width="{BAND}" height="{h:.1f}" fill="url(#shine)"/></g></g>')
def passes(sheet, k, times, length):
    """The band crosses once at each of these times (seconds inside the scene) and waits out of sight in between."""
    def moving(far):
        go = lambda d: f"transform:translateX({d:.0f}px)"
        return sheet.anim(k, [(0, go(0))]+[p for t in times for p in ((t-.01, go(0)), (t, go(0)), (t+length, go(far)), (t+length+.01, go(0)))])
    return moving

def company(sheet, k, c, x, y, w, h, file, name, mobile):
    size = w*.62
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{w}" rx="{w*.235:.1f}" fill="#fff"{P["tile"]}/>'
            +lit(f"kn-c-{file}", logo(file, round(x+(w-size)/2, 1), round(y+(w-size)/2, 1), round(size, 1)), x, y, w, w, passes(sheet, k, (1.2+c*.22, 2.7+c*.22), .85))
            +text(x+w/2, y+w+32, name, 21, P["name"], 600, -.01))
def product(sheet, k, c, x, y, w, h, file, name, mobile):
    ih = h-30
    sheet.defs.append(f'<clipPath id="kn-p-{file}"><rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{ih}" rx="12"/></clipPath>')
    return (f'<image x="{x:.1f}" y="{y:.1f}" width="{w}" height="{ih}" preserveAspectRatio="xMidYMid slice" clip-path="url(#kn-p-{file})" href="{jpeg(f"../assets/{file}.jpg", 480)}"/>'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{ih}" rx="12" fill="none" stroke="{P["line"]}"/>'+text(x+w/2, y+ih+21, name, 16, P["name"], 600, -.01))
# what draws one cell, then columns, cell width, cell height, gap across, gap down: desktop and phone
GRIDS = {"companies": (company, (4, 132, 170, 44, 0), (2, 132, 176, 40, 26)),
         "products": (product, (4, 184, 127, 14, 18), (2, 174, 112, 14, 9))}
def board(sheet, k, mobile, W, H, light):
    _, label, head, items, _, _, shape = SCENES[k]
    draw, *sizes = GRIDS[shape]
    cols, w, h, gx, gy = sizes[mobile]
    rows = math.ceil(len(items)/cols)
    ls = fit([label], 16 if mobile else 17, W-40, spacing=0, factor=.95)
    big = fit(head, 46 if mobile else 54, W-(40 if mobile else 80))
    gap = 26 if mobile else 34
    gh = h*rows+gy*(rows-1)
    top = (H-(ls+12+big+gap+gh))/2
    y0 = top+ls+12+big+gap
    words = text(W/2, top+ls*.8, label, ls, P["body"], 600, 0)+text(W/2, top+ls+12+big*.8, head[0], big, P["head"], 700, -.03)
    columns = [[] for _ in range(cols)]                 # a column at a time, so the grid fills from left to right
    for n, item in enumerate(items):
        r, c = divmod(n, cols)
        inrow = min(cols, len(items)-r*cols)
        x = W/2-(w*inrow+gx*(inrow-1))/2+c*(w+gx)
        columns[c].append(draw(sheet, k, c, x, y0+r*(h+gy), w, h, *item, mobile))
    s = slide(sheet, k, .1, glow(W/2, y0+gh/2, W*.56, gh*.72, light, .75), (W/2, y0+gh/2))
    return s+"".join(slide(sheet, k, .12+c*.6/cols, "".join(col), (W/2, y0+gh/2)) for c, col in enumerate(columns))+slide(sheet, k, 0, words, (W/2, top))

# the stack on one screen, a card per area; the cards come in one after another in this order
AREA_ORDER = ["Frontend", "Backend", "AI", "DevOps", "Cloud and data", "APIs and databases", "Caching", "Queues", "Real-time and P2P", "Low-code, no-code"]
def stack_board(sheet, k, mobile, W, H, light):
    items = {s[2][0]: s[3] for s in STACK}
    assert sorted(items) == sorted(AREA_ORDER)
    head = SCENES[k][2]
    cols, w, h, gap, pad, fs = (2, 193, 98, 8, 11, 14) if mobile else (3, 260, 112, 11, 14, 16)
    big = fit(head, 46 if mobile else 50, W-40)
    inrow = [2]*5 if mobile else [3, 3, 4]        # cards in each row; a row always takes the whole width
    assert sum(inrow) == len(AREA_ORDER)
    rows, full = len(inrow), cols*w+(cols-1)*gap
    gh = rows*h+(rows-1)*gap
    top = (H-(big+(18 if mobile else 20)+gh))/2
    y0, left = top+big+(18 if mobile else 20), (W-full)/2
    places = [(r, c, count) for r, count in enumerate(inrow) for c in range(count)]
    out = slide(sheet, k, .1, glow(W/2, y0+gh/2, W*.56, gh*.72, light, .75), (W/2, y0+gh/2))
    cards = []
    for n, area in enumerate(AREA_ORDER):
        r, c, count = places[n]
        cw = (full-(count-1)*gap)/count
        x, y = left+c*(cw+gap), y0+r*(h+gap)
        card = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{h}" rx="16" fill="{P["card"]}" stroke="{P["line"]}"/>'
                +text(x+pad, y+pad+fs*.75, area, fs, P["head"], 700, -.01).replace('text-anchor="middle" ', ""))
        icons, y1 = items[area], y+pad+fs+4
        half = math.ceil(len(icons)/2)
        lines = [icons] if len(icons) <= 5 else [icons[:half], icons[half:]]
        step = (y+h-8-y1)/len(lines)
        drawn = ""
        for r, line in enumerate(lines):        # every row is spread over the whole width of its card; few icons are drawn bigger
            pitch = (cw-2*pad)/len(line)
            size = min((cw-2*pad)/max(map(len, lines))*.9, step-4, 42 if mobile else 54)
            for m, (file, _) in enumerate(line):
                drawn += logo(stack_file(file), round(x+pad+(m+.5)*pitch-size/2, 1), round(y1+r*step+(step-size)/2, 1), round(size, 1), STACK_DIR)
        card += lit(f"kn-a{n}", drawn, x, y, cw, h, passes(sheet, k, (1.0+n*.45, 6.0+c*.2), 1))     # once when the card is in, once more over the whole board
        cards.insert(0, slide(sheet, k, .3+n*.45, card, (x+cw/2, y+h/2)))      # under the earlier cards, so it comes out from behind them
    return out+"".join(cards)+slide(sheet, k, 0, text(W/2, top+big*.8, head[0], big, P["head"], 700, -.03), (W/2, top))

def globe(x, y, size):
    r, c = size*.44, f'cx="{x+size/2:.1f}" cy="{y+size/2:.1f}"'
    return (f'<g fill="none" stroke="{P["head"]}" stroke-width="{size*.055:.1f}" stroke-linecap="round"><circle {c} r="{r:.1f}"/><ellipse {c} rx="{r*.42:.1f}" ry="{r:.1f}"/>'
            f'<path d="M{x+size/2-r:.1f} {y+size/2:.1f}h{2*r:.1f}"/></g>')

def typewriter(sheet, k, head, cx, base, lh, size, fill, caret):
    """The title appears letter by letter with a caret. Each step is a full line whose untyped rest is invisible, so nothing moves in any font."""
    part = lambda value, look: f'<tspan {look}>{escape(value)}</tspan>' if value else ""
    s, t, end, hidden = "", .25, .25+sum(map(len, head))*TYPE, 'fill-opacity="0"'
    bar = part("|", f'fill="{caret}"')
    for i, line in enumerate(head):
        # an invisible bar in front keeps the line centred, because the caret takes room at the end
        row = lambda inner: text(cx, base+i*lh, "@", size, fill, 700, -.03, ' xml:space="preserve"').replace("@", part("|", hidden)+inner)
        for j in range(len(line)+1):
            last = j == len(line)
            seen = [(0, "opacity:0", "step-end")] if i or j else []
            seen.append((t if seen else 0, "opacity:1", "step-end"))
            if not last: seen.append((t+TYPE, "opacity:0"))
            typed = escape(line)+part("|", hidden) if last else escape(line[:j])+bar+part(line[j:], hidden)
            s += f'<g {sheet.anim(k, seen)}>{row(typed)}</g>'
            if not last: t += TYPE
    blink = [(0, "opacity:0", "step-end"), *((end+n*.45, f"opacity:{1-n%2}", "step-end") for n in range(int((DURATIONS[k]-end)/.45)+1))]
    return s+f'<g {sheet.anim(k, blink)}>{row(part(line, hidden)+bar)}</g>', end+.1

def scene(sheet, k, mobile, W, H):
    _, label, head, body, _, mood, shape = SCENES[k]
    d, cx, light, room, out = DURATIONS[k], W/2, MOODS[mood], W-(48 if mobile else 80), []
    behind = lambda: out.append(f'<g {sheet.anim(k, [(0, pose(0, 0, .8), EASE), (1.4, pose(1), "linear"), (d, pose(1, 0, 1.08))], (cx, H/2))}>{glow(cx, H/2, W*.6, H*.42, light, .55)}</g>')
    if shape == "hello":
        big = fit(head, 76 if mobile else 104, room)*.9
        lh, bs = big*1.04, 21 if mobile else 27
        base = (H-(big*.8+lh+big*.25+22+bs))/2+big*.8
        behind()
        out.append(rise(sheet, k, 0, "".join(text(cx, base+i*lh, l, big, P["head"], 700, -.03) for i, l in enumerate(head)), (cx, base), 48, .9))
        out.append(slide(sheet, k, .3, text(cx, base+lh+big*.25+22+bs*.85, body[0], bs, P["body"], 500, -.01), (cx, base)))
    elif shape == "contact":                # the ways to reach me, side by side (one under the other on a phone)
        big, mark, ts = fit(head, 76 if mobile else 96, room), 72, 22
        step = mark+ts+58
        base = (H-(big+44+(step*2-32 if mobile else mark+22+ts)))/2+big*.8
        behind()
        title, typed = typewriter(sheet, k, head, cx, base, 0, big, P["head"], light)
        out.append(title)
        for i, (icon, where) in enumerate(body):
            x, y = (cx, base+big*.2+44+i*step) if mobile else (cx+(-170, 170)[i], base+big*.2+44)
            pic = globe(x-mark/2, y, mark) if icon == "globe" else logo(icon, x-mark/2, y, mark)
            out.append(slide(sheet, k, typed-.3+i*.15, pic+text(x, y+mark+18+ts*.8, where, ts, P["name"], 600, -.01), (x, y)))
    elif shape == "stack": out.append(stack_board(sheet, k, mobile, W, H, light))
    elif shape in GRIDS: out.append(board(sheet, k, mobile, W, H, light))
    else: out.append(side(sheet, k, mobile, W, H))
    if shape == "portrait": sheet.still_css = f"#kn-s{k}{{visibility:visible}}"     # what stays on screen with reduced motion
    exit_ = [(0, "visibility:visible;"+pose(1)), (d-.34, "visibility:visible;"+pose(1), "cubic-bezier(.5,0,1,1)"),
             (d-.002, "visibility:visible;"+pose(0)), (d, "visibility:hidden;"+pose(0))]
    return f'<g {sheet.anim(k, exit_, (cx, H/2), "sc", f"kn-s{k}")}>{"".join(out)}</g>'

def build(mobile, still=None, white=False):
    P.update(LIGHT if white else DARK)
    W, H = (420, 640) if mobile else (850, 478)
    sheet = Sheet(still or 0)
    sheet.still_css = ""
    scenes = "".join(scene(sheet, k, mobile, W, H) for k in range(len(SCENES)))
    colours = sorted({*MOODS.values(), "#ff1f1f"})
    top_down = 'x1="0" y1="0" x2="0" y2="1"'
    in_box = lambda x1, y1, x2, y2: f'gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"'
    defs = ""
    defs += "".join(radial(glow_id(c), [(0, c, .42), (.45, c, .17), (1, c, 0)]) for c in colours)
    defs += (radial("kn-floor", [(0, P["floor"][0], P["floor"][1]), (.6, P["floor"][0], P["floor"][2]), (1, P["floor"][0], 0)])
             + grad("kn-fade", [(0, "#ffffff", 1), (1, "#ffffff", 0)], top_down)
             + grad("kn-edge", [(o, *c) for o, c in zip((0, .35, 1), P["edge"])])
             + grad("kn-stone", [(o, c, 1) for o, c in zip((0, .4, .75, 1), P["stone"])], in_box(0, 50, 0, 226))
             + grad("kn-gold", [(0, "#d8f3ff", 1), (.5, "#5fb2e0", 1), (1, "#1f5f94", 1)])
             + grad("shine", SHINE, 'x1="0" y1="0" x2="1" y2="0"')
             + '<clipPath id="kn-flag"><rect x=".6" y=".6" width="40.8" height="26.8" rx="6"/></clipPath>'
             + f'<clipPath id="kn-frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>')
    paused = "animation-play-state:paused!important;" if still is not None else ""
    css = (f"text{{font-family:{FONT};font-weight:500}}"
           f".a{{transform-box:view-box;transform-origin:0 0;animation-duration:{TOTAL}s;animation-timing-function:linear;animation-iteration-count:infinite;animation-fill-mode:both;{paused}}}"
           f".sc{{visibility:hidden}}@keyframes knp{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}"
           f".pl{{transform-box:view-box;transform-origin:0 0;animation:knp {TOTAL}s linear infinite;{paused}}}"
           + sheet.keyframes()
           + "@media(prefers-reduced-motion:reduce){.a{animation:none!important}.pl{animation:none;display:none}"+sheet.still_css+"}")
    alt = " ".join(" ".join([a, *h, *(x if isinstance(x, str) else x[1] for x in t)]) for _, a, h, t, *_ in SCENES)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>{escape(alt)}</title>'
            f'<style>{css}</style><defs>{defs}{"".join(sheet.defs)}</defs><g clip-path="url(#kn-frame)"><rect width="{W}" height="{H}" fill="{P["bg"]}"/>{scenes}'
            f'<rect y="{H-2}" width="{W}" height="2" fill="{P["track"]}"/><rect class="pl" style="animation-delay:{-(still or 0):.2f}s" y="{H-2}" width="{W}" height="2" fill="{P["bar"]}"/></g></svg>')

# ---------- the page: the same stack, split by area ----------
AREAS = {False: [["Frontend", "Backend"], ["APIs and databases", "DevOps"], ["Cloud and data", "AI"], ["Caching", "Queues", "Real-time and P2P", "Low-code, no-code"]],
         True: [["Frontend"], ["Backend"], ["APIs and databases"], ["DevOps"], ["Cloud and data"], ["AI"], ["Caching", "Low-code, no-code"], ["Queues"], ["Real-time and P2P"]]}
def stack_picture(mobile, white):
    P.update(LIGHT if white else DARK)
    items = {s[2][0]: s[3] for s in STACK}
    W, gap, pad, most = (420, 10, 12, 4) if mobile else (850, 12, 14, 5)
    size, fs, head, line = (40, 13.5, 46, 92) if mobile else (36, 12.5, 48, 88)
    s, y, shines, edge, usual = "", 1, 0, pad+6, pad
    for row in AREAS[mobile]:
        cols = [min(len(items[a]), 4 if "AI" in row else most) for a in row]
        if mobile and len(row) == 1: cols = [min(most, len(items[row[0]]))]
        pad = 10 if len(row) == 4 else usual
        room = W-2-gap*(len(row)-1)
        cell = (room-2*pad*len(row))/sum(cols)
        need = [width(a, 18, -.02, 1)+2*edge for a in row]       # a card is never narrower than its title
        tight = [cell*n+2*pad < w for n, w in zip(cols, need)]
        if any(tight): cell = (room-sum(w if t else 2*pad for w, t in zip(need, tight)))/sum(n for n, t in zip(cols, tight) if not t)
        cells = [(w-2*pad)/n if t else cell for n, w, t in zip(cols, need, tight)]
        h, x = head+line*max(math.ceil(len(items[a])/c) for a, c in zip(row, cols))+(4 if any(" " in n for a in row for _, n in items[a][-3:]) else -6), 1
        for area, n, cell in zip(row, cols, cells):
            s += (f'<rect x="{x:.1f}" y="{y}" width="{cell*n+2*pad:.1f}" height="{h}" rx="18" fill="{P["card"]}" stroke="{P["line"]}"/>'
                  +text(x+edge, y+31, area, 18, P["head"], 700, -.02).replace('text-anchor="middle" ', ""))
            icons, names = "", ""
            for i, (file, name) in enumerate(items[area]):
                cx, cy = x+pad+cell*(i % n+.5), y+head+line*(i//n)
                lines = [""]
                for word in name.split():       # a name that is too wide goes on 2 lines
                    joined = (lines[-1]+" "+word).strip()
                    if width(joined, fs, 0, .95) <= cell-4 or not lines[-1]: lines[-1] = joined
                    else: lines.append(word)
                f = fit(lines, fs, cell-4, spacing=0, factor=.95)
                icons += logo(stack_file(file), round(cx-size/2, 1), round(cy+4, 1), size, STACK_DIR)
                names += "".join(text(cx, cy+size+20+j*fs*1.15, l, f, P["name"], 500, 0) for j, l in enumerate(lines))
            wide = cell*n+2*pad
            s += names+lit(f"icons{shines}", icons, x, y, wide, h, lambda far: f'class="shine" style="--go:{far:.0f}px;animation-delay:{shines*.35:.2f}s"')
            shines += 1
            x += wide+gap
        y += h+gap
    H = y-gap+1
    alt = ". ".join(f'{a}: {", ".join(n for _, n in items[a])}' for row in AREAS[mobile] for a in row)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>{escape(alt)}</title>'
            f'<style>text{{font-family:{FONT}}}.shine{{animation:shine 5s linear infinite}}'
            '@keyframes shine{0%{transform:translateX(0)}30%,100%{transform:translateX(var(--go))}}'
            '@media(prefers-reduced-motion:reduce){.shine{animation:none}}</style><defs>'
            +grad("shine", SHINE, 'x1="0" y1="0" x2="1" y2="0"')+f'</defs>{s}</svg>')

def write(out, still=None):
    for name, mobile, white in (("keynote", False, False), ("keynote-mobile", True, False), ("keynote-light", False, True)):
        with open(os.path.join(out, name+".svg"), "w") as f:
            f.write(build(mobile, still, white))

if __name__ == "__main__":
    if len(sys.argv) > 2: write(sys.argv[2], float(sys.argv[1]))
    else:
        write(ASSETS)
        for mobile in (False, True):
            for white in (False, True):
                with open(os.path.join(ASSETS, f"stack-{'light' if white else 'dark'}{'-mobile' if mobile else ''}.svg"), "w") as f: f.write(stack_picture(mobile, white))
        print(f"{len(SCENES)} scenes, {TOTAL:.1f} s")
