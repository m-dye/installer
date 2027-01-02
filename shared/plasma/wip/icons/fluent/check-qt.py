"""Compare Fluent icons in Qt before and after unclip.py, against rsvg.
usage: check-qt.py BASE_COPY OUT_DIR   (prints pixels differing from rsvg, before and after)"""
import os,subprocess,sys,io
os.environ['QT_QPA_PLATFORM']='offscreen'
from PySide6.QtGui import QGuiApplication,QImage,QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtCore import Qt,QRectF,QByteArray
from PIL import Image,ImageChops
app=QGuiApplication([])
def qt(data,size=96):
    r=QSvgRenderer(QByteArray(data))
    im=QImage(size,size,QImage.Format_ARGB32); im.fill(Qt.transparent)
    p=QPainter(im); p.setRenderHint(QPainter.Antialiasing); r.render(p,QRectF(0,0,size,size)); p.end()
    buf=im.bits().tobytes()
    return Image.frombuffer('RGBA',(size,size),buf,'raw','BGRA',0,1).copy()
def rs(data,size=96):
    return Image.open(io.BytesIO(subprocess.run(['rsvg-convert','-w',str(size),'-h',str(size)],input=data,capture_output=True).stdout)).convert('RGBA')
def diff(a,b):
    d=ImageChops.difference(a,b); return sum(1 for px in d.get_flattened_data() if max(px)>40)
IN = sys.argv[1] if len(sys.argv) > 1 else '/tmp/fl/in'; OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/fl/batch'; os.makedirs(OUT,exist_ok=True)
rows=[]
for root,_,fs in os.walk(IN):
    for f in fs:
        p=os.path.join(root,f)
        if os.path.islink(p) or not f.endswith('.svg'): continue
        s=open(p,'rb').read()
        if b'clip-path="url' not in s: continue
        rel=os.path.relpath(p,IN); o=os.path.join(OUT,rel); os.makedirs(os.path.dirname(o),exist_ok=True)
        subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)), 'unclip.py'),p,o],capture_output=True)
        t=open(o,'rb').read()
        ref=rs(s); before=diff(qt(s),ref); after=diff(qt(t),ref); change=diff(qt(s),qt(t))
        rows.append((rel,before,after,change))
rows.sort(key=lambda r:-r[1])
for r in rows: print(f'{r[0]:60} qt-vs-rsvg before {r[1]:5} after {r[2]:5} changed {r[3]:5}')
