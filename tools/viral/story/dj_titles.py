# Cards for the Dry January story (subtitles, hook, bubbles, recipe cards). Output /tmp/dj/g/*.png
import json, textwrap
from PIL import Image, ImageDraw, ImageFont
F="/mnt/skills/examples/canvas-design/canvas-fonts/"; OUT="/tmp/dj/g/"
def fnt(n,s): return ImageFont.truetype(F+n,s)
def outline_text(name,text,size=62,color="white",font="Outfit-Bold.ttf",wrap=24):
    fn=fnt(font,size); lines=textwrap.wrap(text,wrap)
    d0=ImageDraw.Draw(Image.new("RGBA",(10,10))); bb=[d0.textbbox((0,0),l,font=fn,stroke_width=7) for l in lines]
    w=max(b[2]-b[0] for b in bb)+20; lh=int(size*1.18); h=lh*len(lines)+24; assert w<=980,(name,w)
    im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    for i,(l,b) in enumerate(zip(lines,bb)):
        d.text(((w-(b[2]-b[0]))/2-b[0],12+i*lh-b[1]),l,font=fn,fill=color,stroke_width=7,stroke_fill="black")
    im.save(OUT+name+".png")
L=json.load(open("/tmp/dj/lines.json"))
for i,t in enumerate(L): outline_text(f"s{i:02d}",t)
outline_text("h1","MY MATE STARTED",84,"white","Boldonse-Regular.ttf",30)
outline_text("h2","DRY JANUARY",104,"0xFFC93C".replace("0x","#"),"Boldonse-Regular.ttf",30)
outline_text("t1","A great drink isn't about the alcohol.",76,"white","Outfit-Bold.ttf",20)
outline_text("t2","It's about the care.",92,"#FFC93C","Outfit-Bold.ttf",20)
outline_text("q1","Doing Dry January? What's your go-to?",60,"white","Outfit-Bold.ttf",22)
def bubble(name,text,size=80,tail="left"):
    fn=fnt("Boldonse-Regular.ttf",size); d0=ImageDraw.Draw(Image.new("RGBA",(10,10))); b=d0.textbbox((0,0),text,font=fn)
    tw,th=b[2]-b[0],b[3]-b[1]; w,h=tw+110,th+150; assert w<=1000,(name,w)
    im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse([6,6,w-6,h-56],fill="white",outline="black",width=8)
    tx= 60 if tail=="left" else w-110
    d.polygon([(tx,h-90),(tx+50,h-80),(tx-10 if tail=="left" else tx+70,h-4)],fill="white",outline="black")
    d.line([(tx,h-88),(tx-10 if tail=="left" else tx+70,h-4),(tx+50,h-82)],fill="black",width=8)
    d.text(((w-tw)/2-b[0],(h-56-th)/2-b[1]),text,font=fn,fill="black")
    im.save(OUT+name+".png")
bubble("b1","PARTY TONIGHT!",62,"right"); bubble("b2","TAP WATER?!",78,"left"); bubble("b3","NOT ON MY WATCH.",54,"right")
bubble("b4","CAN I GET ONE?",56,"left"); bubble("b5","ME TOO!",70,"right")
def card(name, lines, pad=28, bg=(13,10,20,225), accent=None):
    fs=[fnt(f,s) for _,s,_,f in lines]; d0=ImageDraw.Draw(Image.new("RGBA",(10,10))); ws=[];hs=[]
    for (t,s,c,f),fn in zip(lines,fs):
        b=d0.textbbox((0,0),t,font=fn); ws.append(b[2]-b[0]); hs.append(b[3]-b[1])
    W=max(ws)+pad*2+(16 if accent else 0); H=sum(hs)+pad*2+18*(len(lines)-1); assert W<=1000,(name,W)
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,W-1,H-1],22,fill=bg)
    if accent: d.rounded_rectangle([0,0,14,H-1],7,fill=accent)
    y=pad
    for (t,s,c,f),fn,w,h in zip(lines,fs,ws,hs):
        b=d.textbbox((0,0),t,font=fn); d.text(((W-w)/2-b[0]+(8 if accent else 0), y-b[1]), t, font=fn, fill=c); y+=h+18
    im.save(OUT+name+".png")
G="#FFC93C"; M="GeistMono-Bold.ttf"
card("r0",[("VIRGIN MOJITO",74,G,"Boldonse-Regular.ttf")],bg=(13,10,20,200))
card("r1",[("8 mint leaves + 2 lime wedges",46,"white",M)],accent=G)
card("r2",[("Press GENTLY",50,"white",M),("(shredded mint turns bitter)",34,(220,220,220),"GeistMono-Regular.ttf")],accent=(120,220,120))
card("r3",[("25 ml lime  ·  15 ml sugar syrup",42,"white",M)],accent=G)
card("r4",[("Crushed ice. Top with soda.",46,"white",M)],accent=G)
card("r5",[("Slap the mint sprig first",46,"white",M),("(it wakes up the smell)",34,(220,220,220),"GeistMono-Regular.ttf")],accent=(120,220,120))
card("mm",[("MOCKTAIL MODE: ON",56,(120,230,140),"Boldonse-Regular.ttf")],bg=(13,10,20,215))
card("x3",[("3 ROUNDS LATER...",64,G,"Boldonse-Regular.ttf")],bg=(13,10,20,200))
print("ok")
