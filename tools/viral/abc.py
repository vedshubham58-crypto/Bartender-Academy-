import sys, json
sys.path.insert(0, "/tmp/edit")
from lib import *
src, stats_p, out, work = sys.argv[1:5]
drink_title = sys.argv[5]           # e.g. "MOJITO"
reveal1, reveal2 = sys.argv[6], sys.argv[7]  # answer lines
music = sys.argv[8]
st = json.load(open(stats_p))
ans = st["answer"] or "B"
abc = [e["at"] for e in st["events"] if e["kind"] == "abc"]
marks = [e for e in st["events"] if e["kind"] == "mark"]
c = Cut(work)
GOLD = "0xFFC93C"
COLS = ["0x35D0FF", "0xFF4FA3", "0xFFD23C"]
TITLE = "Boldonse-Regular.ttf"
# glass crop at the close-up (camera pushes in; this fits from +0.6 s to +2.2 s)
GX, GY, GW, GH = 440, 380, 400, 1200
def cols_graph(t0, dur, speed, dim=None):
    """three close-ups side by side, 360x1080 each, on a dark background"""
    ins = []
    g = f"color=c=0x0d0a14:s={W}x{H}:r=30:d={dur:.2f}[bg];"
    for i in range(3):
        a = abc[i] + t0
        eq = ""
        if dim and "ABC"[i] != ans:
            eq = ",hue=s=0,eq=brightness=-0.25"
        g += (f"[0:v]trim=start={a:.3f}:duration={dur*speed:.3f},setpts=(PTS-STARTPTS)/{speed},"
              f"crop={GW}:{GH}:{GX}:{GY},scale=352:1056{eq}[c{i}];")
    g += "[bg][c0]overlay=6:430[x0];[x0][c1]overlay=364:430[x1];[x1][c2]overlay=722:430[base]"
    return g
def badges(enable=""):
    out = []
    for i, L in enumerate("ABC"):
        x = 6 + i * 358
        out.append(f"drawbox=x={x+126}:y=1510:w=100:h=100:color={COLS[i]}:t=fill" + (f":enable='{enable}'" if enable else ""))
        out.append(c.txt(L, 76, "black", f"{x+176}-text_w/2", 1515, TITLE, enable, border=0))
    return out
# 1) hook: the three glasses, the question (3.0 s)
hook = [c.txt("ONLY ONE IS", 64, "white", "(w-text_w)/2", 150, TITLE),
        c.txt(f"A REAL {drink_title}", 64 if len(drink_title) < 9 else 52, GOLD, "(w-text_w)/2", 255, TITLE),
        c.txt("COMMENT A, B OR C", 54, "white", "(w-text_w)/2", 1690, "BigShoulders-Bold.ttf")] + badges()
c.fx("boom", 0.0, 0.9); c.fx("whoosh", 0.05, 0.5)
c.seg(src, 0, 3.0, graph=cols_graph(0.5, 3.0, 0.55), post=hook)
# 2) making montage: three quick, clean pour shots (hand on the bottle the whole time)
cuts = [float(x) for x in sys.argv[9].split(",")]
for k, a in enumerate(cuts):
    t0 = c.t
    c.fx("whoosh", t0, 0.5); c.fx("pop", t0 + 0.02, 0.6)
    post = [c.txt("3 MOJITOS.", 92, "white", "(w-text_w)/2", 150, TITLE),
            c.txt("2 ARE WRONG.", 92, "0xFF4F4F", "(w-text_w)/2", 270, TITLE)]
    c.seg(src, a, 0.42, speed=0.9, crop=(1100, 1955, 90, 40), post=post)
# 3) countdown on the three glasses
t0 = c.t
cd = [c.txt("LOCK IN", 64, "white", "(w-text_w)/2", 150, TITLE),
      c.txt("YOUR ANSWER", 64, GOLD, "(w-text_w)/2", 255, TITLE)] + badges()
for k, n in enumerate("321"):
    cd.append(c.txt(n, 260, "white", "(w-text_w)/2", 800, TITLE, f"between(t,{k*0.8:.2f},{k*0.8+0.78:.2f})", border=12))
    c.fx("tick", t0 + k * 0.8, 0.8); c.fx("heartbeat", t0 + k * 0.8, 0.9)
c.seg(src, 0, 2.4, graph=cols_graph(1.0, 2.4, 0.6), post=cd)
# 4) reveal
t0 = c.t
ai = "ABC".index(ans)
rv = badges() + [c.txt("THE ANSWER IS", 60, "white", "(w-text_w)/2", 150, TITLE),
                 c.txt(ans, 110, "0x3CFF7A", "(w-text_w)/2", 240, TITLE)]
for i in range(3):
    x = 6 + i * 358
    if i == ai:
        rv.append(f"drawbox=x={x}:y=430:w=352:h=1056:color=0x3CFF7A:t=10")
    else:
        rv.append(c.txt("X", 300, "0xFF3B3B", f"{x+176}-text_w/2", 760, "BigShoulders-Bold.ttf", border=10))
rv.append(c.txt(reveal1, 46, "white", "(w-text_w)/2", 1640, "BigShoulders-Bold.ttf"))
rv.append(c.txt(reveal2, 40, GOLD, "(w-text_w)/2", 1715, "BigShoulders-Bold.ttf"))
c.fx("buzzer", t0 + 0.05, 0.45); c.fx("ding", t0 + 0.1, 0.9); c.fx("boom", t0, 0.6)
c.seg(src, 0, 3.6, graph=cols_graph(0.9, 3.6, 0.55, dim=True), post=rv)
# 5) end card on the right drink, blurred
t0 = c.t
a = abc[ai] + 0.3
end = [c.txt("BARTENDER:", 92, "white", "(w-text_w)/2", 560, TITLE),
       c.txt("COCKTAIL ACADEMY", 74, GOLD, "(w-text_w)/2", 690, TITLE),
       c.txt("Coming soon on Google Play", 58, "white", "(w-text_w)/2", 1180, "Outfit-Bold.ttf"),
       c.txt("Got it right? Tell us below", 50, "white", "(w-text_w)/2", 1270, "Outfit-Bold.ttf"),
       c.txt("18+ only. Drink responsibly.", 40, "white", "(w-text_w)/2", 1740, "Outfit-Regular.ttf")]
c.fx("whoosh", t0, 0.5)
c.seg(src, a, 2.8, speed=0.9, crop=(1100, 1955, 90, 40), pre="boxblur=18:2,eq=brightness=-0.3", post=end)
total = c.render(out, music=music, music_start=6, music_vol=0.55)
print("total", total)
