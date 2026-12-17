import subprocess, io, sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np, cv2
S=2; svg=sys.argv[1]; outp=sys.argv[2]
cache={}
def piece(pid):
    if pid not in cache:
        png=subprocess.run(['rsvg-convert','-z',str(S),'-i',pid,svg],capture_output=True,check=True).stdout
        cache[pid]=Image.open(io.BytesIO(png)).convert('RGBA')
    return cache[pid]
def frame(prefix,w,h):
    g=lambda n: piece(f'{prefix}-{n}')
    tl,tr,bl=g('topleft'),g('topright'),g('bottomleft')
    L,Rt,Tp,Bt=tl.width,tr.width,tl.height,bl.height
    out=Image.new('RGBA',(w,h),(0,0,0,0)); mw,mh=max(w-L-Rt,1),h-Tp-Bt
    for im,pos in ((tl,(0,0)),(tr,(w-Rt,0)),(bl,(0,h-Bt)),(g('bottomright'),(w-Rt,h-Bt))): out.alpha_composite(im,pos)
    out.alpha_composite(g('top').resize((mw,Tp)),(L,0)); out.alpha_composite(g('bottom').resize((mw,Bt)),(L,h-Bt))
    out.alpha_composite(g('left').resize((L,mh)),(0,Tp)); out.alpha_composite(g('right').resize((Rt,mh)),(w-Rt,Tp))
    out.alpha_composite(g('center').resize((mw,mh)),(L,Tp)); return out
src=Image.open('/mnt/user-data/uploads/7d46f283-image.png').convert('RGB')
dock=Image.open('/home/claude/tasks/dock.png').convert('RGB')
icons=[dock.crop((int(15+i*108.75+22),20,int(15+i*108.75+86),98)) for i in range(8)]
bgs={'Lake':src.crop((700,1500,1720,1650)),'Sky':src.crop((900,60,1920,210)),'Busy foliage':src.crop((60,1040,1080,1190))}
# (state, icon, progress 0..1)
tasks=[('',0,0),('normal',1,0),('focus',3,0),('normal',2,.6),('hover',5,0),('minimized',6,0),('attention',7,0),('focus-hover',4,0)]
labels=['pinned','open','ACTIVE','downloading','hover','minimized','attention','active+hover']
def dockimg(bg):
    base=np.array(bg); W,H=bg.size; x0,y0,x1,y1=12,14,W-12,H-14
    blur=cv2.GaussianBlur(base,(0,0),18).astype(float)
    base[y0:y1,x0:x1]=(blur[y0:y1,x0:x1]*0.62+255*0.38).astype(np.uint8)
    im=Image.fromarray(base).convert('RGBA'); n=len(tasks); cw=(x1-x0-12)//n; th=y1-y0-4
    for i,(st,ic,pr) in enumerate(tasks):
        x=x0+6+i*cw; w=cw-4
        if st: im.alpha_composite(frame(st,w,th),(x+2,y0+2))
        if pr: im.alpha_composite(frame('progress',max(int(w*pr),8),th),(x+2,y0+2))
        icon=icons[ic].resize((50,50)); im.paste(icon,(x+cw//2-25,y0+2+th//2-27))
    return im.convert('RGB')
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
W,H=1020,150; n=len(tasks); cw=(W-24-12)//n
sheet=Image.new('RGB',(W+40,len(bgs)*(H+40)+70),(250,250,250)); d=ImageDraw.Draw(sheet)
for i,l in enumerate(labels): d.text((20+18+i*cw+cw//2,22),l,fill=(30,30,30),font=font,anchor='mt')
for j,(name,bg) in enumerate(bgs.items()):
    y=60+j*(H+40); d.text((20,y),name,fill=(90,90,90),font=font); sheet.paste(dockimg(bg),(20,y+26))
sheet.save(outp); print(sheet.size)
