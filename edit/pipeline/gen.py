"""Generate the HyperFrames composition for the Japan 5-best / 5-tak-best edit."""
import json, sys, math, subprocess, html

S = sys.argv[1]
P = f"{S}/japan-edit"
TL = json.load(open(f"{S}/work/timeline.json"))

# ---------- word index ----------
WORDS = []
for r in TL:
    for w in r["words"]:
        WORDS.append(dict(text=w["text"], s=w["s"], e=w["e"], src=w["src"], part=r["part"]))
TOTAL = round(TL[-1]["dst"] + (TL[-1]["src_e"] - TL[-1]["src_s"]) + 0.9, 2)  # tail for end card


def W(src, part="main"):
    c = [w for w in WORDS if w["part"] == part]
    w = min(c, key=lambda w: abs(w["src"] - src))
    assert abs(w["src"] - src) < 0.06, (src, w)
    return w


def ws(src, part="main"):
    return round(W(src, part)["s"], 3)


def we(src, part="main"):
    return round(W(src, part)["e"], 3)


MAIN0 = [r for r in TL if r["part"] == "main"][0]["dst"]
TITLE_T = round([r for r in TL if r["part"] == "teaser"][-1]["dst"] + ([r for r in TL if r["part"] == "teaser"][-1]["src_e"] - [r for r in TL if r["part"] == "teaser"][-1]["src_s"]), 3)

# ---------- clip schedule: (clip, start, media_start, look) ----------
DUR = {}
for c in "1963 1965 1967 1977 1979 1981 1983 1985 1989 1991 2043 2087 2088 2091 1498 1962 1964 1966 1972 1974 1976 1978 1980 1982 1984 1986 1988 1990 1997 2030 2042 2046 2049 2066 2070 2071 2083 2086 2089 2090 2092 2093 2154 2167 2168 4B0B CB25 DBEC".split():
    DUR[c] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{P}/assets/clips/{c}.mp4"], capture_output=True, text=True).stdout)

C = lambda t: round(t - 0.04, 3)  # cut a hair before the word
SCHED = [
    ("1988", 0.0, 0.2, "day"),
    ("1997", ws(98.54, "teaser") - 0.04, 2.0, "day"),
    ("CB25", TITLE_T, 0.0, "night"),
    ("1498", MAIN0, 0.4, "night"),
    ("2154", C(ws(6.30)), 0.8, "night"),
    ("2089", C(ws(9.06)), 0.3, "day"),
    ("1986", C(ws(10.20)), 0.2, "day"),
    ("2093", C(ws(11.82)), 0.0, "day"),
    ("1989", C(ws(13.16)), 0.5, "day"),
    ("2087", C(ws(15.16)), 0.3, "bright"),
    ("2083", C(ws(17.50)), 0.9, "bright"),
    ("2049", C(ws(18.80)), 0.3, "day"),
    ("1984", C(ws(23.48)), 0.2, "bright"),
    ("2066", C(ws(24.66)), 0.2, "day"),
    ("2070", C(ws(29.08)), 0.3, "day"),
    ("1980", C(ws(31.76)), 0.0, "day"),
    ("2042", C(ws(33.26)), 0.2, "day"),
    ("1965", C(ws(35.84)), 0.5, "day"),
    ("2046", C(ws(36.82)), 1.0, "day"),
    ("2092", C(ws(40.68)), 0.3, "bright"),
    ("2030", C(ws(43.92)), 0.6, "day"),
    ("1985", C(ws(46.32)), 0.5, "day"),
    ("4B0B", C(ws(49.08)), 0.5, "food"),
    ("1990", C(ws(54.44)), 2.0, "food"),
    ("2071", C(ws(57.02)), 0.2, "food"),
    ("1966", C(ws(60.56)), 0.2, "day"),
    ("1962", C(ws(62.12)), 0.5, "day"),
    ("2090", C(ws(63.34)), 1.0, "day"),
    ("1988", C(ws(66.64)), 1.0, "day"),
    ("2088", C(ws(69.12)), 0.0, "day"),
    ("1997", C(ws(73.84)), 3.5, "day"),
    ("2154", C(ws(75.68)), 0.0, "hotel"),
    ("1498", C(ws(81.00)), 1.2, "hotel"),
    ("2168", C(ws(83.30)), 0.0, "day"),
    ("2167", C(ws(86.42)), 0.0, "day"),
    ("2070", C(ws(88.50)), 0.0, "day"),
    ("1964", C(ws(90.86)), 0.5, "day"),
    ("1978", C(ws(93.16)), 0.6, "day"),
    ("1979", C(ws(94.76)), 0.2, "day"),
    ("2086", C(ws(96.12)), 0.2, "bright"),
    ("2043", C(ws(98.54)), 0.5, "day"),
    ("DBEC", C(ws(101.12)), 0.0, "day"),
    ("2089", C(ws(105.94)), 1.8, "day"),
    ("1976", C(ws(108.96)), 0.0, "day"),
    ("2091", C(ws(111.16)), 0.0, "bright"),
]
SCHED[0] = (SCHED[0][0], 0.0, SCHED[0][2], SCHED[0][3])
clips = []
for i, (c, st, ms, look) in enumerate(SCHED):
    en = SCHED[i + 1][1] if i + 1 < len(SCHED) else TOTAL
    d = round(en - st, 3)
    avail = DUR[c] - ms
    if d > avail - 0.02:
        # slow the shot down slightly instead of freezing: shift media start earlier if possible
        ms2 = max(0.0, DUR[c] - d - 0.03)
        if DUR[c] - ms2 < d:
            print(f"WARN clip {c} at {st}: need {d:.2f}s, have {DUR[c]:.2f}s", file=sys.stderr)
        ms = round(ms2, 3)
    clips.append(dict(id=f"v{i}", clip=c, start=round(st, 3), dur=d, ms=ms, look=look))

