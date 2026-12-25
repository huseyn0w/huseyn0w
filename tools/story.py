"""Builds the animated story header: assets/story-{dark,light}{,-mobile}.svg
Run: python3 tools/story.py   (edit SCENES to change the text)
Your photo on the second slide is tools/photo.jpg (square); replace the file and run again.
Every theme into another folder: python3 tools/story.py live <out_dir>, or <seconds> instead of live for a still"""
import base64, math, os, random, re, sys

N = 460                     # stars
# The stack: logos from assets/stack appear one by one, each in a frame of stars. (section, [(file, name), ...])
STACK = [(round(len(l)*.35+3.2, 1), "My Working Stack", [name], l, None, None, "stack") for name, l in [
    ("Frontend", [("typescript", "TypeScript"), ("javascript", "JavaScript"), ("react", "React"), ("nextjs", "Next.js"), ("inertiajs", "Inertia"),
                  ("reactnative", "React Native"), ("threejs", "three.js")]),
    ("Backend", [("python", "Python"), ("php", "PHP"), ("nodejs", "Node.js"), ("nestjs", "NestJS"), ("django", "Django"),
                 ("fastapi", "FastAPI"), ("laravel", "Laravel"), ("rails", "Ruby on Rails"), ("wordpress", "WordPress")]),
    ("APIs and databases", [("restapi", "REST API"), ("graphql", "GraphQL"), ("grpc", "gRPC"), ("postgresql", "PostgreSQL"), ("mysql", "MySQL"), ("dynamodb", "DynamoDB"),
                            ("mongodb", "MongoDB"), ("elasticsearch", "Elasticsearch")]),
    ("Caching", [("redis", "Redis"), ("memcached", "Memcached")]),
    ("Queues", [("rabbitmq", "RabbitMQ"), ("apachekafka", "Apache Kafka"), ("amazonsqs", "Amazon SQS")]),
    ("Real-time and P2P", [("websocket", "WebSocket"), ("socketio", "Socket.IO"), ("webrtc", "WebRTC")]),
    ("DevOps", [("docker", "Docker"), ("kubernetes", "Kubernetes"), ("ansible", "Ansible"), ("terraform", "Terraform"), ("cypressio", "Cypress"),
                ("playwright", "Playwright"), ("grafana", "Grafana"), ("datadog", "Datadog"), ("splunk", "Splunk")]),
    ("Cloud and data", [("amazonwebservices", "AWS"), ("googlecloud", "GCP"), ("googlebigquery", "BigQuery"), ("databricks", "Databricks"),
                        ("apacheairflow", "Apache Airflow"), ("onpremise", "On-premise servers")]),
    ("AI", [("claudecode", "Claude Code"), ("openai", "ChatGPT"), ("claude", "Claude API"), ("googlegemini", "Gemini"), ("modelcontextprotocol", "MCP"),
            ("rag", "RAG"), ("harness", "Agent harness")]),
    ("Low-code, no-code", [("n8n", "n8n"), ("make", "Make")])]]
