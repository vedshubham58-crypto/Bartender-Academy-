# Voiced cartoon + gameplay story: "My mate started Dry January... on party day" (Virgin Mojito, mocktail mode).
# Needs: dj_titles.py cards in /tmp/dj/g, Kokoro lines /tmp/dj/vo/lNN.wav, renders /tmp/dj/d30.avi + abc.avi, art /tmp/toon/art.
# Usage: python3 dj_toon.py OUT.mp4 AUDIO_DIR/   (SHEET=1 only prints the planned timeline)
import sys, os, json, math, subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import functools, toon
from toon import W, H
shot=functools.partial(toon.shot, gpath="/tmp/dj/g/")
from PIL import Image, ImageDraw, ImageFont
G="/tmp/dj/g/"; A="/tmp/toon/art/"; V="/tmp/dj/vo/"; O="/tmp/dj/w/"; SFX="/tmp/sfx/out/"; os.makedirs(O,exist_ok=True)
F="/mnt/skills/examples/canvas-design/canvas-fonts/"
D30="/tmp/dj/d30.avi"; ABC="/tmp/dj/abc.avi"; AUD=sys.argv[2]
ST=json.load(open("/tmp/dj/win.json"))   # gameplay windows picked after QC of the renders
def run(c): subprocess.run(c,check=True)
def size(c): return Image.open(G+c+".png").size
parts=[]; vo=[]; sfx=[]; T=[0.0]
def add(path,dur,voice=(),fx=()):
    parts.append(path)
    for i,at in voice: vo.append((i,T[0]+at))
    for n,a,v in fx: sfx.append((n,T[0]+a,v))
    T[0]+=dur
ZOOM="crop=972:1728:54:192,scale=1080:1920"
def game(src,start,dur,speed=1.0,titles=(),pre=""):
    o=f"{O}g{len(parts)}.mp4"
    cmd=["ffmpeg","-v","error","-y","-ss",f"{start:.3f}","-t",f"{dur*speed+0.1:.3f}","-i",src]
    for c,*_ in titles: cmd+=["-loop","1","-t",f"{dur:.3f}","-i",G+c+".png"]
    g=f"[0:v]setpts=(PTS-STARTPTS)/{speed},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"+(","+pre if pre else "")+"[b0]"; cur="b0"
    for k,tt in enumerate(titles):
        c,at,y=tt[:3]; un=tt[3] if len(tt)>3 else 99
        if at<0:
            g+=f";[{k+1}:v]format=rgba[t{k}];[{cur}][t{k}]overlay=x=(W-w)/2:y={y}[b{k+1}]"; cur=f"b{k+1}"; continue
        g+=f";[{k+1}:v]format=rgba,fade=t=in:st={at}:d=0.22:alpha=1[t{k}]"
        g+=f";[{cur}][t{k}]overlay=x=(W-w)/2:y='{y}+70*max(0\\,1-(t-{at})/0.22)':enable='between(t,{at},{un})'[b{k+1}]"; cur=f"b{k+1}"
    g+=f";[{cur}]fps=30,format=yuv420p[v]"
    run(cmd+["-filter_complex",g,"-map","[v]","-an","-t",f"{dur:.3f}","-c:v","libx264","-crf","17","-preset","fast",o]); return o
SK=(250,172,150)
def hands(fr,py):
    hd=ImageDraw.Draw(fr)
    for sx in (-1,1):
        cx=W//2+sx*318; cy=py+560
        hd.rounded_rectangle([cx-70,cy-40,cx+70,cy+230],60,fill=SK,outline="black",width=8)
        tx=cx-sx*60; hd.rounded_rectangle([tx-26,cy-90,tx+26,cy+40],26,fill=SK,outline="black",width=7)
def phone_body(scr):
    ph=Image.new("RGBA",(620,1060),(0,0,0,0)); d=ImageDraw.Draw(ph)
    d.rounded_rectangle([0,0,619,1059],70,fill=(18,18,22),outline="black",width=8)
    m=Image.new("L",(560,996),0); ImageDraw.Draw(m).rounded_rectangle([0,0,559,995],46,fill=255); ph.paste(scr,(30,32),m)
    d.rounded_rectangle([250,48,370,74],13,fill=(18,18,22)); return ph
def slide(t,t0,top=840):
    p=min((t-t0)/0.35,1); e=1+(2.2)*(p-1)**3+1.2*(p-1)**2; return int(1940-(1940-top)*e)