# ---------- sections / badges ----------
SECTIONS = [
    # (kind, num, title, start_src, end_src(next))
    ("best", 1, "Transport Terbaik", 15.16),
    ("best", 2, "Convenience Store", 24.66),
    ("best", 3, "Empat Musim", 31.76),
    ("best", 4, "Bersih &amp; Selamat", 40.68),
    ("best", 5, "Makanan Sedap", 49.08),
    ("bad", 1, "Kena Banyak Jalan", 62.12),
    ("bad", 2, "Train Sesak", 66.64),
    ("bad", 3, "Hotel Kecil", 75.68),
    ("bad", 4, "Language Barrier", 83.30),
    ("bad", 5, "Terlalu Ramai Pelancong", 90.86),
]
sec = []
for i, (k, n, t, s) in enumerate(SECTIONS):
    st = ws(s)
    if i + 1 < len(SECTIONS):
        nxt = ws(SECTIONS[i + 1][3])
    else:
        nxt = ws(101.12)
    if k == "best" and n == 5:
        nxt = ws(60.56)
    sec.append(dict(id=f"b{i}", kind=k, num=n, title=t, start=round(st - 0.05, 3), dur=round(nxt - st - 0.05, 3)))

BEST0, BAD0, OUT0 = sec[0]["start"], ws(60.56) - 0.05, ws(101.12) - 0.05
for c in clips:
    if BEST0 - 0.01 <= c["start"] < BAD0:
        c["look"] = "goodfood" if c["look"] == "food" else ("good" if c["look"] in ("day", "bright") else c["look"])
    elif BAD0 <= c["start"] < OUT0:
        c["look"] = "bad" if c["look"] in ("day", "bright") else c["look"]

# ---------- captions ----------
groups = []
cur = []
for idx, w in enumerate(WORDS):
    if not w["text"].strip():
        continue
    if cur:
        prev = cur[-1]
        brk = (prev["text"].endswith((".", ",", "?", "!")) or w["s"] - prev["e"] >= 0.15 or len(cur) >= 3)
        if brk:
            groups.append(cur)
            cur = []
    cur.append(w)
if cur:
    groups.append(cur)

GREEN = {"best", "best,", "terbaik.", "bersih", "selamat.", "sedap", "sedap.", "syurga", "berbaloi.", "laju."}
RED = {"stress", "sesak.", "sesak,", "susah", "susah.", "kecil.", "problem.", "bergaduh.", "berebut", "sardin.", "tak"}
NUM = {"325", "km/j,", "15", "ribu", "lima", "Lima", "empat"}

cap_html = []
cap_js = []
for gi, g in enumerate(groups):
    gs = round(g[0]["s"] - 0.06, 3)
    ge = round(g[-1]["e"] + 0.04, 3)
    if gi + 1 < len(groups):
        ge = min(ge, round(groups[gi + 1][0]["s"] - 0.07, 3))
    ge = max(ge, gs + 0.25)
    spans = []
    for wi, w in enumerate(g):
        t = w["text"].strip().replace("-", "", 1) if w["text"].startswith("-") else w["text"].strip()
        low = t.lower()
        cls = "w"
        if t in NUM:
            cls += " num"
        elif low in GREEN:
            cls += " good"
        elif low in RED:
            cls += " bad"
        spans.append(f'<span class="{cls}" id="c{gi}w{wi}">{html.escape(t)}</span>')
        cap_js.append(f'kw("#c{gi}w{wi}",{w["s"]:.3f},{w["e"]:.3f});')
    cap_html.append(f'<div class="cg" id="cg{gi}">{" ".join(spans)}</div>')
    cap_js.append(f'cg("#cg{gi}",{gs:.3f},{ge:.3f});')

# ---------- SFX ----------
PEAK = {"whoosh": 0.162, "pop": 0.12, "impact-bass-1": 0.073, "chime": 0.418, "error": 0.745,
        "sparkle": 0.027, "ping": 0.324, "glitch-1": 0.82, "notification": 0.3, "click": 0.05}
sfx = []


def fx(name, at, vol):
    vol = round(vol * 0.85, 3)
    st = round(max(0.0, at + 1 / 30 - PEAK[name]), 3)
    sfx.append((name, st, vol))


# hook
fx("whoosh", 0.02, 0.5)
fx("impact-bass-1", ws(99.20, "teaser"), 0.35)
fx("whoosh", TITLE_T, 0.55)
fx("impact-bass-1", TITLE_T + 0.05, 0.55)
fx("pop", ws(9.06) + 0.05, 0.6)
fx("pop", ws(10.20) + 0.05, 0.6)
# section badges
for s_ in sec:
    fx("whoosh", s_["start"], 0.45)
    if s_["kind"] == "best":
        fx("pop", s_["start"] + 0.12, 0.7)
        fx("chime", s_["start"] + 0.22, 0.85)        # positive ding as the check lands
        fx("sparkle", s_["start"] + 0.25, 0.22)
    else:
        fx("impact-bass-1", s_["start"] + 0.05, 0.4)  # heavy hit
        fx("error", s_["start"] + 0.15, 2.4)          # buzzer
        fx("glitch-1", s_["start"] + 0.12, 0.3)      # glitch under the shake
# specials
fx("ping", ws(21.30) + 0.9, 0.9)               # 325 lands
for t in (27.10, 27.80, 28.28):
    fx("pop", ws(t), 0.55)
for t in (35.28, 36.00, 36.82, 39.14):
    fx("pop", ws(t), 0.5)
fx("sparkle", ws(39.14), 0.35)
for t in (43.92, 45.06, 46.32):
    fx("pop", ws(t), 0.5)
for t in (52.04, 53.00, 53.58, 54.12):
    fx("pop", ws(t), 0.55)