SCENES = [                  # seconds, small label, headline lines, text lines, flag, logo (tools/logos), star shape
    # "hello" and "chapter" are title screens: centred text with the stars around it
    (2.8, "", ["Hello,", "dear guest"], [], None, None, "hello"),
    (4.0, "", ["Welcome to my", "GitHub profile"], ["Nice to see you here.", "Let me tell you my story."], None, None, "hello"),
    (4.0, "I'm", ["Elman", "Huseynov"], ["Engineering Leader, Founder", "and Senior Full Stack Engineer in Berlin."], None, None, "portrait"),
    (4.0, "Azerbaijan", ["I was born", "in Baku"], ["The capital of Azerbaijan,", "on the Caspian Sea."], "az", None, "baku"),

    (3.6, "", ["Let me tell you", "about my journey"], ["It starts in 2015."], None, None, "chapter"),
    (4.0, "2015 to 2020", ["Freelancer"], ["I worked as a Freelance Developer", "in Azerbaijan."], "az", None, "laptop"),
    (4.0, "2018 to 2020", ["Pineparks"], ["Full Stack Engineer.", "I built a warehouse system", "used across 5 countries."], "az", "pineparks", "warehouse"),
    (4.0, "Germany", ["In 2020", "I moved", "to Berlin"], ["I've lived and worked here since."], "de", None, "berlin"),
    (4.0, "2020 to 2022, cross-functional team", ["Scoutbee"], ["I led Full Stack Engineers and", "Machine Learning Specialists", "at an AI procurement startup."], None, "scoutbee", "hive"),
    (4.0, "2022 to 2023, cross-functional team", ["Shopify"], ["I built Shopify Balance features with", "Senior Full Stack Engineers", "and DevOps."], None, "shopify", "bag"),
    (4.0, "Since 2023, cross-functional team", ["Zalando"], ["I was the Founding Engineer of the", "Brand Marketing AdTech team. I lead it:", "Junior to Senior Engineers,", "Data Engineers, a Product Manager."], None, "zalando", "shirt"),

    (3.6, "", ["My Working", "Stack"], [], None, None, "chapter"),
    *STACK,

    (3.6, "I'm also a Founder", ["My own", "projects"], [], None, None, "chapter"),
    (4.0, "Founder", ["Elman Group"], ["My own company: AI tools", "and products for Developers."], None, "elman-group", "spark"),
    (4.0, "Founder", ["LearnByPractice"], ["My online school for Developers.", "Next up: a course on building", "Generative AI applications."], None, "learnbypractice", "book"),
    (4.0, "Founder", ["SmartHiring"], ["Technical hiring and interviewer", "training for engineering teams.", "100+ interviews behind me."], None, "smarthiring", "interview"),
    (4.0, "Founder, on the App Store and Google Play", ["BerlinArea"], ["My city guide on a treasure map.", "127 places in Berlin.", "It works offline."], None, "berlinarea", "citymap"),

    (3.6, "I build with AI", ["Products that", "AI can run"], ["Agents, MCP and developer tools."], None, None, "chapter"),
    (4.0, "AI product, open source", ["Agentic CMS"], ["A website you run by talking", "to Claude or ChatGPT.", "It has its own MCP server."], None, None, "window"),
    (4.0, "AI product, coming soon", ["WordMCPress"], ["A WordPress plugin that lets", "AI agents work on your site safely."], None, None, "plug"),
    (4.0, "AI tooling, open source", ["Agentic", "Dev Kit"], ["Engineering rules for Claude Code,", "Codex, Copilot and Cursor."], None, None, "blocks"),

    (3.6, "On camera and on air", ["I love to", "join podcasts"], ["Videos and podcasts."], None, None, "chapter"),
    (4.0, "On YouTube", ["YouTuber"], ["I talk about tech, careers", "and hiring."], None, "youtube", "screen"),
    (4.0, "On air", ["Podcaster"], ["I talk about hiring", "and working in Germany."], None, None, "mic"),

    (3.6, "What's next", ["What I'm", "open to"], ["And what you get from it."], None, None, "chapter"),
    (5.0, "Open to, 1 of 4", ["Podcasts"], ["Your listeners get real stories about", "hiring Engineers and AI at work."], None, None, "headphones"),
    (5.0, "Open to, 2 of 4: B2B", ["Technical hiring"], ["I set up your process, shadow", "and train your interviewers,", "so your team hires on evidence."], None, None, "search"),
    (5.0, "Open to, 3 of 4: B2B", ["AI in business"], ["AI adoption for companies:", "I put AI agents on your slow processes,", "so your people get time back."], None, None, "chip"),
    (5.0, "Open to, 4 of 4", ["Leadership roles"], ["I build teams from zero, grow people", "and stay close to the code.", "Berlin and London."], None, None, "towers"),
    (4.4, "That's my story", ["Let's talk"], ["Write to me on LinkedIn."], None, None, "chapter"),
]
CENTRED = ("hello", "chapter")
TOTAL = sum(s[0] for s in SCENES)
STARTS = [sum(s[0] for s in SCENES[:i]) for i in range(len(SCENES))]
# Where the logo sits in each shape: x, y, size
LOGO_BOX = {"warehouse": (128, 122, 104), "hive": (100, 100, 160), "bag": (125, 165, 110), "shirt": (128, 140, 104), "spark": (124, 124, 112),
            "book": (125, 14, 110), "interview": (72, 50, 106), "screen": (100, 72, 160), "citymap": (129, 57, 102)}

