# "The bartender quit on New Year's Eve" story cut (French 75, rooftop). Run nye_titles.py first.
import json, subprocess, os, sys
F="/mnt/skills/examples/canvas-design/canvas-fonts/"; SFX="/tmp/sfx/out/"; G="/tmp/story30/g/"; FW="/tmp/story30/fw/"
W="/tmp/story30/w/"; os.makedirs(W,exist_ok=True)
D1="/tmp/s30/day1.avi"; D30="/tmp/s30/day30.avi"; AUD=sys.argv[2] if len(sys.argv)>2 else "godot/audio/"
SZ=json.load(open(G+"sizes.json"))
def run(c): subprocess.run(c,check=True)
parts=[]; sfx=[]; T=[0.0]; marks={}
def seg(src, start, dur, speed=1.0, titles=(), pre="", fx=(), fw=None, mark=None):
    """titles: [(card, at, y[, until])] pop/slide-in; fw: seconds into the segment the fireworks start"""
    if mark: marks[mark]=T[0]
    o=f"{W}p{len(parts)}.mp4"
    cmd=["ffmpeg","-v","error","-y","-ss",f"{start:.3f}","-t",f"{dur*speed+0.1:.3f}","-i",src]
    for c,*_ in titles: cmd+=["-loop","1","-t",f"{dur:.3f}","-i",G+c+".png"]
    if fw is not None: cmd+=["-framerate","30","-i",FW+"f%03d.png"]
    g=f"[0:v]setpts=(PTS-STARTPTS)/{speed},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"+(","+pre if pre else "")+"[b0]"
    cur="b0"
    if fw is not None:
        g+=f";[{len(titles)+1}:v]format=rgba,setpts=PTS-STARTPTS+{fw}/TB[fwk];[{cur}][fwk]overlay=0:0:eof_action=pass[bf]"; cur="bf"
    for k,tt in enumerate(titles):
        c,at,y=tt[:3]; until=tt[3] if len(tt)>3 else 99
        w,h=SZ[c]
        g+=f";[{k+1}:v]format=rgba,fade=t=in:st={at}:d=0.22:alpha=1[t{k}]"
        g+=f";[{cur}][t{k}]overlay=x=(W-w)/2:y='{y}+70*max(0\\,1-(t-{at})/0.22)':enable='between(t,{at},{until})'[b{k+1}]"; cur=f"b{k+1}"
    g+=f";[{cur}]fps=30,format=yuv420p[v]"
    cmd+=["-filter_complex",g,"-map","[v]","-an","-t",f"{dur:.3f}","-c:v","libx264","-crf","17","-preset","fast",o]
    run(cmd); parts.append(o)
    for n,a,v in fx: sfx.append((n,T[0]+a,v))
    T[0]+=dur
BLUR="boxblur=20:2,eq=brightness=-0.32"
ZOOM="crop=972:1728:54:192,scale=1080:1920"   # drops the top band (in-world TVs with cut-off text)
def blurbox(x,y,w,h): return f"split[q1][q2];[q2]crop={w}:{h}:{x}:{y},boxblur=18:2[q3];[q1][q3]overlay={x}:{y}"
# 1 hook
seg(D1,1.5,2.4,pre="eq=brightness=-0.08,"+blurbox(250,290,580,320),titles=[("h1",0.0,330),("h2",0.55,540),("h3",1.1,730)],fx=[("boom",0,0.9),("pop",0.55,0.7),("buzzer",1.1,0.5)])
seg(D1,3.2,1.6,pre=ZOOM,titles=[("c1",0.05,1480)],fx=[("whoosh",0,0.5)])
seg(D1,6.6,2.3,pre=ZOOM,titles=[("c2",0.1,1440)],fx=[("tick",0.3,0.6),("tick",0.9,0.6),("tick",1.5,0.6)])
seg(D1,8.0,1.5,pre=ZOOM,titles=[("c3",0.05,1520)],fx=[("scratch",0.9,0.6)])
seg(D1,14.6,1.3,speed=1.3,pre=ZOOM,fx=[("whoosh",0,0.4)])
seg(D1,29.4,2.6,speed=0.55,pre="crop=720:1280:150:500,scale=1080:1920,"+blurbox(640,0,440,560)+","+blurbox(0,200,290,140),titles=[("c4",0.25,1500)],fx=[("buzzer",0.25,0.8)])
seg(D1,29.0,2.0,pre=BLUR,titles=[("c5",0.1,800)],fx=[("whoosh",0,0.5),("riser",0.8,0.6)])
# 2nd try, the recipe taught on the real steps
seg(D30,1.5,2.2,pre=ZOOM,titles=[("r0",0.05,1230),("r1",0.6,1440)],fx=[("boom",0,0.6),("ding",0.6,0.5)],mark="try2")
seg(D30,4.3,1.8,pre=ZOOM,titles=[("r2",0.1,1450)],fx=[("ding",0.1,0.5)])
seg(D30,9.2,1.8,pre=ZOOM,titles=[("r3",0.1,1450)],fx=[("ding",0.1,0.5)])
seg(D30,14.2,1.9,pre=ZOOM,titles=[("r4",0.1,1400)],fx=[("ding",0.1,0.5)])
# midnight (run tvmask.py /tmp/s30/day30.avi 18.4 1.8 /tmp/s30/d30tv.mp4 560 400 520 540 first): countdown on the Legendary Serve, fireworks
seg("/tmp/s30/d30tv.mp4",0.0,3.8,speed=0.42,pre=blurbox(0,600,340,140),
    titles=[("k3",0.05,260,0.6),("k2",0.65,260,1.2),("k1",1.25,260,1.85),("c8",1.9,200),("c9",2.5,1560)],
    fx=[("tick",0.05,0.8),("tick",0.65,0.8),("tick",1.25,0.8),("boom",1.9,1.0),("fireworks",1.9,0.9),("ding",2.5,0.6)],fw=1.85)
