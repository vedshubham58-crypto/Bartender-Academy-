# text cards as transparent PNGs (drawn once), animated later by ffmpeg overlay
from PIL import Image, ImageDraw, ImageFont
import json, sys
F="/mnt/skills/examples/canvas-design/canvas-fonts/"
def card(name, lines, pad=26, bg=(13,10,20,225), accent=None):
    # lines: [(text, size, color, font)]
    fs=[ImageFont.truetype(F+f, s) for _,s,_,f in lines]
    ws=[]; hs=[]
    d0=ImageDraw.Draw(Image.new("RGBA",(10,10)))
    for (t,s,c,f),fn in zip(lines,fs):
        b=d0.textbbox((0,0),t,font=fn); ws.append(b[2]-b[0]); hs.append(b[3]-b[1])
    W=min(1040,max(ws)+pad*2); H=sum(hs)+pad*2+18*(len(lines)-1)
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    if bg: d.rounded_rectangle([0,0,W-1,H-1],22,fill=bg)
    if accent: d.rounded_rectangle([0,0,14,H-1],7,fill=accent)
    y=pad
    for (t,s,c,f),fn,w,h in zip(lines,fs,ws,hs):
        b=d.textbbox((0,0),t,font=fn)
        d.text(((W-w)/2-b[0], y-b[1]), t, font=fn, fill=c, stroke_width=0 if bg else 6, stroke_fill="black")
        y+=h+18
    im.save(f"/tmp/story/g/{name}.png"); return W,H
B="BigShoulders-Bold.ttf"; T="Boldonse-Regular.ttf"; O="Outfit-Bold.ttf"
W="white"; G="#FFC93C"; R="#FF4F5E"; GR="#3CFF7A"
sz={}
sz["h1"]=card("h1",[("FIRST SHIFT.",88,W,T)],bg=None)
sz["h2"]=card("h2",[("CHRISTMAS EVE.",88,G,T)],bg=None)
sz["h3"]=card("h3",[("ZERO EXPERIENCE.",80,R,T)],bg=None)
sz["c1"]=card("c1",[("First order: an Old Fashioned.",62,W,B)],accent=G)
sz["c2"]=card("c2",[("No idea how much to pour...",62,W,B)],accent=G)
sz["c3"]=card("c3",[("so I just kept pouring.",62,W,B)],accent=R)
sz["c4"]=card("c4",[("WAY. TOO. STRONG.",76,R,T)],bg=None)
sz["c5"]=card("c5",[("That night I learned",70,W,B),("every recipe by heart.",70,G,B)],bg=None)
sz["c6"]=card("c6",[("30 SHIFTS LATER",92,G,T)],bg=None)
sz["c7"]=card("c7",[("Same drink. No recipe card.",62,W,B)],accent=GR)
sz["c8"]=card("c8",[("THE SECRET",80,W,T),("LEGENDARY SERVE",80,G,T)],bg=None)
sz["m1"]=card("m1",[("Nobody is born",84,W,T),("a bartender.",84,W,T)],bg=None)
sz["m2"]=card("m2",[("You learn it",84,G,T),("one drink at a time.",72,G,T)],bg=None)
sz["m3"]=card("m3",[("What was YOUR first-day disaster?",54,W,O),("Tell me below",50,G,O)],accent=G)
json.dump(sz,open("/tmp/story/g/sizes.json","w"))
print(sz)