fx("chime", ws(57.18), 0.9)
fx("glitch-1", ws(60.56) - 0.05, 0.4)
fx("impact-bass-1", ws(60.56), 0.5)
fx("ping", ws(63.44) + 1.0, 0.8)               # step counter lands
fx("impact-bass-1", ws(75.26), 0.45)           # sardin stamp
fx("pop", ws(77.80), 0.6)
fx("pop", ws(86.42), 0.5)
fx("impact-bass-1", ws(99.20), 0.45)           # bergaduh
fx("whoosh", ws(101.12) - 0.04, 0.5)
fx("chime", ws(103.74), 0.9)
fx("whoosh", ws(108.96) - 0.04, 0.45)
fx("pop", ws(108.96) + 0.25, 0.6)
fx("pop", ws(115.10), 0.7)

# ---------- deterministic PRNG ----------
seed = [1234567]


def rnd():
    seed[0] = (seed[0] * 1103515245 + 12345) % 2147483648
    return seed[0] / 2147483648


# ---------- media lengths ----------
def flen(f): return round(float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)-0.01,3)
VO_LEN = flen(f"{P}/assets/audio/voice.wav")
SLEN = {n: flen(f"{P}/assets/sfx/{n}.mp3") for n in set(x[0] for x in sfx)}
# ---------- build HTML ----------
o = []
A = o.append
A("""<!doctype html>
<html lang="ms" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
:root{--ground:#05070a;--ink:#ffffff;--good:#3ef08a;--bad:#ff4d5e;--accent:#ffd84a;--font-display:'Montserrat',sans-serif;}
*{margin:0;padding:0;box-sizing:border-box}
html,body{margin:0;width:1080px;height:1920px;overflow:hidden;background:var(--ground)}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:var(--font-display);color:var(--ink)}
video.clip{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;z-index:1}
.ov{position:absolute;left:0;top:0;width:1080px;height:1920px;pointer-events:none}
#shade{z-index:5;background:linear-gradient(180deg,rgba(0,0,0,.55) 0%,rgba(0,0,0,0) 26%,rgba(0,0,0,0) 52%,rgba(0,0,0,.6) 78%,rgba(0,0,0,.25) 100%)}
#flash{z-index:40;background:#fff;opacity:0}
#redflash{z-index:40;background:#ff2a3c;opacity:0;mix-blend-mode:screen}
#goodglow{z-index:7;background:radial-gradient(ellipse 75% 65% at 50% 50%,rgba(0,0,0,0) 50%,rgba(46,235,125,.55) 100%);mix-blend-mode:screen;opacity:0}
#badglow{z-index:7;background:radial-gradient(ellipse 75% 65% at 50% 50%,rgba(0,0,0,0) 42%,rgba(150,0,18,.7) 100%);opacity:0}
.spk{position:absolute;z-index:26;left:530px;top:330px;width:18px;height:18px;border-radius:50%;background:#7dffb2;box-shadow:0 0 18px #3ef08a;opacity:0}
.ico{display:inline-block;width:72px;height:72px;margin-right:14px;border-radius:50%;vertical-align:middle;font-weight:900;font-size:46px;line-height:72px;text-align:center}
.badge.best .ico{background:var(--good);color:#06110a;box-shadow:0 0 30px rgba(62,240,138,.8)}
.badge.bad .ico{background:var(--bad);color:#fff;box-shadow:0 0 30px rgba(255,77,94,.8)}
.badge.best .bt{color:#eafff2;text-shadow:0 0 26px rgba(62,240,138,.65),0 6px 26px rgba(0,0,0,.6)}
.badge.bad .bt{color:#fff}
#dim{z-index:6;background:rgba(5,7,10,.62);opacity:0}
/* hook */
#hook{z-index:20;position:absolute;left:0;top:330px;width:1080px;text-align:center}
#hook .k1{display:block;font-weight:900;font-size:54px;letter-spacing:.02em;text-transform:uppercase;text-shadow:0 6px 24px rgba(0,0,0,.6)}
#hook .k2{display:inline-block;margin-top:18px;font-weight:900;font-size:118px;line-height:1;color:var(--accent);text-transform:uppercase;text-shadow:0 8px 30px rgba(0,0,0,.55)}
/* title */
#title{z-index:22;position:absolute;left:0;top:520px;width:1080px;text-align:center}
#title .t5{display:block;font-weight:900;font-size:150px;line-height:.95;letter-spacing:-.02em;text-transform:uppercase}
#title .tg{color:var(--good)} #title .tr{color:var(--bad)}
#title .vs{display:block;font-weight:700;font-size:54px;margin:14px 0;opacity:.9;letter-spacing:.3em}
#title .tj{display:inline-block;margin-top:30px;padding:16px 40px;border-radius:999px;background:#fff;color:#0b0d12;font-weight:900;font-size:58px;letter-spacing:.06em}
.chip{position:absolute;z-index:21;padding:16px 30px;border-radius:999px;background:rgba(255,255,255,.14);border:2px solid rgba(255,255,255,.55);backdrop-filter:blur(8px);font-weight:800;font-size:40px;white-space:nowrap;box-shadow:0 10px 30px rgba(0,0,0,.25)}
.petal{position:absolute;z-index:19;width:34px;height:24px;border-radius:70% 0 70% 0;background:linear-gradient(135deg,#ffd6e4,#ff9fbf);opacity:.9;box-shadow:0 0 12px rgba(255,180,210,.5)}
/* badges */
.badge{position:absolute;z-index:25;left:0;top:300px;width:1080px;text-align:center}
.badge .pill{display:inline-block;padding:12px 30px;border-radius:999px;font-weight:900;font-size:40px;letter-spacing:.12em;color:#06110a}
.badge.best .pill{background:var(--good)} .badge.bad .pill{background:var(--bad);color:#fff}
.badge .bt{display:block;margin-top:16px;font-weight:900;font-size:76px;line-height:1.02;text-transform:uppercase;text-shadow:0 6px 26px rgba(0,0,0,.6);padding:0 120px}
/* graphics */
.g{position:absolute;z-index:24;left:0;width:1080px;text-align:center}
.big{font-weight:900;font-size:220px;line-height:.9;letter-spacing:-.03em;text-shadow:0 10px 40px rgba(0,0,0,.5)}
.unit{font-weight:900;font-size:64px;letter-spacing:.08em}
.speed{position:absolute;z-index:23;height:6px;border-radius:6px;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.9));}
.row{display:flex;flex-wrap:wrap;justify-content:center;gap:22px;padding:0 140px}
.tag{display:inline-block;padding:18px 32px;border-radius:24px;background:rgba(10,12,18,.62);border:2px solid rgba(255,255,255,.35);font-weight:800;font-size:46px;white-space:nowrap}
.tag.g7{border-color:#ff8a3d}.tag.gl{border-color:#4aa3ff}.tag.gf{border-color:#3ef08a}
.check{display:block;margin:14px auto;width:640px;text-align:left;padding:18px 30px;border-radius:22px;background:rgba(10,12,18,.62);font-weight:800;font-size:48px}
.check b{color:var(--good);margin-right:18px}
.stamp{display:inline-block;padding:16px 34px;border:7px solid var(--bad);border-radius:24px;color:var(--bad);font-weight:900;font-size:66px;letter-spacing:.04em;background:rgba(0,0,0,.35);text-transform:uppercase}
.stamp.ok{border-color:var(--good);color:var(--good)}
.snow{position:absolute;z-index:23;border-radius:50%;background:#fff;opacity:.9}
.card{display:inline-block;padding:36px 50px;border-radius:40px;background:rgba(12,14,20,.78);border:2px solid rgba(255,255,255,.18)}
.room{position:relative;width:380px;height:250px;margin:0 auto;border:8px solid #fff;border-radius:18px}
.bag{position:absolute;left:260px;top:90px;width:170px;height:200px;border-radius:28px;background:var(--accent)}
.bag:before{content:"";position:absolute;left:60px;top:-46px;width:80px;height:50px;border:10px solid var(--accent);border-bottom:none;border-radius:20px 20px 0 0}
.bed{position:absolute;left:20px;top:120px;width:220px;height:100px;border-radius:14px;background:rgba(255,255,255,.85)}
.bubble{display:inline-block;padding:30px 44px;border-radius:40px;background:#fff;color:#0b0d12;font-weight:900;font-size:62px;position:relative}
.bubble.jp{font-family:'Noto Sans JP',sans-serif}
/* captions */
#caps{z-index:30}
.cg{position:absolute;left:120px;top:1050px;width:660px;padding:0;text-align:center;font-weight:900;font-size:64px;line-height:1.1;text-transform:uppercase;opacity:0;visibility:hidden;text-shadow:0 4px 0 rgba(0,0,0,.85),0 0 28px rgba(0,0,0,.6)}
.cg .w{display:inline-block;color:#fff;margin:0 .13em}
.cg .num{color:var(--accent)} .cg .good{color:var(--good)} .cg .bad{color:var(--bad)}
/* end */
#cta{z-index:26}
</style>
</head>
<body>
""")
A(f'<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">')

