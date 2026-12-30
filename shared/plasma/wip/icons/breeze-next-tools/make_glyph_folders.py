"""Put the Breeze Plus glyph (projects, steam) on the new folder, using folder-music as template."""
import re,sys
from svgelements import Path
IN,FIX=sys.argv[1],sys.argv[2]   # original upload tree, fixed tree (written into)
MUSIC_C={32:(16,18),48:(24,27),64:(32,37),96:(48,56),128:(64,74),256:(128,148)}
def glyph(name,size):
    src,scale=(size,1) if size<=96 else (64,size/64)
    s=open(f'{IN}/{src}/folder-{name}.svg').read()
    d=re.findall(r'\sd="([^"]*)"',s)[-1]
    b=Path(d).bbox(); cx,cy=(b[0]+b[2])/2*scale,(b[1]+b[3])/2*scale
    mx,my=MUSIC_C[size]; dx,dy=round(mx-cx),round(my-cy)
    t='translate(%g,%g)'%(dx,dy)+(' scale(%g)'%scale if scale!=1 else '')
    return '<path class="ColorScheme-Text" d="%s" fill="currentColor" opacity=".6" transform="%s"/>'%(d,t),(dx,dy,scale)
for size in MUSIC_C:
    tpl=open(f'{FIX}/{size}/folder-music.svg').read()
    # the decal group is the first <g> inside the content group
    i=tpl.find('<g',tpl.find('<g id="content"')+2); depth=0; j=i
    for m in re.finditer(r'<g\b|</g>',tpl[i:]):
        depth+= 1 if m.group(0)=='<g' else -1
        if depth==0: j=i+m.end(); break
    for name in ('projects','steam'):
        g,info=glyph(name,size)
        open(f'{FIX}/{size}/folder-{name}.svg','w').write(tpl[:i]+g+tpl[j:]); print(size,name,info)
