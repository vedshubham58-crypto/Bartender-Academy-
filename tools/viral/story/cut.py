import json, subprocess, os, sys
F="/mnt/skills/examples/canvas-design/canvas-fonts/"; SFX="/tmp/sfx/out/"; G="/tmp/story/g/"
W="/tmp/story/w/"; os.makedirs(W,exist_ok=True)
D1="/tmp/story/day1.avi"; D30="/tmp/story/day30.avi"
SZ=json.load(open(G+"sizes.json"))
def run(c): subprocess.run(c,check=True)
parts=[]; sfx=[]; T=[0.0]
def seg(src, start, dur, speed=1.0, titles=(), pre="", fx=()):
    """titles: [(card, at, y)] animated pop/slide-in inside this segment"""
    o=f"{W}p{len(parts)}.mp4"
    cmd=["ffmpeg","-v","error","-y","-ss",f"{start:.3f}","-t",f"{dur*speed+0.1:.3f}","-i",src]
    for c,_,_ in titles: cmd+=["-loop","1","-t",f"{dur:.3f}","-i",G+c+".png"]
    g=f"[0:v]setpts=(PTS-STARTPTS)/{speed},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"+(","+pre if pre else "")+"[b0]"
    cur="b0"
    for k,(c,at,y) in enumerate(titles):
        w,h=SZ[c]
        g+=f";[{k+1}:v]format=rgba,fade=t=in:st={at}:d=0.22:alpha=1[t{k}]"
        g+=f";[{cur}][t{k}]overlay=x=(W-w)/2:y='{y}+70*max(0\\,1-(t-{at})/0.22)':enable='gte(t,{at})'[b{k+1}]"; cur=f"b{k+1}"
    g+=f";[{cur}]fps=30,format=yuv420p[v]"
    cmd+=["-filter_complex",g,"-map","[v]","-an","-t",f"{dur:.3f}","-c:v","libx264","-crf","17","-preset","fast",o]
    run(cmd); parts.append(o)
    for n,a,v in fx: sfx.append((n,T[0]+a,v))
    T[0]+=dur
BLUR="boxblur=20:2,eq=brightness=-0.32"
# 1 hook
seg(D1,1.0,2.4,titles=[("h1",0.0,620),("h2",0.6,800),("h3",1.2,980)],fx=[("boom",0,0.9),("pop",0.6,0.7),("pop",1.2,0.7)])
seg(D1,3.4,1.5,titles=[("c1",0.05,1500)],fx=[("whoosh",0,0.5)])
seg(D1,7.4,2.4,titles=[("c2",0.1,1500)],fx=[("tick",0.3,0.6),("tick",0.9,0.6),("tick",1.5,0.6)])
seg(D1,10.9,2.0,titles=[("c3",0.1,1500)],fx=[("scratch",1.4,0.6)])
seg(D1,23.7,2.4,speed=0.67,pre="crop=864:1536:0:150,scale=1080:1920,split[x][y];[y]crop=380:660:700:290,boxblur=16:2[z];[x][z]overlay=700:290",titles=[("c4",0.25,180)],fx=[("buzzer",0.25,0.8)])
seg(D1,24.6,3.0,titles=[("c5",0.1,760),("c6",1.6,1060)],pre=BLUR,fx=[("whoosh",0,0.5),("riser",1.4,0.7)])
seg(D30,1.3,2.1,titles=[("c7",0.1,1500)],fx=[("whoosh",0,0.5)])
seg(D30,10.4,2.6,speed=0.6,titles=[("c8",0.35,1120)],fx=[("boom",0.3,0.9),("ding",0.35,0.8)])
seg(D30,11.4,3.4,titles=[("m1",0.15,640),("m2",1.4,1000)],pre=BLUR,fx=[("whoosh",0,0.4),("pop",1.4,0.6)])
seg(D30,10.9,2.2,titles=[("m3",0.1,880)],pre=BLUR,fx=[("whoosh",0,0.3)])
# end card (static text via drawtext)
def txt(v,size,color,y,font):
    p=f"{W}e{abs(hash(v))}.txt"; open(p,"w").write(v)
    return f"drawtext=fontfile={F}{font}:textfile={p}:fontsize={size}:fontcolor={color}:x=(w-text_w)/2:y={y}:borderw=6:bordercolor=black"
end=",".join([txt("BARTENDER:",92,"white",560,"Boldonse-Regular.ttf"),txt("COCKTAIL ACADEMY",74,"0xFFC93C",690,"Boldonse-Regular.ttf"),
  txt("DOWNLOAD NOW",64,"0xFFC93C",1090,"Boldonse-Regular.ttf"),txt("Free on Google Play",58,"white",1190,"Outfit-Bold.ttf"),
  txt("Your first shift starts here",48,"white",1280,"Outfit-Bold.ttf"),txt("18+ only. Drink responsibly.",40,"white",1740,"Outfit-Regular.ttf")])
seg(D30,10.6,2.6,pre=BLUR+","+end,fx=[("whoosh",0,0.5)])
total=T[0]
open(W+"l.txt","w").write("".join(f"file '{p}'\n" for p in parts))
run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",W+"l.txt","-c","copy",W+"video.mp4"])
ins=["-i",W+"video.mp4","-i","/home/claude/bt-viral/godot/audio/music_lounge.ogg","-i","/home/claude/bt-viral/godot/audio/music_party.ogg"]
cut=12.0  # sad/quiet lounge for the struggle, party track from "30 shifts later"
a=[f"[1:a]atrim=start=0:duration={cut+0.6},asetpts=PTS-STARTPTS,volume=0.45,afade=t=out:st={cut-0.2}:d=0.8[m1]",
   f"[2:a]atrim=start=6:duration={total-cut+1},asetpts=PTS-STARTPTS,volume=0.6,afade=t=in:d=0.6,afade=t=out:st={total-cut-0.2}:d=1.0,adelay={int((cut+1.5)*1000)}|{int((cut+1.5)*1000)}[m2]"]
for j,(nm,tt,v) in enumerate(sfx):
    ins+=["-i",SFX+nm+".wav"]; ms=int(tt*1000); a.append(f"[{j+3}:a]adelay={ms}|{ms},volume={v}[s{j}]")
a.append("[m1][m2]"+"".join(f"[s{j}]" for j in range(len(sfx)))+f"amix=inputs={len(sfx)+2}:normalize=0,alimiter=limit=0.9[a]")
run(["ffmpeg","-v","error","-y"]+ins+["-filter_complex",";".join(a),"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-ac","2","-t",f"{total}",sys.argv[1]])
print("done",total)