# videos
for c in clips:
    A(f'<video id="{c["id"]}" class="clip look-{c["look"]}" src="assets/clips/{c["clip"]}.mp4" data-start="{c["start"]}" data-duration="{c["dur"]}" data-media-start="{c["ms"]}" data-track-index="0" muted playsinline></video>')

A('<div id="shade" class="ov clip" data-start="0" data-duration="%s" data-track-index="1"></div>' % TOTAL)
A('<div id="dim" class="ov clip" data-start="0" data-duration="%s" data-track-index="2"></div>' % TOTAL)
A('<div id="goodglow" class="ov clip" data-start="0" data-duration="%s" data-track-index="2"></div>' % TOTAL)
A('<div id="badglow" class="ov clip" data-start="0" data-duration="%s" data-track-index="2"></div>' % TOTAL)
for k in range(12):
    A(f'<div class="spk clip" id="spk{k}" data-start="0" data-duration="{TOTAL}" data-track-index="9"></div>')

# hook text (frame 0)
A(f'<div id="hook" class="clip" data-start="0" data-duration="{TITLE_T}" data-track-index="3"><span class="k1" id="hk1">Jepun tak seindah TikTok?</span><span class="k2" id="hk2">Sampai bergaduh!</span></div>')

# title + floating chips + petals (intro)
INTRO_END = round(ws(15.16) - 0.05, 3)
A(f'<div id="title" class="clip" data-start="{TITLE_T}" data-duration="{round(INTRO_END - TITLE_T, 3)}" data-track-index="4"><div id="tin"><span class="t5 tg" id="tA">5 Best</span><span class="vs" id="tvs">VS</span><span class="t5 tr" id="tB">5 Tak Best</span><span class="tj" id="tJ">DI JEPUN 🇯🇵</span></div></div>')
CHIPS = [("🚄 Shinkansen", 120, 950), ("🍜 Ramen", 600, 980), ("🌸 Sakura", 150, 1080), ("🏪 Konbini", 560, 1110), ("🗻 Fuji", 360, 1200)]
chip_start = round(ws(9.06), 3)
for i, (t, x, y) in enumerate(CHIPS):
    A(f'<div class="chip clip" id="ch{i}" style="left:{x}px;top:{y - 260}px" data-start="{chip_start}" data-duration="{round(INTRO_END - chip_start, 3)}" data-track-index="5">{t}</div>')