def bez(p0, p1, p2, p3, n=24):
    return [tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d for a, b, c, d in zip(p0, p1, p2, p3))
            for t in (i/n for i in range(n+1))]
def circle(x, y, r, a0=0, a1=360, n=40):
    return [(x+r*math.cos(math.radians(a0+(a1-a0)*i/n)), y+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def rect(x, y, w, h): return [(x, y), (x+w, y), (x+w, y+h), (x, y+h), (x, y)]
def rrect(x, y, w, h, r):
    p = circle(x+w-r, y+r, r, -90, 0, 8)+circle(x+w-r, y+h-r, r, 0, 90, 8)+circle(x+r, y+h-r, r, 90, 180, 8)+circle(x+r, y+r, r, 180, 270, 8)
    return p+[p[0]]

# Shapes are polylines in a 360 x 360 box.
def baku():
    s = []
    for x, w, top in ((40, 84, 95), (134, 92, 40), (238, 84, 110)):
        b = 300; tip = (x+w*.62, top)
        s += [bez((x, b), (x-14, b-110), (x+w*.2, top+70), tip), bez(tip, (x+w*1.05, top+80), (x+w+12, b-90), (x+w, b))]
        s += [bez((x+w*.34, b), (x+w*.2, b-90), (x+w*.42, top+90), tip), bez((x+w*.68, b), (x+w*.78, b-90), (x+w*.72, top+90), tip)]
    return s+[[(10, 300), (350, 300)], bez((10, 322), (120, 310), (230, 334), (350, 322))]
def berlin():
    s = [[(262, 8), (262, 84)], circle(262, 110, 26), [(237, 110), (287, 110)], [(255, 136), (250, 310)], [(269, 136), (274, 310)]]
    s += [rect(24, 178, 178, 20), rect(34, 160, 158, 18), [(24, 310), (202, 310)]]
    for i in range(6): s += [rect(30+i*31.5, 198, 9, 112)]
    s += [rect(86, 134, 54, 26), bez((92, 134), (98, 106), (108, 108), (113, 134)), bez((113, 134), (118, 106), (130, 108), (134, 134))]
    return s+[[(5, 312), (350, 312)]]
def interview():
    return [rrect(20, 28, 210, 152, 26), rrect(30, 38, 190, 132, 18), [(60, 180), (56, 218), (98, 180)],
            rrect(160, 200, 180, 104, 26), [(300, 304), (308, 338), (264, 304)], [(214, 252), (240, 278), (290, 226)]]
def poly(*p): return list(p)+[p[0]]
def hive():
    h = lambda x, y, r: [(x+r*math.sin(math.radians(60*i)), y-r*math.cos(math.radians(60*i))) for i in range(7)]
    return [h(180, 180, 122), h(180, 180, 136)]+[h(180+158*math.sin(math.radians(60*i+30)), 180-158*math.cos(math.radians(60*i+30)), 26) for i in range(6)]
def bag():
    return [poly((62, 116), (298, 116), (322, 330), (38, 330)), poly((74, 128), (286, 128), (308, 318), (52, 318)),
            [(120, 150), (120, 92)]+circle(180, 92, 60, 180, 360)+[(240, 150)], [(132, 150), (132, 92)]+circle(180, 92, 48, 180, 360)+[(228, 150)]]
def shirt():
    s = []
    for m in (1, -1):
        s.append([(180+m*x, y) for x, y in [(44, 36), (98, 56), (170, 128), (124, 174), (98, 148), (98, 328), (0, 328)]])
        s.append([(180+m*x, y) for x, y in [(158, 128), (124, 162)]])
    return s+[bez((136, 36), (146, 84), (214, 84), (224, 36)), bez((124, 41), (138, 100), (222, 100), (236, 41)), [(82, 316), (278, 316)]]
def spark():
    st = lambda x, y, R: sum([bez(*[(x+R*(a*c-b*s), y+R*(a*s+b*c)) for a, b in ((0, -1), (.28, -.5), (.5, -.28), (1, 0))]) for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1))], [])
    return [st(180, 180, 176), st(312, 60, 34), st(52, 300, 26), st(318, 296, 18), st(56, 64, 18)]
