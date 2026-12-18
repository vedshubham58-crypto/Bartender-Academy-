import sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
from lib import *
R = "/tmp/r3/"
V = [("rooftop", "ROOFTOP BAR", "0x35D0FF"), ("beach", "BEACH SHACK", "0xFFD23C"),
     ("hotel", "GRAND HOTEL", "0xFF4FA3"), ("speakeasy", "THE HIDDEN DOOR", "0x3CFF7A")]
WIDE = (1100, 1955, 90, 40)
CLOSE = float(sys.argv[1]) if len(sys.argv) > 1 else 18.3
c = Cut("/tmp/r3/work")
GOLD = "0xFFC93C"; T = "Boldonse-Regular.ttf"; B = "BigShoulders-Bold.ttf"
def grid(at, speed=1.0, crop=WIDE):
    g = ""
    for i in range(4):
        g += (f"[{i}:v]trim=start={at:.2f}:duration=4,setpts=(PTS-STARTPTS)/{speed},crop={crop[0]}:{crop[1]}:{crop[2]}:{crop[3]},"
              f"scale=536:956,pad=540:960:2:2:color=0x0d0a14[g{i}];")
    return g + "[g0][g1][g2][g3]xstack=inputs=4:layout=0_0|540_0|0_960|540_960[base]"
srcs = [R + v + ".avi" for v, _, _ in V]
def nums():
    out = []
    for i, (_, name, col) in enumerate(V):
        x, y = (i % 2) * 540, (i // 2) * 960
        out.append(f"drawbox=x={x+20}:y={y+(30 if i<2 else 820)}:w=110:h=110:color={col}:t=fill")
        out.append(c.txt(str(i + 1), 80, "black", f"{x+75}-text_w/2", y + (38 if i<2 else 828), T, border=0))
    return out
# 1) hook: 4 bars at once
hook = nums() + [f"drawbox=x=0:y=760:w=1080:h=400:color=0x0d0a14@0.82:t=fill",
    c.txt("WHICH BAR WOULD", 70, "white", "(w-text_w)/2", 800, T),
    c.txt("YOU WORK AT?", 70, GOLD, "(w-text_w)/2", 920, T),
    c.txt("COMMENT 1, 2, 3 OR 4", 54, "white", "(w-text_w)/2", 1060, B)]
c.fx("boom", 0.0, 0.9); c.fx("whoosh", 0.05, 0.5)
c.seg(srcs[0], 0, 2.6, graph=grid(1.0, 0.6), post=hook, extra_inputs=srcs[1:])
# 2) each bar: the room, then the same Margarita served there
for i, (v, name, col) in enumerate(V):
    post = [f"drawbox=x=40:y=120:w=150:h=150:color={col}:t=fill",
            c.txt(str(i + 1), 110, "black", "115-text_w/2", 128, T, border=0),
            c.txt(name, 64, "white", 220, 160, T)]
    c.fx("whoosh", c.t, 0.6); c.fx("pop", c.t + 0.05, 0.5)
    c.seg(R + v + ".avi", 1.0, 1.4, crop=WIDE, post=post)
    c.seg(R + v + ".avi", CLOSE, 1.1, speed=0.8, crop=(700, 1244, 290, 380), post=post)
# 3) vote: all four drinks
vote = nums() + [f"drawbox=x=0:y=800:w=1080:h=320:color=0x0d0a14@0.82:t=fill",
    c.txt("SAME DRINK. 4 BARS.", 64, "white", "(w-text_w)/2", 830, T),
    c.txt("PICK YOURS BELOW", 64, GOLD, "(w-text_w)/2", 950, T)]
c.fx("ding", c.t + 0.1, 0.8)
c.seg(srcs[0], 0, 2.2, graph=grid(CLOSE, 0.8, (700, 1244, 290, 380)), post=vote, extra_inputs=srcs[1:])
# 4) end card
end = [c.txt("BARTENDER:", 92, "white", "(w-text_w)/2", 560, T),
       c.txt("COCKTAIL ACADEMY", 74, GOLD, "(w-text_w)/2", 690, T),
       c.txt("DOWNLOAD NOW", 64, GOLD, "(w-text_w)/2", 1090, T),
       c.txt("Free on Google Play", 58, "white", "(w-text_w)/2", 1190, "Outfit-Bold.ttf"),
       c.txt("Play all 4 bars in the game", 48, "white", "(w-text_w)/2", 1280, "Outfit-Bold.ttf"),
       c.txt("18+ only. Drink responsibly.", 40, "white", "(w-text_w)/2", 1740, "Outfit-Regular.ttf")]
c.fx("whoosh", c.t, 0.5)
c.seg(R + "speakeasy.avi", CLOSE, 2.8, speed=0.85, crop=(700, 1244, 290, 380), pre="boxblur=18:2,eq=brightness=-0.3", post=end)
print("total", c.render("/tmp/r3/bars.mp4", music="/home/user/bartender-academy-/godot/audio/music_party.ogg", music_start=6, music_vol=0.55))
