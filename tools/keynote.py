"""Builds version 2 of the story header, in keynote style: assets/keynote.svg, assets/keynote-mobile.svg (black) and assets/keynote-light.svg (white)
Run: python3 -B tools/keynote.py   (the text is SCENES in story.py, so both versions change together)
A paused still: python3 -B tools/keynote.py <seconds> <out_dir>
Images are resized with sips (macOS). Visuals are keyed by shape name (s[6]) in VISUALS below."""
import base64, functools, math, os, subprocess, sys, tempfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from story import CENTRED, SCENES, STACK_DIR, flag, logo

ASSETS = os.path.join(HERE, "..", "assets")
TYPE = .07                      # section titles are typed: seconds per letter
EASE = "cubic-bezier(.16,1,.3,1)"
FONT = "-apple-system,BlinkMacSystemFont,'SF Pro Display','Segoe UI',Helvetica,Arial,sans-serif"

def duration(s):
    seconds, text, shape = s[0], s[3], s[6]
    if shape == "chapter": return round(max(seconds, sum(map(len, s[2]))*TYPE+2.6), 2)      # typing, then time to read
    if shape in CENTRED: return seconds
    if shape == "stack": return seconds
    if shape == "berlin": return 7.0                        # the plane needs 3 of them
    return max(seconds, 5.5 if len(text) >= 3 else 4.8)     # long enough to read
DURATIONS = [duration(s) for s in SCENES]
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
MOODS = {"career": "#7c8cae", "stack": "#5e5ce6", "founder": "#ff6a3d", "ai": "#bf5af2", "camera": "#ff3b30", "open": "#14b8c6",
         "baku": "#4a9be0", "berlin": "#4a9be0"}
CHAPTER_MOOD = {"Let me tell you about my journey": "career", "My Working Stack": "stack", "My own projects": "founder",
                "Products that AI can run": "ai", "I love to join podcasts": "camera", "What I'm open to": "open"}
BRAND = {"pineparks": "#469d74", "scoutbee": "#7a6cf0", "shopify": "#6fae47", "zalando": "#ff6900", "elman-group": "#9a9aa8", "youtube": "#ff1f1f"}
MOOD = []
for s in SCENES:
    m = CHAPTER_MOOD.get(" ".join(s[2]), MOOD[-1] if MOOD else "career")
    MOOD.append(m)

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

def rise(sheet, k, at, inner, origin, dy=46, length=.8, push=None):
    """Fade in from below; `push` keeps a slow zoom going until the scene ends."""
    pts = [(0, pose(0, dy, .94))] if at > 0 else []
    pts += [(at, pose(0, dy, .94), EASE), (at+length, pose(1), "linear")]
    if push: pts.append((push, pose(1, 0, 1.04)))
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

def laptop(sheet, k, screen):
    sheet.defs.append(f'<clipPath id="kn-sc{k}"><rect x="-200" y="9" width="400" height="210" rx="5"/></clipPath>')
    body = ('<rect x="-209" y="0" width="418" height="228" rx="15" fill="#0b0b0d" stroke="url(#kn-edge)" stroke-width="1.6"/>'
            f'<g clip-path="url(#kn-sc{k})">{screen}</g><circle cx="0" cy="4.6" r="1.6" fill="#2c2c30"/>'
            '<path d="M-230 228H230V232Q230 240 214 241H-214Q-230 240 -230 232Z" fill="url(#kn-metal)"/>'
            '<rect x="-230" y="228" width="460" height="1.4" fill="#d1d1d6" opacity=".55"/><path d="M-38 228H38Q36 234 30 234H-30Q-36 234 -38 228Z" fill="#161618"/>')
    return device(sheet, k, body, 0, 241, 460), 460, 241

def shot(name):
    def make(sheet, k, mobile):
        return laptop(sheet, k, f'<image x="-200" y="9" width="400" height="210" preserveAspectRatio="xMidYMid slice" href="{jpeg(f"../assets/{name}.jpg", 800)}"/>')
    return make

