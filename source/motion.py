"""Frame-addressable comic lettering, paper props and dream transitions."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from fonts import font_path

INK = "#30263b"
NEAREST = Image.Resampling.NEAREST
PALETTES = {
    "sun": ("#fff0ba", "#ffa653", "#af513f"),
    "mint": ("#e5ffe1", "#79dcab", "#397d77"),
    "pink": ("#fff1d2", "#ff928b", "#a94e6a"),
}

# In/out are measured against the supplied recording. Coordinates avoid the
# actor or diegetic interface that carries each shot.
HITS = [
    (13.35,15.08,"升！",240,58,31,"sun",6),
    (18.75,20.82,"上岸",69,66,31,"sun",8),
    (23.13,24.80,"移除",250,43,21,"pink",-7),
    (34.62,35.55,"来！",154,42,23,"sun",5),
    (52.21,54.52,"技能 +1",71,45,20,"mint",6),
    (61.51,63.36,"上岸",241,43,29,"sun",-6),
    (71.72,73.18,"上岸！",63,46,24,"mint",5),
    (82.54,84.50,"转职！",71,44,23,"sun",8),
    (92.20,93.90,"不可能",69,54,24,"pink",6),
    (94.51,96.10,"不可能！",240,88,26,"pink",-7),
    (98.54,99.86,"HP -1",238,67,20,"pink",-6),
    (100.28,101.72,"HP -1",226,41,20,"pink",6),
    (118.91,120.10,"撤回",245,39,21,"mint",7),
    (140.07,141.44,"上岸",242,43,30,"sun",-6),
    (149.67,151.48,"上岸！",60,45,25,"mint",6),
]


@lru_cache(maxsize=24)
def font(size):
    return ImageFont.truetype(font_path("display"),size)


def bounded(value):
    return max(0.,min(1.,value))


@lru_cache(maxsize=100)
def letter(ch,size,palette):
    top,base,edge=PALETTES[palette]
    im=Image.new("RGBA",(size+24,size+24))
    d=ImageDraw.Draw(im)
    d.fontmode="1"
    for dx,dy,color,sw in [(3,5,INK,2),(2,3,edge,2),(0,0,base,2)]:
        d.text((8+dx,5+dy),ch,font=font(size),anchor="lt",fill=color,stroke_width=sw,stroke_fill=INK)
    glow=Image.new("RGBA",im.size)
    g=ImageDraw.Draw(glow)
    g.fontmode="1"
    g.text((8,5),ch,font=font(size),anchor="lt",fill=top)
    im.alpha_composite(glow.crop((0,0,im.width,5+int(size*.5))),(0,0))
    return im.crop(im.getbbox())


def blit(im,sprite,x,y):
    im.paste(sprite,(round(x-sprite.width/2),round(y-sprite.height/2)),sprite)


def star(d,x,y,r,c):
    x,y,r=round(x),round(y),max(1,round(r))
    d.line((x-r,y,x+r,y),fill=c)
    d.line((x,y-r,x,y+r),fill=c)
    if r>=3:d.rectangle((x-1,y-1,x+1,y+1),fill=c)


def lettering(im,event,t):
    start,end,text,cx,cy,size,palette,angle=event
    elapsed=t-start
    chars=[(ch,letter(ch,size,palette)) for ch in text if ch!=" "]
    widths=[size*.86 if ord(ch)>255 else size*.60 for ch,_ in chars]
    x=cx-sum(widths)/2
    d=ImageDraw.Draw(im)
    # An expanding ring of ink flecks follows the landing of the last glyph.
    burst=bounded((elapsed-.14)/.46)
    if 0<burst<1:
        for n in range(12):
            a=n*math.pi/6+.13
            rx=(sum(widths)*.54+8+13*burst)*math.cos(a)
            ry=(size*.5+3+11*burst)*math.sin(a)
            h=(1-burst)*5
            d.line((cx+rx,cy+ry,cx+rx+h*math.cos(a),cy+ry+h*math.sin(a)),fill=PALETTES[palette][0],width=2)
    for idx,((ch,glyph),width) in enumerate(zip(chars,widths)):
        u=elapsed-idx*.046
        if u<0:
            x+=width
            continue
        # Compressed low pose, release, then a damped overshoot and settle.
        q=bounded(u/.15)
        overshoot=math.exp(-max(0,u-.13)*9)*math.sin(max(0,u-.13)*23)
        leave=bounded((t-end+.22)/.22)
        sx=(.70+.30*q+.20*overshoot)*(1-.64*leave**2)
        sy=(.24+.76*q-.18*overshoot)*(1-.52*leave**2)
        a=angle+(-6+idx*3)*(1-q)+4*overshoot
        scaled=glyph.resize((max(1,round(glyph.width*sx)),max(1,round(glyph.height*sy))),NEAREST)
        scaled=scaled.rotate(a,NEAREST,expand=True)
        gh=cy+size*.55*(1-q)**2-6*overshoot-16*leave**2
        blit(im,scaled,x+width/2,gh-(x-cx)*math.tan(angle*math.pi/180))
        x+=width
    tw=(elapsed-.57)/.44
    if 0<tw<1:
        star(d,cx+sum(widths)*.55,cy-size*.53,4*math.sin(tw*math.pi),PALETTES[palette][0])


@lru_cache(maxsize=1)
def ticket_halves():
    paper=Image.new("RGBA",(76,38))
    d=ImageDraw.Draw(paper)
    d.polygon([(0,5),(5,0),(71,0),(75,4),(75,32),(70,37),(5,37),(0,32)],
              fill="#ffe7a4",outline=INK,width=2)
    d.rectangle((5,5,70,32),outline="#bd8053")
    d.fontmode="1"
    d.text((37,17),"整  个",font=font(17),anchor="mm",fill="#63444e")
    for x in range(9,68,4):d.point((x,29),fill="#ad7656")
    left=paper.copy()
    right=paper.copy()
    for y in range(38):
        split=37+[0,2,0,-2,-1,1][(y//3)%6]
        ImageDraw.Draw(left).line((split,y,76,y),fill=(0,0,0,0))
        ImageDraw.Draw(right).line((0,y,split-1,y),fill=(0,0,0,0))
    return left,right


def tear(im,t,a,split,end):
    cx,cy=242,43
    intro=bounded((t-a)/.23)
    r=bounded((t-split)/.64)
    loss=bounded((t-end+.26)/.26)
    cy+=25*(1-intro)**2-20*loss**2
    left,right=ticket_halves()
    blit(im,left.rotate(6+14*r,NEAREST,expand=True),cx-6*r,cy-7*math.sin(math.pi*r))
    if r<1:
        blit(im,right.rotate(6-98*r,NEAREST,expand=True),cx+54*r,cy-17*math.sin(math.pi*r)+133*r*r)
    if r>0:
        d=ImageDraw.Draw(im)
        d.fontmode="1"
        d.text((cx+18,cy+3),"1/2",font=font(20),anchor="mm",fill="#f6f4c5",stroke_width=1,stroke_fill=INK)
        if r<.75:
            for i in range(5):
                star(d,cx+(i-2)*14*r,cy+(i%2*2-1)*r*27,2*(1-r),"#fff3ce")


def accents(im,t):
    for hit in HITS:
        if hit[0]<=t<hit[1]:
            lettering(im,hit,t)
            break
    for a,split,end in [(73.90,75.44,77.98),(151.97,153.34,155.82)]:
        if a<=t<end:tear(im,t,a,split,end)
    return im


def collapse(old,new,progress):
    height=146
    im=Image.new("RGB",(320,180),(28,31,45))
    if progress<.43:
        q=progress/.43
        h=max(2,round(height*(1-q*q)))
        src=old.crop((0,0,320,height)).resize((320,h),NEAREST)
    elif progress<.53:
        d=ImageDraw.Draw(im)
        d.line((22,72,298,72),fill="#a7c6bc",width=2)
        return im
    else:
        q=(progress-.53)/.47
        h=max(2,round(height*(1-(1-q)**2)))
        src=new.crop((0,0,320,height)).resize((320,h),NEAREST)
    im.paste(src,(0,(height-h)//2))
    if h<80:
        ImageDraw.Draw(im).line((8,(height-h)//2,311,(height-h)//2),fill="#a5c4b7")
    return im
