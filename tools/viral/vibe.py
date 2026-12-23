import json, subprocess, os, sys
F="/mnt/skills/examples/canvas-design/canvas-fonts/"; SFX="/tmp/sfx/out/"
SRC="/tmp/xmas/x.avi"; W="/tmp/xmas/w/"; os.makedirs(W,exist_ok=True)
ab=[e for e in json.load(open("/tmp/xmas/stats.json"))["events"] if e["kind"]=="abc"]
assert len(ab)==4, ab
SRCS=[SRC]*4
mm=[e for e in json.load(open("/tmp/tier/stats.json"))["events"] if e["kind"]=="abc"][0]
ab[1]=mm; SRCS[1]="/tmp/tier/tier.avi"
GR=["null","eq=brightness=-0.06:saturation=1.08,colorbalance=rs=0.04:bs=-0.04","null","null"]
D=[("ESPRESSO MARTINI","THE NIGHT OWL","Last to leave the party","0xFF4F5E"),
   ("MOSCOW MULE","THE EASYGOING ONE","Down for any plan","0x35D0FF"),
   ("MIMOSA","THE BRUNCH HOST","Christmas morning energy","0xFFD23C"),
   ("COSMOPOLITAN","THE MAIN CHARACTER","Everyone remembers you","0xFF4FA3")]
GOLD="0xFFC93C"; T="Boldonse-Regular.ttf"
CR=os.environ.get("CR","700:1244:290:380")
def run(c): subprocess.run(c,check=True)
n=[0]
def txt(v,size,color,x,y,font="BigShoulders-Bold.ttf",en="",bw=7):
    n[0]+=1; p=f"{W}t{n[0]}.txt"; open(p,"w").write(v)
    s=f"drawtext=fontfile={F}{font}:textfile={p}:fontsize={size}:fontcolor={color}:x={x}:y={y}:borderw={bw}:bordercolor=black"
    return s+(f":enable='{en}'" if en else "")
parts=[]; sfx=[]; t=[0.0]
def seg(graph, dur, post, inputs):
    o=f"{W}p{len(parts)}.mp4"
    run(["ffmpeg","-v","error","-y"]+sum([["-ss",f"{s:.3f}","-t",f"{d:.3f}","-i",src] for src,s,d in inputs],[])+
        ["-filter_complex",graph+";[base]"+",".join(post)+",fps=30,format=yuv420p[v]","-map","[v]","-t",f"{dur:.3f}",
         "-c:v","libx264","-crf","17","-preset","fast",o]); parts.append(o); t[0]+=dur
def grid(off, speed):
    g=""
    for i in range(4):
        g+=f"[{i}:v]setpts=(PTS-STARTPTS)/{speed},crop={CR},{GR[i]},scale=536:956,pad=540:960:2:2:color=0x0d0a14[g{i}];"
    return g+"[g0][g1][g2][g3]xstack=inputs=4:layout=0_0|540_0|0_960|540_960[base]"