def editor(sheet, k, mobile):
    ink = {"p": "#ff7ab2", "b": "#6bb8ff", "g": "#8fe388", "y": "#ffd479", "v": "#c49bff", "w": "#d6d6dd", "d": "#55555f"}
    code = [(0, "p44 b72 w30"), (1, "v38 w64 y52"), (1, "p30 b48 w20 g84"), (2, "b56 w36"), (2, "y70 w24 v46"), (3, "g110 w18"), (2, "p26"),
            (1, "d150"), (1, "p40 b64 v30 w42"), (2, "w50 g76 y28"), (1, "p26"), (0, "v34 b58")]
    s = '<rect x="-200" y="9" width="400" height="210" fill="#141419"/><rect x="-200" y="9" width="400" height="22" fill="#1f1f26"/>'
    s += "".join(f'<circle cx="{-188+i*12}" cy="20" r="3.6" fill="{c}"/>' for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")))
    s += '<rect x="-142" y="14" width="78" height="17" rx="5" fill="#141419"/><rect x="-132" y="20" width="46" height="5" rx="2.5" fill="#6bb8ff"/>'
    s += "".join(f'<rect x="{-188+(i%3 > 0)*10}" y="{42+i*17}" width="{(52, 40, 46, 34)[i%4]}" height="6" rx="3" fill="#4a4a55"/>' for i in range(10))
    for i, (indent, words) in enumerate(code):
        x, y = -92+indent*20, 41+i*14.6
        s += f'<rect x="-116" y="{y+1}" width="9" height="4" rx="2" fill="#3c3c46"/>'
        for word in words.split():
            w = int(word[1:]); s += f'<rect x="{x}" y="{y:.1f}" width="{w}" height="6.6" rx="3.3" fill="{ink[word[0]]}"/>'; x += w+9
    return laptop(sheet, k, s+'<rect x="33" y="185.4" width="2.4" height="12" fill="#fff"/>')

def phone(sheet, k, mobile):
    sheet.defs.append(f'<clipPath id="kn-sc{k}"><rect x="-98" y="8" width="196" height="425" rx="28"/></clipPath>')
    screen = jpeg("../assets/berlinarea.jpg", 0, 85, (797, 100, 196, 425))     # the third phone in the picture, screen only
    s = ('<rect x="-108" y="92" width="4" height="30" rx="2" fill="#6e6e73"/><rect x="-108" y="132" width="4" height="52" rx="2" fill="#6e6e73"/>'
         '<rect x="104" y="122" width="4" height="70" rx="2" fill="#6e6e73"/>'
         '<rect x="-105" y="1" width="210" height="439" rx="36" fill="#050506" stroke="url(#kn-edge)" stroke-width="2.4"/>'
         f'<image clip-path="url(#kn-sc{k})" x="-98" y="8" width="196" height="425" preserveAspectRatio="xMidYMid slice" href="{screen}"/>')
    return s, 216, 440

STAR = "M16 4.5C17.2 12.6 19.4 14.8 27.5 16C19.4 17.2 17.2 19.4 16 27.5C14.8 19.4 12.6 17.2 4.5 16C12.6 14.8 14.8 12.6 16 4.5Z"
def tile(name):
    def make(sheet, k, mobile):
        # the Elman Group logo is a white star on a black tile, so here its star is black on white
        mark = f'<path transform="translate(-85 0) scale(5.3125)" d="{STAR}" fill="#0a0a0a"/>' if name == "elman-group" else logo(name, -53, 32, 106)
        body = f'<rect x="-85" y="0" width="170" height="170" rx="40" fill="#fff"{P["tile"]}/>'+mark
        under = glow(0, 85, 230, 150, BRAND[name], .9)
        return under+device(sheet, k, body, 0, 172, 250), 250, 210
    return make

def youtube(sheet, k, mobile):
    mark = logo("youtube", -130, -46, 260)
    return glow(0, 84, 270, 160, BRAND["youtube"])+device(sheet, k, mark, 0, 171, 270), 270, 208

def podcasts(sheet, k, mobile):
    places = ((-36, 92, -6), (34, 244, 5)) if mobile else ((-135, 116, -6), (135, 112, 5))
    s = ""
    for i, (name, (x, y, turn)) in enumerate(zip(("podcast-berlin-elsewhere", "podcast-peritus"), places)):
        sheet.defs.append(f'<clipPath id="kn-pc{k}-{i}"><rect x="-160" y="-90" width="320" height="180" rx="18"/></clipPath>')
        s += (f'<g transform="translate({x} {y}) rotate({turn})"><rect x="-166" y="-90" width="332" height="194" rx="24" fill="#000" opacity="{P["shade"]}"/>'
              f'<image clip-path="url(#kn-pc{k}-{i})" x="-160" y="-90" width="320" height="180" preserveAspectRatio="xMidYMid slice" href="{jpeg(f"../assets/{name}.jpg", 640)}"/>'
              '<rect x="-160" y="-90" width="320" height="180" rx="18" fill="none" stroke="url(#kn-edge)" stroke-width="1.6"/></g>')
    return s, (390 if mobile else 604), (346 if mobile else 224)

def framed(ident, href, w, h):
    """A plain photo with rounded corners, nothing drawn over it."""
    return (f'<clipPath id="{ident}"><rect x="{-w/2}" y="0" width="{w}" height="{h}" rx="20"/></clipPath>'
            f'<image x="{-w/2}" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" clip-path="url(#{ident})" href="{href}"/>'), w, h

def portrait(sheet, k, mobile):
    raw = open(os.path.join(HERE, "photo.jpg"), "rb").read()            # the original file, not even recompressed
    return framed("kn-me", "data:image/jpeg;base64,"+base64.b64encode(raw).decode(), 340, 340)

def baku(sheet, k, mobile):
    # Flame Towers from the boulevard, Rufatazizzade, CC BY-SA 4.0, commons.wikimedia.org/wiki/File:Baku_Boulevard_2024.jpg
    return framed("kn-baku", jpeg("baku.jpg", 1100, 82, (870, 260, 2300, 1946)), 390, 330)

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
def icon(shape):
    """A solid gradient icon in a 170 x 170 box: the shape, then the same shape again with a soft light from above."""
    def make(sheet, k, mobile):
        parts = shape("url(#kn-ic)")+f'<g opacity=".9">{shape("url(#kn-hi)")}</g>'
        return glow(0, 85, 250, 160, "#14b8c6", .8)+device(sheet, k, parts, 0, 172, 220), 220, 206
    return make
def headphones(f):
    cups = "".join(f'<rect x="{x}" y="88" width="44" height="80" rx="20" fill="{f}"/>' for x in (-82, 38))
    return f'<path d="M-72 108V80A72 74 0 0 1 72 80V108H50V80A50 52 0 0 0 -50 80V108Z" fill="{f}"/>{cups}' \
           '<rect x="-44" y="98" width="12" height="60" rx="6" fill="#0b5563"/><rect x="32" y="98" width="12" height="60" rx="6" fill="#123f8f"/>'
def search(f):
    return (f'<rect x="-16" y="0" width="32" height="78" rx="16" transform="translate(28 100) rotate(-45)" fill="{f}"/>'
            f'<circle cx="-16" cy="68" r="55" fill="{f}" opacity=".22"/>'
            f'<path fill-rule="evenodd" fill="{f}" d="M-84 68a68 68 0 1 0 136 0a68 68 0 1 0 -136 0ZM-61 68a45 45 0 1 1 90 0a45 45 0 1 1 -90 0Z"/>'
            '<path d="M-48 58A34 34 0 0 1 -22 36" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" opacity=".55"/>')
def chip(f):
    pins = "".join(f'<rect x="{a-6}" y="{y}" width="12" height="30" rx="6" fill="{f}"/>' for a in (-36, -12, 12, 36) for y in (0, 140))
    pins += "".join(f'<rect x="{x}" y="{a-6}" width="30" height="12" rx="6" fill="{f}"/>' for a in (49, 73, 97, 121) for x in (-85, 55))
    return (pins+f'<rect x="-63" y="22" width="126" height="126" rx="26" fill="{f}"/><rect x="-42" y="43" width="84" height="84" rx="16" fill="#06121f" opacity=".8"/>'
            f'<path d="M0 56C4 76 9 81 29 85C9 89 4 94 0 114C-4 94 -9 89 -29 85C-9 81 -4 76 0 56Z" fill="{f}"/>')
def towers(f):
    return (f'<path d="M-72 46L-48 2L-24 46Z" fill="{f}"/><rect x="-75" y="44" width="54" height="46" rx="5" fill="{f}"/><rect x="-69" y="88" width="42" height="76" fill="{f}"/>'
            '<circle cx="-48" cy="67" r="15" fill="#06121f"/><path d="M-48 58V67L-41 71" fill="none" stroke="#fff" stroke-width="3.6" stroke-linecap="round"/>'
            '<g fill="#06121f" opacity=".55"><rect x="-61" y="100" width="6" height="56" rx="3"/><rect x="-51" y="100" width="6" height="56" rx="3"/><rect x="-41" y="100" width="6" height="56" rx="3"/></g>'
            f'<path d="M36 164L42 70H54L60 164Z" fill="{f}"/><rect x="46" y="0" width="4" height="36" rx="2" fill="{f}"/><rect x="43" y="26" width="10" height="26" rx="3" fill="{f}"/>'
            f'<circle cx="48" cy="64" r="25" fill="{f}"/><rect x="24" y="61" width="48" height="6" fill="#06121f" opacity=".7"/>'
            f'<rect x="-85" y="162" width="170" height="10" rx="5" fill="{f}"/>')

VISUALS = {"portrait": portrait, "baku": baku, "laptop": editor, "warehouse": tile("pineparks"), "berlin": flight, "hive": tile("scoutbee"),
           "bag": tile("shopify"), "shirt": tile("zalando"), "spark": tile("elman-group"), "book": shot("learnbypractice"), "interview": shot("smarthiring"),
           "citymap": phone, "window": shot("agenticcms"), "plug": shot("wordmcpress"), "blocks": shot("adk"), "screen": youtube, "mic": podcasts,
           "headphones": icon(headphones), "search": icon(search), "chip": icon(chip), "towers": icon(towers)}
# How big a visual may get (desktop, mobile), and whether the bottom edge may crop it like a hero shot
SIZE = {"portrait": (1.0, 1.08, False), "citymap": (1.0, 1.12, True), "screen": (1.0, 1.3, False), "mic": (1.0, 1.0, False), "baku": (1.0, 1.08, False),
        "berlin": (1.0, 1.0, False), "warehouse": (1.0, 1.4, False), "hive": (1.0, 1.4, False), "bag": (1.0, 1.4, False), "shirt": (1.0, 1.4, False),
        "spark": (1.0, 1.4, False), "headphones": (1.0, 1.4, False), "search": (1.0, 1.4, False), "chip": (1.0, 1.4, False), "towers": (1.0, 1.4, False)}

# ---------- the cards of a stack slide: one size on every slide, centred rows ----------
ROWS = {2: [2], 3: [3], 4: [2, 2], 5: [3, 2], 6: [3, 3], 7: [3, 2, 2], 8: [3, 3, 2], 9: [3, 3, 3]}
def stack_grid(sheet, k, mobile, items, at):
    """The cards, right of the headline (below it on a phone); they glide in from the left one after another."""
    w, h, gap, cx, y0, room = (118, 136, 12, 210, 148, 444) if mobile else (138, 130, 12, 599, 0, 476)
    rows = ROWS[len(items)]
    gw, gh = w*max(rows)+gap*(max(rows)-1), h*len(rows)+gap*(len(rows)-1)
    y0 += (room-gh)/2
    cells = [(cx-(w*c+gap*(c-1))/2+i*(w+gap), y0+r*(h+gap)) for r, c in enumerate(rows) for i in range(c)]
    size, s = 50 if mobile else 54, ""
    for j, ((file, name), (x, y)) in enumerate(zip(items, cells)):
        if P["logo"] and os.path.exists(os.path.join(HERE, STACK_DIR, file+P["logo"]+".svg")): file += P["logo"]
        cx, cy = x+w/2, y+h/2
        fs = fit([name], 15 if mobile else 16, w-14, spacing=-.01)
        inner = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="20" fill="{P["card"]}" stroke="{P["line"]}"/>'
                 f'{logo(file, round(cx-size/2, 1), round(cy-(size+28)/2, 1), size, STACK_DIR)}'
                 f'<text x="{cx:.1f}" y="{cy+(size+28)/2-4:.1f}" font-size="{fs}" text-anchor="middle" fill="{P["name"]}" letter-spacing="-.01em">{escape(name)}</text>')
        s += slide(sheet, k, at+j*.05, inner, (cx, cy))
    mid = 210 if mobile else 599, y0+gh/2
    return slide(sheet, k, at, glow(*mid, gw*.66, gh*.75, "#5e5ce6", .75), mid)+s

