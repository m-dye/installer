import sys,re,subprocess,io,os
from PIL import Image
# simulate KIconLoader: replace the current-color-scheme stylesheet
SHEET={'light':dict(Text='#232629',Background='#eff0f1',Highlight='#3daee9',HighlightedText='#ffffff',PositiveText='#27ae60',NeutralText='#f67400',NegativeText='#da4453',Accent='#3daee9'),
       'dark':dict(Text='#fcfcfc',Background='#202326',Highlight='#3daee9',HighlightedText='#ffffff',PositiveText='#27ae60',NeutralText='#f67400',NegativeText='#da4453',Accent='#3daee9')}
def kde(svg,scheme):
    css=''.join('.ColorScheme-%s{ color:%s; }'%kv for kv in SHEET[scheme].items())
    return re.sub(r'(<style[^>]*id="current-color-scheme"[^>]*>).*?(</style>)',lambda m:m.group(1)+css+m.group(2),svg,count=1,flags=re.S)
def r(svg,s):
    p=subprocess.run(['rsvg-convert','-w',str(s),'-h',str(s)],input=svg.encode(),capture_output=True)
    if p.returncode: return Image.new('RGBA',(s,s),(255,0,0,255))
    return Image.open(io.BytesIO(p.stdout)).convert('RGBA')
if __name__=='__main__':
    # args: out.png size mode(raw|light|dark) files...
    out,size,modes=sys.argv[1],int(sys.argv[2]),sys.argv[3].split(',')
    files=sys.argv[4:]; pad=8
    bg={'raw':(240,240,242,255),'light':(239,240,241,255),'dark':(32,35,38,255)}
    W=len(files)*(size+pad)+pad; H=len(modes)*(size+pad)+pad
    c=Image.new('RGBA',(W,H),(128,128,128,255))
    for j,m in enumerate(modes):
        row=Image.new('RGBA',(W,size+pad),bg[m]); c.paste(row,(0,j*(size+pad)+pad//2))
        for i,f in enumerate(files):
            svg=open(f).read()
            if m!='raw': svg=kde(svg,m)
            c.alpha_composite(r(svg,size),(pad+i*(size+pad),pad+j*(size+pad)))
    sc=max(1,128//size)
    c.resize((W*sc,H*sc),Image.NEAREST).save(out)