def screen():
    return [rrect(20, 40, 320, 206, 22), rrect(32, 52, 296, 182, 14), [(152, 246), (140, 300)], [(208, 246), (220, 300)], [(96, 300), (264, 300)],
            [(20, 334), (340, 334)], circle(130, 334, 8)]
def laptop():
    return [rrect(56, 66, 248, 170, 16), rrect(70, 80, 220, 142, 8), poly((34, 250), (326, 250), (352, 284), (8, 284)), [(146, 262), (214, 262)],
            [(142, 118), (110, 150), (142, 182)], [(218, 118), (250, 150), (218, 182)], [(196, 108), (164, 192)]]
def warehouse():
    s = [[(28, 326), (28, 134), (180, 44), (332, 134), (332, 326)], [(42, 326), (42, 142), (180, 60), (318, 142), (318, 326)], [(6, 326), (354, 326)]]
    for i in range(4): s += [rect(62+i*60, 270, 54, 54), [(82+i*60, 270), (82+i*60, 288), (96+i*60, 288), (96+i*60, 270)]]
    return s
def headphones():
    s = [circle(180, 184, 136, 180, 360), circle(180, 184, 120, 180, 360)]
    for x in (30, 278): s += [rrect(x, 184, 52, 116, 20), rrect(x+10, 196, 32, 92, 12)]
    return s+[[(116+i*16, 238-h), (116+i*16, 238+h)] for i, h in enumerate((10, 26, 44, 20, 58, 34, 48, 22, 10))]
def search():               # a magnifier over a candidate
    return [circle(148, 148, 124), circle(148, 148, 110), [(242, 230), (336, 324)], [(230, 242), (324, 336)], [(336, 324), (324, 336)],
            circle(148, 112, 34), circle(148, 224, 62, 180, 360), [(86, 224), (210, 224)]]
def chip():
    s = [rrect(88, 88, 184, 184, 22), rrect(104, 104, 152, 152, 12), [(132, 220), (158, 140), (184, 220)], [(142, 192), (174, 192)], [(216, 140), (216, 220)]]
    for i in range(5):
        a = 116+i*32; e = 26 if i % 2 else 12
        s += [[(a, 88), (a, e+12)], circle(a, e+6, 6), [(a, 272), (a, 348-e)], circle(a, 354-e, 6), [(88, a), (e+12, a)], circle(e+6, a, 6), [(272, a), (348-e, a)], circle(354-e, a, 6)]
    return s
def towers():               # Big Ben and the Berlin TV tower
    s = [[(56, 76), (98, 6), (140, 76)], rect(54, 76, 88, 66), circle(98, 109, 25), [(98, 92), (98, 109), (110, 115)], rect(62, 142, 72, 168)]
    s += [[(x, 142), (x, 310)] for x in (80, 98, 116)]+[[(62, 226), (134, 226)]]
    return s+[[(262, 8), (262, 84)], circle(262, 110, 26), [(237, 110), (287, 110)], [(255, 136), (250, 310)], [(269, 136), (274, 310)], [(5, 312), (350, 312)]]
def around(kind, W, H, rnd):  # stars around the centred text of a title screen
    pts = []
    for i in range(N):
        a = i*2*math.pi/N
        if kind == "hello": k, tilt = 0.96+abs(rnd.gauss(0, .15)), 0
        else: k, tilt = (1, .07) if i % 2 else (.96, -.07)
        x, y = min(W*.43, 330)*k*math.cos(a), min(H*.42, 215)*k*math.sin(a)
        pts.append((W/2+x*math.cos(tilt)-y*math.sin(tilt)+rnd.gauss(0, 1), H/2-8+x*math.sin(tilt)+y*math.cos(tilt)+rnd.gauss(0, 1)))
    return pts
def mic():
    s = [rrect(128, 24, 104, 176, 52), [(162, 82), (162, 142), (212, 112), (162, 82)]]
    s += [[(96, 140), (96, 158)]+circle(180, 158, 84, 180, 0)+[(264, 140)], [(180, 242), (180, 306)], [(122, 308), (238, 308)]]
    for r in (128, 160): s += [circle(180, 112, r, -28, 28), circle(180, 112, r, 152, 208)]
    return s
