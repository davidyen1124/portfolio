# woff2 -> ttf (+ a fixed weight) for the 3D letters: uv run --with fonttools --with brotli --with skia-pathops python Tools/fonts.py
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont, OverlapMode
import glob
C = '.cache/fonts/'
v = TTFont('node_modules/@fontsource-variable/bricolage-grotesque/files/bricolage-grotesque-latin-wght-normal.woff2'); v = instantiateVariableFont(v, {'wght': 800}, overlap=OverlapMode.REMOVE); v.flavor = None; v.save(C + 'bricolage.ttf')
for n, w in (('alfa-slab-one', 400), ('fredoka', 700), ('bebas-neue', 400), ('poppins', 700), ('archivo-black', 400), ('titan-one', 400), ('limelight', 400)):
    f = TTFont(f'{C}{n}/files/{n}-latin-{w}-normal.woff2'); f.flavor = None; f.save(C + n + '.ttf')