# ---------- one scene ----------
def text(x, y, value, size, fill, weight, spacing, extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" font-size="{size:.1f}" font-weight="{weight}" letter-spacing="{spacing}em" '
            f'fill="{fill}"{extra}>{escape(value)}</text>')

FLAG = '<rect x=".6" y=".6" width="40.8" height="26.8" rx="6" fill="none" stroke="#a1a1a6" stroke-width=".9"/>'   # keeps a black band visible on black

def slide(sheet, k, at, inner, origin, dx=-90, length=.95, push=None):
    """Glide in from the left; `push` keeps a slow zoom going until the scene ends."""
    pts = [(0, pose(0, 0, 1, dx))] if at > 0 else []
    pts += [(at, pose(0, 0, 1, dx), EASE), (at+length, pose(1), "linear")]
    if push: pts.append((push, pose(1, 0, 1.03)))
    return f'<g {sheet.anim(k, pts, origin)}>{inner}</g>'

def badge(file, x, y, w):
    data = base64.b64encode(open(os.path.join(HERE, "../assets", file), "rb").read()).decode()
    return f'<image x="{x}" y="{y:.1f}" width="{w}" height="40" href="data:image/svg+xml;base64,{data}"/>'

# stack headlines that need 2 lines beside the cards
STACK_HEADS = {"APIs and databases": ["APIs and", "databases"], "Real-time and P2P": ["Real-time", "and P2P"], "Cloud and data": ["Cloud", "and data"]}
TITLES = {"Pineparks": "Full Stack Engineer", "Scoutbee": "Team Lead, Full Stack Engineer",
          "Shopify": "Senior Full Stack Engineer", "Zalando": "Engineering Team Lead"}      # my title, right under the company name

