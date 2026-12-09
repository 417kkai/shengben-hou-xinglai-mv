"""Three original 320 × 180 pixel-art sequences for 升本后醒来."""

import math
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from fonts import font_path

ENGINE = Path(__file__).parent / "vendor/pixel-rpg-mv/scripts"
sys.path.insert(0, str(ENGINE))
from pixel_rpg_engine import draw_pixel_boy, draw_px_text


@lru_cache(maxsize=24)
def font(size, bold):
    return ImageFont.truetype(font_path("bold_mono" if bold else "mono"), size)


def label(d, pos, text, color, size=9, bold=False):
    d.fontmode = "1"
    d.text(pos, text, font=font(size, bold), fill=color, anchor="lt")


def tree(d, x, top, scale):
    trunk = "#34565b"
    def p(points, color):
        d.polygon([(round(x+a*scale), round(top+b*scale)) for a,b in points], fill=color)
    p([(-2,34),(0,9),(3,9),(3,34)], trunk)
    p([(-6,25),(0,28),(2,28),(-6,22)], trunk)
    crown = [(-14,12),(-11,12),(-11,6),(-7,6),(-7,3),(-2,3),(-2,0),
             (5,0),(5,3),(10,3),(10,7),(14,7),(14,16),(10,16),(10,20),
             (3,20),(3,23),(-6,23),(-6,20),(-12,20),(-12,17),(-14,17)]
    p(crown, "#376a5b")
    p([(-14,12),(-11,10),(-11,6),(-7,6),(-7,3),(-1,3),(-1,1),(5,1),
       (5,5),(9,5),(9,10),(4,10),(4,15),(-5,15),(-5,18),(-11,18),(-11,15),(-14,15)],"#74a765")
    p([(-10,9),(-7,9),(-7,5),(-2,5),(-2,3),(3,3),(3,6),(0,6),(0,8),(-6,8),(-6,11),(-10,11)],"#c0cb77")