petals = []
for i in range(22):
    x = int(rnd() * 1000) + 20
    delay = rnd() * 6
    dur = 5 + rnd() * 4
    sc = 0.6 + rnd() * 0.8
    petals.append((i, x, delay, dur, sc))
    A(f'<div class="petal clip" id="p{i}" style="left:{x}px;top:-60px" data-start="{TITLE_T}" data-duration="{round(INTRO_END - TITLE_T, 3)}" data-track-index="6"></div>')

# badges
for s_ in sec:
    label = ("BEST" if s_["kind"] == "best" else "TAK BEST") + f" #{s_['num']}"
    A(f'<div class="badge {s_["kind"]} clip" id="{s_["id"]}" data-start="{s_["start"]}" data-duration="{s_["dur"]}" data-track-index="7"><span class="ico" id="{s_["id"]}i">{"✓" if s_["kind"] == "best" else "✕"}</span><span class="pill" id="{s_["id"]}p">{label}</span><span class="bt" id="{s_["id"]}t">{s_["title"]}</span></div>')

# --- specials ---
def clipdiv(id_, st, en, top, inner, extra=""):
    A(f'<div class="g clip" id="{id_}" style="top:{top}px" data-start="{round(st, 3)}" data-duration="{round(en - st, 3)}" data-track-index="8"{extra}>{inner}</div>')

T325 = ws(21.30)
clipdiv("g325", T325 - 0.1, ws(23.48), 600, '<div class="big" id="n325">0</div><div class="unit">KM/J</div>')
for i in range(6):
    y = 560 + i * 70
    A(f'<div class="speed clip" id="sp{i}" style="top:{y}px;left:0;width:{300 + i * 37 % 200}px" data-start="{round(T325 - 0.1, 3)}" data-duration="{round(ws(23.48) - T325 + 0.1, 3)}" data-track-index="9"></div>')
clipdiv("gkon", ws(27.10) - 0.1, ws(31.76) - 0.1, 640, '<div class="row"><span class="tag g7" id="k1">7-Eleven</span><span class="tag gl" id="k2">Lawson</span><span class="tag gf" id="k3">FamilyMart</span></div><div style="height:26px"></div><div class="tag" id="k4" style="font-size:40px">🌙 Buka 24 jam</div>')
clipdiv("gsea", ws(35.28) - 0.1, ws(40.68) - 0.1, 620, '<div class="row"><span class="tag" id="s1">🌱 Spring</span><span class="tag" id="s2">🌸 Sakura</span><span class="tag" id="s3">🍁 Autumn</span><span class="tag" id="s4">❄️ Winter</span></div>')
for i in range(36):
    x = int(rnd() * 1060)
    sz = 6 + int(rnd() * 10)
    A(f'<div class="snow clip" id="sn{i}" style="left:{x}px;top:-30px;width:{sz}px;height:{sz}px" data-start="{ws(39.14)}" data-duration="{round(ws(40.68) - ws(39.14), 3)}" data-track-index="9"></div>')
clipdiv("gcln", ws(43.92) - 0.1, ws(49.08) - 0.1, 620, '<div class="check" id="q1"><b>✓</b>Jalan bersih</div><div class="check" id="q2"><b>✓</b>Masyarakat berdisiplin</div><div class="check" id="q3"><b>✓</b>Suasana teratur</div>')
clipdiv("gfood", ws(52.04) - 0.1, ws(57.02) - 0.1, 640, '<div class="row"><span class="tag" id="f1">🍜 Ramen</span><span class="tag" id="f2">🍣 Sushi</span><span class="tag" id="f3">🥩 Wagyu</span><span class="tag" id="f4">🍤 Tempura</span></div>')
clipdiv("gsyu", ws(57.02) - 0.05, ws(60.56) - 0.08, 680, '<div class="stamp ok" id="syu">Syurga Makanan</div>')
# tak best transition card
clipdiv("gbad", ws(60.56) - 0.05, ws(62.12) - 0.06, 640, '<div class="big" style="color:var(--bad)" id="bad5">5</div><div class="unit" style="font-size:96px">TAK BEST</div>')
clipdiv("gstep", ws(63.34) - 0.1, ws(66.64) - 0.1, 620, '<div class="big" id="nstep">0</div><div class="unit">LANGKAH / HARI</div>')
clipdiv("gdes", ws(69.56) - 0.1, ws(73.84) - 0.1, 640, '<div class="bubble jp" id="jp1">新宿？渋谷？</div><div style="height:24px"></div><div class="tag" id="jp2">Destinasi pun susah faham</div>')
clipdiv("gsar", ws(74.82) - 0.05, ws(75.68) - 0.06, 660, '<div class="stamp" id="sar">Macam Ikan Sardin</div>')
clipdiv("ghot", ws(77.04) - 0.1, ws(83.30) - 0.1, 450, '<div class="card" id="hcard"><div class="room" id="room"><div class="bed"></div><div class="bag" id="bag"></div></div><div style="height:40px"></div><div class="unit" style="font-size:52px" id="htx">Beg besar tak muat!</div><div style="height:18px"></div><div class="tag" id="htx2" style="font-size:38px">+1 bilik untuk simpan beg 💸</div></div>')
clipdiv("glang", ws(86.42) - 0.1, ws(90.86) - 0.1, 620, '<div class="bubble jp" id="l1">日本語だけ…</div><div style="height:30px"></div><div class="bubble" id="l2" style="background:var(--accent)">English? 🤷</div>')
clipdiv("gfuji", ws(96.12) - 0.1, ws(98.06) - 0.06, 640, '<div class="tag" id="fj" style="font-size:54px">📸 Mount Fuji = berebut!</div>')
clipdiv("gdeer", ws(98.06) - 0.04, ws(101.12) - 0.08, 660, '<div class="stamp" id="ger">Sampai Bergaduh</div>')
# outro
clipdiv("gok", ws(103.74) - 0.1, ws(108.96) - 0.1, 600, '<div class="stamp ok" id="okb">Tetap Berbaloi ✈️</div><div style="height:36px"></div><div class="tag" id="ok2">Pergi sekali → nak pergi lagi</div>')
A(f'<div id="cta" class="g clip" style="top:560px" data-start="{round(ws(108.96) - 0.05, 3)}" data-duration="{round(TOTAL - ws(108.96) + 0.05, 3)}" data-track-index="8"><div class="bubble" id="ctab">💬 Best &amp; tak best<br/>korang di Jepun?</div><div style="height:40px"></div><div class="stamp ok" id="ctac" style="font-size:72px">Komen kat bawah 👇</div></div>')