def side(sheet, k, mobile, W, H, light, at=0):
    """Text on the left, picture on the right (below the text on a phone); all of it glides in from the left together."""
    _, label, head, lines, flagged, _, shape = SCENES[k]
    is_stack = shape == "stack"
    left = 28 if mobile else 52
    room = W-2*left if mobile else 300 if is_stack else 352
    if is_stack:
        items, lines = lines, []
        if not mobile: head = STACK_HEADS.get(head[0], head)
    title = TITLES.get(head[0])
    if title: lines = [l for l in lines if l != title+"."]
    big = fit(head, 50 if mobile else 60, room)
    ts = fit([title], 25 if mobile else 26, room, spacing=0, factor=.95) if title else 0
    under = ts*1.2+6 if title else 0
    ls = fit([label], 16 if mobile else 17, room-(44 if flagged else 0), spacing=0, factor=.95)
    bs = fit(lines, 18.5 if mobile else 19, room, spacing=0, factor=.95)
    lh, blh = big*1.04, bs*1.42
    stores = shape == "citymap"
    height = ls+16+big*.8+lh*(len(head)-1)+big*.22+under+(16+blh*len(lines) if lines else 0)+(62 if stores else 0)
    top = 34 if mobile else (H-height)/2
    say = lambda x, y, value, size, fill, weight, spacing: text(x, y, value, size, fill, weight, spacing).replace('text-anchor="middle" ', "")
    y = top+ls*.8
    words = f'<g transform="translate({left} {y-ls*.36-11:.1f}) scale(.78)"><g clip-path="url(#kn-flag)">{flag(flagged, 0, 0)}</g>{FLAG}</g>' if flagged else ""
    words += say(left+(44 if flagged else 0), y, label, ls, P["body"], 600, 0)
    y = top+ls+16+big*.8
    words += "".join(say(left-big*.04, y+i*lh, l, big, P["head"], 700, -.03) for i, l in enumerate(head))
    y += lh*(len(head)-1)+big*.22+16
    if title:
        words += say(left, y+ts*.6, title, ts, P["head"], 600, -.01)
        y += under
    words += "".join(say(left, y+bs*.85+i*blh, l, bs, P["body"], 500, -.01) for i, l in enumerate(lines))
    if stores:                              # the official badges, both 40 high
        y += blh*len(lines)+20
        words += badge("badge-app-store.svg", left, y, 119.7)+badge("badge-google-play.svg", left+131, y, 135)
    if is_stack: return stack_grid(sheet, k, mobile, items, at+.12)+slide(sheet, k, at, words, (left, top))
    # the picture
    svg, vw, vh = VISUALS[shape](sheet, k, mobile or shape == "mic")
    _, biggest, crop = SIZE.get(shape, (1.0, 1.0, False))
    if mobile: x0, x1, y0, y1 = 10, W-10, top+height+24, H-22
    else: x0, x1, y0, y1 = 424, W-18, 24, H-24
    cx = (x0+x1)/2
    if crop:                                # stands on the bottom edge
        s = biggest if mobile else 1.2
        y = y0+(0 if mobile else 26)
    else:
        s = min(biggest if mobile else 1.0 if shape in ("portrait", "baku") else 1.45, (x1-x0)/vw, (y1-y0)/vh)
        y = y0+(y1-y0-vh*s)*(.4 if mobile else .5)
    behind = glow(cx, y+min(vh*s, H-y)*.5, (x1-x0)*.62, H*.36, light, .7) if shape in ("laptop", "book", "interview", "window", "plug", "blocks", "citymap", "mic") else ""
    picture = f'{behind}<g transform="translate({cx:.1f} {y:.1f}) scale({s:.3f})">{svg}</g>'
    return slide(sheet, k, at+.12, picture, (cx, y+vh*s/2), push=DURATIONS[k])+slide(sheet, k, at, words, (left, top))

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
    _, label, head, body, flagged, _, shape = SCENES[k]
    d, cx, room = DURATIONS[k], W/2, W-(48 if mobile else 80)
    mood = "baku" if shape == "baku" else "berlin" if shape == "berlin" else MOOD[k]
    fill, light = P["head"], MOODS[mood]
    centred, lines = shape in CENTRED, body
    big = fit(head, (84 if mobile else 104), room)
    if shape == "hello": big = big*.8 if body else fit(head, 76 if mobile else 104, room)
    lh = big*1.04
    label_size = 16 if mobile else 18
    out = []
    head_texts = lambda base, paint: "".join(text(cx, base+i*lh, l, big, paint, 700, -.03) for i, l in enumerate(head))
    if centred:                             # beat 1 only: label, huge headline with a light sweep, text below
        opening = "journey" in head[-1]         # "It starts in 2015." is a big line of its own, on a clean background
        bs = fit(lines, (34 if mobile else 48) if opening else 19 if mobile else 23, room, spacing=0, factor=.95)
        blh = bs*1.42
        mark = (72 if mobile else 88) if any("LinkedIn" in l for l in lines) else 0   # the LinkedIn icon above the line that names it
        gap = mark+18 if mark else 0
        block = (label_size+22 if label else 0)+big*.8+lh*(len(head)-1)+big*.25+(22+gap+blh*len(lines) if lines else 0)
        top = (H-block)/2
        base = top+(label_size+22 if label else 0)+big*.8
        if not opening: out.append(f'<g {sheet.anim(k, [(0, pose(0, 0, .8)), (0, pose(0, 0, .8), EASE), (1.4, pose(1), "linear"), (d, pose(1, 0, 1.08))], (cx, H/2))}>'
                   f'{glow(cx, H/2, W*.6, H*.42, light, .55)}</g>')
        if label:
            out.append(rise(sheet, k, 0, text(cx, top+label_size*.8, label, label_size, P["label"], 600, 0), (cx, top), 30, .6))
        typed = .3
        if shape == "chapter":
            title, typed = typewriter(sheet, k, head, cx, base, lh, big, fill, light)
            out.append(title)
        else: out.append(rise(sheet, k, 0, head_texts(base, fill), (cx, base), 48, .9, d))
        y = base+lh*(len(head)-1)+big*.25+22
        if lines:
            icon_ = logo("linkedin", cx-mark/2, y, mark) if mark else ""
            y += gap
            out.append(rise(sheet, k, typed, icon_+"".join(text(cx, y+bs*.85+i*blh, l, bs, P["body"], 500, -.01) for i, l in enumerate(lines)), (cx, y), 24, .8))
    else:
        out.append(side(sheet, k, mobile, W, H, light))
        if shape == "portrait": sheet.still_css = f"#kn-s{k}{{visibility:visible}}"     # what stays on screen with reduced motion
    exit_ = [(0, "visibility:visible;"+pose(1)), (d-.34, "visibility:visible;"+pose(1), "cubic-bezier(.5,0,1,1)"),
             (d-.002, "visibility:visible;"+pose(0, 0, 1.045)), (d, "visibility:hidden;"+pose(0))]
    return f'<g {sheet.anim(k, exit_, (cx, H/2), "sc", f"kn-s{k}")}>{"".join(out)}</g>'

