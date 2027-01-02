"""Fruitful 2027 campaign art: sunburst background and transparent overlay (vine, grapes, lettering, footer)."""
import math, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D='/home/claude/work/campaign/'
PURPLE=(152,30,151,255); CHAR=(52,55,53,255); LAV=(193,164,202,255); LAV2=(204,180,212,255); WHITE=(255,255,255,255); VEIN=(193,164,202,255)
S=2
LOGO='/home/claude/vineop-media/clients/vinedentity/brand/10_Vinedentity_Logo_Primary_Light_Backgrounds.png'
def font(n,sz): return ImageFont.truetype(D+n+'.ttf', int(sz*S))
def bg(W,H,cx=None,cy=None):
    w,h=W*S,H*S; im=Image.new('RGBA',(w,h),LAV); d=ImageDraw.Draw(im)
    cx=(W/2 if cx is None else cx)*S; cy=(H*0.53 if cy is None else cy)*S; R=(w+h)
    n=28
    for i in range(0,n,2):
        a0=2*math.pi*i/n; a1=2*math.pi*(i+1)/n
        d.polygon([(cx,cy),(cx+R*math.cos(a0),cy+R*math.sin(a0)),(cx+R*math.cos(a1),cy+R*math.sin(a1))],fill=LAV2)
    return im.resize((W,H),Image.LANCZOS)
LEAF=[(0,-1.0),(0.18,-0.62),(0.52,-0.76),(0.48,-0.36),(0.98,-0.34),(0.70,-0.02),(0.88,0.28),(0.42,0.30),(0.46,0.70),(0.10,0.52),(0,0.62),(-0.10,0.52),(-0.46,0.70),(-0.42,0.30),(-0.88,0.28),(-0.70,-0.02),(-0.98,-0.34),(-0.48,-0.36),(-0.52,-0.76),(-0.18,-0.62)]
def leaf(d,x,y,r,ang,col):
    c,s=math.cos(math.radians(ang)),math.sin(math.radians(ang))
    T=lambda px,py:((x+r*(px*c-py*s))*S,(y+r*(px*s+py*c))*S)
    d.polygon([T(*p) for p in LEAF],fill=col)
    v=VEIN if col!=WHITE else LAV
    d.line([T(0,0.9),T(0,-0.68)],fill=v,width=max(2,int(r*0.08*S)))
    for a,b in [((0,0.2),(0.55,-0.22)),((0,0.2),(-0.55,-0.22)),((0,0.42),(0.5,0.22)),((0,0.42),(-0.5,0.22))]:
        d.line([T(*a),T(*b)],fill=v,width=max(2,int(r*0.06*S)))
def grape(d,x,y,r,col):
    d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=col,outline=LAV,width=max(2,int(r*0.12*S)))
    hr=r*0.22; hx,hy=x-r*0.38,y-r*0.36
    d.ellipse([(hx-hr)*S,(hy-hr)*S,(hx+hr)*S,(hy+hr)*S],fill=WHITE)
def cluster(d,cx,top,r):
    leaf(d,cx+r*0.9,top-r*0.5,r*1.5,25,WHITE)
    rows=[4,5,4,3,2,1]
    dark={(0,0),(1,1),(2,2),(4,0)}
    for i,n in enumerate(rows):
        y=top+i*r*1.52
        for j in range(n):
            x=cx+(j-(n-1)/2)*r*1.76
            grape(d,x,y,r,CHAR if (i,j) in dark else PURPLE)
def vine(d,W,y0,amp):
    pts=[]
    for i in range(0,201):
        x=-30+(W+60)*i/200
        y=y0+amp*math.sin(2*math.pi*(x/(W*0.72))+2.6)-x*0.06
        pts.append((x,y))
    d.line([(x*S,y*S) for x,y in pts],fill=CHAR,width=14*S,joint='curve')
    n=9
    for k in range(n):
        x,y=pts[int((k+0.35)/n*200)]
        up = k%2==0
        leaf(d,x,y+(-34 if up else 40),46,(-18 if up else 162)+(k%3-1)*14,PURPLE if k%4 not in (2,) else WHITE)
def text(im,s,f,x,y,fill,stroke=0,strokefill=None,shadow=None,angle=0,maxw=None,name=None,size=None):
    """centered text at x,y (canvas px); shrinks to maxw."""
    if maxw:
        while (ImageDraw.Draw(im).textlength(s,font=f)/S + 2*stroke) > maxw:
            size-=2; f=font(name,size)
    d=ImageDraw.Draw(im)
    bb=d.textbbox((0,0),s,font=f,stroke_width=stroke*S)
    tw,th=bb[2]-bb[0],bb[3]-bb[1]; pad=40*S
    layer=Image.new('RGBA',(tw+2*pad,th+2*pad),(0,0,0,0)); ld=ImageDraw.Draw(layer)
    o=(pad-bb[0],pad-bb[1])
    if shadow:
        ld.text((o[0]+shadow[0]*S,o[1]+shadow[0]*S),s,font=f,fill=shadow[1],stroke_width=stroke*S,stroke_fill=shadow[1])
    ld.text(o,s,font=f,fill=fill,stroke_width=stroke*S,stroke_fill=strokefill)
    if angle: layer=layer.rotate(angle,resample=Image.BICUBIC,expand=True)
    im.alpha_composite(layer,(int(x*S-layer.width/2),int(y*S-layer.height/2)))
