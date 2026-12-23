"""One tapioca pearl, 80 triangles."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('pearl', 256, 4); p = k.part('pearl')
def m(n):
    c = n.mix(n.noise(9, 4, .6), '#160b07', '#2c150a'); c = n.mix(n.ss(n.noise(5, 3, .5), .55, .8) * .5, c, '#4a2410'); return out(c, n.clamp(.13 + n.noise(18, 4) * .16), 0, n.noise(7, 3) * .012 + n.noise(40, 3) * .0008, 0)
k.add(p, ico(.08, 2, c=(0, 0, .08)), m, sharp=0, wn=False); k.finish(view=(-20, 14), margin=.02)
