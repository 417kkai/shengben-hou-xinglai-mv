"""Six original indexed-colour scenes for the Shangrao pixel music video."""

import math
import random
from functools import lru_cache
from PIL import Image, ImageDraw


INK = "#202039"
MID = "#46405a"
STEEL = "#68708a"
CREAM = "#ffe6ae"
OCHRE = "#e59a43"
RED = "#c75b55"
HAIR = "#383044"
SKIN = "#e8a179"
SKIN_L = "#ffcc90"
MINT = "#84c5a4"
NAVY = "#293650"


def box(d, x, y, w, h, col):
    if w > 0 and h > 0:
        d.rectangle((int(x), int(y), int(x+w-1), int(y+h-1)), fill=col)


def poly(d, pts, col):
    d.polygon(pts, fill=col)


def seg(d, a, b, colour, w=1):
    d.line((a, b), fill=colour, width=w)


def smooth(first,last,value):
    u=max(0,min(1,(value-first)/(last-first)))
    return u*u*(3-2*u)


def sun(d, x, y, r, colour):
    # Staircase octagon, hand-shaped for the native pixel grid.
    cut = int(r*.48)
    poly(d, [(x-r+cut,y-r),(x+r-cut,y-r),(x+r,y-r+cut),
             (x+r,y+r-cut),(x+r-cut,y+r),(x-r+cut,y+r),
             (x-r,y+r-cut),(x-r,y-r+cut)], colour)


def bands(d, coords, colours):
    x,y,w,h=coords
    for i,c in enumerate(colours):
        a=round(i*h/len(colours))
        b=round((i+1)*h/len(colours))
        box(d,x,y+a,w,b-a,c)


def sparkle(d,x,y,k,colour):
    box(d,x-k,y,k*2+1,1,colour)
    box(d,x,y-k,1,k*2+1,colour)
    if k>2:
        box(d,x-1,y-1,3,3,colour)


def city(d,x,y,w,seed,shade,glow):
    rng=random.Random(seed)
    stop=x+w
    while x<stop:
        bw=rng.randint(5,17); bh=rng.randrange(4,17)
        box(d,x,y-bh,min(stop-x,bw),bh,shade)
        if bw>9 and x+bw-3<stop:
            box(d,x+2,y-bh-2,bw-5,2,shade)
        for yy in range(y-bh+3,y-1,4):
            for xx in range(x+2,min(x+bw-1,stop),4):
                if rng.random()>.57:
                    box(d,xx,yy,2,1,glow)
        x+=bw+rng.randrange(1,4)


def clouds(d,x,y,shade):
    for dx,dy,w,h in [(0,3,25,2),(4,1,8,3),(8,0,15,3),(19,2,13,2),(31,3,7,1)]:
        box(d,x+dx,y+dy,w,h,shade)


def books(d,x,y,n,s=0):
    # y is the lower edge of the stack.
    for i in range(n):
        w=[30,23,26,28,20][(i+s)%5]; dx=[0,2,-1,4,1][(i+s)%5]
        c=[RED,"#547d81","#605873",OCHRE][(i+s)%4]
        box(d,x+dx,y-5,w,6,INK)
        box(d,x+dx+1,y-4,w-2,4,c)
        box(d,x+dx+5,y-3,w-7,2,"#ddc6a1")
        box(d,x+dx+7,y-2,w-10,1,"#af9d8b")
        y-=5


def plant(d,x,y):
    box(d,x-1,y-18,2,12,"#435f5d")
    for pts,c in [([(-1,-13),(-9,-16),(-10,-21),(-4,-20),(0,-16)],"#528679"),
                  ([(0,-16),(2,-24),(7,-26),(7,-21),(2,-16)],"#74ad8c"),
                  ([(0,-12),(5,-17),(10,-17),(8,-13)],"#86b98c")]:
        poly(d,[(x+a,y+b) for a,b in pts],c)
    box(d,x-6,y-9,13,3,"#db8965"); box(d,x-5,y-6,11,5,RED)
    box(d,x-3,y-1,7,1,"#985756")