def footer(im,W,H,top,h,support,cta):
    d=ImageDraw.Draw(im)
    f=font('mont700',38); lines=[support]
    if d.textlength(support,font=f)/S > W-80 and W<=H:
        w=support.split(' ')
        i=min(range(1,len(w)),key=lambda i:max(d.textlength(' '.join(w[:i]),font=f),d.textlength(' '.join(w[i:]),font=f)))
        lines=[' '.join(w[:i]),' '.join(w[i:])]
        top-=40; h+=40
    d.rectangle([0,top*S,W*S,H*S if top+h>=H-50 else (top+h)*S],fill=WHITE)
    if len(lines)==1: text(im,support,f,W/2,top+h*0.24,CHAR,maxw=W-80,name='mont700',size=38)
    else:
        for i,l in enumerate(lines): text(im,l,f,W/2,top+42+i*47,CHAR,maxw=W-80,name='mont700',size=38)
    logo=Image.open(LOGO).convert('RGBA'); logo=logo.crop(logo.getbbox())
    lh=h*0.40; lw=lh*logo.width/logo.height
    if cta:
        lw=min(lw,W*0.40); lh=lw*logo.height/logo.width
    lg=logo.resize((int(lw*S),int(lh*S)),Image.LANCZOS)
    cy=top+h*0.66 if len(lines)==1 else top+h-(h-130)*0.5-8
    if cta:
        f=font('mont800',34); cw=d.textlength(cta,font=f)/S+76; ch=84
        gap=44; x0=(W-(cw+gap+lw))/2
        d.rounded_rectangle([x0*S,(cy-ch/2)*S,(x0+cw)*S,(cy+ch/2)*S],radius=int(ch/2*S),fill=PURPLE)
        text(im,cta,f,x0+cw/2,cy,WHITE)
        im.alpha_composite(lg,(int((x0+cw+gap)*S),int((cy-lh/2)*S)))
    else:
        im.alpha_composite(lg,(int((W-lw)/2*S),int((cy-lh/2)*S)))
def overlay(W,H,small,big,support,cta):
    im=Image.new('RGBA',(W*S,H*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    land = W>H
    tall = H/W>1.6
    big=big.split('|')
    if land:
        vine(d,W,78,34); cluster(d,W-92,150,20); 
        cx=W*0.30; y=250
        text(im,small,font('lilita',76),cx,y,CHAR,shadow=(5,WHITE),maxw=W*0.52,name='lilita',size=76)
        yy=y+130
        for line in big:
            text(im,line,font('lilita',150),cx,yy,WHITE,stroke=14,strokefill=PURPLE,angle=3,maxw=W*0.54,name='lilita',size=150); yy+=150
        footer(im,W,H,H-200,200,support,cta)
    else:
        vy = 250 if tall else 96
        vine(d,W,vy,40)
        cluster(d,92,vy+92,22); cluster(d,W-92,vy+58,22)
        y = vy+175 if tall else vy+150
        text(im,small,font('lilita',84),W/2,y,CHAR,shadow=(5,WHITE),maxw=W-330,name='lilita',size=84)
        yy=y+142
        for i,line in enumerate(big):
            sz = 190 if len(big)==1 else 138
            text(im,line,font('lilita',sz),W/2,yy,WHITE,stroke=15,strokefill=PURPLE,angle=3,maxw=W-150,name='lilita',size=sz); yy+=sz*0.93
        if tall: footer(im,W,H,1440,260,support,cta)
        else: footer(im,W,H,H-220,220,support,cta)
    return im.resize((W,H),Image.LANCZOS)
SIZES={'4x5':(1080,1350),'9x16':(1080,1920),'4x3':(1200,900)}
if __name__=='__main__':
    spec=json.load(open(sys.argv[1]))
    for p in spec['posts']:
        for k in p.get('sizes',['4x5']):
            W,H=SIZES[k]
            overlay(W,H,p['small'],p['big'],p['support'],p.get('cta','')).save(f"{D}out/{p['id']}-over-{k}.png",optimize=True)
    for k,(W,H) in SIZES.items():
        bg(W,H,cx=(W*0.74 if W>H else None)).save(f"{D}out/bg-{k}.png",optimize=True)