def nums():
    o=[]
    for i,(_,_,_,c) in enumerate(D):
        x,y=(i%2)*540,(i//2)*960; yy=y+(40 if i<2 else 800)
        o+= [f"drawbox=x={x+24}:y={yy}:w=110:h=110:color={c}:t=fill", txt(str(i+1),80,"black",f"{x+79}-text_w/2",yy+8,T,bw=0)]
    return o
# 1 hook
hook=nums()+["drawbox=x=0:y=740:w=1080:h=440:color=0x0d0a14@0.85:t=fill",
  txt("PICK YOUR",76,"white","(w-text_w)/2",770,T), txt("CHRISTMAS COCKTAIL",64,GOLD,"(w-text_w)/2",890,T),
  txt("IT SAYS YOUR VIBE  ·  1, 2, 3 OR 4?",50,"white","(w-text_w)/2",1050)]
sfx+=[("boom",0,0.9),("whoosh",0.05,0.6)]
seg(grid(0,0.7),3.0,hook,[(SRCS[i],e["at"]+0.3,2.2) for i,e in enumerate(ab)])
# 2 reveals
for i,(name,vibe,line,c) in enumerate(D):
    e=ab[i]; T0=t[0]
    post=[f"drawbox=x=40:y=110:w=150:h=150:color={c}:t=fill", txt(str(i+1),110,"black","115-text_w/2",120,T,bw=0),
          txt(name,62,"white",220,150,T),
          f"drawbox=x=0:y=1380:w=1080:h=330:color=0x0d0a14@0.85:t=fill:enable='gte(t,0.6)'",
          txt(vibe,76,c,"(w-text_w)/2",1415,T,"gte(t,0.6)"), txt(line,60,"white","(w-text_w)/2",1570,"Outfit-Bold.ttf","gte(t,0.6)")]
    sfx+=[("whoosh",T0,0.6),("pop",T0+0.6,0.8)]
    seg(f"[0:v]setpts=(PTS-STARTPTS)/0.8,crop={CR},{GR[i]},scale=1080:1920:flags=lanczos,setsar=1[base]",2.6,post,[(SRCS[i],e["at"]+0.3,2.1)])
# 3 vote
vote=nums()+["drawbox=x=0:y=780:w=1080:h=360:color=0x0d0a14@0.85:t=fill",
  txt("WHICH ONE ARE YOU?",68,"white","(w-text_w)/2",810,T), txt("COMMENT 1, 2, 3 OR 4",64,GOLD,"(w-text_w)/2",940,T),
  txt("Tag a friend who is the night owl",46,"white","(w-text_w)/2",1060,"Outfit-Bold.ttf")]
sfx.append(("ding",t[0]+0.1,0.8))
seg(grid(0,0.8),2.6,vote,[(SRCS[i],e["at"]+0.7,2.1) for i,e in enumerate(ab)])
# 4 end
end=[txt("BARTENDER:",92,"white","(w-text_w)/2",560,T), txt("COCKTAIL ACADEMY",74,GOLD,"(w-text_w)/2",690,T),
     txt("DOWNLOAD NOW",64,GOLD,"(w-text_w)/2",1090,T), txt("Free on Google Play",58,"white","(w-text_w)/2",1190,"Outfit-Bold.ttf"),
     txt("Make all 4 in the game",48,"white","(w-text_w)/2",1280,"Outfit-Bold.ttf"),
     txt("18+ only. Drink responsibly.",40,"white","(w-text_w)/2",1740,"Outfit-Regular.ttf")]
sfx.append(("whoosh",t[0],0.5))
seg(f"[0:v]setpts=(PTS-STARTPTS)/0.85,crop={CR},scale=1080:1920,boxblur=18:2,eq=brightness=-0.3[base]",2.6,end,[(SRC,ab[3]["at"]+0.5,2.3)])
total=t[0]
open(W+"l.txt","w").write("".join(f"file '{p}'\n" for p in parts))
run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",W+"l.txt","-c","copy",W+"video.mp4"])
ins=["-i",W+"video.mp4","-i","/home/claude/bt-viral/godot/audio/music_lounge.ogg"]
a=[f"[1:a]atrim=start=2:duration={total},asetpts=PTS-STARTPTS,volume=0.6,afade=t=out:st={total-0.8}:d=0.8[m]"]
for j,(nm,tt,v) in enumerate(sfx):
    ins+=["-i",SFX+nm+".wav"]; ms=int(tt*1000); a.append(f"[{j+2}:a]adelay={ms}|{ms},volume={v}[s{j}]")
a.append("[m]"+"".join(f"[s{j}]" for j in range(len(sfx)))+f"amix=inputs={len(sfx)+1}:normalize=0,alimiter=limit=0.9[a]")
run(["ffmpeg","-v","error","-y"]+ins+["-filter_complex",";".join(a),"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-ac","2","-t",f"{total}",sys.argv[1]])
print("done",total)
