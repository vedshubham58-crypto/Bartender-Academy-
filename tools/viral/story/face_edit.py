from PIL import Image, ImageDraw
SK=(250,172,150); K=(10,10,10)
src=Image.open('/tmp/toon/art/A_shock.webp').convert('RGB')
def edit(kind, out):
    S=6; x0,y0,x1,y1=240,200,380,345
    c=src.crop((x0,y0,x1,y1)).resize(((x1-x0)*S,(y1-y0)*S),Image.LANCZOS); d=ImageDraw.Draw(c)
    P=lambda x,y:((x-x0)*S,(y-y0)*S)
    def ell(a,b,cx,cy,**k): d.ellipse([P(cx-a,cy-b),P(cx+a,cy+b)],**k)
    if kind in("happy","blink"):
        for cx,cy in((280,242),(331,242)):
            ell(21,23,cx,cy+1,fill=SK)
            if kind=="happy": d.arc([P(cx-13,cy-6),P(cx+13,cy+16)],200,340,fill=K,width=4*S)
            else: d.line([P(cx-13,cy+3),P(cx+13,cy+3)],fill=K,width=4*S)
    if kind=="happy":
        ell(30,25,300,311,fill=SK)
        d.chord([P(276,296),P(326,334)],0,180,fill=K)
        d.chord([P(281,300),P(321,322)],0,180,fill=(255,255,255))
        d.chord([P(288,316),P(314,332)],180,360,fill=(230,110,120))
    c=c.resize((x1-x0,y1-y0),Image.LANCZOS); im=src.copy(); im.paste(c,(x0,y0)); im.save(out)
    im.crop((220,150,440,380)).resize((440,460)).save(out.replace('.png','_face.png'))
edit("happy","/tmp/toon/art/A_happy.png"); edit("blink","/tmp/toon/art/A_blink.png")
