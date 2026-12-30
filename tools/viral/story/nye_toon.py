# Voiced cartoon + gameplay version of the New Year's Eve story (Kokoro voice lines in /tmp/toon/vo/lNN.wav).
# Needs: nye_titles.py + nye_toon_titles.py cards, /tmp/s30/day1.avi + day30.avi, /tmp/s30/d30tv.mp4 (tvmask.py), art in /tmp/toon/art.
import sys, os, json, math, subprocess, wave
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from toon import shot, W, H
from PIL import Image, ImageDraw
G="/tmp/story30/g/"; FW="/tmp/story30/fw/"; A="/tmp/toon/art/"; V="/tmp/toon/vo/"; O="/tmp/toon/w/"; SFX="/tmp/sfx/out/"
F="/mnt/skills/examples/canvas-design/canvas-fonts/"
D1="/tmp/s30/day1.avi"; D30="/tmp/s30/day30.avi"; AUD=sys.argv[2]
SZ=json.load(open(G+"sizes.json"))
def run(c): subprocess.run(c,check=True)
parts=[]; vo=[]; sfx=[]; T=[0.0]
def add(path,dur,voice=(),fx=()):
    parts.append(path)
    for i,at in voice: vo.append((i,T[0]+at))
    for n,a,v in fx: sfx.append((n,T[0]+a,v))
    T[0]+=dur
ZOOM="crop=972:1728:54:192,scale=1080:1920"
def blurbox(x,y,w,h): return f"split[q1][q2];[q2]crop={w}:{h}:{x}:{y},boxblur=18:2[q3];[q1][q3]overlay={x}:{y}"
def game(src,start,dur,speed=1.0,titles=(),pre="",fw=None):
    o=f"{O}g{len(parts)}.mp4"
    cmd=["ffmpeg","-v","error","-y","-ss",f"{start:.3f}","-t",f"{dur*speed+0.1:.3f}","-i",src]
    for c,*_ in titles: cmd+=["-loop","1","-t",f"{dur:.3f}","-i",G+c+".png"]
    if fw is not None: cmd+=["-framerate","30","-i",FW+"f%03d.png"]
    g=f"[0:v]setpts=(PTS-STARTPTS)/{speed},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"+(","+pre if pre else "")+"[b0]"; cur="b0"
    if fw is not None: g+=f";[{len(titles)+1}:v]format=rgba,setpts=PTS-STARTPTS+{fw}/TB[fwk];[{cur}][fwk]overlay=0:0:eof_action=pass[bf]"; cur="bf"
    for k,tt in enumerate(titles):
        c,at,y=tt[:3]; un=tt[3] if len(tt)>3 else 99; w,h=SZ[c]
        g+=f";[{k+1}:v]format=rgba,fade=t=in:st={at}:d=0.22:alpha=1[t{k}]"
        g+=f";[{cur}][t{k}]overlay=x=(W-w)/2:y='{y}+70*max(0\\,1-(t-{at})/0.22)':enable='between(t,{at},{un})'[b{k+1}]"; cur=f"b{k+1}"
    g+=f";[{cur}]fps=30,format=yuv420p[v]"
    run(cmd+["-filter_complex",g,"-map","[v]","-an","-t",f"{dur:.3f}","-c:v","libx264","-crf","17","-preset","fast",o]); return o
