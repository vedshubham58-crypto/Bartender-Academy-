# Cartoon storyteller shots: key drawings (image tool) played in code with holds, pop-in overshoot,
# slow push, impact shake, pose swaps with a squash smear, captions sliding in. 1080x1920 @30.
import numpy as np, subprocess, math, json
from PIL import Image, ImageFilter
W,H,FPS=1080,1920,30
def load(p):
    im=Image.open(p).convert("RGB"); s=max(W/im.width,H/im.height)*1.12  # room for camera moves
    return im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
def ease_back(x):  # overshoot
    c=1.9; x=min(max(x,0),1); return 1+ (c+1)*(x-1)**3 + c*(x-1)**2
def shot(out, poses, dur, cards=(), push=(1.0,1.04), shakes=(), focus=(0.5,0.45), gpath="/tmp/story30/g/", green=None, draw=None, blur=0):
    """poses: [(t, path)]; cards: [(png, t, y)]; shakes: [t]; green: fn(frame_idx)->RGB image for a #00FF00 screen"""
    ims=[(t,load(p)) for t,p in poses]
    cs=[(Image.open(gpath+c[0]+".png").convert("RGBA"),c[1],c[2],(c[3] if len(c)>3 else 99),(c[4] if len(c)>4 else None)) for c in cards]
    enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-crf","17","-preset","fast","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    n=round(dur*FPS)
    for f in range(n):
        t=f/FPS
        k=max(i for i,(t0,_) in enumerate(ims) if t0<=t+1e-6); t0,src=ims[k]; dt=t-t0
        z=push[0]+(push[1]-push[0])*(t/dur)
        pop=ease_back(dt/0.28) if dt<0.28 else 1.0
        z*= 1.0+0.10*(1-pop) if dt<0.28 else 1.0
        sq=1.0
        if k>0 and dt<0.1: sq=1.0+0.05*math.sin(dt/0.1*math.pi)   # squash smear on a pose change
        sx,sy=0,0
        for st in shakes:
            if 0<=t-st<0.35: a=(1-(t-st)/0.35)*22; sx=a*math.sin(t*90); sy=a*math.cos(t*77)
        bw,bh=src.size; cw,ch=W/z*sq, H/z/sq
        cx=bw*focus[0]+sx; cy=bh*focus[1]+sy
        x0=min(max(cx-cw/2,0),bw-cw); y0=min(max(cy-ch*focus[1]*2/2,0),bh-ch)
        fr=src.crop((round(x0),round(y0),round(x0+cw),round(y0+ch))).resize((W,H),Image.BILINEAR)
        if blur: fr=fr.filter(ImageFilter.GaussianBlur(blur))
        if green is not None:
            a=np.asarray(fr).astype(int); m=(a[...,1]>150)&(a[...,0]<120)&(a[...,2]<120)
            if m.sum()>500:
                ys,xs=np.nonzero(m); bx=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
                g=green(f).resize((bx[2]-bx[0],bx[3]-bx[1]),Image.BILINEAR)
                mk=Image.fromarray((m[bx[1]:bx[3],bx[0]:bx[2]]*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))
                fr.paste(g,(bx[0],bx[1]),mk)
        if k>0 and dt<0.05: fr=Image.blend(fr,Image.new("RGB",(W,H),"white"),0.35)
        fr=fr.convert("RGBA")
        if draw: draw(t,f,fr)
        for im,ct,y,un,cx in cs:
            if t<ct or t>un: continue
            p=min((t-ct)/0.22,1); a=im.copy(); a.putalpha(a.getchannel("A").point(lambda v:int(v*p)))
            fr.alpha_composite(a,(((W-im.width)//2 if cx is None else cx),int(y+70*(1-p))))
        enc.stdin.write(fr.convert("RGB").tobytes())
    enc.stdin.close(); enc.wait(); return out