seg(D30,19.0,3.4,pre=BLUR,titles=[("m1",0.15,600),("m2",1.4,1000)],fx=[("whoosh",0,0.4),("pop",1.4,0.6)])
seg(D30,19.6,2.2,pre=BLUR,titles=[("m3",0.1,880)],fx=[("whoosh",0,0.3)])
def txt(v,size,color,y,font):
    p=f"{W}e{abs(hash(v))}.txt"; open(p,"w").write(v)
    return f"drawtext=fontfile={F}{font}:textfile={p}:fontsize={size}:fontcolor={color}:x=(w-text_w)/2:y={y}:borderw=6:bordercolor=black"
end=",".join([txt("BARTENDER:",92,"white",560,"Boldonse-Regular.ttf"),txt("COCKTAIL ACADEMY",74,"0xFFC93C",690,"Boldonse-Regular.ttf"),
  txt("DOWNLOAD NOW",64,"0xFFC93C",1090,"Boldonse-Regular.ttf"),txt("Free on Google Play",58,"white",1190,"Outfit-Bold.ttf"),
  txt("Practise before the pressure",48,"white",1280,"Outfit-Bold.ttf"),txt("18+ only. Drink responsibly.",40,"white",1740,"Outfit-Regular.ttf")])
seg(D30,20.0,2.6,pre=BLUR+","+end,fx=[("whoosh",0,0.5)])
total=T[0]; cut=marks["try2"]
open(W+"l.txt","w").write("".join(f"file '{p}'\n" for p in parts))
run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",W+"l.txt","-c","copy",W+"video.mp4"])
ins=["-i",W+"video.mp4","-i",AUD+"music_lounge.ogg","-i",AUD+"music_party.ogg"]
a=[f"[1:a]atrim=start=0:duration={cut+0.6},asetpts=PTS-STARTPTS,volume=0.45,afade=t=out:st={cut-0.3}:d=0.8[m1]",
   f"[2:a]atrim=start=6:duration={total-cut+1},asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:d=0.4,afade=t=out:st={total-cut-1.0}:d=1.0,adelay={int(cut*1000)}|{int(cut*1000)}[m2]"]
for j,(nm,tt,v) in enumerate(sfx):
    ins+=["-i",SFX+nm+".wav"]; ms=int(tt*1000); a.append(f"[{j+3}:a]adelay={ms}|{ms},volume={v}[s{j}]")
a.append("[m1][m2]"+"".join(f"[s{j}]" for j in range(len(sfx)))+f"amix=inputs={len(sfx)+2}:normalize=0,alimiter=limit=0.9[a]")
run(["ffmpeg","-v","error","-y"]+ins+["-filter_complex",";".join(a),"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-ac","2","-t",f"{total}",sys.argv[1]])
print("done",total)
