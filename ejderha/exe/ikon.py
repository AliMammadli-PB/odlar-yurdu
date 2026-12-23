# Draws the icon: a flame that is also a dragon's head (ikon.ico + ikon.png).
from PIL import Image, ImageDraw, ImageFilter
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S = 1024
def curve(p, n=40):
    out = []
    for (a, b, c, d) in p:
        for i in range(n):
            t = i / n; u = 1 - t
            out.append(tuple(S * (u**3*a[k] + 3*u*u*t*b[k] + 3*u*t*t*c[k] + t**3*d[k]) for k in (0, 1)))
    return out
def shape(p, top, bot):
    m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).polygon(curve(p), fill=255)
    g = Image.new('RGB', (1, S)); g.putdata([tuple(int(top[k] + (bot[k]-top[k]) * y / S) for k in range(3)) for y in range(S)])
    return g.resize((S, S)), m
im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((24, 24, S-24, S-24), 210, fill=(17, 12, 14, 255), outline=(120, 52, 18, 255), width=14)
# outer flame: three tongues, the left one is the horn
outer = [((.50,.93),(.20,.93),(.13,.70),(.20,.52)), ((.20,.52),(.22,.44),(.20,.34),(.16,.26)), ((.16,.26),(.28,.30),(.35,.38),(.37,.46)),
         ((.37,.46),(.44,.36),(.46,.22),(.40,.08)), ((.40,.08),(.60,.16),(.68,.32),(.66,.46)), ((.66,.46),(.71,.42),(.73,.36),(.72,.30)),
         ((.72,.30),(.86,.44),(.92,.62),(.80,.80)), ((.80,.80),(.73,.90),(.62,.93),(.50,.93))]
g, m = shape(outer, (255, 176, 74), (196, 38, 14))
glow = Image.new('RGBA', (S, S), (255, 96, 20, 0)); glow.putalpha(m.filter(ImageFilter.GaussianBlur(46)).point(lambda v: v * 6 // 10))
card = Image.new('L', (S, S), 0); ImageDraw.Draw(card).rounded_rectangle((36, 36, S-36, S-36), 200, fill=255)
im.paste(Image.alpha_composite(im, glow), (0, 0), card); im.paste(g, (0, 0), m)
inner = [((.50,.93),(.32,.92),(.27,.78),(.33,.66)), ((.33,.66),(.40,.58),(.49,.52),(.50,.40)), ((.50,.40),(.62,.50),(.72,.62),(.70,.76)), ((.70,.76),(.68,.88),(.60,.93),(.50,.93))]
g, m = shape(inner, (255, 236, 170), (255, 150, 40)); im.paste(g, (0, 0), m)
# slit eye
e = [((.415,.745),(.46,.67),(.55,.67),(.60,.715)), ((.60,.715),(.56,.80),(.47,.80),(.415,.745))]
d = ImageDraw.Draw(im); d.polygon(curve(e), fill=(38, 10, 8, 255)); d.ellipse((S*.487, S*.690, S*.527, S*.780), fill=(255, 196, 60, 255))
im.resize((256, 256), Image.LANCZOS).save('ikon.png')
im.resize((256, 256), Image.LANCZOS).save('ikon.ico', sizes=[(n, n) for n in (16, 20, 24, 32, 40, 48, 64, 128, 256)])
