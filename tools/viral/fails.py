import sys, json
sys.path.insert(0, "/tmp/edit")
from lib import *
src, stats_p, out, work, music = sys.argv[1:6]
T = json.loads(sys.argv[6])  # hand-picked moments: d1/d2/d3 = making windows, r1/r2/r3 = reactions
st = json.load(open(stats_p))
c = Cut(work)
MEME = "BigShoulders-Bold.ttf"
CROP = (1100, 1955, 90, 40)
FULL = (1280, 2274, 0, 0)
RED, GREEN, GOLD = "0xFF3B3B", "0x7CFF4F", "0xFFC93C"
def meme(top, size=96, y=150, color="white", en=""):
    lines = top.split("\n")
    return [c.txt(l, size, color, "(w-text_w)/2", y + i * int(size * 1.08), MEME, en, border=9) for i, l in enumerate(lines)]
def punch(dur, z0=1.0, z1=1.25):
    # crash zoom: scale up over the shot, keep the centre
    return f"zoompan=z='{z0}+({z1}-{z0})*min(on/({dur}*30*0.25),1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30"
# 1) hook: the steam, crash zoom, the promise
r1 = T["r1"]
c.fx("scratch", 0.0, 0.7); c.fx("boom", 0.05, 0.9)
c.seg(src, r1 + 0.6, 1.8, speed=0.6, crop=FULL, pre=punch(1.8, 1.0, 1.35),
      post=meme("I TRIED TO BE THE\nWORST BARTENDER\nEVER", 104, 140))
# 2) guest 1, way too much vodka
t = c.t; c.fx("whoosh", t, 0.6)
c.seg(src, T["d1"][0], 1.8, speed=(T["d1"][1] - T["d1"][0]) / 1.8, crop=CROP,
      post=meme("GUEST: \"COSMOPOLITAN,\nPLEASE\"", 80, 150) +
           meme("ME: A LITTLE MORE VODKA...", 64, 1600, GOLD, "gte(t,0.4)"))
# 3) reaction 1
t = c.t; c.fx("honk", t + 0.2, 0.5); c.fx("boom", t, 0.6)
c.seg(src, r1, 2.4, speed=0.8, crop=FULL, pre=punch(2.4, 1.0, 1.15),
      post=meme("TOO STRONG", 120, 150, RED) + meme("EARS. STEAMING.", 84, 1620, "white", "gte(t,0.8)"))
# 4) guest 2, barely any tequila
t = c.t; c.fx("whoosh", t, 0.6)
c.seg(src, T["d2"][0], 1.6, speed=(T["d2"][1] - T["d2"][0]) / 1.6, crop=CROP,
      post=meme("ROUND 2:", 90, 150, GOLD) + meme("BARELY ANY TEQUILA", 80, 250))
# 5) reaction 2
t = c.t; c.fx("buzzer", t + 0.3, 0.5)
c.seg(src, T["r2"], 2.4, speed=0.8, crop=FULL, pre=punch(2.4, 1.0, 1.15),
      post=meme("ONE SIP.", 120, 150, GREEN) + meme("DONE.", 120, 280, "white", "gte(t,0.9)"))
# 6) fine, properly
t = c.t; c.fx("whoosh", t, 0.6); c.fx("riser", t + 0.2, 0.6)
c.seg(src, T["d3"][0], 1.5, speed=(T["d3"][1] - T["d3"][0]) / 1.5, crop=CROP,
      post=meme("OK FINE.\nLET'S DO IT RIGHT", 88, 150))
# 7) secret ending
t = c.t; c.fx("boom", t, 1.0); c.fx("ding", t + 0.1, 0.9)
c.seg(src, T["r3"], 2.4, speed=0.45, crop=FULL,
      post=meme("SECRET ENDING\nUNLOCKED", 100, 150, GOLD))
# 8) end card
e = [c.txt("Which drink would you send back?", 52, "white", "(w-text_w)/2", 520, "Outfit-Bold.ttf"),
     c.txt("BARTENDER:", 92, "white", "(w-text_w)/2", 760, "Boldonse-Regular.ttf"),
     c.txt("COCKTAIL ACADEMY", 74, GOLD, "(w-text_w)/2", 890, "Boldonse-Regular.ttf"),
     c.txt("Coming soon on Google Play", 58, "white", "(w-text_w)/2", 1250, "Outfit-Bold.ttf"),
     c.txt("18+ only. Drink responsibly.", 40, "white", "(w-text_w)/2", 1740, "Outfit-Regular.ttf")]
c.fx("whoosh", c.t, 0.5)
c.seg(src, T["r3"] + 0.5, 2.8, speed=0.6, crop=CROP, pre="boxblur=18:2,eq=brightness=-0.35", post=e)
print("total", c.render(out, music=music, music_start=4, music_vol=0.6))
