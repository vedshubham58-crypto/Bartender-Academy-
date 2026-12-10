import sys, json
sys.path.insert(0, "/tmp/edit")
from lib import *
src, stats_p, out, work, drink, music = sys.argv[1:7]
st = json.load(open(stats_p))
ev = st["events"]
marks = [e for e in ev if e["kind"] == "mark"]
react = [e for e in ev if e["kind"] == "react"][0]
serve = react["at"] - 1.15
t_go = marks[0]["at"]           # the glass: the clock starts
SP = 1.35
S0 = t_go - 0.25                # footage start of the run
c = Cut(work)
MONO = "GeistMono-Bold.ttf"
NEON = "0x39FF88"
GOLD = "0xFFC93C"
CROP = (1100, 1955, 90, 40)
# splits: what each step is called on the board
recipe_srcs = {"tequila": "TEQUILA", "triple_sec": "TRIPLE SEC", "lime": "LIME", "white_rum": "RUM", "sugar": "SUGAR",
               "vodka": "VODKA", "gin": "GIN"}
names = {"glass": "GLASS", "rim": "SALT RIM", "ice": "ICE", "shake": "SHAKE", "strain": "STRAIN", "garnish": "GARNISH",
         "muddle": "MUDDLE", "stir": "STIR", "top": "TOP UP", "dash": "BITTERS", "flame": "FLAME"}
pours = sys.argv[7].split(",") if len(sys.argv) > 7 else []
splits = []
pi = 0
for i, m in enumerate(marks):
    end = marks[i + 1]["at"] if i + 1 < len(marks) else serve
    if m["text"] == "pour":
        label = recipe_srcs.get(pours[pi], pours[pi].upper()) if pi < len(pours) else "POUR"; pi += 1
    else:
        label = names.get(m["text"], m["text"].upper())
    if m["text"] == "glass":
        continue  # glass + rim are one split (the rim follows at once)
    splits.append((label, end))
final = serve - t_go
def clock(offset, speed):
    # game seconds on screen = (t * speed + offset), never below zero, frozen at the final time
    g = f"min(max(0,t*{speed}+{offset:.3f}),{final:.3f})"
    return f"%{{eif:trunc({g}):d:2}}.%{{eif:mod(trunc({g}*100),100):d:2}}"
# 1) hook: 1.4 s, clock at zero, the dare
post = [f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.35:t=fill",
        c.txt(f"{drink.upper()}", 120, "white", "(w-text_w)/2", 520, "Boldonse-Regular.ttf"),
        c.txt("SPEEDRUN", 150, NEON, "(w-text_w)/2", 690, "Boldonse-Regular.ttf"),
        c.txt("00.00", 170, "white", "(w-text_w)/2", 1000, MONO),
        c.txt("Can you beat it?", 64, "white", "(w-text_w)/2", 1260, "Outfit-Bold.ttf")]
c.fx("riser", 0.0, 0.5); c.fx("boom", 1.35, 1.0)
c.seg(src, S0, 1.4, speed=1.0, crop=CROP, pre="eq=saturation=0.6", post=post)
# 2) the run, sped up, with the clock and the splits
run_len = (serve - S0) / SP
t_run = c.t
p = [f"drawbox=x=(iw-520)/2:y=90:w=540:h=180:color=black@0.88:t=fill",
     c.txt(clock(S0 - t_go, SP), 150, "white", "(w-text_w)/2", 100, MONO),
     c.txt("GO!", 200, NEON, "(w-text_w)/2", 760, "Boldonse-Regular.ttf", "lt(t,0.5)", border=10)]
y = 330
for k, (label, at) in enumerate(splits):
    o = (at - S0) / SP
    g = at - t_go
    en = f"gte(t,{o:.2f})"
    p.append(f"drawbox=x=30:y={y-8}:w=500:h=72:color=black@0.8:t=fill:enable='{en}'")
    p.append(c.txt(label, 46, "white", "48", y, MONO, en, border=0))
    p.append(c.txt(f"{g:5.2f}", 46, NEON, "530-text_w-18", y, MONO, en, border=0))
    c.fx("tick", t_run + o, 0.5)
    y += 80
c.seg(src, S0, run_len, speed=SP, crop=CROP, post=p)
# 3) finish: the clock stops, the secret Legendary Serve
t_fin = c.t
f = [f"drawbox=x=(iw-620)/2:y=90:w=620:h=190:color=black@0.6:t=fill",
     c.txt(f"{final:05.2f}", 170, GOLD, "(w-text_w)/2", 95, MONO),
     c.txt("SECRET LEGENDARY", 70, GOLD, "(w-text_w)/2", 1420, "Boldonse-Regular.ttf", "gte(t,0.3)"),
     c.txt("SERVE UNLOCKED", 70, "white", "(w-text_w)/2", 1520, "Boldonse-Regular.ttf", "gte(t,0.3)")]
c.fx("ding", t_fin, 1.0); c.fx("boom", t_fin + 0.45, 0.9)
fin_len = 2.0
c.seg(src, react["at"] + 0.05, fin_len, speed=0.45, crop=(1280, 2274, 0, 0), post=f)
# 4) end card
e = [c.txt(f"BEAT {final:.2f} SECONDS?", 64, NEON, "(w-text_w)/2", 470, "Boldonse-Regular.ttf"),
     c.txt("Comment your time", 60, "white", "(w-text_w)/2", 590, "Outfit-Bold.ttf"),
     c.txt("BARTENDER:", 92, "white", "(w-text_w)/2", 820, "Boldonse-Regular.ttf"),
     c.txt("COCKTAIL ACADEMY", 74, GOLD, "(w-text_w)/2", 950, "Boldonse-Regular.ttf"),
     c.txt("Coming soon on Google Play", 58, "white", "(w-text_w)/2", 1300, "Outfit-Bold.ttf"),
     c.txt("18+ only. Drink responsibly.", 40, "white", "(w-text_w)/2", 1740, "Outfit-Regular.ttf")]
c.fx("whoosh", c.t, 0.5)
c.seg(src, react["at"] + 0.5, 2.8, speed=0.6, crop=CROP, pre="boxblur=18:2,eq=brightness=-0.35", post=e)
ga = [(src, S0, run_len, SP, t_run, 0.9), (src, react["at"] + 0.05, fin_len, 0.5, t_fin, 0.8)]
total = c.render(out, music=music, music_start=10, music_vol=0.5, game_audio=ga)
print("total", total, "final", final, splits)