# captions host
A(f'<div id="caps" class="ov clip" data-start="0" data-duration="{TOTAL}" data-track-index="10" data-track-kind="captions">')
o.extend(cap_html)
A('</div>')
A(f'<div id="flash" class="ov clip" data-start="0" data-duration="{TOTAL}" data-track-index="11"></div>')
A(f'<div id="redflash" class="ov clip" data-start="0" data-duration="{TOTAL}" data-track-index="11"></div>')

# audio
A(f'<audio id="vo" src="assets/audio/voice.wav" data-start="0" data-duration="{VO_LEN}" data-volume="1" data-track-index="20"></audio>')
for i, (n, st, v) in enumerate(sfx):
    A(f'<audio id="sfx{i}" src="assets/sfx/{n}.mp3" data-start="{st}" data-duration="{min(SLEN[n], round(TOTAL - st, 3))}" data-volume="{v}" data-track-index="21"></audio>')
A('</div>')

# ---------- timeline JS ----------
js = []
J = js.append
J("const tl = gsap.timeline({ paused: true });")
J("function cg(s,a,b){tl.fromTo(s,{opacity:0,visibility:'visible',y:24,scale:.92},{opacity:1,y:0,scale:1,duration:.14,ease:'back.out(2.2)'},a);tl.to(s,{opacity:0,duration:.08,ease:'power2.in'},b-.08);tl.set(s,{opacity:0,visibility:'hidden'},b);}")
J("function kw(s,a,b){tl.fromTo(s,{scale:1},{scale:1.13,duration:.08,ease:'power2.out'},a);tl.to(s,{scale:1,duration:.12,ease:'power2.inOut'},Math.max(a+.08,b-.04));}")
J("function flash(t,o){tl.fromTo('#flash',{opacity:0},{opacity:o||.75,duration:.04},t);tl.to('#flash',{opacity:0,duration:.22,ease:'power2.out'},t+.04);}")
J("function pop(s,t){tl.fromTo(s,{opacity:0,scale:.4,y:30},{opacity:1,scale:1,y:0,duration:.32,ease:'back.out(2.4)'},t);}")
J("function out(s,t){tl.to(s,{opacity:0,scale:.85,duration:.16,ease:'power2.in'},t-.16);}")
J("function bob(s,t0,t1,amp,per,ph){const n=Math.max(1,Math.floor((t1-t0)/per));tl.fromTo(s,{y:-amp},{y:amp,duration:per/2,ease:'sine.inOut',yoyo:true,repeat:n*2-1},t0+ph);}")

# video motion: ken burns + punch-in on each cut
for i, c in enumerate(clips):
    s0, d = c["start"], c["dur"]
    zin = i % 2 == 0
    ox = [50, 40, 60, 50][i % 4]
    J(f"tl.fromTo('#{c['id']}',{{scale:{1.16 if zin else 1.04},transformOrigin:'{ox}% 45%'}},{{scale:{1.04 if zin else 1.14},duration:{d},ease:'none'}},{s0});")
# hook: shaky push on teaser
J("tl.fromTo('#hk1',{opacity:0,y:-30},{opacity:1,y:0,duration:.3,ease:'power3.out'},0.0);")
J(f"tl.fromTo('#hk2',{{opacity:0,scale:2.2}},{{opacity:1,scale:1,duration:.22,ease:'expo.out'}},{ws(99.20,'teaser')-0.03});")
J(f"tl.to('#hook',{{x:8,duration:.04,yoyo:true,repeat:5,ease:'none'}},{ws(99.20,'teaser')});")
# title smash + float
J(f"flash({TITLE_T},.9);")
J(f"tl.to('#dim',{{opacity:1,duration:.15}},{TITLE_T});tl.to('#dim',{{opacity:.0,duration:.4}},{MAIN0});")
J(f"tl.fromTo('#tA',{{opacity:0,scale:2.6}},{{opacity:1,scale:1,duration:.3,ease:'expo.out'}},{TITLE_T});")
J(f"tl.fromTo('#tvs',{{opacity:0}},{{opacity:.9,duration:.2}},{TITLE_T+0.18});")
J(f"tl.fromTo('#tB',{{opacity:0,scale:2.6}},{{opacity:1,scale:1,duration:.3,ease:'expo.out'}},{TITLE_T+0.28});")
J(f"tl.fromTo('#tJ',{{opacity:0,y:40}},{{opacity:1,y:0,duration:.35,ease:'back.out(2)'}},{TITLE_T+0.5});")
# title floats up to the top & keeps bobbing through the intro
J(f"tl.to('#title',{{y:-250,scale:.62,duration:.6,ease:'power3.inOut'}},{MAIN0+0.1});")
J(f"bob('#tin',{TITLE_T+0.6},{INTRO_END},12,2.4,0);")
J(f"tl.fromTo('#tin',{{rotation:-1.5}},{{rotation:1.5,duration:1.7,ease:'sine.inOut',yoyo:true,repeat:{max(1,int((INTRO_END-TITLE_T)/1.7))}}},{TITLE_T+0.6});")
J(f"out('#title',{INTRO_END});")
for i in range(len(CHIPS)):
    t = round(chip_start + i * 0.32, 3)
    J(f"pop('#ch{i}',{t});bob('#ch{i}',{t+0.32},{INTRO_END},{14 + i * 3},{2.0 + i * 0.35},0);out('#ch{i}',{INTRO_END});")