# chat screen: friend's texts pop in
fB=ImageFont.truetype(F+"Outfit-Bold.ttf",40); fR=ImageFont.truetype(F+"Outfit-Regular.ttf",44); fS=ImageFont.truetype(F+"Outfit-Regular.ttf",26)
MSG=[(0.0,"Happy new year mate!"),(0.9,"Dry January starts today."),(1.7,"Still coming to your party tonight")]
def chat_screen(t):
    s=Image.new("RGB",(560,996),(236,229,221)); d=ImageDraw.Draw(s)
    d.rectangle([0,0,560,150],fill=(32,44,51)); d.ellipse([30,70,100,140],fill=(120,170,200)); d.text((52,84),"S",font=fB,fill="white")
    d.text((120,78),"Sam",font=fB,fill="white"); d.text((120,122),"online",font=fS,fill=(200,210,215))
    y=200
    for at,txt in MSG:
        if t<at: break
        p=min((t-at)/0.18,1); b=d.textbbox((0,0),txt,font=fR); lines=[txt] if b[2]<400 else None
        if lines is None:   # wrap in two
            words=txt.split(); lines=[" ".join(words[:len(words)//2+1])," ".join(words[len(words)//2+1:])]
        bw=max(d.textbbox((0,0),l,font=fR)[2] for l in lines)+44; bh=58*len(lines)+26
        d.rounded_rectangle([24,y,24+bw*p,y+bh],24,fill="white")
        if p>0.9:
            for k,l in enumerate(lines): d.text((46,y+14+58*k),l,font=fR,fill=(20,20,20))
        y+=bh+26
    return s
def chat(t,f,fr,t0=1.2):
    if t<t0: return
    py=slide(t,t0); fr.alpha_composite(phone_body(chat_screen(t-t0-0.3)),((W-620)//2,py)); hands(fr,py)
def water(t,f,fr,t0=0.15):
    if t<t0: return
    p=min((t-t0)/0.25,1); s=0.6+0.4*p
    g=Image.new("RGBA",(260,380),(0,0,0,0)); d=ImageDraw.Draw(g)
    d.polygon([(20,10),(240,10),(215,370),(45,370)],fill=(215,235,245,150),outline="black")
    d.polygon([(38,120),(222,120),(215,370),(45,370)],fill=(170,210,235,200))
    d.line([(20,10),(45,370),(215,370),(240,10)],fill="black",width=8); d.line([(60,40),(75,330)],fill=(255,255,255,200),width=10)
    g=g.resize((int(260*s),int(380*s))); fr.alpha_composite(g,(760-g.width//2,1330-g.height//2))
def pframes(src,start,dur):
    p=subprocess.run(["ffmpeg","-v","error","-ss",str(start),"-t",str(dur),"-i",src,"-vf","setpts=3*PTS,scale=560:996:force_original_aspect_ratio=increase,crop=560:996,fps=30","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    n=560*996*3; return [Image.frombytes("RGB",(560,996),p[i*n:(i+1)*n]) for i in range(len(p)//n)]
PF=pframes(D30,*ST["phone"])
def gphone(t,f,fr,t0=0.6):
    if t<t0: return
    py=slide(t,t0); i=min(int((t-t0)*30),len(PF)-1); fr.alpha_composite(phone_body(PF[i]),((W-620)//2,py)); hands(fr,py)
# --- shots (voice line durations ~ [4.54,2.03,2.39,4.27,6.19,4.89,3.05,2.41,3.52,3.31]) ---
add(shot(O+"t1.mp4",[(0,A+"A_shock.webp"),(3.4,A+"A_blink.png"),(3.52,A+"A_shock.webp")],4.9,
    cards=[("h1",0.0,1120,1.15),("h2",0.3,1270,1.15),("s00",1.3,90)],draw=chat),4.9,
    voice=[(0,0.1)],fx=[("boom",0,0.8),("pop",1.5,0.5),("pop",2.4,0.5),("pop",3.2,0.5)])
add(shot(O+"t2.mp4",[(0,A+"A_shock.webp")],2.3,cards=[("b1",0.1,760,99,1080-20-__import__("PIL.Image").Image.open(G+"b1.png").width),("s01",0.1,1440)],shakes=[0.1],push=(1.03,1.07)),2.3,
    voice=[(1,0.05)],fx=[("pop",0.1,0.7)])
add(shot(O+"t3.mp4",[(0,A+"A_blink.png"),(0.12,A+"A_shock.webp")],2.6,cards=[("b2",0.15,760,99,40),("s02",0.2,1500)],shakes=[0.2],draw=water),2.6,
    voice=[(2,0.05)],fx=[("scratch",0.15,0.5)])
add(shot(O+"t4.mp4",[(0,A+"A_shock.webp"),(0.5,A+"A_happy.png")],4.6,cards=[("s03",0.1,90),("mm",2.6,1790)],draw=gphone),4.6,
    voice=[(3,0.1)],fx=[("ding",0.5,0.6),("whoosh",0.6,0.6),("ding",2.6,0.5)])
r=ST
KEEP=[("r0",-1,1100),("r1",-1,1290)]
def seg(win,dur,titles=(),voice=(),fx=(),pre=ZOOM,src=D30):
    st,src_len=win; add(game(src,st,dur,speed=src_len/dur,pre=pre,titles=titles),dur,voice=voice,fx=fx)
seg(r["wide1"],2.3,[("r0",0.0,1100),("r1",0.5,1290)],voice=[(4,0.1)],fx=[("ding",0.5,0.4)])
seg(r["woman"],2.0,KEEP+[("r2",0.2,1420)],fx=[("ding",0.2,0.4)])
seg(r["wide2"],1.9,KEEP+[("r2",-1,1420)])
seg(r["wide3"],2.4,[("r3",0.1,1300)],voice=[(5,0.1)],fx=[("ding",0.1,0.4)])
seg(r["woman2"],2.5,[("r3",-1,1300),("r4",0.1,1440)],fx=[("ding",0.1,0.4)])
seg(r["glass"],3.3,[("r5",0.1,1380)],voice=[(6,0.1)],fx=[("ding",0.1,0.4)])
seg(r["cheer"],2.7,[("x3",0.0,1500)],voice=[(7,0.1)],fx=[("riser",0,0.5)],src="/tmp/dj/cheer.mp4")
add(shot(O+"t9.mp4",[(0,A+"A_happy.png")],3.9,cards=[("t1",0.1,1150),("t2",1.9,1480)],push=(1.0,1.05)),3.9,voice=[(8,0.1)],fx=[("pop",1.9,0.5)])
def txt(v,size,color,y,font):
    p=f"{O}e{abs(hash(v))}.txt"; open(p,"w").write(v)
    return f"drawtext=fontfile={F}{font}:textfile={p}:fontsize={size}:fontcolor={color}:x=(w-text_w)/2:y={y}:borderw=6:bordercolor=black"
end=",".join([txt("Doing Dry January?",70,"white",260,"Outfit-Bold.ttf"),txt("What's your go-to? 👇".replace(" 👇",""),70,"0xFFC93C",360,"Outfit-Bold.ttf"),
  txt("BARTENDER:",92,"white",660,"Boldonse-Regular.ttf"),txt("COCKTAIL ACADEMY",74,"0xFFC93C",790,"Boldonse-Regular.ttf"),
  txt("DOWNLOAD NOW",64,"0xFFC93C",1130,"Boldonse-Regular.ttf"),txt("Free on Google Play",58,"white",1230,"Outfit-Bold.ttf"),
  txt("Mocktail mode inside",48,"white",1320,"Outfit-Bold.ttf"),txt("18+ only. Drink responsibly.",40,"white",1740,"Outfit-Regular.ttf")])
add(game(D30,r["end"],3.9,pre="boxblur=20:2,eq=brightness=-0.32,"+end),3.9,voice=[(9,0.1)],fx=[("whoosh",0,0.5)])
total=T[0]
if os.environ.get("NOVO"): vo=[]   # text-only version: music + sfx, captions carry the story
open(O+"l.txt","w").write("".join(f"file '{p}'\n" for p in parts))
run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",O+"l.txt","-c","copy",O+"video.mp4"])
ins=["-i",O+"video.mp4","-i",AUD+"music_party.ogg"]
a=[f"[1:a]aloop=loop=-1:size=2e9,atrim=start=4:duration={total},asetpts=PTS-STARTPTS,highpass=f=120,volume=0.15,afade=t=in:d=0.5,afade=t=out:st={total-1.2}:d=1.2[m]"]
k=2
for i,at in vo:
    ins+=["-i",f"{V}l{i:02d}.wav"]; ms=int(at*1000); a.append(f"[{k}:a]aresample=44100,adelay={ms}|{ms},volume=1.5[v{k}]"); k+=1
for n,at,v in sfx:
    ins+=["-i",SFX+n+".wav"]; ms=int(at*1000); a.append(f"[{k}:a]aresample=44100,adelay={ms}|{ms},volume={v*0.6}[v{k}]"); k+=1
a.append("[m]"+"".join(f"[v{j}]" for j in range(2,k))+f"amix=inputs={k-1}:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
run(["ffmpeg","-v","error","-y"]+ins+["-filter_complex",";".join(a),"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-ac","2","-t",f"{total}",sys.argv[1]])
print("done",total)
