import json, subprocess, os, sys
F="/mnt/skills/examples/canvas-design/canvas-fonts/"; SFX="/tmp/sfx/out/"
SRC="/tmp/tier/tier.avi"; W="/tmp/tedit/w/"; os.makedirs(W,exist_ok=True)
st=json.load(open("/tmp/tier/stats.json"))
ab=[e for e in st["events"] if e["kind"]=="abc"]
assert len(ab)==5, ab
# drink order as rendered, tier per drink
D=[("MOSCOW MULE","C",3),("COSMOPOLITAN","A",1),("TEQUILA SUNRISE","B",2),("ESPRESSO MARTINI","A",1),("LONG ISLAND","S",0)]
WORD={"S":"HARDEST","A":"HARD","B":"MEDIUM","C":"EASY"}
TCOL={"S":"0xFF4F5E","A":"0xFF9F3C","B":"0xFFD23C","C":"0x3CFF7A"}
CROP=tuple(int(x) for x in os.environ.get("CROP","1000,889,210,775").split(","))
TH=tuple(int(x) for x in os.environ.get("TH","560,560,430,880").split(","))
def run(c): subprocess.run(c,check=True)
n=[0]
def txt(v,size,color,x,y,font="BigShoulders-Bold.ttf",en="",bw=6):
    n[0]+=1; p=f"{W}t{n[0]}.txt"; open(p,"w").write(v)
    s=f"drawtext=fontfile={F}{font}:textfile={p}:fontsize={size}:fontcolor={color}:x={x}:y={y}:borderw={bw}:bordercolor=black"
    return s+(f":enable='{en}'" if en else "")
# panel clips
parts=[]
def clip(start,dur,speed=1.0):
    o=f"{W}p{len(parts)}.mp4"
    run(["ffmpeg","-v","error","-y","-ss",f"{start:.3f}","-t",f"{dur*speed:.3f}","-i",SRC,"-vf",
         f"setpts=(PTS-STARTPTS)/{speed},crop={CROP[0]}:{CROP[1]}:{CROP[2]}:{CROP[3]},scale=1080:960:flags=lanczos,setsar=1,fps=30",
         "-an","-t",f"{dur:.3f}","-c:v","libx264","-crf","16","-preset","fast",o]); parts.append(o)
for e in ab: clip(e["at"]+1.6,0.3)
for e in ab: clip(e["at"]+0.35,2.4)
clip(ab[4]["at"]+0.6,2.6,0.8)
open(W+"l.txt","w").write("".join(f"file '{p}'\n" for p in parts))
run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",W+"l.txt","-c","copy",W+"panel.mp4"])
# thumbnails
for i,e in enumerate(ab):
    run(["ffmpeg","-v","error","-y","-ss",f"{e['at']+1.6:.3f}","-i",SRC,"-frames:v","1","-vf",
         f"crop={TH[0]}:{TH[1]}:{TH[2]}:{TH[3]},scale=150:150,pad=158:158:4:4:color=white",W+f"th{i}.png"])
TOP=1150; RH=182
slots={}; fl=[]; ins=["-loop","1","-i","/tmp/tedit/board.png","-i",W+"panel.mp4"]
for i in range(5): ins+=["-loop","1","-i",W+f"th{i}.png"]
g="[0:v]trim=duration=16.1,setpts=PTS-STARTPTS[b];[b][1:v]overlay=0:170[v0]"
cur="v0"; sfx=[("boom",0.0,0.9),("whoosh",0.05,0.6)]
for k in range(5): sfx.append(("tick",0.3*k,0.6))
for i,(name,tier,row) in enumerate(D):
    T=1.5+2.4*i; s=slots.get(row,0); slots[row]=s+1
    x=210+s*172; y=TOP+row*RH+4; at=T+1.5
    g+=f";[{cur}][{i+2}:v]overlay={x}:{y}:enable='gte(t,{at:.2f})'[v{i+1}]"; cur=f"v{i+1}"
    fl.append(txt(name,72,"white","(w-text_w)/2",1010,en=f"between(t,{T:.2f},{T+2.4:.2f})"))
    fl.append(f"drawbox=x=340:y=440:w=400:h=250:color={TCOL[tier]}:t=fill:enable='between(t,{at:.2f},{T+2.4:.2f})'")
    fl.append(txt(f"{tier} TIER",96,"black","(w-text_w)/2",470,"Boldonse-Regular.ttf",f"between(t,{at:.2f},{T+2.4:.2f})",0))
    fl.append(txt(WORD[tier],58,"black","(w-text_w)/2",600,en=f"between(t,{at:.2f},{T+2.4:.2f})",bw=0))
    sfx+= [("whoosh",T,0.5),("boom" if tier=="S" else "pop",at,0.9 if tier=="S" else 0.8)]
