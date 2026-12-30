# subtitle cards for the voiced cartoon version (one per spoken line, wrapped), drawn like nye_titles.card
import json, sys, textwrap
sys.path.insert(0,"/home/user/bar/tools/viral/story")
from PIL import Image, ImageDraw, ImageFont
F="/mnt/skills/examples/canvas-design/canvas-fonts/"; OUT="/tmp/story30/g/"
SZ=json.load(open(OUT+"sizes.json"))
def sub(name,text,color="white",size=62):
    fn=ImageFont.truetype(F+"Outfit-Bold.ttf",size); lines=textwrap.wrap(text,24)
    d0=ImageDraw.Draw(Image.new("RGBA",(10,10))); bb=[d0.textbbox((0,0),l,font=fn,stroke_width=7) for l in lines]
    w=max(b[2]-b[0] for b in bb)+20; lh=size+14; h=lh*len(lines)+20; assert w<=960,(name,w)
    im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    for i,(l,b) in enumerate(zip(lines,bb)):
        d.text(((w-(b[2]-b[0]))/2-b[0],10+i*lh-b[1]),l,font=fn,fill=color,stroke_width=7,stroke_fill="black")
    im.save(OUT+name+".png"); SZ[name]=(w,h)
L=json.load(open("/tmp/toon/lines.json"))
for i,t in enumerate(L): sub(f"s{i:02d}",t)
# hook tag + bubbles
def bubble(name,text,size=86,tail="left"):
    fn=ImageFont.truetype(F+"Boldonse-Regular.ttf",size); d0=ImageDraw.Draw(Image.new("RGBA",(10,10))); b=d0.textbbox((0,0),text,font=fn)
    tw,th=b[2]-b[0],b[3]-b[1]; w,h=tw+110,th+150
    im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse([6,6,w-6,h-56],fill="white",outline="black",width=8)
    tx= 60 if tail=="left" else w-110
    d.polygon([(tx,h-90),(tx+50,h-80),(tx-10 if tail=="left" else tx+70,h-4)],fill="white",outline="black")
    d.line([(tx,h-88),(tx-10 if tail=="left" else tx+70,h-4),(tx+50,h-82)],fill="black",width=8)
    d.text(((w-tw)/2-b[0],(h-56-th)/2-b[1]),text,font=fn,fill="black")
    im.save(OUT+name+".png"); SZ[name]=(w,h)
bubble("bq","I QUIT!",110,"right"); bubble("b1","FRENCH 75!",70); bubble("b2","TWO MORE!",64,"right"); bubble("b3","BEFORE MIDNIGHT!",56)
json.dump(SZ,open(OUT+"sizes.json","w")); print({k:SZ[k] for k in SZ if k[0] in "sb"})
