# blur an in-world TV (cut-off text) but keep skin (raised hands) sharp: src start dur out x y w h
import subprocess, sys, numpy as np
from PIL import Image, ImageFilter
src,st,du,out=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]; x,y,w,h=map(int,sys.argv[5:9])
W,H=1080,1920
dec=subprocess.Popen(["ffmpeg","-v","error","-ss",st,"-t",du,"-i",src,"-vf","scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","14","-preset","fast","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3).copy()
    r=f[y:y+h,x:x+w].astype(int)
    skin=(r[...,0]>110)&(r[...,0]-r[...,2]>58)&(r[...,0]>=r[...,1])
    m=Image.fromarray((skin*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
    m=np.asarray(m)[...,None]/255.0
    bl=np.asarray(Image.fromarray(f[y:y+h,x:x+w]).filter(ImageFilter.GaussianBlur(22))).astype(float)*0.8
    f[y:y+h,x:x+w]=(r*m+bl*(1-m)).astype(np.uint8)
    enc.stdin.write(f.tobytes())
enc.stdin.close(); enc.wait()