# title bar + hook + final
fl=[txt("BARTENDER TIER LIST",50,"white","(w-text_w)/2",30,"Boldonse-Regular.ttf"),
    txt("HARDEST COCKTAILS TO MAKE",54,"0xFFC93C","(w-text_w)/2",106)]+fl
fl+=[ "drawbox=x=0:y=470:w=1080:h=300:color=0x0d0a14@0.8:t=fill:enable='lt(t,1.5)'",
    txt("HOW HARD TO MAKE?",62,"white","(w-text_w)/2",510,"Boldonse-Regular.ttf","lt(t,1.5)"),
    txt("S = HARDEST, C = EASIEST",62,"0xFFC93C","(w-text_w)/2",640,"Boldonse-Regular.ttf","lt(t,1.5)"),
    "drawbox=x=0:y=430:w=1080:h=360:color=0x0d0a14@0.85:t=fill:enable='gte(t,13.5)'",
    txt("AGREE OR WRONG?",64,"white","(w-text_w)/2",470,"Boldonse-Regular.ttf","gte(t,13.5)"),
    txt("FIX MY TIER LIST",64,"0xFFC93C","(w-text_w)/2",590,"Boldonse-Regular.ttf","gte(t,13.5)"),
    txt("IN THE COMMENTS",56,"white","(w-text_w)/2",705,en="gte(t,13.5)")]
fl+=[txt("HARDEST",58,"0xFF4F5E","1040-text_w",TOP+50),txt("EASIEST",58,"0x3CFF7A","1040-text_w",TOP+3*RH+50)]
sfx.append(("ding",13.55,0.8))
g+=f";[{cur}]"+",".join(fl)+",fps=30,format=yuv420p[v]"
run(["ffmpeg","-v","error","-y"]+ins+["-filter_complex",g,"-map","[v]","-t","16.1","-c:v","libx264","-crf","17","-preset","fast",W+"main.mp4"])
# end card
end=[txt("BARTENDER:",92,"white","(w-text_w)/2",560,"Boldonse-Regular.ttf"),
     txt("COCKTAIL ACADEMY",74,"0xFFC93C","(w-text_w)/2",690,"Boldonse-Regular.ttf"),
     txt("DOWNLOAD NOW",64,"0xFFC93C","(w-text_w)/2",1090,"Boldonse-Regular.ttf"),
     txt("Free on Google Play",58,"white","(w-text_w)/2",1190,"Outfit-Bold.ttf"),
     txt("Make every drink in the game",48,"white","(w-text_w)/2",1280,"Outfit-Bold.ttf"),
     txt("18+ only. Drink responsibly.",40,"white","(w-text_w)/2",1740,"Outfit-Regular.ttf")]
e=ab[4]["at"]
run(["ffmpeg","-v","error","-y","-ss",f"{e+0.5:.3f}","-t","2.3","-i",SRC,"-vf",
     f"setpts=(PTS-STARTPTS)/0.85,crop=700:1244:290:380,scale=1080:1920,boxblur=18:2,eq=brightness=-0.3,"+",".join(end)+",fps=30,format=yuv420p",
     "-an","-t","2.6","-c:v","libx264","-crf","17","-preset","fast",W+"end.mp4"])
sfx.append(("whoosh",16.1,0.5))
open(W+"l2.txt","w").write(f"file '{W}main.mp4'\nfile '{W}end.mp4'\n")
run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",W+"l2.txt","-c","copy",W+"video.mp4"])
# audio
ins=["-i",W+"video.mp4","-stream_loop","-1","-i","/home/claude/bt-viral/godot/audio/music_disco.ogg"]
a=["[1:a]atrim=start=4:duration=18.7,asetpts=PTS-STARTPTS,volume=0.55,afade=t=out:st=17.9:d=0.8[m]"]
for j,(nm,t,v) in enumerate(sfx):
    ins+=["-i",SFX+nm+".wav"]; ms=int(t*1000)
    a.append(f"[{j+2}:a]adelay={ms}|{ms},volume={v}[s{j}]")
a.append("[m]"+"".join(f"[s{j}]" for j in range(len(sfx)))+f"amix=inputs={len(sfx)+1}:normalize=0,alimiter=limit=0.9[a]")
run(["ffmpeg","-v","error","-y"]+ins+["-filter_complex",";".join(a),"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-ac","2","-t","18.7",sys.argv[1]])
print("done")