def book():
    s = []
    for m in (1, -1):
        f = lambda q: [(180+m*(x-180), y) for x, y in q]
        s += [f(bez((180, 170), (220, 138), (290, 138), (340, 158))), f([(340, 158), (340, 300)]), f(bez((180, 312), (220, 280), (290, 280), (340, 300)))]
        for d in (34, 62, 90): s.append(f(bez((202, 158+d), (236, 138+d), (284, 138+d), (318, 150+d))))
    return s+[[(180, 170), (180, 312)]]
def citymap():              # a pin on a folded map
    pin = lambda r, tip: circle(180, 108, r, 150, 390)+[(180, tip), (180+r*math.cos(math.radians(150)), 108+r*math.sin(math.radians(150)))]
    return [pin(96, 262), pin(84, 242), [(94, 196), (20, 172), (20, 316), (126, 346), (234, 316), (340, 346), (340, 202), (266, 178)],
            [(126, 222), (126, 346)], [(234, 206), (234, 316)], [(44, 286), (76, 262), (104, 298)], [(256, 292), (286, 262), (318, 304)]]
def portrait():             # rings around the photo
    return [circle(180, 180, r, n=90) for r in (147, 156, 172)]
def window():               # a site with a chat bubble talking to it
    return [rrect(14, 40, 262, 230, 16), [(14, 82), (276, 82)], circle(36, 61, 5), circle(56, 61, 5), circle(76, 61, 5), rect(38, 104, 94, 68),
            [(152, 112), (252, 112)], [(152, 138), (252, 138)], [(152, 164), (220, 164)], [(38, 198), (160, 198)], [(38, 226), (150, 226)],
            rrect(182, 192, 166, 100, 24), [(300, 292), (314, 328), (264, 292)], circle(226, 242, 7), circle(265, 242, 7), circle(304, 242, 7)]
def plug():
    return [rrect(104, 118, 152, 112, 26), rrect(116, 130, 128, 88, 18), rrect(134, 50, 20, 68, 6), rrect(206, 50, 20, 68, 6), [(150, 230), (164, 262), (196, 262), (210, 230)],
            bez((180, 262), (180, 350), (60, 340), (60, 268))+bez((60, 268), (60, 200), (18, 210), (12, 150)), [(192, 148), (164, 178), (194, 178), (168, 206)],
            circle(180, 118, 128, 200, 250), circle(180, 118, 128, 290, 340)]
def blocks():               # rules stacked in one place, code on the front one
    cube = lambda x, y, r: [poly((x, y-r), (x+r*.87, y-r/2), (x+r*.87, y+r/2), (x, y+r), (x-r*.87, y+r/2), (x-r*.87, y-r/2)), [(x-r*.87, y-r/2), (x, y), (x+r*.87, y-r/2)], [(x, y), (x, y+r)]]
    return cube(180, 98, 84)+cube(103, 232, 84)+cube(257, 232, 84)
def sample(lines, rnd):
    seg = [(a, b, math.dist(a, b)) for l in lines for a, b in zip(l, l[1:])]
    total = sum(s[2] for s in seg); pts = []; k = 0; acc = 0
    for i in range(N):
        d = (i+.5)*total/N
        while k < len(seg)-1 and acc+seg[k][2] < d: acc += seg[k][2]; k += 1
        a, b, L = seg[k]; t = (d-acc)/L if L else 0
        pts.append((a[0]+(b[0]-a[0])*t+rnd.gauss(0, .7), a[1]+(b[1]-a[1])*t+rnd.gauss(0, .7)))
    return pts