def person(d,x,y,scale=1,back=False,stride=0,reach=0):
    # Anchor at the upper left of a 14x25 sprite. Gold jacket, jade satchel.
    def r(a,b,w,h,c):
        box(d,x+a*scale,y+b*scale,w*scale,h*scale,c)
    r(4,0,6,1,INK); r(2,1,10,6,INK); r(3,1,7,4,HAIR)
    r(4,1,4,1,"#685367"); r(1,3,2,4,INK)
    if back:
        r(3,5,8,3,HAIR);r(4,7,6,2,SKIN)
    else:
        r(4,4,7,4,SKIN_L);r(3,5,2,3,SKIN); r(4,4,3,1,HAIR)
        r(9,5,1,1,INK);r(10,6,2,1,SKIN_L);r(6,8,4,1,SKIN)
    r(3,9,8,1,INK);r(2,10,10,8,INK);r(1,11,2,6,INK)
    r(3,10,7,7,OCHRE);r(4,10,4,1,"#f4c266");r(2,12,2,5,"#c8823f")
    if reach:
        elbow=(x+round((12+3*reach)*scale),y+round((15-2*reach)*scale))
        palm=(x+round((12+7*reach)*scale),y+round((18-14*reach)*scale))
        seg(d,(x+10*scale,y+11*scale),elbow,INK,4*scale)
        seg(d,elbow,palm,INK,3*scale)
        seg(d,(x+10*scale,y+11*scale),elbow,OCHRE,3*scale)
        seg(d,elbow,palm,OCHRE,2*scale);sun(d,*palm,scale,SKIN_L)
    else:
        r(11,12,2,6,"#aa693e");r(11,17,2,2,SKIN)
    if back:
        sway=round(stride)
        r(4,10,1,4,NAVY);r(7,10,1,5,NAVY);r(3+sway,12,7,7,NAVY)
        r(4+sway,13,5,4,"#5c9f94");r(4+sway,16,5,2,"#467b7a");r(6+sway,16,1,1,CREAM)
    else:
        for a in range(5): r(8-a,10+a,1,2,"#42545b")
        r(2,15,4,4,"#497d76")
    r(3,18,8,2,INK)
    for offset,step in [(3,stride),(8,-stride)]:
        shift=round(step*1.5); lift=round(max(0,step)*3)
        r(offset,20,3,3,NAVY);r(offset+shift,21-lift//2,3,3-lift//2,NAVY)
        r(offset+shift-1,23-lift,5,2,INK);r(offset+shift-1,24-lift,5,1,"#c3bcaa")


def ceiling(d):
    box(d,0,0,320,5,INK);box(d,0,5,320,2,"#685068")
    for x in range(-70,325,85):
        poly(d,[(x,7),(x+3,7),(x+50,23),(x+46,23)],"#51425b")


@lru_cache(maxsize=2)
def bedroom(morning):
    im=Image.new("RGB",(320,180),INK);d=ImageDraw.Draw(im)
    bands(d,(0,0,320,144),["#665568","#756170","#826969","#93736c"] if morning else
          ["#3f3b58","#48415d","#504861","#5c4b61"])
    ceiling(d)
    # Panelled dorm, filing shelf and pinboard.
    for x in range(13,320,45):
        box(d,x,22,1,79,"#615568" if morning else "#4c455c")
    box(d,17,38,69,40,INK);box(d,19,40,65,36,"#98725f")
    for x,y,w,h,c in [(24,44,18,20,"#ded4b3"),(48,47,13,14,"#c0bfad"),(66,43,14,22,"#e4b886")]:
        box(d,x,y,w,h,c);box(d,x+w//2,y,2,2,RED)
        for q in range(3): box(d,x+3,y+6+q*3,w-7-q,1,"#aa9181")
    # Window reveals mountains and a slice of river outside.
    box(d,106,16,149,76,INK);box(d,110,19,141,68,"#74627e")
    bands(d,(113,21,135,61),["#8384ae","#ab9cb0","#e0b2a6","#f5ca99"] if morning else
          ["#484e70","#696487","#957b94","#d69494"])
    sun(d,217,50 if morning else 65,10,"#ffe4a2" if morning else "#e6b498")
    clouds(d,132,35,"#c3adc0" if morning else "#7f7796")
    poly(d,[(113,68),(130,62),(139,62),(154,51),(162,55),(170,55),(185,64),
            (204,54),(214,59),(230,51),(248,61),(248,79),(113,79)],"#85829b" if morning else "#686582")
    city(d,113,81,135,4,"#75778c" if morning else "#535770","#dbc0a5")
    box(d,110,64,141,2,"#705b69");box(d,174,20,4,63,"#554958")
    box(d,111,82,141,6,"#645464");box(d,102,88,157,4,INK);box(d,104,88,151,1,"#d0a685")
    box(d,100,15,158,3,INK);box(d,100,15,158,1,"#b88681")
    # Buckled little tiled floor / wall skirting.
    box(d,0,106,320,4,"#6a5056");bands(d,(0,110,320,36),["#805e5c","#8d695f","#997363"])
    for x in range(-20,340,31):seg(d,(x+30,110),(x-12,145),"#6c565a")
    for y in (118,129,143):box(d,0,y,320,1,"#70585a")
    # Bed frame and striped sheet.
    box(d,0,101,17,31,"#514456");box(d,0,96,16,7,"#977568")
    box(d,2,89,5,48,INK);box(d,3,90,2,45,"#bf8e70")
    poly(d,[(6,104),(141,100),(174,115),(159,126),(6,122)],INK)
    poly(d,[(8,105),(141,102),(166,114),(156,121),(8,119)],"#8b8b9a")
    box(d,7,122,153,7,INK);box(d,8,123,149,3,"#9d7166")
    box(d,11,129,5,14,INK);box(d,151,129,5,14,INK)
    poly(d,[(13,105),(24,98),(56,98),(67,104),(59,110),(20,111)],"#cec3b0")
    poly(d,[(17,106),(27,100),(54,100),(58,102),(29,103),(23,107)],"#ece0bd")
    # Table and alarm on the far bedside.
    box(d,184,105,69,5,INK);box(d,184,105,69,2,"#c78e6d")
    box(d,188,110,5,33,"#534555");box(d,246,110,4,31,"#5d4856")
    box(d,190,111,56,9,"#89665e");box(d,214,114,8,2,"#d1a57e")
    books(d,218,104,2,2);plant(d,242,94)
    # Wardrobe and hanging varsity jacket.
    box(d,275,15,45,108,INK);box(d,278,18,39,101,"#77616a")
    box(d,280,20,15,96,"#826c6d");box(d,298,20,16,96,"#8d7471")
    box(d,294,23,2,90,"#574c5b");box(d,290,70,2,8,CREAM);box(d,299,70,2,8,CREAM)
    return im


def dorm(phase,t,morning=False):
    im=bedroom(morning).copy();d=ImageDraw.Draw(im)
    # Heavy pleats part progressively and respond to a breeze at the hem.
    opening=smooth(.08,.76,phase) if morning else .45+.14*math.sin(t*1.6)
    for side in [1,-1]:
        anchor=105 if side==1 else 252
        spread=48-round(30*opening)
        edge=[(anchor+side*round(spread*k/5),72-k*7+round(2*math.sin(t*2+k*.7))) for k in range(6)]
        poly(d,[(anchor,18),(anchor+side*spread,18)]+edge[::-1],"#714c69")
        for k in range(5):
            topx=anchor+side*round(spread*(k+.3)/5)
            hemx,hemy=edge[k]
            poly(d,[(topx,18),(topx+side*3,18),(hemx+side*3,hemy-1),(hemx,hemy)],"#aa7581")
    if morning:
        glaze=ImageDraw.Draw(im,"RGBA")
        beam=round(30*opening)
        poly(glaze,[(183,66),(185+beam,66),(112+beam,144),(105,144)],(255,208,137,35))
        poly(glaze,[(218,66),(227+beam//2,66),(147+beam//2,144),(138,144)],(255,220,153,25))
    if morning:
        # A warm window reflection falls across the floor by the empty bed.
        poly(d,[(167,129),(191,129),(170,145),(145,145)],"#aa806a")
        for x in range(151,166,7):seg(d,(x,144),(x+17,131),"#b3886c")
        # Slippers and one mistimed sock waiting by the bed.
        for x,y in [(72,130),(83,133)]:
            box(d,x,y,9,3,"#315d65");box(d,x+2,y-2,5,2,"#66998d")
    else:
        # Forehead, fringe and sleepy cheek nestled into the pillow.
        turn=smooth(.29,.48,phase)-smooth(.73,.92,phase)
        hx=28+round(9*turn);hy=96-round(6*math.sin(math.pi*turn))
        box(d,hx,hy,17,11,HAIR);box(d,hx+3,hy-2,10,3,HAIR)
        cheek=hx+round(9-9*turn)
        box(d,cheek,hy+4,12,6,SKIN);box(d,cheek+2,hy+5,8,3,SKIN_L)
        box(d,cheek+2,hy+7,4,1,"#865c58");box(d,hx+2,hy+2,13,3,HAIR)
        seg(d,(hx+22,hy+10),(hx+15,hy+5),OCHRE,5)
        box(d,hx+10,hy+3,7,4,SKIN_L)
    turnover=math.sin(math.pi*(smooth(.26,.56,phase)-smooth(.70,.99,phase)))
    lift=0 if morning else round(2+2*math.sin(t*2.3)+10*turnover)
    x=54 if morning else 46-round(10*turnover)
    poly(d,[(x,105),(x+11,100-lift),(98,98-lift),(124,100),(138,105),
            (161,115),(154,125),(106,126),(95,121),(67,120),(x,116)],"#344f64")
    poly(d,[(x+2,105),(x+13,102-lift),(98,100-lift),(119,102),(147,112),
            (136,116),(73,115),(x+2,112)],"#63858a")
    for a in (67,84,101,118):
        crest=101+abs(96-a)//12-round(lift*max(0,1-abs(88-a)/48))
        poly(d,[(a,crest),(a+3,crest),(a+18,115),(a+16,117)],"#84a09a")
    for a in (67,84,101,118,135):seg(d,(a,118),(a+3,122),"#47697a")
    if morning:
        walk=smooth(.10,.61,phase);swat=smooth(.54,.67,phase)-smooth(.73,.88,phase)
        stride=math.sin(walk*math.tau*2)
        person(d,127+round(42*walk),89-round(abs(stride)*3),2,stride=stride,reach=swat)
        if phase>.75:
            stretch=smooth(.75,.91,phase)*(1-.24*smooth(.91,1,phase))
            # A long sleepy stretch after the clock falls silent.
            for sign in [-1,1]:
                sx=182+sign*8;sy=113
                elbow=(sx+sign*round(11*stretch),sy+6-round(14*stretch))
                hand=(sx+sign*round(17*stretch),sy+12-round(31*stretch))
                d.line([(sx,sy),elbow,hand],fill=INK,width=6)
                d.line([(sx,sy),elbow,hand],fill=OCHRE,width=4)
                sun(d,*hand,2,SKIN_L)
    # Alarm clock with two bells, feet, moving second hand.
    ringing=phase<.69 if morning else phase>.54
    shake=round(math.sin(t*23)*3.0) if ringing else 0
    a=200+shake
    j=round(abs(math.sin(t*15))*4) if ringing else 0
    box(d,a-7,91-j,4,3,RED);box(d,a+4,91-j,4,3,RED);box(d,a-5,102-j,2,3,INK);box(d,a+4,102-j,2,3,INK)
    sun(d,a,97-j,7,INK);sun(d,a,97-j,5,"#e8c793");box(d,a,94-j,1,4,INK)
    ang=t*2.0;seg(d,(a,97-j),(a+int(4*math.sin(ang)),97-j-int(4*math.cos(ang))),RED)
    for i in range(9):
        px=108+(i*17+int(t*(3+i%3)))%132;py=26+(i*19+int(t*3))%61
        if i%3 or morning: box(d,px,py,1+i%2,1,"#d9b99e" if morning else "#ab8da1")
    if ringing and j>1:
        for sign in [-1,1]:
            for delta in [0,4]:
                seg(d,(a+sign*(10+delta),93-j),(a+sign*(14+delta),87-j),CREAM)
    return im


@lru_cache(maxsize=1)
def desk_base():
    im=Image.new("RGB",(320,180),INK);d=ImageDraw.Draw(im)
    bands(d,(0,0,320,145),["#303650","#423e5b","#574b64","#6b5563"])
    box(d,0,70,320,4,"#342e43");bands(d,(0,74,320,71),["#71525a","#825e5d","#936c61","#a07764"])
    for y in [89,111,137]:box(d,0,y,320,1,"#634c53")
    r=random.Random(123)
    for i in range(92):
        x=r.randrange(320);y=r.randrange(76,145)
        box(d,x,y,r.randrange(2,16),1,"#a17a69" if i%3 else "#7e605c")
    # Lamp bent back over pile of exercise books.
    box(d,29,76,24,4,INK);box(d,33,74,16,3,MID)
    seg(d,(40,74),(27,46),INK,5);seg(d,(27,46),(54,25),INK,5)
    seg(d,(40,74),(27,46),"#91a09d",2);seg(d,(27,46),(54,25),"#91a09d",2)
    sun(d,27,46,3,"#a79386")
    poly(d,[(51,24),(56,19),(64,21),(70,31),(75,36),(73,39),(47,34)],INK)
    poly(d,[(53,24),(57,21),(63,23),(70,32),(72,35),(50,32)],"#4c777a")
    seg(d,(49,34),(73,38),"#ffe2a0",2)
    # Angular pool of lamplight illuminating papers.
    poly(d,[(48,77),(108,77),(240,143),(22,143)],"#a57b68")
    # Five exercise books / test calendar clipped to the wall.
    box(d,192,11,45,47,INK);box(d,194,13,41,42,"#c6b49b")
    box(d,194,13,41,6,RED)
    for i in range(3):
        for j in range(5):
            box(d,198+7*j,23+8*i,5,5,"#ab988e")
            if i<2 or j<2:
                seg(d,(198+7*j,23+8*i),(202+7*j,27+8*i),"#aa6159")
    for x in [199,228]:box(d,x,10,2,6,INK)
    for x,y,n,s in [(5,104,5,1),(27,105,3,2),(248,83,7,3),(278,86,5,1),(255,102,3,0)]:books(d,x,y,n,s)
    # Open review notes, symmetrical sheets, red pen and correction circles.
    poly(d,[(93,82),(143,78),(156,82),(187,78),(210,81),(226,119),
            (169,123),(159,128),(146,123),(68,130)],INK)
    poly(d,[(94,82),(143,80),(156,84),(157,124),(145,120),(72,127)],"#ded1a9")
    poly(d,[(158,84),(182,81),(208,82),(221,116),(166,122),(159,125)],"#f3dfb0")
    for i in range(7):
        x=94-i*2;y=88+i*5
        seg(d,(x,y),(x+36+i%3*4,y-3),"#8a8883")
        seg(d,(164,y),(201+i*2,y-4),"#aea08b")
    for x,y in [(129,95),(181,105),(104,112)]:
        d.ellipse((x-4,y-2,x+5,y+2),outline=RED)
    seg(d,(209,90),(230,111),INK,4);seg(d,(209,90),(229,110),RED,2)
    # Mug, ceramic glaze and coffee level.
    box(d,263,111,16,17,INK);box(d,264,111,14,14,"#9cbeb0")
    box(d,265,111,12,3,"#825955");box(d,267,116,2,7,"#cbdbbc")
    box(d,278,114,6,9,"#93aba0");box(d,278,116,4,4,"#926d60")
    # Charming old handheld, original pocket device.
    box(d,23,111,44,28,INK);box(d,21,114,49,21,INK)
    box(d,24,112,42,24,"#ac6c75");box(d,23,115,45,17,"#ce8990")
    box(d,32,114,24,17,"#53465a");box(d,34,116,20,13,"#97b495")
    box(d,25,121,7,2,INK);box(d,27,119,2,6,INK)
    box(d,60,121,3,3,"#684c5a");box(d,63,118,3,3,"#684c5a")
    box(d,37,133,6,1,"#735361");box(d,47,133,6,1,"#735361")
    return im


def desk(phase,t):
    im=desk_base().copy();d=ImageDraw.Draw(im)
    xx=35+int(t*6)%16;box(d,35,125,18,2,"#658574");box(d,xx,122-int(abs(math.sin(t*4))*3),3,3,"#3f675f")
    for j in range(3):
        y=109-int((t*8+j*5)%16);x=269+int(math.sin(t*3+j)*2)
        seg(d,(x,y),(x+1,y-3),"#c4ae99")
    # A page arches up and rolls over the spine before the next exercise.
    flip=smooth(.36,.60,phase)
    if 0<flip<1:
        angle=math.pi*flip; bend=math.sin(angle)
        top=(158+round(52*math.cos(angle)),82-round(36*bend))
        foot=(158+round(62*math.cos(angle)),123-round(31*bend))
        verts=[(157,82),top,foot,(158,124)]
        poly(d,verts,INK)
        poly(d,[(158,83),(top[0],top[1]+1),(foot[0]-1,foot[1]-1),(158,122)],
             "#f7e4b7" if flip<.52 else "#ccbb9f")
        for i in range(1,7):
            u=i/8
            outerx=top[0]+(foot[0]-top[0])*u
            outery=top[1]+(foot[1]-top[1])*u
            insidey=82+41*u
            seg(d,(158+(outerx-158)*.17,insidey+(outery-insidey)*.17),
                (158+(outerx-158)*.75,insidey+(outery-insidey)*.75),"#ab9e85")
    if .36<=phase<.60:
        xx=round(201-53*flip);yy=round(102-23*math.sin(flip*math.pi))
    else:
        write=smooth(.02,.36,phase) if phase<.36 else smooth(.60,.97,phase)
        xx=166+round(write*37); yy=109-round(write*4)+round(2*math.sin(write*24))
        trail=[(166+i,109-round(i/37*4)+round(2*math.sin(i/37*24))) for i in range(round(write*37)+1)]
        if len(trail)>1:d.line(trail, fill="#a35354",width=2)
    # Keep the cuff connected to the lower edge while the wrist tracks the tip.
    poly(d,[(xx+20,yy+19),(xx+33,yy+11),(xx+71,146),(xx+40,146)],INK)
    poly(d,[(xx+23,yy+19),(xx+33,yy+14),(xx+66,145),(xx+42,145)],OCHRE)
    seg(d,(xx+25,yy+20),(xx+34,yy+16),"#f0bb69",2)
    poly(d,[(xx+4,yy+10),(xx+7,yy+3),(xx+15,yy+2),(xx+21,yy+4),
            (xx+32,yy+12),(xx+22,yy+20),(xx+11,yy+17)],SKIN)
    poly(d,[(xx+5,yy+9),(xx+9,yy+4),(xx+16,yy+4),(xx+18,yy+6),(xx+10,yy+12)],SKIN_L)
    seg(d,(xx,yy),(xx+28,yy+17),INK,3);seg(d,(xx+2,yy+1),(xx+27,yy+16),"#dfb265",2)
    return im


def ride(phase,t):
    im=Image.new("RGB",(320,180),INK);d=ImageDraw.Draw(im)
    bands(d,(0,0,320,145),["#9bb5bb","#b5c8bd","#d4d4b7","#e6d4ae"])
    sun(d,222,37,12,"#ffe4a4")
    for i in range(4):clouds(d,(i*97-int(t*1.4))%380-38,21+i%2*15,"#ecdec1")
    for offset,c,y in [(int(t*1.4),"#9baaaa",65),(int(t*3),"#829a99",78)]:
        pts=[(x, y+round(6*math.sin((x+offset)*.052)+4*math.sin((x+offset)*.103))) for x in range(-4,325,4)]
        poly(d,pts+[(324,98),(-4,98)],c)
    o=int(t*8)%180
    for i in range(3):city(d,i*180-o,85,178,23,"#728689","#b5ada1")
    bands(d,(0,86,320,22),["#7d9f9e","#94b4a8","#78a5a1"])
    for i in range(32):
        x=(i*41-int(t*(6+i%7)))%331-8;y=88+(i*7)%15
        box(d,x,y,3+i%11,1,"#d2ccaa")
    # Long embankment wall and passing bridge piers.
    # A ferry drifts across the broad middle plane while bridge lights rush past.
    boat=round((t*7.5)%368)-28
    poly(d,[(boat,95),(boat+30,95),(boat+25,99),(boat+5,99)],"#716c72")
    box(d,boat+7,91,15,4,"#e1d6b1");box(d,boat+10,92,9,2,"#789598")
    for i in range(3):box(d,boat-6-i*4,98+i,8,1,"#d7d2b2")
    o=int(t*48)%64
    for x in range(-o-64,325,64):
        box(d,x,104,64,10,"#a39184");box(d,x+1,99,4,8,"#776e6e")
        box(d,x,97,65,2,"#9b8a80");box(d,x,111,64,1,"#796f70")
        for j in range(4):box(d,x+j*16,105,1,5,"#8d807b")
    for j in range(2):
        xx=round((j*195-t*111)%390)-34
        poly(d,[(xx+1,111),(xx+1,47),(xx+6,38),(xx+16,36),(xx+16,39),(xx+8,41),
                (xx+5,48),(xx+5,111)],"#706e70")
        box(d,xx+13,36,10,3,"#777677");box(d,xx+14,39,8,2,"#e2cda7")
        if j==0:
            box(d,xx+5,54,14,20,"#bc7569");box(d,xx+6,56,11,2,"#e5cba2")
            seg(d,(xx+8,68),(xx+15,59),"#e9c997",2)
    # Window gasket, roll-up blind, strap rings and ridged seats.
    box(d,0,0,320,16,"#585463");box(d,0,9,320,5,"#bba48f");box(d,0,14,320,3,INK)
    for x in [13,145,293]:
        box(d,x,15,6,100,"#3f4353");box(d,x+1,16,2,97,"#a49b93")
    box(d,0,113,320,5,INK);box(d,0,114,320,2,"#c2aa93")
    box(d,0,118,320,27,"#746471");box(d,0,128,320,2,"#897780")
    for j,x in enumerate([75,217,265]):
        s=round(math.sin(t*2.5+j*.33)*7+2*math.sin(t*6))
        seg(d,(x,13),(x+s,26),"#4a4557",2)
        poly(d,[(x+s-2,25),(x+s+2,25),(x+s+6,33),(x+s+4,36),(x+s-5,36),(x+s-7,33)],INK)
        poly(d,[(x+s-1,28),(x+s+1,28),(x+s+3,33),(x+s-4,33)],"#a9babe")
    bob=round(1.7*math.sin(t*4.1)-4*max(0,math.sin(t*2.25))**10)
    # Passenger in profile in near foreground, hand holding a jingling card.
    x=61+round(3*math.sin(t*2.5));y=47+bob
    poly(d,[(x,y+14),(x+4,y+4),(x+14,y),(x+31,y),(x+39,y+6),
            (x+41,y+13),(x+40,y+29),(x+35,y+38),(x+15,y+41),(x+2,y+32)],INK)
    poly(d,[(x+4,y+13),(x+11,y+5),(x+29,y+3),(x+37,y+8),(x+38,y+15),
            (x+31,y+20),(x+23,y+26),(x+17,y+36),(x+5,y+31)],HAIR)
    seg(d,(x+9,y+11),(x+21,y+6),"#69576a",2)
    poly(d,[(x+33,y+15),(x+39,y+14),(x+39,y+22),(x+43,y+25),(x+42,y+27),
            (x+39,y+28),(x+37,y+33),(x+30,y+35),(x+29,y+42),(x+17,y+39),
            (x+21,y+27),(x+26,y+26),(x+26,y+19)],SKIN_L)
    box(d,x+35,y+21,3,1,INK);box(d,x+32,y+33,6,2,SKIN);box(d,x+21,y+25,4,4,SKIN)
    poly(d,[(x+15,y+36),(x+29,y+38),(x+41,y+44),(x+47,y+70),(x+65,y+66),
            (x+70,y+74),(x+50,y+87),(x+32,y+83),(x+30,144),(x-12,144),(x-6,y+50)],INK)
    poly(d,[(x+16,y+39),(x+30,y+41),(x+39,y+46),(x+43,y+72),(x+62,y+69),
            (x+65,y+74),(x+50,y+82),(x+34,y+78),(x+28,144),(x-8,144),(x-2,y+52)],OCHRE)
    for j in range(3):seg(d,(x+7+j*2,y+45),(x-2+j*2,y+70),"#bc783f")
    box(d,x+61,y+65,9,8,SKIN_L);box(d,x+65,y+58,10,12,INK);box(d,x+66,y+59,8,10,MINT)
    for x,w,h in [(0,45,54),(160,67,29),(267,55,36)]:
        poly(d,[(x,144),(x,145-h+8),(x+5,145-h),(x+w-7,145-h-2),
                (x+w,145-h+4),(x+w+2,144)],INK)
        poly(d,[(x+2,144),(x+2,145-h+9),(x+7,145-h+3),(x+w-8,145-h+1),
                (x+w-3,145-h+5),(x+w,144)],"#537a7d")
        seg(d,(x+8,145-h+4),(x+w-8,145-h+2),"#82a39c",2)
    return im


def reward(phase,t):
    im=Image.new("RGB",(320,180),"#312b46");d=ImageDraw.Draw(im)
    # Radial, stepped rays seen behind a lacquered admissions envelope.
    for j in range(20):
        angle=(j+t*.10)*math.pi/10
        edge=lambda a:(round(160+230*math.cos(a)),round(76+230*math.sin(a)))
        poly(d,[(160,76),edge(angle),edge(angle+.14)],"#493650")
    for x in range(0,321,5):
        for y in range((x//5)%2*3,147,6):
            if abs(x-160)+abs(y-76)>133: box(d,x,y,1,1,"#614659")
    # Offset border corners read like an encounter/treasure cut-in.
    for side in [0,1]:
        flip=lambda x:319-x if side else x
        for y,dy in [(12,1),(139,-1)]:
            seg(d,(flip(10),y),(flip(42),y),"#d69a62",2)
            seg(d,(flip(10),y),(flip(10),y+13*dy),"#d69a62",2)
            seg(d,(flip(15),y+4*dy),(flip(28),y+4*dy),"#876351")
    rise=smooth(.11,.48,phase)
    spring=math.sin(rise*math.pi*2)*math.sin(rise*math.pi)
    py=92-round(44*rise+17*spring)
    # Back of envelope, opening flap, raised certificate with red seal.
    flap=round(103-48*smooth(.02,.20,phase))
    poly(d,[(96,89),(160,flap),(223,89),(223,133),(96,133)],INK)
    poly(d,[(99,91),(161,flap+3),(220,91),(220,130),(99,130)],"#a7534e")
    certificate=Image.new("RGBA",(106,66));cd=ImageDraw.Draw(certificate)
    box(cd,3,3,98,56,INK);box(cd,5,5,94,53,"#f6d79c")
    cd.rectangle((9,9,95,50),outline="#c19465")
    box(cd,26,16,51,3,"#92695d");box(cd,36,22,29,1,"#bf906b")
    for j,w in enumerate([47,40,41]):box(cd,17,28+j*4,w,1,"#c8a37e")
    sun(cd,79,36,8,RED);sun(cd,79,36,5,"#efcc98")
    for dx,dy in [(0,-4),(-4,-1),(3,-2),(-2,2),(1,2)]:
        box(cd,79+dx,36+dy,2,3,"#b96355")
    tilt=9*spring if rise<1 else 2*math.sin(t*2.9)
    certificate=certificate.rotate(tilt,Image.Resampling.NEAREST)
    certificate=certificate.crop((0,0,certificate.width,min(certificate.height,132-(py-3))))
    im.paste(certificate,(109,py-3),certificate)
    poly(d,[(96,87),(158,109),(223,87),(223,132),(96,132)],INK)
    poly(d,[(99,91),(155,111),(161,114),(220,91),(220,129),(99,129)],"#d78d66")
    poly(d,[(100,128),(146,106),(158,112),(172,106),(219,128)],"#e2a677")
    seg(d,(100,128),(144,107),"#b7745d");seg(d,(174,108),(218,128),"#b7745d")
    # A fabulously disproportionate crown floats above the certificate.
    if phase>.22:
        # Catches in the air, drops onto the letter, squashes, then rebounds.
        pop=smooth(.22,.44,phase);fall=smooth(.44,.58,phase)
        bounce=max(0,phase-.58)
        cy=round(58-41*pop+19*fall-14*abs(math.sin(bounce*19))*math.exp(-bounce*6))
        if phase>.78:cy+=round(2*math.sin(t*3))
        crown=Image.new("RGBA",(66,38));crownd=ImageDraw.Draw(crown)
        scale_y=.72+.28*pop-.27*math.exp(-((phase-.58)/.035)**2)
        width=round(66*(.55+.45*pop+(.98-scale_y)*.3))
        shape=[(-28,-5),(-16,3),(-11,-10),(-4,1),(0,-16),(8,0),
               (17,-10),(18,2),(29,-5),(23,14),(-21,14)]
        poly(crownd,[(33+x,19+y) for x,y in shape],INK)
        poly(crownd,[(33+round(x*.87),19+round(y*.78)) for x,y in shape],"#f7c764")
        box(crownd,14,27,39,5,"#ce8042");box(crownd,16,28,35,1,CREAM)
        for dx,col in [(-13,"#73c3b5"),(0,RED),(13,"#73c3b5")]:
            poly(crownd,[(33+dx,22),(36+dx,25),(33+dx,28),(30+dx,25)],col)
        crown=crown.resize((width,round(38*scale_y)),Image.Resampling.NEAREST)
        crown=crown.rotate(12*(1-pop)-4*math.sin(bounce*17)*math.exp(-bounce*8),
                           Image.Resampling.NEAREST,expand=True)
        im.paste(crown,(160-crown.width//2,cy-crown.height//2),crown)
        # A short radial burst marks the landing.
        burst=(phase-.58)/.16
        if 0<burst<1:
            for j in range(12):
                ang=j*math.tau/12
                r=32+burst*35; length=10*(1-burst)
                seg(d,(160+math.cos(ang)*r,35+math.sin(ang)*r*.62),
                    (160+math.cos(ang)*(r+length),35+math.sin(ang)*(r+length)*.62),CREAM,2)
        for j in range(21):
            a=j*2.4;radius=49+j%6*8
            x=160+int(math.cos(a)*radius)
            y=62+int(math.sin(a)*radius*.62)+int(math.sin(t*3+j)*2)
            k=round(2+1.7*math.sin(t*4+j))
            if k>0:sparkle(d,x,y,k,CREAM if j%2 else OCHRE)
    return im


def tree(d,x,y,scale,light=False,wind=0):
    # A single branching crown built from clusters, with sunlit pixels.
    s=scale
    box(d,x-2*s,y-23*s,4*s,23*s,"#605355")
    seg(d,(x,y-12*s),(x-9*s,y-23*s),"#605355",2*s)
    for dx,dy,r in [(-9,-23,7),(6,-25,9),(-3,-34,9),(-13,-28,5),(12,-29,5)]:
        sway=round(wind*(-dy-19)/10)
        sun(d,x+dx*s+sway,y+dy*s,r*s,"#4d756f")
        sun(d,x+(dx-1)*s+sway,y+(dy-2)*s,max(2,r-2)*s,"#79a08a" if light else "#668c7b")
    for dx,dy,w in [(-8,-37,5),(-14,-29,3),(4,-31,5),(1,-38,4),(10,-28,4)]:
        box(d,x+dx*s+wind,y+dy*s,w*s,s,"#acc59a" if light else "#93ae8b")


@lru_cache(maxsize=11)
def school(wind):
    im=Image.new("RGB",(320,180),INK);d=ImageDraw.Draw(im)
    bands(d,(0,0,320,145),["#82a7b7","#a0bac1","#bdd0c6","#d6d9be","#dfd5b4"])
    sun(d,240,33,12,"#f6daa1")
    for x in range(0,320,4):
        y=63+int(5*math.sin(x*.079)+7*math.sin(x*.031))
        box(d,x,y,5,87-y,"#99b0a4")
    # Three campus blocks flanking a small bell tower.
    for x,y,w,h in [(10,57,68,37),(70,66,58,27),(174,62,66,35),(235,50,80,46)]:
        box(d,x,y,w,h,"#b89c87");box(d,x,y,w,3,"#927e78")
        box(d,x+3,y+3,3,h-3,"#d6baa0")
        for yy in range(y+7,y+h-5,7):
            for xx in range(x+8,x+w-4,9):
                box(d,xx,yy,5,4,"#797f7f");box(d,xx,yy,2,3,"#98aaa3")
    box(d,133,44,26,48,"#bba78c");box(d,130,44,33,3,"#8e837b")
    poly(d,[(131,44),(146,33),(161,44)],"#817e78")
    sun(d,146,55,5,"#e6d4aa");seg(d,(146,52),(146,55),"#716f6e");seg(d,(146,55),(149,56),"#716f6e")
    for x in [0,23,37,83,230,273,303]:tree(d,x,103,1,True,wind)
    # Foreground gate posts, brick retaining wall, metal fence.
    bands(d,(0,99,320,47),["#acb09a","#b5b4a0","#c0b7a2"])
    for x in range(0,350,11):
        if 110<x<206:continue
        box(d,x,82,2,20,"#4d6365");box(d,x,80,1,3,"#5c7272")
    for x,w in [(0,111),(208,112)]:
        box(d,x,87,w,2,"#566d6c");box(d,x,94,w,2,"#566d6c")
        box(d,x,102,w,14,"#aa8c77");box(d,x,101,w,3,"#d6b997")
        for y in [107,113]:
            box(d,x,y,w,1,"#987e70")
            for xx in range(x+(y%2)*6,x+w,13):box(d,xx,y-4,1,4,"#967f74")
    for x in [100,200]:
        box(d,x,70,18,47,"#8d796d");box(d,x+2,72,11,42,"#dfc39d")
        for y in [77,86,95,104,113]:box(d,x+2,y,11,1,"#c3a78c")
        box(d,x-2,69,22,4,"#816d65");box(d,x-2,69,22,1,"#ead2a8")
        box(d,x-1,115,21,4,"#998778")
    # Unpretentious campus-opening plaque, flanked by small lamp globes.
    box(d,103,81,9,23,"#846d57");box(d,104,82,7,21,"#cfa973")
    for yy in range(85,101,4):
        box(d,105,yy,5,1,"#81664e");box(d,107,yy-1,1,3,"#81664e")
    for x in [109,209]:
        box(d,x-2,65,5,5,"#6c6a63");sun(d,x,61,4,"#e7d6b3");box(d,x-2,56,5,1,"#6c6a63")
    # Path laid in large pavers with changing perspective.
    poly(d,[(148,94),(161,94),(237,145),(59,145)],"#d5c3a7")
    for y in [100,108,122,140]:
        width=(y-94)*1.7
        seg(d,(153-int(width),y),(155+int(width*1.05),y),"#beae98")
    for dx in [-53,-18,17,54]:seg(d,(155,96),(155+dx,145),"#c6b59b")
    # Foreground hedges, litter bin and tiny bicycles beyond gate.
    for x in [13,28,47,258,277,293]:
        sun(d,x,116,9,"#648877");box(d,x-7,111,13,2,"#83a382")
        box(d,x,113,6,1,"#a4b78f")
    box(d,222,106,8,13,"#5a7a72");box(d,220,105,12,3,"#476568")
    for x in [175,184]:
        d.ellipse((x-2,100,x+2,104),outline="#627775")
    seg(d,(175,102),(178,98),"#7c7e70");seg(d,(178,98),(182,102),"#7c7e70");seg(d,(184,102),(182,96),"#7c7e70")
    return im


def gate(phase,t):
    wind=round(2.4*math.sin(t*2.4)+1.3*math.sin(t*3.7+.7))
    im=school(wind).copy();d=ImageDraw.Draw(im)
    for i,(x,y,c) in enumerate([(46,24,"#dce1cb"),(249,19,"#d5ddca")]):
        clouds(d,(x+round(t*(1+i*.4)))%360-27,y,c)
    # Strips of cloth on the bell tower ripple in two waves along their length.
    seg(d,(146,34),(146,14),"#767775")
    flag=[(146+i*3,16+round(math.sin(t*6-i*.8)*i*.32)) for i in range(7)]
    poly(d,flag+[(x,y+max(1,6-i//2)) for i,(x,y) in reversed(list(enumerate(flag)))],RED)
    d.line(flag[:4],fill="#df967e")
    for j in range(4):
        x=int((24+j*23+t*3.2)%280);y=24+j%2*7+int(math.sin(t+j)*2)
        seg(d,(x-3,y-1),(x,y+1),"#738586");seg(d,(x,y+1),(x+3,y-1),"#738586")
    # Students crossing farther away make the hero one ordinary arrival.
    for j in range(2):
        x=126+((int(t*2.4)+j*17)%48)
        bob=int(math.sin(t*4+j)>.36)
        box(d,x,88+bob,3,3,HAIR);box(d,x,91+bob,4,5,"#82978b" if j else "#ab8074")
        box(d,x,96+bob,1,3,STEEL);box(d,x+3,96+bob,1,3-bob,STEEL)
    progress=smooth(.06,.93,phase);stride=math.sin(progress*math.pi*11)
    size=2.25-.86*progress;feet=round(144-33*progress)
    cx=round(150+11*progress+stride*1.4)
    shadow=round(8*size)
    d.ellipse((cx-shadow,feet-2,cx+shadow,feet+2),fill="#ab9e8d")
    wave=(smooth(.18,.31,phase)-smooth(.48,.60,phase))*(.87+.13*math.sin(t*9))
    actor=Image.new("RGBA",(46,54));ad=ImageDraw.Draw(actor)
    person(ad,3,1,2,back=True,stride=stride,reach=wave)
    actor=actor.resize((round(23*size),round(27*size)),Image.Resampling.NEAREST)
    im.paste(actor,(cx-round(9*size),feet-actor.height-round(abs(stride)*2)),actor)
    for j in range(8):
        x=int((j*39+t*(12+j%3))%335)-8;y=int(41+(j*33+t*8)%100)
        if x<120 or x>194:seg(d,(x,y),(x+2,y-1),"#b29769" if j%2 else "#8fa487")
    return im


def paint(index,phase,t):
    """Return a 320x180 RGB frame. phase=0..1; t is in seconds."""
    phase=max(0.,min(1.,float(phase)))
    if index==0:return dorm(phase,t)
    if index==1:return desk(phase,t)
    if index==2:return ride(phase,t)
    if index==3:return reward(phase,t)
    if index==4:return dorm(phase,t,True)
    if index==5:return gate(phase,t)
    raise ValueError(f"Scene {index} is outside the supported range 0..5")
