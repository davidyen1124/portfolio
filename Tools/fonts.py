"""The letters of the giant printed page and the game's own hand lettering as outlines: public/m/type.json (typeface.js format, only what is needed).
uv run --with fonttools --with brotli --with skia-pathops python Tools/fonts.py"""
import json, os
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont, OverlapMode
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment
CH = [chr(i) for i in range(32, 127)] + list('é’“”…·×−')
def outlines(f):
    k = 1000 / f['head'].unitsPerEm; r = lambda v: round(v * k); cm = f.getBestCmap(); gs = f.getGlyphSet(); G = {}
    for c in CH:
        n = cm.get(ord(c))
        if not n: continue
        p = DecomposingRecordingPen(gs); gs[n].draw(p); o = []
        for op, a in p.value:
            if op == 'moveTo': o += ['m', r(a[0][0]), r(a[0][1])]
            elif op == 'lineTo': o += ['l', r(a[0][0]), r(a[0][1])]
            elif op == 'curveTo': o += ['b', r(a[2][0]), r(a[2][1]), r(a[0][0]), r(a[0][1]), r(a[1][0]), r(a[1][1])]
            elif op == 'qCurveTo':
                for q, e in decomposeQuadraticSegment(a): o += ['q', r(e[0]), r(e[1]), r(q[0]), r(q[1])]
        G[c] = dict(ha=r(gs[n].width), x_min=0, x_max=r(gs[n].width), o=' '.join(map(str, o)))
    return dict(glyphs=G, familyName='x', ascender=r(f['hhea'].ascent), descender=r(f['hhea'].descent), underlinePosition=0, underlineThickness=0, boundingBox=dict(yMin=-250, xMin=0, yMax=1000, xMax=1000), resolution=1000)
puff = instantiateVariableFont(TTFont('node_modules/@fontsource-variable/dynapuff/files/dynapuff-latin-wght-normal.woff2'), {'wght': 700}, overlap=OverlapMode.REMOVE)
serif = TTFont('node_modules/@fontsource/eb-garamond/files/eb-garamond-latin-800-normal.woff2')
os.makedirs('public/m', exist_ok=True); s = json.dumps(dict(serif=outlines(serif), puff=outlines(puff)), separators=(',', ':')); open('public/m/type.json', 'w').write(s); print(len(s) // 1024, 'KB')