for (i, x, delay, dur, sc) in petals:
    t0 = TITLE_T + delay * 0.4
    J(f"tl.fromTo('#p{i}',{{y:-40,x:0,rotation:0,scale:{sc:.2f},opacity:0}},{{y:2050,x:{int((rnd()-0.5)*260)},rotation:{int(200+rnd()*400)},opacity:.9,duration:{dur:.2f},ease:'none'}},{t0:.3f});")
# badges
for s_ in sec:
    st, en = s_["start"], s_["start"] + s_["dur"]
    if s_["kind"] == "best":
        J(f"flash({st},.5);")
        J(f"tl.fromTo('#goodglow',{{opacity:0}},{{opacity:1,duration:.12}},{st});tl.to('#goodglow',{{opacity:.4,duration:.8,ease:'power2.out'}},{st+0.12});tl.to('#goodglow',{{opacity:0,duration:.25}},{en-0.25});")
        J(f"tl.fromTo('#{s_['id']}i',{{opacity:0,scale:0,rotation:-120}},{{opacity:1,scale:1,rotation:0,duration:.45,ease:'back.out(3)'}},{st+0.08});")
        J(f"tl.fromTo('#{s_['id']}t',{{scale:1}},{{scale:1.06,duration:.18,yoyo:true,repeat:1,ease:'sine.inOut'}},{st+0.45});")
        for k in range(12):
            a = 2 * math.pi * k / 12
            r = 220 + (k % 3) * 60
            J(f"tl.fromTo('#spk{k}',{{x:0,y:0,scale:1.2,opacity:1}},{{x:{int(r*math.cos(a))},y:{int(r*math.sin(a)*0.6)},scale:.2,opacity:0,duration:.7,ease:'power3.out'}},{st+0.2});")
    else:
        J(f"tl.fromTo('#redflash',{{opacity:0}},{{opacity:.5,duration:.04}},{st});tl.to('#redflash',{{opacity:0,duration:.3}},{st+0.04});")
        J(f"tl.fromTo('#badglow',{{opacity:0}},{{opacity:1,duration:.1}},{st});tl.to('#badglow',{{opacity:.5,duration:.9,ease:'power2.out'}},{st+0.1});tl.to('#badglow',{{opacity:0,duration:.25}},{en-0.25});")
        J(f"tl.fromTo('#{s_['id']}i',{{opacity:0,scale:2.6}},{{opacity:1,scale:1,duration:.22,ease:'expo.out'}},{st+0.06});tl.to('#{s_['id']}i',{{rotation:14,duration:.05,yoyo:true,repeat:5,ease:'none'}},{st+0.3});")
        J(f"tl.to('#{s_['id']}',{{x:16,duration:.035,yoyo:true,repeat:7,ease:'none'}},{st+0.12});")
        J(f"tl.set('#{s_['id']}t',{{textShadow:'-6px 0 rgba(255,0,60,.9),6px 0 rgba(0,220,255,.9)'}},{st+0.1});tl.set('#{s_['id']}t',{{textShadow:'4px 0 rgba(255,0,60,.9),-4px 0 rgba(0,220,255,.9)'}},{st+0.2});tl.set('#{s_['id']}t',{{textShadow:'0 6px 26px rgba(0,0,0,.6)'}},{st+0.36});")
        vid = [c for c in clips if c["start"] <= st + 0.05 < c["start"] + c["dur"]]
        if vid:
            J(f"tl.to('#{vid[0]['id']}',{{x:22,y:-10,duration:.04,yoyo:true,repeat:7,ease:'none'}},{st+0.1});")
    J(f"tl.fromTo('#{s_['id']}p',{{opacity:0,scale:.3}},{{opacity:1,scale:1,duration:.3,ease:'back.out(2.6)'}},{st});")
    J(f"tl.fromTo('#{s_['id']}t',{{opacity:0,y:50}},{{opacity:1,y:0,duration:.35,ease:'power3.out'}},{st+0.1});")
    J(f"bob('#{s_['id']}p',{st+0.35},{en-0.2},5,2.2,0);")
    J(f"out('#{s_['id']}',{en});")
# specials
J(f"tl.fromTo('#g325',{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.3,ease:'back.out(2)'}},{T325-0.1});")
J(f"const n325={{v:0}};tl.to(n325,{{v:325,duration:.95,ease:'power3.out',onUpdate:()=>{{document.querySelector('#n325').textContent=Math.round(n325.v)}}}},{T325});")
J(f"out('#g325',{ws(23.48)});")
for i in range(6):
    J(f"tl.fromTo('#sp{i}',{{x:-700}},{{x:1400,duration:{0.45 + i*0.07:.2f},ease:'none',repeat:{int((ws(23.48)-T325)/0.6)}}},{T325 - 0.1 + i*0.05:.3f});")
for j, t in zip((1, 2, 3), (27.10, 27.80, 28.28)):
    J(f"pop('#k{j}',{ws(t)});")
J(f"pop('#k4',{ws(29.08)});out('#gkon',{ws(31.76)-0.1});")
for j, t in zip((1, 2, 3, 4), (35.28, 36.00, 36.82, 39.14)):
    J(f"pop('#s{j}',{ws(t)});")
