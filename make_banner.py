"""Generate the animated Butterfly Mansion header. Requires Pillow (pip install pillow)."""
from pathlib import Path
from math import sin, cos, pi, exp
from random import Random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

NAME = 'Jaima Islam'
TITLE = 'Butterfly Mansion'
TAGLINE = 'Grace in bloom. Precision in code.'
W, H = 840, 360
FRAMES = 72
OUT = Path(__file__).resolve().parents[1] / 'assets'


def font(size, mono=False):
    candidates = ['DejaVuSansMono.ttf', 'consola.ttf'] if mono else ['DejaVuSerif.ttf', 'georgia.ttf']
    for f in candidates:
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)

# Midnight background with lavender and rose light.
small = Image.new('RGB', (210, 90))
for y in range(90):
    for x in range(210):
        u,v=x/209,y/89
        a=exp(-((u-.20)/.34)**2-((v-.44)/.35)**2)
        b=exp(-((u-.84)/.39)**2-((v-.65)/.48)**2)
        small.putpixel((x,y), (int(19+42*a+51*b),int(14+28*a+19*b),int(32+65*a+34*b)))
background=small.resize((W,H),Image.Resampling.BICUBIC).convert('RGBA')


def butterfly(im, x, y, scale, t):
    # Butterfly wings fold and open, with a gentle lavender halo.
    flap = .30+.70*abs(cos(t*4))
    glow=Image.new('RGBA',(W,H))
    gd=ImageDraw.Draw(glow)
    gd.ellipse((x-30*scale,y-25*scale,x+30*scale,y+25*scale),fill=(184,137,255,80))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12*scale)))
    d=ImageDraw.Draw(im)
    for side in (-1,1):
        def p(u,v): return (x+side*u*scale*flap,y+v*scale)
        upper=[(1,0),(5,-10),(15,-20),(27,-24),(29,-12),(24,-3),(14,3),(5,5)]
        lower=[(2,3),(14,3),(23,8),(21,17),(14,21),(7,15)]
        for wing in (upper,lower):
            d.polygon([p(*q) for q in wing],fill='#efae50',outline='#30263e',width=max(1,int(2*scale)))
        for q in ((25,-19),(21,-7),(15,-16),(12,11),(19,10)):
            d.line([p(2,1),p(*q)],fill='#57405b',width=max(1,int(scale)))
        for u,v in ((25,-17),(26,-12),(23,-6),(19,14),(14,17)):
            xx,yy=p(u,v); r=max(.7,1.25*scale)
            d.ellipse((xx-r,yy-r,xx+r,yy+r),fill='#f8e8ff')
    d.line((x,y-8*scale,x,y+12*scale),fill='#372a48',width=max(2,int(3*scale)))
    d.line((x,y-7*scale,x-5*scale,y-16*scale),fill='#bca2d6',width=1)
    d.line((x,y-7*scale,x+5*scale,y-16*scale),fill='#bca2d6',width=1)


def flower(d,x,y,r,angle,alpha=190):
    for k in range(5):
        theta=angle+2*pi*k/5
        px=x+r*.63*cos(theta); py=y+r*.63*sin(theta)
        d.ellipse((px-r*.48,py-r*.48,px+r*.48,py+r*.48),fill=(242,174,210,alpha))
    d.ellipse((x-r*.19,y-r*.19,x+r*.19,y+r*.19),fill=(157,89,142,alpha))

rng=Random(12)
petals=[(rng.uniform(20,W-20),rng.random(),rng.uniform(2,6),rng.random()*2*pi) for _ in range(12)]
frames=[]
for i in range(FRAMES):
    t=2*pi*i/FRAMES
    im=background.copy()
    layer=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(layer)
    for x,phase,r,a in petals:
        yy=((phase+i/FRAMES)%1)*(H+24)-12
        flower(d,x+15*sin(t+a),yy,r,t+a,85)
    flower(d,721+5*sin(t),48,11,t,140)
    flower(d,754,290+8*cos(t),15,-t,200)
    im.alpha_composite(layer)
    for x,y,s,phase in [(92,70,1.05,0),(750,239,1.15,2),(228,280,.60,4)]:
        butterfly(im,x+12*sin(t+phase),y+10*cos(t+phase),s,t+phase)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((5,5,W-6,H-6),radius=25,outline='#62436f',width=1)
    d.text((W/2,138),TITLE,font=font(55),fill='#faeaff',anchor='mm')
    d.text((W/2,205),NAME,font=font(35),fill='#e9ccef',anchor='mm')
    typed=int(len(TAGLINE)*min(1,max(0,(i-3)/35)))
    if i>=65: typed=int(len(TAGLINE)*(FRAMES-i)/7)
    f=font(20,mono=True)
    left=(W-d.textlength(TAGLINE,font=f))/2
    d.text((left,263),TAGLINE[:typed]+('|' if i%12<7 else ''),font=f,fill='#f2bae7',anchor='lm')
    frames.append(im.convert('RGB').quantize(colors=128))
OUT.mkdir(exist_ok=True)
frames[0].save(OUT/'banner.gif',save_all=True,append_images=frames[1:],duration=80,loop=0,disposal=2,optimize=False)
frames[45].convert('RGB').save(OUT/'banner-preview.png')
print('Generated banner.gif and banner-preview.png')