# --- code-drawn props ---
def apron(t,f,fr,t0=2.8):
    if not (t0<=t<t0+1.1): return
    p=(t-t0)/1.1; x=1180-1500*p; y=520-380*math.sin(p*math.pi)+200*p; ang=-40+400*p
    im=Image.new("RGBA",(300,360),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.polygon([(80,40),(220,40),(270,340),(30,340)],fill=(20,20,22),outline="black"); d.line([(80,40),(40,0)],fill=(20,20,22),width=10); d.line([(220,40),(260,0)],fill=(20,20,22),width=10)
    d.rectangle([110,150,190,210],outline=(70,70,75),width=6)
    im=im.resize((420,504)).rotate(ang,expand=True,resample=Image.BICUBIC); fr.alpha_composite(im,(int(x),int(y)))
def phone_frames():
    fr=[]; p=subprocess.run(["ffmpeg","-v","error","-ss","1.4","-t","3.2","-i",D30,"-vf","scale=560:996,fps=30","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    n=560*996*3
    for i in range(len(p)//n): fr.append(Image.frombytes("RGB",(560,996),p[i*n:(i+1)*n]))
    return fr
PF=phone_frames()
def phone(t,f,fr,t0=1.5):
    if t<t0: return
    p=min((t-t0)/0.35,1); e=1+(2.2)*(p-1)**3+1.2*(p-1)**2
    px=(W-620)//2; py=int(1940-(1940-840)*e)
    ph=Image.new("RGBA",(620,1060),(0,0,0,0)); d=ImageDraw.Draw(ph)
    d.rounded_rectangle([0,0,619,1059],70,fill=(18,18,22),outline="black",width=8)
    i=min(int((t-t0)*30),len(PF)-1); scr=PF[i]
    m=Image.new("L",(560,996),0); ImageDraw.Draw(m).rounded_rectangle([0,0,559,995],46,fill=255); ph.paste(scr,(30,32),m)
    d.rounded_rectangle([250,48,370,74],13,fill=(18,18,22))
    fr.alpha_composite(ph,(px,py))
    hd=ImageDraw.Draw(fr); SK=(250,172,150)
    for sx in (-1,1):   # cartoon hands gripping the sides
        cx=W//2+sx*318; cy=py+560
        hd.rounded_rectangle([cx-70,cy-40,cx+70,cy+230],60,fill=SK,outline="black",width=8)
        tx=cx-sx*60; hd.rounded_rectangle([tx-26,cy-90,tx+26,cy+40],26,fill=SK,outline="black",width=7)
from PIL import ImageFilter
_m=Image.new("L",(W,H),255); ImageDraw.Draw(_m).ellipse([150,-120,930,760],fill=0); ImageDraw.Draw(_m).rectangle([0,820,W,H],fill=0); _m=_m.filter(ImageFilter.GaussianBlur(40))
def _mask(im):
    a=im.getchannel("A"); from PIL import ImageChops; im=im.copy(); im.putalpha(ImageChops.multiply(a,_m)); return im
FWI=[_mask(Image.open(f"{FW}f{i:03d}.png")) for i in range(75)]
def fireworks(t,f,fr,t0=0.0):
    i=int((t-t0)*30)%75; fr.alpha_composite(FWI[i])
# --- shots ---
add(shot(O+"t1.mp4",[(0,A+"A_shock.webp"),(1.5,A+"A_blink.png"),(1.62,A+"A_shock.webp")],4.4,
    cards=[("h1",0.0,1120),("h2",0.45,1310),("bq",2.75,40,99,520)],shakes=[2.8],draw=apron),4.4,
    voice=[(0,0.1)],fx=[("boom",0,0.8),("pop",0.45,0.6),("buzzer",2.75,0.4),("whoosh",2.8,0.6)])
add(shot(O+"t2.mp4",[(0,A+"B_shaker.webp")],4.5,cards=[("s01",0.1,1430),("b1",2.4,720,99,20),("b2",2.95,930,99,500),("b3",3.5,1150,99,40)],shakes=[2.4,2.95,3.5],push=(1.0,1.06)),4.5,
    voice=[(1,0.1)],fx=[("pop",2.4,0.7),("pop",2.95,0.7),("pop",3.5,0.7)])
add(game(D1,8.0,2.3,pre=ZOOM,titles=[("s02",0.05,1430)]),2.3,voice=[(2,0.05)],fx=[("scratch",1.5,0.5)])
add(game(D1,29.4,2.0,speed=0.55,pre="crop=720:1280:150:500,scale=1080:1920,"+blurbox(640,0,440,560)+","+blurbox(0,200,290,140),titles=[("c4",0.15,1500)]),2.0,voice=[(3,0.15)],fx=[("buzzer",0.15,0.6)])
add(shot(O+"t5.mp4",[(0,A+"A_shock.webp"),(0.55,A+"A_happy.png")],4.2,cards=[("s04",0.1,110)],draw=phone,blur=0),4.2,voice=[(4,0.1)],fx=[("ding",0.55,0.6),("whoosh",1.5,0.6)])
add(game(D30,1.5,3.8,speed=1.05,pre=ZOOM,titles=[("r0",0.0,1080),("r1",0.35,1290),("r2",1.55,1420)]),3.8,voice=[(5,0.1)],fx=[("ding",0.35,0.4),("ding",1.55,0.4)])
add(game(D30,8.6,2.4,pre=ZOOM,titles=[("r3",0.1,1420)]),2.4,voice=[(6,0.1)],fx=[("ding",0.1,0.4)])
add(game(D30,13.0,3.3,pre=ZOOM,titles=[("r4",0.1,1380)]),3.3,voice=[(7,0.1)],fx=[("ding",0.1,0.4)])
add(game("/tmp/s30/d30tv.mp4",0.0,3.9,speed=0.42,pre=blurbox(0,600,340,140),
    titles=[("k3",0.05,260,0.5),("k2",0.5,260,0.95),("k1",0.95,260,1.85),("c8",1.9,200),("c9",2.6,1560)],fw=1.85),3.9,
    voice=[(8,0.05),(9,1.9)],fx=[("tick",0.05,0.7),("tick",0.5,0.7),("tick",0.95,0.7),("boom",1.9,1.0),("fireworks",1.9,0.8)])
add(shot(O+"t10.mp4",[(0,A+"A_happy.png")],4.8,cards=[("m1",0.1,1180,2.85),("m2",1.35,1460,2.85),("s11",2.95,1300)],draw=fireworks,push=(1.0,1.05)),4.8,
    voice=[(10,0.1),(11,2.95)],fx=[("fireworks",0,0.4),("pop",1.35,0.5)])
def txt(v,size,color,y,font):
    p=f"{O}e{abs(hash(v))}.txt"; open(p,"w").write(v)
    return f"drawtext=fontfile={F}{font}:textfile={p}:fontsize={size}:fontcolor={color}:x=(w-text_w)/2:y={y}:borderw=6:bordercolor=black"
end=",".join([txt("BARTENDER:",92,"white",560,"Boldonse-Regular.ttf"),txt("COCKTAIL ACADEMY",74,"0xFFC93C",690,"Boldonse-Regular.ttf"),
  txt("DOWNLOAD NOW",64,"0xFFC93C",1090,"Boldonse-Regular.ttf"),txt("Free on Google Play",58,"white",1190,"Outfit-Bold.ttf"),
  txt("Practise before the pressure",48,"white",1280,"Outfit-Bold.ttf"),txt("18+ only. Drink responsibly.",40,"white",1740,"Outfit-Regular.ttf")])
add(game(D30,20.0,3.5,pre="boxblur=20:2,eq=brightness=-0.32,"+end),3.5,voice=[(12,0.1)],fx=[("whoosh",0,0.5)])
total=T[0]
open(O+"l.txt","w").write("".join(f"file '{p}'\n" for p in parts))
run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",O+"l.txt","-c","copy",O+"video.mp4"])
ins=["-i",O+"video.mp4","-i",AUD+"music_party.ogg"]
a=[f"[1:a]aloop=loop=-1:size=2e9,atrim=start=4:duration={total},asetpts=PTS-STARTPTS,highpass=f=120,volume=0.16,afade=t=in:d=0.5,afade=t=out:st={total-1.2}:d=1.2[m]"]
k=2
for i,at in vo:
    ins+=["-i",f"{V}l{i:02d}.wav"]; ms=int(at*1000); a.append(f"[{k}:a]aresample=44100,adelay={ms}|{ms},volume=1.5[v{k}]"); k+=1
for n,at,v in sfx:
    ins+=["-i",SFX+n+".wav"]; ms=int(at*1000); a.append(f"[{k}:a]aresample=44100,adelay={ms}|{ms},volume={v*0.6}[v{k}]"); k+=1
a.append("[m]"+"".join(f"[v{j}]" for j in range(2,k))+f"amix=inputs={k-1}:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
run(["ffmpeg","-v","error","-y"]+ins+["-filter_complex",";".join(a),"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-ac","2","-t",f"{total}",sys.argv[1]])
print("done",total)
