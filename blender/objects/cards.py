"""test pictures for screen / print faces in the previews (not shipped)"""
import os
from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'tmp')
for n, bg, fg in (('light', '#efe9dc', '#23303f'), ('dark', '#05070a', '#ffd48a')):
    i = Image.new('RGB', (512, 512), bg); d = ImageDraw.Draw(i); d.rectangle((14, 14, 498, 498), outline=fg, width=5); d.text((60, 60), 'TOP', fill=fg, font_size=120); d.line((60, 260, 450, 260), fill=fg, width=8); d.text((60, 300), 'left', fill=fg, font_size=100); d.ellipse((400, 60, 450, 110), fill=fg); i.save(f'{D}/card_{n}.png')