# Colours of the quote cards in PersonalBrandAnalyser (QuoteCardRenderer.php); hot = its teal-to-blue bar.
THEMES = {"dark": dict(bg="#0b1220", glow="#1b3350", ink="#ffffff", dim="#a9b8cb", star="#cfe6fb", hot=["#2dd4bf", "#38bdf8", "#7db8ff"]),
          "light": dict(bg="#f1f8fe", glow="#cfe6fa", ink="#0b1220", dim="#4a5a70", star="#2c5f94", hot=["#0d9488", "#0284c7", "#1d4ed8"]),
          # LearnByPractice: its brand blue, and the black card with the teal corner and the sky-to-indigo headline
          "blue": dict(bg="#1d4ed8", glow="#3b82f6", ink="#ffffff", dim="#e0eaff", star="#ffffff", hot=["#67e8f9", "#bae6fd", "#dbeafe"]),
          "black": dict(bg="#000000", glow="#06343b", ink="#ffffff", dim="#a1a1aa", star="#dbeafe", hot=["#38bdf8", "#5b9bf8", "#6d6af5"], corner=True)}
HEADER = ("dark", "light")  # themes written to assets/

STACK_DIR = "../assets/stack"
HERE = os.path.dirname(os.path.abspath(__file__))
PHOTO = base64.b64encode(open(os.path.join(HERE, "photo.jpg"), "rb").read()).decode()
def logo(name, x, y, size, folder="logos"):  # inlined, because an SVG shown as an image cannot load other files
    s = open(os.path.join(HERE, folder, name+".svg")).read().strip()
    s = re.sub(r'(id="|url\(#|href="#)', lambda m: m[1]+name+"-", s).replace("xlink:href", "href")
    head, body = re.match(r"<svg[^>]*>", s)[0], s[re.match(r"<svg[^>]*>", s).end():]
    fill = re.search(r' fill="[^"]+"', head)
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}"{fill[0] if fill else ""} viewBox="{re.search(chr(34).join(["viewBox=", "([^", "]+)", ""]), head)[1]}">{body}'

def tiles(n, W, H, mobile):  # centres of the logo frames on a stack slide, and the frame size
    if mobile: cols, dx, dy, top, size = 3, 122, 122, 176, 70
    else: cols, dx, dy, top, size = (4 if n in (4, 7, 8) else 3 if n == 6 else 6), 122, 126, 190, 72
    rows = [min(cols, n-i) for i in range(0, n, cols)]
    if len(rows) == 1 and not mobile: top += 50
    return [(W/2+(c-(r-1)/2)*dx, top+k*dy) for k, r in enumerate(rows) for c in range(r)], size

def flag(kind, x, y):       # drawn, because Windows has no flag emoji; 42 x 28
    cols = {"az": ("#00b5e2", "#ef3340", "#509e2f"), "de": ("#000000", "#dd0000", "#ffce00")}[kind]
    s = "".join(f'<rect y="{i*28/3:.2f}" width="42" height="9.5" fill="{c}"/>' for i, c in enumerate(cols))
    if kind == "az":
        star = " ".join(f"{24+r*math.sin(i*math.pi/8):.2f},{14-r*math.cos(i*math.pi/8):.2f}" for i in range(16) for r in [2.3 if i % 2 == 0 else 1.2])
        s += f'<circle cx="19.5" cy="14" r="3.6" fill="#fff"/><circle cx="20.7" cy="14" r="3" fill="{cols[1]}"/><polygon points="{star}" fill="#fff"/>'
    return (f'<g transform="translate({x} {y})"><svg width="42" height="28">{s}</svg>'
            '<rect width="42" height="28" fill="none" stroke="#8fa6c0" stroke-opacity=".6"/></g>')

