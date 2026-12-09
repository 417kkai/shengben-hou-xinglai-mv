"""Animated riverfront title map and final save menu."""
import math
import random
from functools import lru_cache
from fonts import font_path
from PIL import Image, ImageChops, ImageDraw, ImageFont
from pixel_rpg_engine import draw_pixel_boy


def box(d,x,y,w,h,col):
    d.rectangle((x,y,x+w-1,y+h-1),fill=col)


@lru_cache(None)
def type_mask(words,size,bold=False):
    ft=ImageFont.truetype(font_path("bold_title" if bold else "title"),size)
    layer=Image.new("1",(max(48,(len(words)+1)*size),size*2),0)
    dd=ImageDraw.Draw(layer)
    dd.fontmode="1"
    dd.text((1,0),words,font=ft,fill=1)
    return layer.crop(layer.getbbox())


def letters(im,x,y,words,size,col,bold=False):
    mask=type_mask(words,size,bold)
    im.paste(col,(x,y,x+mask.width,y+mask.height),mask)


@lru_cache(None)
def title_logo():
    mask=type_mask("升本后醒来",32,True)
    # Gold-and-ivory lettering, with a narrow ink keyline and solid relief.
    logo=Image.new("RGBA",(mask.width+9,mask.height+10))
    for dx,dy,col in [(4,6,"#272e4e"),(4,5,"#674958"),(3,4,"#674958"),
                      (2,3,"#674958"),(1,1,"#2e314e"),(2,0,"#2e314e"),
                      (0,1,"#2e314e"),(2,2,"#2e314e")]:
        logo.paste(col,(dx,dy,dx+mask.width,dy+mask.height),mask)
    fill=Image.new("RGBA",mask.size,"#fff4ca")
    fd=ImageDraw.Draw(fill)
    box(fd,0,mask.height*2//3,mask.width,mask.height,"#f6cc89")
    logo.paste(fill,(1,1),mask)
    return logo


def mountain(d,points,base,col):
    d.polygon(points+[(320,base),(0,base)],fill=col)


def pavilion(d,x,y,col,trim):
    # The small southern-style pavilion deliberately stays below the title.
    box(d,x-9,y+2,18,10,col)
    for dx in [-6,-1,4]: box(d,x+dx,y+3,2,8,trim)
    d.polygon([(x-14,y+1),(x-10,y-1),(x-6,y-2),(x,y-8),(x+7,y-2),(x+12,y-1),(x+15,y+1)],fill=col)
    box(d,x-14,y+1,30,1,trim)
    box(d,x,y-10,1,3,col)


@lru_cache(None)
def map_base(night):
    im=Image.new("RGB",(320,180))
    d=ImageDraw.Draw(im)
    sky=(["#18223e","#202b46","#293653","#3b4560","#51536a","#685e72"]
         if night else ["#5d6385","#8a829c","#bb93a1","#dfa29d","#ecb498","#f2c49d"])
    bands=[0,11,28,43,61,78,104]
    for k,c in enumerate(sky):
        box(d,0,bands[k],320,bands[k+1]-bands[k],c)
        if k:
            for x in range((k%2)*2,320,4):
                d.point((x,bands[k]-1),fill=c)
    x,y=(256,38) if night else (258,57)
    d.ellipse((x-12,y-12,x+12,y+12),fill="#e8deb4" if night else "#ffda99")
    if night:
        d.ellipse((x-17,y-15,x+6,y+7),fill=sky[2])
    else:
        for yy,w in [(63,24),(67,14)]: box(d,x-w//2,yy,w,1,"#e7b095")
    # Small torn strips of cloud along the mountain ridge.
    rng=random.Random(109)
    for k in range(22):
        cx,cy=rng.randrange(-8,321),rng.randrange(16,78)
        if cx<191 and cy<63: continue
        w=rng.randrange(7,25)
        col=("#596074" if night else "#e7b0ab")
        box(d,cx,cy,w,1,col)
        box(d,cx+3,cy-1,max(3,w//2),1,col)
    def clear_sheet():
        layer=Image.new("RGBA",im.size)
        return layer,ImageDraw.Draw(layer)
    far,d=clear_sheet()
    back=[(0,86),(16,80),(28,81),(38,74),(51,78),(75,69),(87,70),(100,66),(120,73),(136,61),(143,63),(161,48),(170,57),(176,53),(192,65),(206,58),(222,73),(242,67),(259,75),(277,61),(286,63),(306,47),(320,52)]
    mountain(d,back,103,"#51556c" if night else "#b08b96")
    town,d=clear_sheet()
    mid=[(0,93),(17,88),(38,91),(52,82),(69,84),(88,80),(104,87),(128,74),(142,78),(154,74),(170,83),(186,75),(194,78),(214,61),(225,67),(235,58),(248,72),(264,70),(286,84),(304,71),(320,76)]
    mountain(d,mid,106,"#41485e" if night else "#8b788a")
    for x in range(-5,322,6):
        yy=91+int(3*math.sin(x*.14))
        d.polygon([(x-4,99),(x,yy-4),(x+4,99)],fill="#313f53" if night else "#677183")
    # Clusters of riverside homes, roof tiles and scattered lit windows.
    for x in range(-3,324,14):
        yy=91+rng.randrange(-4,4)
        wall="#505567" if night else "#ad958f"
        roof="#323c51" if night else "#655d70"
        box(d,x,yy+1,13,10,wall)
        d.polygon([(x-2,yy+1),(x+1,yy-3),(x+10,yy-3),(x+14,yy+1)],fill=roof)
        for dx in [2,7]: box(d,x+dx,yy+4,3,3,("#ce9a6a" if rng.random()<.36 else roof) if night else "#776c7a")
    pavilion(d,287,86,"#2a344a" if night else "#56536a","#938374" if night else "#c89a86")
    river,d=clear_sheet()
    # Water reflected from sunset, then a three-arch masonry bridge.
    water="#3a4d61" if night else "#9b9da8"
    box(d,0,101,320,43,water)
    for i in range(125):
        xx,yy=rng.randrange(320),rng.randrange(102,143)
        ww=rng.randrange(2,13)
        box(d,xx,yy,ww,1,("#4a6072" if i%4 else "#647184") if night else ("#b7a5a6" if i%3 else "#83949e"))
    pier="#4a4858" if night else "#736573"
    stone="#6c6471" if night else "#bc9890"
    shadow="#2d394b" if night else "#697482"
    # Draw piers and outline half-ellipses without painting over transparent water.
    for x in range(190,317,31):
        box(d,x,103,4,12,pier)
        d.arc((x+2,99,x+32,119),180,360,fill=shadow,width=3)
        d.arc((x+2,98,x+32,118),180,360,fill=stone,width=2)
        box(d,x,114,5,1,shadow)
    box(d,187,99,133,3,pier)
    box(d,187,98,133,1,stone)
    for x in range(188,321,6): box(d,x,95,1,4,stone)
    box(d,188,95,131,1,pier)
    promenade,d=clear_sheet()
    # Foreground masonry, promenade and slanted tile joints.
    box(d,0,145,320,35,"#333e51" if night else "#6c6370")
    box(d,0,133,320,13,"#495264" if night else "#8d7981")
    box(d,0,131,320,3,"#838083" if night else "#ccae9c")
    for y in [136,141]:
        box(d,0,y,320,1,"#373e50" if night else "#6b6573")
        for x in range((y%2)*11,321,24):
            box(d,x,y+1,1,4,"#373e50" if night else "#6b6573")
    box(d,0,145,320,2,"#222d42" if night else "#575563")
    for y in [153,163,177]:
        box(d,0,y,320,1,"#252f44" if night else "#585867")
    for x in range(-30,335,26):
        d.line((x,147,x+(x-160)//8,180),fill="#2c3549" if night else "#605c69")
    # Ornamental riverside lamps with nested luminous window panes.
    for x in [23,219,309]:
        box(d,x-3,128,7,4,shadow)
        box(d,x,106,2,23,shadow)
        box(d,x-3,99,8,8,shadow)
        box(d,x-2,100,5,5,"#f3cd8b" if night else "#f0ce9b")
        box(d,x,100,1,5,"#9c8277")
        d.polygon([(x-5,99),(x,95),(x+2,95),(x+6,99)],fill=shadow)
    return im,far,town,river,promenade


def ambience(im,night,t):
    d=ImageDraw.Draw(im)
    for i in range(28):
        x=239+(13*i+int(t*(4+i%3)))%53
        y=105+(5*i)%23
        width=2+round(3*(.5+.5*math.sin(t*3.2+i)))
        box(d,x,y,width,1,"#a6a795" if night else "#ebc9af")
    if night:
        for i in range(40):
            x=(i*97+7)%320
            y=(i*31+5)%71
            if i%3 or (int(t*2)+i)%4<2:
                d.point((x,y),fill="#999aab" if i%3 else "#d5c6a6")
        for i in range(6):
            if (int(t*1.5)+i)%5>1:
                box(d,9+28*i,95+(i%3),2,2,"#dcaa73")
    else:
        for i in range(3):
            x=(193+int(t*6.8)+i*12)%350
            y=27+i%2*4+round(2*math.sin(t*2.5+i))
            wing=round(2*math.sin(t*5.8+i))
            d.line((x-4,y+wing,x,y+1,x+4,y+wing),fill="#655b75")


def riverfront(night,phase,t):
    sky,far,town,river,promenade=map_base(night)
    im=sky.copy()
    d=ImageDraw.Draw(im)
    for i in range(5):
        xx=round((43+i*76+phase*(24+3*i))%365)-24
        yy=9+i*9
        color="#48506a" if night else "#d9acaa"
        box(d,xx,yy,18+i*2,2,color)
        box(d,xx+5,yy-2,9+i,2,color)
    camera=(.5-phase) if not night else (phase-.5)
    for layer,step in [(far,4),(town,9),(river,14)]:
        shifted=ImageChops.offset(layer,round(camera*step),0)
        im.paste(shifted,(0,0),shifted)
    ambience(im,night,t)
    # A covered ferry moves between the changing reflections and the front bank.
    d=ImageDraw.Draw(im)
    fx=round(205-99*phase) if not night else round(163+82*phase)
    fy=123+round(math.sin(t*2.9))
    for j in range(5):
        xx=fx+(24+j*4 if not night else -j*4-3)
        box(d,xx,fy+3+j%2,3+j%3,1,"#759198" if night else "#cebbac")
    d.polygon([(fx-3,fy-2),(fx+24,fy-2),(fx+20,fy+2),(fx+2,fy+2)],fill="#374353")
    box(d,fx+4,fy-8,13,5,"#8f7b71")
    box(d,fx+3,fy-9,15,2,"#554e5a")
    for k in [6,12]: box(d,fx+k,fy-7,3,3,"#e4c99b")
    shifted=ImageChops.offset(promenade,round(camera*25),0)
    im.paste(shifted,(0,0),shifted)
    return im


def walker(d,x,y,t,walking,expr):
    step=round(3*math.sin(t*8.3)) if walking else 0
    y-=abs(step)//2
    d.ellipse((x-8,y+1,x+9,y+3),fill="#393a4b")
    draw_pixel_boy(d,x,y,1,t=t,expr=expr)
    if walking:
        for side in [-1,1]:
            xx=x+3*side
            d.line((xx,y-7,xx+side*step,y-2),fill="#374c67",width=3)
            box(d,xx+side*step-2,y-2,5,2,"#eadfc8")


def paint(name,phase,t):
    """Render a fullscreen game title or end save screen (0..1 local phase)."""
    if name not in ("title","end"):
        raise ValueError(name)
    night=name=="end"
    im=riverfront(night,phase,t)
    d=ImageDraw.Draw(im)
    if not night:
        box(d,13,12,3,7,"#ffdb94")
        letters(im,20,12,"SHANGRAO   /   JIANGXI",8,"#fff1d3",True)
        logo=title_logo()
        im.paste(logo,(12,25),logo)
        box(d,14,68,82,17,"#353b53")
        box(d,14,68,2,17,"#f7c881")
        letters(im,21,71,"上饶天选之子",11,"#f6e4bf",True)
        actor_x=114+round(111*min(1,phase/.82))
        walker(d,actor_x,157,t,phase<.82,"normal" if phase<.82 else "cheer")
        box(d,10,149,97,17,"#2d344a")
        if int(t*2)%3!=2: d.polygon([(15,154),(15,160),(19,157)],fill="#f3cc89")
        letters(im,24,153,"PRESS START",10,"#ffe6b0",True)
    else:
        # Save window floats over the left bank; the real landscape is visible at right.
        box(d,13,17,176,92,"#151e32")
        box(d,9,13,176,92,"#91918c")
        box(d,11,15,172,88,"#26344a")
        box(d,14,18,166,82,"#334059")
        box(d,16,20,162,17,"#536572")
        box(d,16,20,3,17,"#cbbb8c")
        letters(im,24,23,"冒险记录",12,"#fff0c9",True)
        letters(im,136,25,"FILE 01",8,"#e4d8ae",True)
        # A little cartridge/save icon with a paper label.
        box(d,23,47,27,32,"#18263c")
        box(d,24,46,25,30,"#9ac1b5")
        box(d,28,46,16,9,"#506979")
        box(d,39,47,3,6,"#bad5c3")
        box(d,28,60,17,12,"#f1dfb5")
        save=min(1,phase/.65)
        if save>0:
            box(d,30,63,max(1,round(12*min(1,save*2))),1,"#928b83")
        if save>.5:
            box(d,30,67,max(1,round(8*(save-.5)*2)),1,"#928b83")
        letters(im,57,44,"升本后醒来",17,"#ffe4a9",True)
        letters(im,58,68,"上饶天选之子",11,"#dedbc6")
        box(d,18,83,158,1,"#5c6b7b")
        letters(im,23,87,"已存档" if save>=1 else "存档中",10,"#aedcc4",True)
        for k in range(10):
            box(d,66+6*k,90,4,4,"#a9d2b4" if k+1<=round(10*save) else "#55697a")
        if save>=1:
            box(d,66,88,60,8,"#334059")
            d.line((66,92,69,95,74,87),fill="#aedcc4",width=2)
        letters(im,143,88,"02:52",9,"#ddd3b6")
        x=192+round(44*min(1,phase/.48))
        walker(d,x,158,t,phase<.48,"cheer" if save==1 else "normal")
        if .45<phase<.89:
            q=(phase-.45)/.44
            col="#ead697"
            sy=round(105-13*math.sin(math.pi*q))
            d.polygon([(x,sy-5),(x+2,sy-1),(x+6,sy),(x+2,sy+2),(x,sy+6),(x-2,sy+2),(x-6,sy),(x-2,sy-1)],fill=col)
    return im
