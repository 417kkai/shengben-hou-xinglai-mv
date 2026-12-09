"""Battle inserts and trophy close-ups on the native 320 x 180 RPG canvas."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from fonts import font_path
from pixel_rpg_engine import draw_pixel_boy, draw_px_text


@lru_cache(maxsize=12)
def font(size):
    return ImageFont.truetype(font_path("display"), size)


def headline(d, xy, s, size, ink, outline="#292039"):
    d.fontmode = "1"
    d.text((xy[0]+2, xy[1]+3), s, font=font(size), fill=outline, anchor="mm", stroke_width=2, stroke_fill=outline)
    d.text(xy, s, font=font(size), fill=ink, anchor="mm", stroke_width=1, stroke_fill=outline)


def hud(im, x, name, value, colour):
    d = ImageDraw.Draw(im)
    d.polygon([(x,9),(x+96,9),(x+91,30),(x-4,30)],fill="#262137")
    draw_px_text(im,(x+3,8),name,(255,235,192),12)
    d.rectangle((x+2,24,x+82,26), fill="#554959")
    d.rectangle((x+2,24,x+2+round(80*value),26),fill=colour)


def paint(name,p,t):
    beat=t*123/60
    im=Image.new("RGB",(320,180),"#252437")
    d=ImageDraw.Draw(im)
    if name=="brag":
        # Woodblock sunburst tilted around the hero's face.
        cx,cy=80,84
        d.rectangle((0,0,319,146),fill="#e69a5c")
        for i in range(20):
            angle=i*math.pi/10 + .01*math.sin(t*2)
            a,b=angle,angle+.064
            d.polygon([(cx,cy),(cx+400*math.cos(a),cy+400*math.sin(a)),
                       (cx+400*math.cos(b),cy+400*math.sin(b))],fill="#c46758")
        for y in range(4,145,4):
            for x in range((y%8)//2,320,8):
                if x+y>315:d.point((x,y),fill="#b35656")
        jump=round(11*math.sin(math.pi*min(1,p*3)))
        draw_pixel_boy(d,76,158-jump,3,"hoodie",t,"cheer" if p<.42 else "laugh",True)
        crown_y=44-jump-round(33*max(0,1-p*4)**2)-round(2*math.sin(beat*math.pi))
        d.polygon([(45,crown_y-16),(57,crown_y-9),(65,crown_y-24),(75,crown_y-10),
                   (88,crown_y-27),(93,crown_y-11),(106,crown_y-19),(98,crown_y),(52,crown_y+2)],
                  fill="#f5ce69",outline="#5c3950",width=2)
        d.rectangle((62,crown_y-3,92,crown_y-1),fill="#fff2bc")
        punch=math.exp(-p*9)*math.sin(p*24)
        headline(d,(218+round(12*punch),76-round(8*punch)),"狂",round(76+18*punch),"#fff0b7")
        for i in range(12):
            angle=i*math.pi/6
            r=(p*86+i*13)%73
            x,y=76+math.cos(angle)*r,62+math.sin(angle)*r*.68
            if r>41:d.line((x,y,x+3*math.cos(angle),y+3*math.sin(angle)),fill="#fff1b1",width=2)
        d.rectangle((165,122,271,136),fill="#3b293c")
        draw_px_text(im,(172,120),"气场  +9999",(255,213,110),12)
        return im
    friendly=name=="friends"
    d.rectangle((0,0,320,103),fill="#5c6278" if friendly else "#605278")
    for i in range(10):
        y=31+i*8
        for x in range(-30,350,32):
            bx=x+int(i%2*16)
            d.rectangle((bx,y,bx+30,y+6),fill="#66697a" if friendly else "#706081")
    d.rectangle((0,105,320,147),fill="#a38b85")
    for x in range(-380,750,33):
        d.line([(160+(x-160)*.3,105),(x,147)],fill="#78697a")
    for y in [109,117,130,144]:d.line((0,y,319,y),fill="#83737b")
    for i in range(24):
        x=(13+i*49+int(t*11))%323
        y=35+(i*37)%63
        d.point((x,y),fill="#b1a5a0")
    sep=47 if friendly else 84
    entry=max(0.,1-p*5)**2
    cycle=(p*2.0)%1
    reach=math.sin(math.pi*min(1,max(0,(cycle-.20)/.45)))
    first=round(160-sep-43*entry+(9 if friendly else 18)*reach)
    second=round(160+sep+43*entry+(5 if friendly else 12)*reach)
    for x in (first,second):
        d.ellipse((x-23,120,x+23,129),fill="#6f626e")
    leap=round(10*reach) if not friendly else 0
    draw_pixel_boy(d,first,124-leap,2,"hoodie",t,
                   ("cheer" if .15<cycle<.30 else "happy") if friendly else ("cheer" if leap else "normal"))
    draw_pixel_boy(d,second,124,2,"uniform",t+.3,
                   ("cheer" if .60<cycle<.77 else "happy") if friendly else ("shock" if reach>.58 else "normal"))
    hud(im,14,"玩家一号",min(1,.42+p*2),"#a5d798")
    hud(im,211,"同班同学" if friendly else "路过同学",1,"#f3bb6c")
    if friendly:
        pass_phase=min(1,max(0,(cycle-.20)/.40))
        if p>=.5:pass_phase=1-pass_phase
        px=round(first+15+(second-first-31)*pass_phase)
        y=round(103-33*math.sin(math.pi*pass_phase))
        d.polygon([(px-8,y-3),(px+6,y-3),(px+10,y+2),(px+6,y+6),(px-8,y+6),(px-12,y+1)],fill="#d67569",outline="#392e48")
        d.polygon([(px-6,y-4),(px-5,y-10),(px-1,y-8),(px+1,y-12),(px+5,y-9),(px+5,y-4)],fill="#fff2d2",outline="#938593")
        draw_px_text(im,(128,37),"共用道具",(255,230,166),14,shadow=(48,35,52))
        if .61<cycle<.86:
            tx=second if p<.5 else first
            draw_px_text(im,(tx+9,round(59-(cycle-.61)*49)),"+1",(245,222,133),13,(64,45,63))
    else:
        bob=int(math.sin(beat*math.pi)*2)
        headline(d,(161,82+bob),"VS",round(28+7*reach),"#fbd779")
        for j in range(3):
            x=127+j*9
            d.line((x,106,x+26,102),fill="#d9b2a3")
    return im
