# "Bartender quit on New Year's Eve" story: title cards (PNG) + code-made fireworks frames
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import json, math, random, os
F="/mnt/skills/examples/canvas-design/canvas-fonts/"; OUT="/tmp/story30/g/"
def card(name, lines, pad=26, bg=(13,10,20,225), accent=None):
    fs=[ImageFont.truetype(F+f, s) for _,s,_,f in lines]
    d0=ImageDraw.Draw(Image.new("RGBA",(10,10))); ws=[];hs=[]
    for (t,s,c,f),fn in zip(lines,fs):
        b=d0.textbbox((0,0),t,font=fn,stroke_width=0 if bg else 6); ws.append(b[2]-b[0]); hs.append(b[3]-b[1])
    W=max(ws)+pad*2; H=sum(hs)+pad*2+18*(len(lines)-1)
    assert W<=1040, (name,W)
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    if bg: d.rounded_rectangle([0,0,W-1,H-1],22,fill=bg)
    if accent: d.rounded_rectangle([0,0,14,H-1],7,fill=accent)
    y=pad
    for (t,s,c,f),fn,w,h in zip(lines,fs,ws,hs):
        sw=0 if bg else 6; b=d.textbbox((0,0),t,font=fn,stroke_width=sw)
        d.text(((W-w)/2-b[0], y-b[1]), t, font=fn, fill=c, stroke_width=sw, stroke_fill="black"); y+=h+18
    im.save(OUT+name+".png"); return W,H
B="BigShoulders-Bold.ttf"; T="Boldonse-Regular.ttf"; O="Outfit-Bold.ttf"; M="GeistMono-Bold.ttf"
W="white"; G="#FFC93C"; R="#FF4F5E"; GR="#3CFF7A"
sz={}
sz["h1"]=card("h1",[("11:48 PM.",96,W,T)],bg=None)
sz["h2"]=card("h2",[("NEW YEAR'S EVE.",84,G,T)],bg=None)
sz["h3"]=card("h3",[("THE BARTENDER",80,R,T),("JUST QUIT.",80,R,T)],bg=None)
sz["c1"]=card("c1",[("...and I'm the only one left.",62,W,B)],accent=G)
sz["c2"]=card("c2",[("Everyone wants a French 75",60,W,B),("before midnight.",60,G,B)],accent=G)
sz["c3"]=card("c3",[("Never made one. So I guessed.",60,W,B)],accent=R)
sz["c4"]=card("c4",[("WAY. TOO. STRONG.",76,R,T)],bg=None)
sz["c5"]=card("c5",[("11:54 PM. Breathe.",84,W,B),("Do it by the recipe.",84,G,B)],bg=None)
# recipe card lines (motion graphic, one by one)
sz["r0"]=card("r0",[("FRENCH 75",86,G,T)],bg=None)
sz["r1"]=card("r1",[("30 ml gin",64,W,M)],accent=G)
sz["r2"]=card("r2",[("15 ml lemon  ·  15 ml sugar",56,W,M)],accent=G)
sz["r3"]=card("r3",[("Shake hard with ice. Strain.",56,W,M)],accent=G)
sz["r4"]=card("r4",[("Top with bubbles LAST",60,GR,M),("(never shake the bubbles)",44,W,O)],accent=GR)
sz["c6"]=card("c6",[("11:58 PM. Second try.",64,W,B)],accent=GR)
sz["k3"]=card("k3",[("3",260,W,T)],bg=None); sz["k2"]=card("k2",[("2",260,W,T)],bg=None); sz["k1"]=card("k1",[("1",260,G,T)],bg=None)
sz["c8"]=card("c8",[("HAPPY",110,G,T),("NEW YEAR",100,W,T)],bg=None)
sz["c9"]=card("c9",[("+ THE SECRET LEGENDARY SERVE",50,G,B)],accent=G)
sz["m1"]=card("m1",[("Pressure doesn't",80,W,T),("ruin a drink.",80,W,T)],bg=None)
sz["m2"]=card("m2",[("Guessing does.",86,G,T)],bg=None)
sz["m3"]=card("m3",[("What are YOU making",66,W,O),("at midnight? Tell me below",56,G,O)],accent=G)
json.dump(sz,open(OUT+"sizes.json","w"))
# fireworks: 75 RGBA frames 1080x1920 (burst particles with gravity + fade)
random.seed(5); FW="/tmp/story30/fw/"; N=75
bursts=[(random.uniform(150,930),random.uniform(220,800),random.randint(0,40),random.choice([(255,201,60),(255,79,94),(60,255,122),(120,200,255),(255,255,255)])) for _ in range(12)]
parts=[]
for bx,by,t0,c in bursts:
    for k in range(70):
        a=random.uniform(0,2*math.pi); v=random.uniform(8,20); parts.append((bx,by,t0,c,math.cos(a)*v,math.sin(a)*v))
for f in range(N):
    im=Image.new("RGBA",(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    for bx,by,t0,c,vx,vy in parts:
        t=f-t0
        if t<0 or t>34: continue
        x=bx+vx*t*1.4; y=by+vy*t*1.4+0.35*t*t; al=int(255*max(0,1-t/34))
        for tr in range(3):
            tt=max(0,t-tr*1.5); xx=bx+vx*tt*1.4; yy=by+vy*tt*1.4+0.35*tt*tt
            r=8-tr*2.2; d.ellipse([xx-r,yy-r,xx+r,yy+r],fill=c+(int(al*(1-tr*0.3)),))
    glow=im.filter(ImageFilter.GaussianBlur(8)); out=Image.alpha_composite(glow,im)
    out.save(FW+f"f{f:03d}.png")
print(sz)