def build(mobile, still=None, white=False):
    P.update(LIGHT if white else DARK)
    W, H = (420, 640) if mobile else (850, 478)
    sheet = Sheet(still or 0)
    sheet.still_css = ""
    scenes = "".join(scene(sheet, k, mobile, W, H) for k in range(len(SCENES)))
    colours = sorted({c for c in MOODS.values()} | set(BRAND.values()) | {"#2f7bff", "#ff5a7a", "#5e5ce6", "#14b8c6"})
    top_down = 'x1="0" y1="0" x2="0" y2="1"'
    in_box = lambda x1, y1, x2, y2: f'gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"'
    defs = ""
    defs += "".join(radial(glow_id(c), [(0, c, .42), (.45, c, .17), (1, c, 0)]) for c in colours)
    defs += (radial("kn-floor", [(0, P["floor"][0], P["floor"][1]), (.6, P["floor"][0], P["floor"][2]), (1, P["floor"][0], 0)])
             + grad("kn-fade", [(0, "#ffffff", 1), (1, "#ffffff", 0)], top_down)
             + grad("kn-edge", [(o, *c) for o, c in zip((0, .35, 1), P["edge"])])
             + grad("kn-metal", [(o, c, 1) for o, c in zip((0, .45, 1), P["metal"])], top_down)
             + grad("kn-glass", [(0, "#323236", 1), (.5, "#19191c", 1), (1, "#0e0e10", 1)])
             + grad("kn-gloss", [(0, "#ffffff", .14), (1, "#ffffff", .02)], top_down)
             + grad("kn-stone", [(o, c, 1) for o, c in zip((0, .4, .75, 1), P["stone"])], in_box(0, 50, 0, 226))
             + grad("kn-gold", [(0, "#d8f3ff", 1), (.5, "#5fb2e0", 1), (1, "#1f5f94", 1)])
             + grad("kn-ic", [(0, "#4df0c8", 1), (.55, "#23b8e6", 1), (1, "#3b6cf6", 1)], in_box(-70, 0, 70, 170))
             + grad("kn-hi", [(0, "#ffffff", .5), (.3, "#ffffff", .12), (.55, "#ffffff", 0)], in_box(0, 0, 0, 170))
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

def write(out, still=None):
    for name, mobile, white in (("keynote", False, False), ("keynote-mobile", True, False), ("keynote-light", False, True)):
        with open(os.path.join(out, name+".svg"), "w") as f:
            f.write(build(mobile, still, white))

if __name__ == "__main__":
    if len(sys.argv) > 2: write(sys.argv[2], float(sys.argv[1]))
    else:
        write(ASSETS)
        print(f"{len(SCENES)} scenes, {TOTAL:.1f} s")