def build(theme, mobile, still=None):
    c, rnd = THEMES[theme], random.Random(7)
    W, H = (420, 640) if mobile else (850, 430)
    ox, oy, sc = (45, 14, .92) if mobile else (460, 36, 1.0)
    forms = [[((x-ox)/sc, (y-oy)/sc) for x, y in around(s[6], W, H, rnd)] if s[6] in CENTRED
             else [((x-ox)/sc, (y-oy)/sc) for x, y in sample([rrect(x-z/2, y-z/2, z, z, 16) for t, z in [tiles(len(s[3]), W, H, mobile)] for x, y in t], rnd)] if s[6] == "stack"
             else sample(globals()[s[6]](), rnd) for s in SCENES]
    for f in forms: f.sort(key=lambda p: (round(p[0]/40), p[1]))      # neighbours stay close, so stars flow
    pct = lambda sec: f"{sec/TOTAL*100:.2f}%"
    # The stars start scattered and fly in from the first moment (fast start, slow landing); the loop ends scattered again.
    move = f"0%{{transform:translate(var(--a),var(--b));animation-timing-function:cubic-bezier(.15,.6,.3,1)}}{pct(2.4)},{pct(SCENES[0][0]-1.4)}{{transform:translate(var(--x0),var(--y0))}}"
    move += "".join(f"{pct(a)},{pct(a+s[0]-1.4)}{{transform:translate(var(--x{i}),var(--y{i}))}}" for i, (a, s) in enumerate(zip(STARTS, SCENES)) if i)
    move += "100%{transform:translate(var(--a),var(--b))}"
    sky = random.Random(3)
    fades = "".join(f"@keyframes s{int(d*10)}{{0%,{pct(d-1.1)}{{opacity:1;transform:none}}{pct(d-.55)}{{opacity:0;transform:translateY(-8px)}}"
                    f"{pct(TOTAL-.65)}{{opacity:0;transform:translateY(10px)}}100%{{opacity:1;transform:none}}}}" for d in {s[0]: 0 for s in SCENES})
    show = lambda k, cls="t": f'<g class="{cls}" style="animation-name:s{int(SCENES[k][0]*10)};animation-delay:{(STARTS[k]-TOTAL if k else 0)-off:.2f}s">'
    off = still or 0
    pause = "animation-play-state:paused!important;" if still is not None else ""
    css = (f"@keyframes m{{{move}}}{fades}"
           f"@keyframes q{{0%{{opacity:0;transform:scale(.2)}}{pct(.3)}{{opacity:1;transform:scale(1.15)}}{pct(.5)},{pct(15)}{{opacity:1;transform:none}}{pct(15.1)},100%{{opacity:0;transform:scale(.2)}}}}"
           f".q{{animation:q {TOTAL}s ease infinite;{pause}}}"
           f"@keyframes p{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}@keyframes w{{50%{{opacity:.25}}}}"
           f".p{{animation:m {TOTAL}s cubic-bezier(.65,0,.25,1) infinite;{pause}}}.t{{opacity:0;animation:{TOTAL}s ease infinite;{pause}}}"
           f".b{{animation:w 4s ease-in-out infinite;{pause}}}.g{{transform-origin:0 0;animation:p {TOTAL}s linear infinite;{pause}}}"
           "@media(prefers-reduced-motion:reduce){.p,.b,.g,.q{animation:none}.p{transform:translate(var(--x1),var(--y1))}.t{animation:none!important}.t1{opacity:1}}"
           "text{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}.h{font-family:Georgia,'Times New Roman',serif}")
    alt = " ".join(" ".join([a, *h, *(x if isinstance(x, str) else x[1] for x in t)]) for _, a, h, t, *_ in SCENES)
    gx, gy, rx, ry = (ox+180*sc, oy+180*sc, 205 if mobile else 300, 190 if mobile else 212)
    if c.get("corner"): gx, gy, rx, ry = W, 0, W*.62, H*.62
    glow = f'<clipPath id="cp"><rect width="{W}" height="{H}" rx="14"/></clipPath><ellipse clip-path="url(#cp)" cx="{gx:.0f}" cy="{gy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="url(#gl)"/>'
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>{alt}</title><style>{css}</style>',
         f'<defs><radialGradient id="gl"><stop stop-color="{c["glow"]}"/><stop offset="1" stop-color="{c["glow"]}" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="br"><stop stop-color="{c["hot"][0]}"/><stop offset=".45" stop-color="{c["hot"][1]}"/><stop offset="1" stop-color="{c["hot"][2]}"/></linearGradient></defs>',
         f'<rect width="{W}" height="{H}" rx="14" fill="{c["bg"]}"/>{glow}']
    for i in range(70):
        o.append(f'<circle class="b" style="animation-delay:{-rnd.random()*4-off:.1f}s" cx="{rnd.random()*W:.0f}" cy="{rnd.random()*H:.0f}" r="{rnd.uniform(.4,.9):.1f}" fill="{c["star"]}" opacity=".45"/>')
    for k, s in enumerate(SCENES):
        if s[5]: o.append(show(k)+f'<g transform="translate({ox} {oy}) scale({sc})">{logo(s[5], *LOGO_BOX[s[6]])}</g></g>')
        if s[6] == "portrait": o.append(show(k, f"t t{k}")+f'<g transform="translate({ox} {oy}) scale({sc})"><clipPath id="ph"><circle cx="180" cy="180" r="138"/></clipPath>'
                                        f'<image clip-path="url(#ph)" x="42" y="42" width="276" height="276" href="data:image/jpeg;base64,{PHOTO}"/></g></g>')
    for i in range(N):
        v = "".join(f"--x{k}:{ox+f[i][0]*sc:.0f}px;--y{k}:{oy+f[i][1]*sc:.0f}px;" for k, f in enumerate(forms))
        v += f"--a:{sky.random()*W:.0f}px;--b:{sky.random()*H:.0f}px;"
        hot = rnd.random() < .5
        r = rnd.uniform(1.2, 2.2) if hot else rnd.uniform(.9, 1.7)
        o.append(f'<circle class="p" style="{v}animation-delay:{rnd.random()*.45-.45-off:.2f}s" r="{r:.1f}" fill="{rnd.choice(c["hot"]) if hot else c["star"]}"/>')
    x = left = 32 if mobile else 48
    hs, ts = (44, 17.5) if mobile else (54, 18)
    for k, (_, label, head, text, fl, _, shape) in enumerate(SCENES):
        if shape == "stack":
            o.append(show(k, f"t t{k}")+f'<text x="{W/2}" y="{70 if mobile else 50}" text-anchor="middle" font-size="{ts}" fill="{c["hot"][1]}" font-weight="600">{label}</text>'
                     f'<text class="h" x="{W/2}" y="{112 if mobile else 96}" text-anchor="middle" font-size="{38 if mobile else 44}" fill="{c["ink"]}">{head[0]}</text>')
            for j, ((file, name), (tx, ty)) in enumerate(zip(text, tiles(len(text), W, H, mobile)[0])):
                if theme != "light" and os.path.exists(os.path.join(HERE, STACK_DIR, file+"-dark.svg")): file += "-dark"
                o.append(f'<g transform="translate({tx:.0f} {ty:.0f})"><g class="q" style="animation-delay:{STARTS[k]+j*.35-TOTAL-off:.2f}s">{logo(file, -22, -22, 44, STACK_DIR)}'
                         f'<text y="57" text-anchor="middle" font-size="15" fill="{c["dim"]}">{name}</text></g></g>')
            o.append('</g>'); continue
        mid = shape in CENTRED
        x = W/2 if mid else left
        y = H/2-68 if mid else 398 if mobile else 128
        o.append(show(k, f"t t{k}")+(f'<g text-anchor="middle">' if mid else '<g>'))
        if fl: o.append(flag(fl, x, y-20))
        o.append(f'<text x="{x+(54 if fl else 0)}" y="{y}" font-size="{ts}" fill="{c["hot"][1]}" font-weight="600">{label}</text>'); y += 6
        for i, l in enumerate(head):
            y += hs*1.04
            o.append(f'<text class="h" x="{x if mid else x-2}" y="{y:.0f}" font-size="{hs}" fill="{"url(#br)" if i and c.get("corner") else c["ink"]}">{l}</text>')
        y += 12
        for l in text: y += ts*1.5; o.append(f'<text x="{x}" y="{y:.0f}" font-size="{ts}" fill="{c["dim"]}">{l}</text>')
        o.append('</g></g>')
    x = left
    o.append(f'<g transform="translate({x} {H-22})"><rect width="{W-2*x}" height="2" fill="{c["dim"]}" opacity=".25"/><rect class="g" style="animation-delay:{-off}s" width="{W-2*x}" height="2" fill="url(#br)"/></g></svg>')
    return "".join(o)

if __name__ == "__main__":
    still = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != "live" else None
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
    for th in THEMES if len(sys.argv) > 2 else HEADER:
        for mob in (False, True):
            open(os.path.join(out, f"story-{th}{'-mobile' if mob else ''}.svg"), "w").write(build(th, mob, still))