J(f"out('#gsea',{ws(40.68)-0.1});")
for i in range(36):
    J(f"tl.fromTo('#sn{i}',{{y:-30,x:0}},{{y:{1500 + int(rnd()*500)},x:{int((rnd()-0.5)*120)},duration:{1.3 + rnd()*0.6:.2f},ease:'none'}},{ws(39.14) + rnd()*0.3:.3f});")
for j, t in zip((1, 2, 3), (43.92, 45.06, 46.32)):
    J(f"tl.fromTo('#q{j}',{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.3,ease:'back.out(2)'}},{ws(t)});")
J(f"out('#gcln',{ws(49.08)-0.1});")
for j, t in zip((1, 2, 3, 4), (52.04, 53.00, 53.58, 54.12)):
    J(f"pop('#f{j}',{ws(t)});")
J(f"out('#gfood',{ws(57.02)-0.1});")
J(f"tl.fromTo('#syu',{{opacity:0,scale:2.4,rotation:-8}},{{opacity:1,scale:1,rotation:-4,duration:.25,ease:'expo.out'}},{ws(57.18)});bob('#syu',{ws(57.18)+0.3},{ws(60.56)-0.2},6,1.6,0);out('#gsyu',{ws(60.56)-0.08});")
# tak best transition
tb = ws(60.56)
J(f"tl.fromTo('#redflash',{{opacity:0}},{{opacity:.55,duration:.05}},{tb});tl.to('#redflash',{{opacity:0,duration:.35}},{tb+0.05});")
J(f"tl.to('#dim',{{opacity:1,duration:.1}},{tb});tl.to('#dim',{{opacity:0,duration:.3}},{ws(62.12)-0.2});")
J(f"tl.fromTo('#bad5',{{opacity:0,scale:3}},{{opacity:1,scale:1,duration:.3,ease:'expo.out'}},{tb});tl.to('#gbad',{{x:10,duration:.04,yoyo:true,repeat:5}},{tb+0.05});out('#gbad',{ws(62.12)-0.06});")
J(f"tl.fromTo('#gstep',{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.3,ease:'back.out(2)'}},{ws(63.34)-0.1});")
J(f"const nst={{v:0}};tl.to(nst,{{v:15000,duration:1.0,ease:'power2.out',onUpdate:()=>{{document.querySelector('#nstep').textContent=Math.round(nst.v).toLocaleString('en-US')}}}},{ws(63.44)});out('#gstep',{ws(66.64)-0.1});")
J(f"pop('#jp1',{ws(69.56)});pop('#jp2',{ws(70.14)});bob('#jp1',{ws(69.56)+0.3},{ws(73.84)-0.2},8,1.8,0);out('#gdes',{ws(73.84)-0.1});")
J(f"tl.fromTo('#sar',{{opacity:0,scale:2.6,rotation:6}},{{opacity:1,scale:1,rotation:3,duration:.22,ease:'expo.out'}},{ws(75.26)-0.03});out('#gsar',{ws(75.68)-0.06});")
J(f"tl.to('#dim',{{opacity:.8,duration:.3}},{ws(77.04)-0.1});tl.to('#dim',{{opacity:0,duration:.3}},{ws(83.30)-0.3});")
J(f"pop('#hcard',{ws(77.04)-0.1});tl.fromTo('#bag',{{x:0}},{{x:-40,duration:.12,yoyo:true,repeat:7,ease:'power1.inOut'}},{ws(77.80)});tl.fromTo('#room',{{scale:1}},{{scale:.82,duration:1.2,ease:'power2.inOut'}},{ws(77.20)});")
J(f"pop('#htx',{ws(77.80)});pop('#htx2',{ws(80.30)});out('#ghot',{ws(83.30)-0.1});")
J(f"pop('#l1',{ws(86.42)});pop('#l2',{ws(88.50)});bob('#l2',{ws(88.5)+0.3},{ws(90.86)-0.2},8,1.6,0);out('#glang',{ws(90.86)-0.1});")
J(f"pop('#fj',{ws(96.12)});out('#gfuji',{ws(98.06)-0.06});")
J(f"tl.fromTo('#ger',{{opacity:0,scale:2.6,rotation:-6}},{{opacity:1,scale:1,rotation:-3,duration:.22,ease:'expo.out'}},{ws(99.20)-0.03});tl.to('#gdeer',{{x:10,duration:.04,yoyo:true,repeat:5}},{ws(99.20)});out('#gdeer',{ws(101.12)-0.08});")
J(f"flash({ws(101.12)-0.04},.6);")
J(f"tl.fromTo('#okb',{{opacity:0,scale:2.4}},{{opacity:1,scale:1,duration:.25,ease:'expo.out'}},{ws(103.74)});pop('#ok2',{ws(106.38)});bob('#okb',{ws(103.74)+0.3},{ws(108.96)-0.3},8,2,0);out('#gok',{ws(108.96)-0.1});")
J(f"flash({ws(108.96)-0.04},.5);pop('#ctab',{ws(108.96)+0.2});pop('#ctac',{ws(115.10)});bob('#ctab',{ws(108.96)+0.5},{TOTAL-0.1},10,2.2,0);bob('#ctac',{ws(115.1)+0.3},{TOTAL-0.1},8,1.2,0);")
J(f"tl.to('#flash',{{opacity:0,duration:.01}},{TOTAL-0.02});")
js.extend(cap_js)
J('window.__timelines = window.__timelines || {};')
J('window.__timelines["main"] = tl;')
J('tl.seek(0);')
A("<script>\n" + "\n".join(js) + "\n</script>\n</body>\n</html>\n")
open(f"{P}/index.html", "w").write("\n".join(o))
json.dump(dict(total=TOTAL, clips=clips, sections=sec, sfx=sfx), open(f"{S}/work/plan.json", "w"), indent=1)
print("TOTAL", TOTAL, "clips", len(clips), "caption groups", len(groups), "sfx", len(sfx))
