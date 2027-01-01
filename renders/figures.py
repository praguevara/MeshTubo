"""Joins the renders into the labelled figures used in the guides. Needs Pillow and the Inter font (any sans font works)."""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D=Path(__file__).resolve().parent; I=lambda n: Image.open(D/f'{n}.jpg').convert('RGB'); INK='#1c2024'
FONT=subprocess.check_output(['fc-match','-f','%{file}','Inter:medium'],text=True); font=lambda s: ImageFont.truetype(FONT,s)
def save(o,n): o.save(D/f'{n}.jpg',quality=90,optimize=True); print(n,o.size)

a,b=I('inside'),I('inside-electronics'); w=1700; a=a.resize((w,a.height*w//a.width)); b=b.resize((w,b.height*w//b.width)); h=a.height+12+b.height
p=I('post').crop((420,0,1080,2200)); p=p.resize((p.width*h//p.height,h)); o=Image.new('RGB',(p.width+12+w,h),'white')
for i,xy in ((p,(0,0)),(a,(p.width+12,0)),(b,(p.width+12,a.height+12))): o.paste(i,xy)
save(o,'figure-node')

o=Image.new('RGB',(1700,2350),'white'); d=ImageDraw.Draw(o)
for x,n,t in ((0,'post','Wood, or a short metal post:\nties only'),(860,'mast','Tall metal mast:\nties and two standoffs')):
    o.paste(I(n).crop((330,0,1170,2200)),(x,0)); d.multiline_text((x+6,2224),t,font=font(44),fill=INK,spacing=10)
save(o.resize((1157,1600),Image.LANCZOS),'figure-mounts')

o=Image.new('RGB',(1412,1412),'white'); d=ImageDraw.Draw(o)
for k,(n,t) in enumerate((('cap-open','Bottom cap, open'),('cap-shut','Clicked on, cut in half'),('buckle-open','Frame buckle, open'),('buckle-shut','Clicked shut, back cut away'))):
    x,y=k%2*712,k//2*712; o.paste(I(n).resize((700,700),Image.LANCZOS),(x,y)); d.text((x+24,y+22),t,font=font(26),fill=INK)
save(o,'figure-snaps')

f=I('frame'); o=Image.new('RGB',(f.width,f.height+80),'white'); o.paste(f,(0,0)); d=ImageDraw.Draw(o)
for x,t in ((255,'Battery clip'),(775,'Board tray'),(1400,'Mast'),(1900,'Rings'),(2185,'Tip ring')): d.text((x,f.height+40),t,font=font(38),fill=INK,anchor='mm')
save(o,'figure-frame')
