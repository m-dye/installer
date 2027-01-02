import sys, os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtCore import Qt, QRectF
app = QGuiApplication([])
def render(path, size, out):
    r = QSvgRenderer(path)
    im = QImage(size, size, QImage.Format_ARGB32_Premultiplied); im.fill(Qt.transparent)
    p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); r.render(p, QRectF(0, 0, size, size)); p.end()
    im.save(out)
for a in sys.argv[1:]:
    path, size, out = a.split(',')
    render(path, int(size), out)