def ride(phase, t):
    im = Image.new("RGB",(320,180),"#a5dacc")
    d = ImageDraw.Draw(im)
    for y, color in [(28,"#c6e0c9"),(47,"#e4e6bb"),(58,"#f1ddaa")]:
        d.rectangle((0,y,319,104),fill=color)
    d.ellipse((235,13,265,43),fill="#fff1be")
    scroll = int(phase*255)
    for n in range(5):
        x = (n*99 - scroll//9) % 379 - 36
        y = 11 + ((n*17)%25)
        d.rectangle((x,y+3,x+29,y+5),fill="#f3f0cb")
        d.rectangle((x+6,y,x+22,y+3),fill="#f3f0cb")
    for level, (baseline, amp, color) in enumerate([(69,19,"#a8b8a5"),(77,15,"#829f92")]):
        hill = [(x,baseline-round(amp*(.5+.27*math.sin((x+scroll/7)*.029+level)+.24*math.sin((x+scroll/7)*.086+level)))) for x in range(-4,327,4)]
        d.polygon(hill+[(325,83),(-4,83)],fill=color)
    for i in range(24):
        x = i*17 - scroll//11-15
        height = 6 + i*11%16
        d.rectangle((x,77-height,x+9,77),fill="#769c91")
        for yy in range(79-height,76,4):
            d.line((x+2,yy,x+6,yy),fill="#afbf9e")
    d.rectangle((0,78,319,115),fill="#66a6a8")
    for i in range(90):
        x=(i*83-int(t*4)*(1+i%3))%346-18
        y=79+i*13%32
        d.line((x,y,x+2+i%12,y), fill=("#a1cdba","#dfddaf","#82b8af")[i%3])
    for i in range(12):
        yy=79+i*2
        cx=249+round((i+2)*.53*math.sin(t*2.8+i*.86))
        half=2+i//2+round(2*math.sin(t*3+i))
        d.line((cx-half,yy,cx+half,yy),fill="#f7de9f" if i%3 else "#fff2ba")
    # Library with a sunswept stepped roof on the opposite riverbank.
    libx=round(231-phase*37)
    d.rectangle((libx-32,55,libx+37,78),fill="#c58d63")
    d.rectangle((libx-37,52,libx+40,55),fill="#414f55")
    d.rectangle((libx-35,50,libx+38,52),fill="#e7b674")
    for i in range(7):
        x=libx-28+i*9
        d.rectangle((x,59,x+4,74),fill="#4b6567")
        d.line((x+1,59,x+1,73),fill="#749499")
    for x in range(-80,433,51):
        tree(d, x-scroll//3%51, 51+(x%3), .78)
    d.rectangle((0,105,319,114),fill="#3e5863")
    d.line((0,104,319,104),fill="#efd197",width=2)
    d.rectangle((0,114,319,117),fill="#ddbc8c")
    d.rectangle((0,118,319,179),fill="#596576")
    d.line((0,120,319,120),fill="#798287")
    for x in range(-40,379,45):
        xx=x-scroll%45
        d.rectangle((xx,99,xx+2,110),fill="#44555b")
        d.rectangle((xx,137,xx+19,138),fill="#e1cf9c")
    d.rectangle((0,99,319,100),fill="#8e9987")
    sx=round(187 - 286*phase)
    d.rectangle((sx+3,67,sx+5,100),fill="#485c57")
    d.rectangle((sx-5,65,sx+42,79),fill="#284d4f",outline="#f1d9a3")
    draw_px_text(im,(sx-3,63),"图书馆",size=12,color=(246,225,175))
    d.polygon([(sx+32,70),(sx+36,70),(sx+36,68),(sx+40,72),(sx+36,76),(sx+36,74),(sx+32,74)],fill="#eed29c")
    x=round(75+74*phase+2*math.sin(t*1.2))
    acceleration=max(0,math.sin(t*1.65))
    bob=round(1.45*math.sin(t*10)-1.8*max(0,math.sin(t*4.1))**6)
    d.ellipse((x-24,130,x+32,135),fill="#494e5e")
    for dx in [-17,24]:
        wx=x+dx
        d.ellipse((wx-8,116,wx+8,132),fill="#212c3d")
        d.ellipse((wx-5,119,wx+5,129),fill="#607374",outline="#a0b5a7")
        for j in range(3):
            angle=t*13+j*math.tau/3
            d.line((wx,124,wx+round(4*math.cos(angle)),124+round(4*math.sin(angle))),fill="#c8d3b2")
        angle=(math.degrees(t*8)+dx)%360
        d.arc((wx-7,117,wx+7,131),angle,angle+69,fill="#e5ce9d")
        d.point((wx,124),fill="#fff0b7")
    lean=0
    def piece(pts,fill):
        d.polygon([(x+i+round(lean*max(0,102-j)/30),
                    j+bob+round(lean*max(0,102-j)/69)) for i,j in pts],fill=fill)
    piece([(-24,117),(-20,110),(-3,109),(0,117),(10,117),(16,101),(22,99),(24,105),(18,112),(24,118),(19,122),(13,122),(7,125),(-6,125),(-8,120),(-24,120)],"#294559")
    piece([(-24,116),(-17,111),(-3,111),(0,119),(11,119),(17,103),(22,101),(21,106),(16,114),(22,118),(18,120),(13,120),(7,123),(-5,123),(-8,117),(-24,118)],"#de7753")
    piece([(-22,115),(-5,113),(-5,115),(-21,117)],"#ffbd79")
    piece([(-19,108),(-15,106),(0,106),(2,109),(-2,111),(-19,111)],"#293043")
    piece([(17,98),(23,97),(25,99),(24,102),(19,102)],"#ffe4a1")
    # Profile rider crouched on the moped, with one hand on its throttle.
    piece([(-12,101),(-2,98),(5,103),(4,113),(12,115),(11,118),(0,117),(-2,108),(-12,108)],"#303c55")
    lean=round(7*acceleration)
    swing=round(3*math.sin(t*9.7))
    # Backpack swings from the shoulder and the jacket hem streams behind it.
    piece([(-11,84),(-15,85),(-22,92+swing),(-20,100+swing),(-13,101),(-7,89)],"#354c59")
    piece([(-13,87),(-16,89),(-19,93+swing),(-17,96+swing),(-12,95),(-9,88)],"#659789")
    piece([(-11,94),(-20,95+swing),(-25,92+swing),(-21,99+swing),(-13,102),(-8,99)],"#d1873c")
    piece([(-13,100),(-10,87),(-4,82),(1,82),(5,93),(14,97),(12,100),(4,98),(-1,96),(-2,103)],"#e8ac49")
    piece([(-12,94),(-11,89),(-4,85),(0,85),(-2,89),(-7,90),(-8,97)],"#ffcf65")
    piece([(-7,77),(4,77),(5,84),(1,87),(-5,85)],"#ffd2a0")
    piece([(-10,77),(-8,73),(-4,73),(-3,71),(2,71),(4,73),(7,73),(7,77),(3,77),(2,80),(-1,80),(-1,82),(-7,82),(-8,79)],"#303142")
    piece([(3,80),(4,80),(4,81),(3,81)],"#303142")
    piece([(12,97),(16,97),(16,99),(12,100)],"#ffd2a0")
    for i in range(4):
        ax=x-31-(i*19+int(t*40))%40
        d.line((ax,111+5*i,ax+6,111+5*i), fill="#b8b49e")
    # Leaves in front of the bridge move faster than the distant tree line.
    for i in range(9):
        fx=round((i*67-t*(57+i%3*12))%362)-20
        fy=round(32+(i*27)%101+4*math.sin(t*2+i))
        tilt=round(2*math.sin(t*7+i))
        d.polygon([(fx-4,fy),(fx,fy-2),(fx+3,fy+tilt),(fx,fy+1)],fill=("#a4ad68","#d7bb70","#708d62")[i%3])
    # A blurred shadow of the foreground balustrade sweeps through the low edge.
    for i in range(4):
        fx=round((i*111-t*112)%444)-70
        d.polygon([(fx,141),(fx+22,138),(fx+29,138),(fx+9,142)],fill="#424f59")
    return im


def waiting(phase,t):
    im=Image.new("RGB",(320,180),"#4c465e")
    d=ImageDraw.Draw(im)
    for x in range(0,320,9):
        d.line((x,0,x,143),fill="#51495f")
    d.rectangle((10,12,151,91),fill="#37384e")
    d.rectangle((14,16,147,85),fill="#595e85")
    for y,c in [(37,"#a88597"),(48,"#d09991"),(63,"#dba78e")]:
        d.rectangle((14,y,147,85),fill=c)
    d.ellipse((91,47,106,62),fill="#ffd99e")
    for i in range(14):
        x=14+10*i
        y=64-i*7%15
        d.rectangle((x,y,x+9,85),fill="#656377")
        for j in range(2):
            d.rectangle((x+2+j*4,y+5,x+3+j*4,y+7),fill="#dfb181")
    d.rectangle((78,15,81,86),fill="#554a61")
    d.rectangle((11,86,151,90),fill="#ad8076")
    breeze=round(6*math.sin(t*1.9))
    for i in range(4):
        bx=round(19+(t*12+i*23)%117)
        by=round(29+i%2*7+3*math.sin(.8*t+i))
        wing=round(2*math.sin(t*6+i))
        d.line([(bx-2,by-wing),(bx,by),(bx+2,by-wing)],fill="#71728a")
    d.polygon([(11,12),(37,12),(29+breeze//2,40),(21+breeze,55),(23+breeze,79),(12,82)],fill="#887789")
    d.line([(16,13),(19+breeze//3,39),(15+breeze,56),(17+breeze,78)],fill="#bea1a0")
    d.line([(32,13),(27+breeze//2,39),(18+breeze,57)],fill="#a58d95")
    d.rectangle((4,110,154,144),fill="#7c626b")
    for y in [112,119,129,137]:
        d.line((4,y,153,y+3),fill="#957476")
    # Desk lamp, exam paper pile and home phone glow.
    d.rectangle((20,93,23,110),fill="#36394f")
    d.line((21,95,30,86),fill="#36394f",width=3)
    d.polygon([(26,84),(32,82),(40,89),(39,91),(25,91)],fill="#eab66e")
    d.rectangle((16,108,27,110),fill="#d29a69")
    for i in range(4):
        d.rectangle((31+i%2,107-i*3,59+i%2,109-i*3),fill=("#d4b58e","#ded1a9","#bb806c","#ecd3a0")[i])
    d.rectangle((70,113,106,142),fill="#34394e")
    # Two quick pacing steps, a pause to tap, then a glance toward the window.
    cycle=(t%4.8)/4.8
    pacing=cycle<.51
    px=round(85+14*math.sin(math.tau*cycle/.51)) if pacing else 85
    stride=round(4*math.sin(cycle*math.tau*7)) if pacing else 0
    py=137-abs(stride)//2
    glance=cycle>.82
    draw_pixel_boy(d,px,py,s=2,t=t*.7,expr="normal" if glance else "phone")
    if pacing:
        # Redraw the alternating boots below the coat.
        d.rectangle((px-11,py-6,px+11,py+3),fill="#715e69")
        d.rectangle((px-10-stride,py-7,px-3-stride,py-3),fill="#41516b")
        d.rectangle((px+3+stride,py-7,px+10+stride,py-3),fill="#354360")
        d.rectangle((px-11-stride,py-2,px-2-stride,py),fill="#e7d6be")
        d.rectangle((px+3+stride,py-2,px+12+stride,py),fill="#e7d6be")
    if glance:
        pulse=round(2*math.sin(t*8))
        d.line((px+20,py-53,px+25,py-58-pulse),fill="#d9bea0",width=2)
        d.line((px+22,py-49,px+29,py-49-pulse),fill="#eac89c",width=2)
    tap=(t*1.55)%1
    if not glance and tap<.45:
        finger=round(6*math.sin(tap/.45*math.pi))
        d.rectangle((px+4,py-25-finger,px+11,py-22-finger),fill="#f3c597")
    for i in range(3):
        ax=112+((i*13+int(t*13))%48)
        d.line((ax,97,ax+3,97),fill="#dbca9c")
    # Enlarged view of the screen, with a waiting cursor and refresh control.
    # Draw the close-up separately so the whole device can recoil on a tap.
    room=im
    im=Image.new("RGB",(320,180),"#010102")
    d=ImageDraw.Draw(im)
    d.rectangle((174,12,281,150),fill="#383447")
    d.rectangle((169,8,278,148),fill="#292b40")
    d.rectangle((171,9,276,147),outline="#b49493",width=2)
    d.rectangle((176,15,271,139),fill="#e8dbc1")
    d.rectangle((209,15,235,18),fill="#292b40")
    d.rectangle((176,24,271,42),fill="#4a6870")
    draw_px_text(im,(181,22),"录取查询",size=14,color=(250,234,197))
    label(d,(180,49),"ADMISSIONS", "#737170",8,True)
    d.line((181,59,265,59),fill="#b6a896")
    draw_px_text(im,(181,65),"等待更新",size=13,color=(71,72,80))
    for i in range(8):
        ang=i*math.tau/8
        x,y=round(222+8*math.cos(ang)),round(94+8*math.sin(ang))
        step=(int(t*9)-i)%8
        radius=2 if step<2 else 1
        d.rectangle((x-radius,y-radius,x+radius,y+radius),fill=("#345e63","#628b80","#96aa96","#c9bca9")[min(3,step//2)])
    pressed=tap<.18 and not glance
    d.rectangle((191,111+int(pressed),256,128),fill="#709387" if pressed else "#517f79")
    draw_px_text(im,(201,109),"刷 新",size=14,color=(247,232,194))
    # A fingertip enters from the edge of the screen, lands and retracts.
    if not glance and tap<.66:
        travel=round(9*abs(tap-.16))
        fx,fy=250+travel,121+travel
        d.polygon([(fx,fy),(fx+3,fy-2),(fx+12,fy+7),(fx+14,fy+6),
                   (fx+23,fy+13),(fx+20,fy+20),(fx+10,fy+18),(fx+4,fy+11),(fx+4,fy+6)],fill="#ab7a72")
        d.line((fx+2,fy,fx+10,fy+8),fill="#f1c79c",width=3)
        if tap<.35:
            r=3+round(tap*29)
            d.arc((fx-r,fy-r,fx+r,fy+r),155,305,fill="#f6d085",width=2)
    shake=(round(2*math.sin(tap*math.pi*23)*(1-tap/.24)) if tap<.24 and not glance else 0)
    mask=im.getchannel("R").point([0,0]+[255]*254)
    room.paste(im,(shake,abs(shake)//2),mask)
    return room


def language(phase,t):
    im=Image.new("RGB",(320,180),"#4e4643")
    d=ImageDraw.Draw(im)
    for y in range(2,180,16):
        d.line((0,y,320,y),fill="#675646")
        for i in range(3):
            x=(7*y+41*i)%320
            d.line((x,y+4,x+18,y+4),fill="#5b4f43")
    # A ticket and loose pages peek from beneath the toy.
    d.polygon([(0,35),(49,22),(76,106),(16,125)],fill="#c0ad79")
    for i in range(7):
        d.line((5+i,52+i*6,32+i,45+i*6),fill="#9f916b")
    ink="#193e3c"; dark="#24574e"; mid="#4e8161"; light="#90b972"; pale="#c4d78b"
    d.rounded_rectangle((15,14,305,145),radius=14,fill="#312f37")
    d.rounded_rectangle((11,9,302,140),radius=14,fill=ink)
    d.rounded_rectangle((13,10,300,137),radius=12,fill="#69977c")
    d.rounded_rectangle((15,12,298,133),radius=10,fill="#89ab89")
    d.line((26,13,286,13),fill="#c3cc9a")
    for x in [22,289]:
        for y in [21,125]:
            d.rectangle((x,y,x+2,y+2),fill=mid)
    d.rounded_rectangle((52,18,252,124),radius=5,fill=ink)
    d.rectangle((57,23,247,118),fill=pale)
    d.rectangle((58,24,246,35),fill=dark)
    label(d,(62,26),"VOCAB QUEST",pale,10,True)
    label(d,(210,26),"1-UP",pale,9,True)
    # Side-scrolling vocabulary quest on a dot matrix LCD.
    idx=int(t/2.6)%3
    word,meaning=[("WAKE","醒来"),("DREAM","梦想"),("RETRY","重试")][idx]
    runway=round(t*39)
    for i in range(4):
        x=63+(i*63-runway//4)%171
        y=42+(i%2)*9
        d.line((x,y+2,x+12,y+2),fill=light,width=2)
        d.line((x+4,y,x+10,y),fill=light)
    d.rectangle((61,93,243,97),fill=mid)
    for i in range(13):
        x=61+(i*15-runway)%183
        d.line((x,94,x,97),fill=ink)
        d.line((x+1,94,min(x+6,243),94),fill=light)
    # Two-level platform and a changing jump arc.
    for i in range(2):
        px=76+(i*93-runway)%185-26
        left,right=max(px,62),min(px+36,242)
        if left<=right:
            d.rectangle((left,80,right,84),fill=mid)
            d.line((left,80,right,80),fill=ink)
            for xx in range(px+3,px+35,7):
                if left<=xx<=right:
                    d.point((xx,82),fill=pale)
    # Runner takes four strides and jumps for a passing vocabulary crystal.
    action=(t%1.9)/1.9
    start_jump,end_jump=.19,.78
    airborne=start_jump<action<end_jump
    u=(action-start_jump)/(end_jump-start_jump)
    jump=round(22*4*u*(1-u)) if airborne else 0
    ax=111+round(3*math.sin(t*3.1))
    ay=92-jump
    if airborne:
        legs=["  XXX X "," XX XX  "]
    elif int(t*10)%2:
        legs=[" XXX XX ","XX   XX "]
    else:
        legs=["  XXX   ","   XX XX"]
    sprite=["  XXXX  "," XXXXXX ","XXXX XXX"," XXXXX  ","  XXXX  "," XXX XX "]+legs
    for y,row in enumerate(sprite):
        for x,c in enumerate(row):
            if c=="X":
                d.rectangle((ax+x*2,ay+(y-8)*2,ax+x*2+1,ay+(y-8)*2+1),fill=ink)
    if action<.49:
        cx=round(175-113*action)
        cy=60+round(2*math.sin(t*8))
        width=1+round(2*abs(math.sin(t*5)))
        d.polygon([(cx,cy-5),(cx+width,cy),(cx,cy+5),(cx-width,cy)],fill=dark)
        d.point((cx,cy-2),fill=pale)
    elif action<.81:
        burst=(action-.49)/.32
        for i in range(8):
            angle=i*math.tau/8
            r=3+round(13*burst)
            xx=round(119+r*math.cos(angle)); yy=round(59+r*math.sin(angle)-4*burst)
            d.rectangle((xx,yy,xx+int(burst<.5),yy+1),fill=mid)
        label(d,(105,39-round(5*burst)),"+10",dark,9,True)
    d.rectangle((144,48,216,70),outline=mid)
    label(d,(151,52),word,ink,18,True)
    d.rectangle((61,102,242,115),fill=light)
    draw_px_text(im,(64,99),meaning,size=12,color=(25,62,60))
    for i in range(7):
        d.rectangle((191+i*7,106,194+i*7,111),fill=dark if i<=int(phase*7) else mid)
    # Molded D-pad, action buttons, speaker slots and screen print.
    d.rectangle((20,65,46,75),fill=ink); d.rectangle((28,57,38,83),fill=ink)
    d.rectangle((22,66,44,73),fill="#355e59"); d.rectangle((30,59,36,80),fill="#355e59")
    for idx,(x,y) in enumerate([(265,76),(283,62)]):
        pulse=(idx==0 and .17<action<.34) or (idx==1 and int(t*6)%4==0)
        d.ellipse((x-6,y-5,x+6,y+7),fill=ink)
        dy=2 if pulse else 0
        d.ellipse((x-5,y-5+dy,x+5,y+4+dy),fill="#eab268" if pulse else "#bb7662")
        d.line((x-2,y-3+dy,x+2,y-3+dy),fill="#ffe3a0" if pulse else "#e7aa78")
        if pulse:
            d.arc((x-9,y-8,x+9,y+10),210,330,fill="#d9e2aa")
    for i in range(4):
        d.line((265+i*6,103,262+i*6,109),fill=mid,width=2)
    label(d,(118,127),"POCKET LEXICON",ink,7,True)
    return im


SCENES={"ride":ride,"waiting":waiting,"language":language}


def paint(name, phase, t):
    """Draw a scene with normalized shot progress and animation time in seconds."""
    return SCENES[name](max(0.0,min(1.0,phase)),t)
