import subprocess, io, sys, re
from PIL import Image, ImageDraw, ImageFont
import numpy as np, cv2
S=2; TW,TH=52,48
def loader(svg):
    cache={}; txt=open(svg).read()
    def piece(pid):
        if pid not in cache:
            png=subprocess.run(['rsvg-convert','-z',str(S),'-i',pid,svg],capture_output=True).stdout
            cache[pid]=Image.open(io.BytesIO(png)).convert('RGBA') if png else None
        return cache[pid]
    def margin(side):
        m=re.search(rf'<rect[^>]*id="normal-hint-{side}-margin"[^>]*>',txt,re.S)
        if not m:
            b=piece('normal-'+{'top':'top','bottom':'bottom','left':'left','right':'right'}[side])
            return (b.height if side in('top','bottom') else b.width)//S
        t=m.group(0); k='height' if side in('top','bottom') else 'width'
        return float(re.search(rf'\b{k}="([0-9.]+)"',t).group(1))
    return piece, margin
def frame(piece,prefix,w,h):
    g=lambda n: piece(f'{prefix}-{n}')
    if g('center') is None: return None
    tl,tr,bl=g('topleft'),g('topright'),g('bottomleft')
    L,Rt,Tp,Bt=tl.width,tr.width,tl.height,bl.height
    out=Image.new('RGBA',(w,h),(0,0,0,0)); mw,mh=max(w-L-Rt,1),max(h-Tp-Bt,1)
    for im,pos in ((tl,(0,0)),(tr,(w-Rt,0)),(bl,(0,h-Bt)),(g('bottomright'),(w-Rt,h-Bt))): out.alpha_composite(im,pos)
    out.alpha_composite(g('top').resize((mw,Tp)),(L,0)); out.alpha_composite(g('bottom').resize((mw,Bt)),(L,h-Bt))
    out.alpha_composite(g('left').resize((L,mh)),(0,Tp)); out.alpha_composite(g('right').resize((Rt,mh)),(w-Rt,Tp))
    out.alpha_composite(g('center').resize((mw,mh)),(L,Tp)); return out
src=Image.open('/mnt/user-data/uploads/7d46f283-image.png').convert('RGB')
dock=Image.open('/home/claude/tasks/dock.png').convert('RGB')
icons=[dock.crop((int(15+i*108.75+22),20,int(15+i*108.75+86),98)) for i in range(8)]
tasks=[('',0,0),('normal',1,0),('focus',3,0),('focus-hover',4,0),('normal',2,.6),('normal-hover',5,0),('minimized',6,0),('attention',7,0)]
labels=['pinned','open','ACTIVE','active+hover','download 60%','hover','minimized','attention']
def dockimg(svg,bg):
    piece,margin=loader(svg); mt,mb,ml,mr=(margin(s) for s in('top','bottom','left','right'))
    w,h=TW*S,TH*S; n=len(tasks)
    base=np.array(bg.resize((n*w+40,h+28))); x0,y0=20,14
    blur=cv2.GaussianBlur(base,(0,0),18).astype(float)
    base[y0:y0+h,x0:x0+n*w]=(blur[y0:y0+h,x0:x0+n*w]*0.5+255*0.5).astype(np.uint8)
    im=Image.fromarray(base).convert('RGBA')
    for i,(st,ic,pr) in enumerate(tasks):
        x=x0+i*w
        hv={'normal-hover':'hover','focus-hover':'hover','minimized-hover':'hover','attention-hover':'hover'}
        name=st
        if st and piece(f'{st}-center') is None: name=hv.get(st,st)
        if name:
            f=frame(piece,name,w,h)
            if f: im.alpha_composite(f,(x,y0))
        size=int(min(w-(ml+mr)*S,h-(mt+mb)*S))
        cx=x+int(ml*S)+(w-int((ml+mr)*S))//2; cy=y0+int(mt*S)+(h-int((mt+mb)*S))//2
        ico=icons[ic].resize((size,size)); im.paste(ico,(cx-size//2,cy-size//2))
        if pr:
            f=frame(piece,'progress',max(int(w*pr),8),h)
            if f: im.alpha_composite(f,(x,y0))
    return im.convert('RGB')
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
bg=src.crop((700,1500,1720,1650)); sky=src.crop((900,60,1920,210))
rows=[('Uploaded file, Lake','up.svg',bg),('Rebuilt, Lake','pill.svg',bg),('Rebuilt, Sky','pill.svg',sky)]
imgs=[(t,dockimg(f,b)) for t,f,b in rows]
W=imgs[0][1].width; H=imgs[0][1].height
sheet=Image.new('RGB',(W+40,len(imgs)*(H+40)+50),(250,250,250)); d=ImageDraw.Draw(sheet)
for i,l in enumerate(labels): d.text((40+i*TW*S+TW*S//2,18),l,fill=(30,30,30),font=font,anchor='mt')
for j,(t,im) in enumerate(imgs):
    y=50+j*(H+40); d.text((20,y),t,fill=(90,90,90),font=font); sheet.paste(im,(20,y+22))
sheet.save(sys.argv[1]); print(sheet.size)
