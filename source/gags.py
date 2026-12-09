"""Four campus locations for the 320 × 180 pixel music video."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw
from pixel_rpg_engine import draw_pixel_boy, draw_px_text


INK = "#202039"
CREAM = "#fff0c5"
GOLD = "#f6c864"
JADE = "#85d7b4"
SALMON = "#f68472"


def label(im, x, y, words, color=CREAM, size=12):
    draw_px_text(im, (x, y), words, color, size)


def rect(d, x, y, w, h, color):
    d.rectangle((x, y, x+w-1, y+h-1), fill=color)


def cloud(d, x, y, col):
    for dx, dy, w, h in [(0,4,28,3),(4,2,18,4),(9,0,9,6),(21,4,13,2)]:
        rect(d,x+dx,y+dy,w,h,col)


def contact_avatar(d,x,y,col,i):
    rect(d,x,y,18,18,"#36485c")
    rect(d,x+4,y+11,10,7,col)
    rect(d,x+5,y+3,8,8,"#edbf9d")
    rect(d,x+4,y+2,10,4,INK)
    rect(d,x+3+i%2,y+3,3,5,INK)
    rect(d,x+9,y+7,2,1,INK)


@lru_cache(None)
def contacts_background():
    im = Image.new("RGB",(320,180),INK)
    d=ImageDraw.Draw(im)
    for x in range(0,320,20):
        rect(d,x,0,1,145,"#2e304e")
    for y in range(5,145,20):
        rect(d,0,y,320,1,"#2e304e")
    # Giant phone on the left, cropped before the lower lyric rail.
    rect(d,17,9,176,126,"#0e1525")
    rect(d,12,7,177,125,"#9fa4bc")
    rect(d,15,5,171,129,"#838ca8")
    rect(d,16,8,169,123,"#323951")
    rect(d,20,12,161,115,"#e3d6b3")
    rect(d,20,12,161,24,"#364657")
    label(im,27,15,"通讯录",CREAM,14)
    for i in range(4):
        rect(d,145+3*i,25-i*2,2,2+i*2,JADE)
    d.rectangle((161,19,174,25),outline=JADE)
    rect(d,163,21,8,3,JADE)
    for idx,(name,col) in enumerate([("宿舍老周",SALMON),("二班群主",GOLD),("前桌阿哲",JADE)]):
        yy=39+28*idx
        rect(d,24,yy,153,26,"#f4e6c6" if idx%2==0 else "#d9cba9")
        contact_avatar(d,28,yy+3,col,idx)
        label(im,52,yy+5,name,INK,12)
        rect(d,152,yy+12,10,1,"#667881")
        rect(d,158,yy+10,2,5,"#667881")
    # Antenna and radio arcs behind the protagonist.
    d.ellipse((209,30,294,115),outline="#475771",width=1)
    d.ellipse((219,40,284,105),outline="#637b8a",width=1)
    rect(d,210,112,87,3,"#687388")
    rect(d,219,115,70,5,"#37465a")
    return im


def contacts(p,t):
    im=contacts_background().copy()
    d=ImageDraw.Draw(im)
    undo=p>=.74
    progress=min(2.999,((p-.74)/.26 if undo else p/.74)*3)
    turn=int(progress)
    u=progress-turn
    active=2-turn if undo else turn
    lost=set(range(active if not undo else active+1))
    if u>.38 and not undo: lost.add(active)
    if u>.82 and undo: lost.discard(active)
    for i in lost:
        yy=39+i*28
        rect(d,26,yy+2,149,22,"#c7bca5")
        d.rectangle((28,yy+4,45,yy+20),outline="#9b8a84")
        d.line((31,yy+8,42,yy+17),fill="#ad7368",width=2)
        d.line((42,yy+8,31,yy+17),fill="#ad7368",width=2)
        label(im,53,yy+5,"已移除","#786f70",12)
    yy=40+active*28
    # The selector springs into the row. A bright ring marks the exact tap.
    if u<.48:
        ax=130+round((1-min(1,u/.30))**2*34)
        ay=yy+5-round((1-min(1,u/.30))**2*9)
        d.rectangle((24,yy-1,177,yy+24),outline="#419383" if undo else "#c96d5b",width=2)
        if .22<u<.48:
            radius=round(3+(u-.22)*48)
            d.ellipse((ax-radius,ay-radius,ax+radius,ay+radius),outline="#b35f50")
        d.polygon([(ax,ay),(ax+1,ay+15),(ax+5,ay+11),(ax+8,ay+15),(ax+10,ay+13),(ax+7,ay+9),(ax+13,ay+8)],fill=INK)
    draw_pixel_boy(d,253,111,2,t=t,expr="cheer" if undo and u>.68 else ("shock" if u>.41 else "phone"))
    # Large avatar tiles travel between the handset and the player's inventory.
    if u>.31:
        travel=(u-.31)/.69
        q=1-travel if undo else travel
        sx=round(32+204*q)
        sy=round(yy+4+(62-yy)*q-39*math.sin(math.pi*q))
        colors=(SALMON,GOLD,JADE)
        for j in range(3):
            rect(d,sx+(-1 if not undo else 1)*(j+1)*4,sy+10+j*2,3,2,colors[active])
        rect(d,sx-2,sy-2,22,22,INK)
        contact_avatar(d,sx,sy,colors[active],active)
        d.line((sx+4,sy+4,sx+7,sy+6),fill="#5f4149",width=2)
        rect(d,sx+10,sy+9,3,2,"#855752")
    rect(d,220,120,68,16,JADE if undo else SALMON)
    label(im,226,120,"恢复联系" if undo else "批量移除",INK,12)
    return im


def campus(d,x,y,color,facade):
    rect(d,x,y,77,34,color)
    rect(d,x-2,y,81,3,facade)
    for row in range(3):
        for ix in range(8):
            rect(d,x+4+9*ix,y+6+row*9,5,5,facade)
            rect(d,x+4+9*ix,y+6+row*9,2,1,"#d2c5a8")


def tree(d,x,y,col,dark):
    rect(d,x-2,y-18,4,20,"#655e68")
    for dx,dy,w,h,c in [(-10,-30,20,15,dark),(-7,-35,14,19,dark),(-12,-27,23,10,dark),(-8,-30,14,10,col),(-5,-34,9,6,col)]:
        rect(d,x+dx,y+dy,w,h,c)


@lru_cache(None)
def wall_background():
    im=Image.new("RGB",(320,180),"#213445")
    d=ImageDraw.Draw(im)
    rect(d,0,0,161,91,"#a8c5b5")
    rect(d,161,0,159,91,"#e7b08e")
    for x in [-37,45,210,289]:
        campus(d,x,65 if x%2==0 else 68,"#918f94","#717e88")
    for i,x in enumerate([12,83,119,194,247,304]):
        tree(d,x,106+i%3*2,"#577f76","#49666c")
    rect(d,0,105,320,42,"#ac958a")
    rect(d,0,108,320,3,"#bfb19c")
    for y in [116,130,142]:
        rect(d,0,y,320,1,"#897c7b")
    for x in range(-40,350,26):
        d.line((x,108,x+(x-160)//5,146), fill="#958787")
    for x,word,bg in [(18,"专","#49696e"),(264,"本","#a66a60")]:
        rect(d,x+20,52,4,43,"#62585c")
        rect(d,x,16,45,39,INK)
        rect(d,x+2,18,41,34,bg)
        label(im,x+8,17,word,CREAM,28)
    return im


def wall(p,t):
    im=wall_background().copy()
    d=ImageDraw.Draw(im)
    for x,y in [(65,15),(187,30),(286,9)]: cloud(d,(x+int(t*1.6))%350-16,y,"#efe1bd")
    # Individual masonry blocks fall and settle in staggered courses.
    build=p*10.9
    for i in range(12):
        ab=130-8*i
        split=15 if i%2 else 36
        for half,(left,width) in enumerate([(131,split),(132+split,60-split)]):
            u=build-i+1.55-half*.32
            if u<0: continue
            falling=min(1,u/.72)
            y=ab-round((1-falling**2)*46)
            if y<0: continue
            brick="#b77a69" if (i+half)%3 else "#9f6360"
            rect(d,left,y,width,8,INK)
            rect(d,left+1,y,width-2,6,brick)
            rect(d,left+1,y,width-3,1,"#f1ad84")
            rect(d,left+width-3,y+2,2,5,"#784b53")
            if falling<.92:
                for xx in (left+4,left+width-5):
                    rect(d,xx,y-9,1,5,"#dbbc9c")
            dust=(u-.72)/.45
            if 0<=dust<1:
                for j in range(6):
                    side=-1 if j%2 else 1
                    dx=left+(0 if side<0 else width)+side*int(dust*(6+2*j))
                    dy=ab+5-round(9*math.sin(math.pi*dust))+(j%3)
                    rect(d,dx,dy,3 if dust<.5 else 2,2,"#edd3ab")
    jump=max(0,math.sin(math.pi*min(1,max(0,(p-.56)/.30))))
    boy_x=88+round(19*p)+round(9*jump)
    draw_pixel_boy(d,boy_x,129-round(25*jump),1,t=t,expr="shock" if jump>.4 else "normal")
    draw_pixel_boy(d,225+round(7*math.sin(p*math.pi)),128,1,outfit="uniform",t=t+.8,expr="cheer" if p>.65 else "happy")
    if jump>.8:
        rect(d,boy_x-2,125,16,2,"#837577")
        d.line((boy_x-11,112,boy_x-8,107),fill=CREAM)
    return im


@lru_cache(None)
def garage_background():
    im=Image.new("RGB",(320,180),"#253640")
    d=ImageDraw.Draw(im)
    rect(d,0,0,320,94,"#39464f")
    # Roller shutter with ribbed metal and two structural pillars.
    rect(d,66,18,176,78,"#55616c")
    for y in range(20,96,6):
        rect(d,66,y,176,2,"#37444d")
        rect(d,66,y+2,176,1,"#74818a")
    for x in [62,242]:
        rect(d,x,3,5,118,"#1a3040")
        rect(d,x+1,28,2,67,"#da9a65")
    rect(d,4,27,53,51,"#795e51")
    for x in range(8,55,5):
        for y in range(30,77,5): d.point((x,y),fill="#453d40")
    for i in range(4):
        x=10+i*10
        rect(d,x,35,3,13+i*2,"#d3d7bd")
        rect(d,x-1,33,5,4,"#d3d7bd")
        rect(d,x,32,2,3,"#795e51")
    for y in [87,95,103]:
        rect(d,4,y,49,7,"#ae615c")
        rect(d,19,y+2,16,1,"#e3b7a0")
    for x in [37,172,279]:
        rect(d,x,0,2,7,"#93969b")
        rect(d,x-15,6,33,3,"#182833")
        rect(d,x-14,9,31,2,"#fae9bb")
    rect(d,0,115,320,30,"#47545a")
    d.polygon([(0,122),(221,122),(204,126),(0,126)],fill="#716957")
    for x in range(-6,221,16):
        d.polygon([(x,123),(x+6,123),(x+1,126),(x-5,126)],fill=GOLD)
    rect(d,250,23,65,16,"#ab765b")
    label(im,255,23,"实训车间",CREAM,12)
    return im


def wheel(d,x,y,rad,t):
    for dr,col in [(0,"#172331"),(2,"#36414c"),(5,"#a0aba8"),(7,"#53626b")]:
        rr=max(1,rad-dr)
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=col)
    for i in range(4):
        a=t+i*math.pi/2
        d.line((x,y,x+round((rad-5)*math.cos(a)),y+round((rad-5)*math.sin(a))),fill="#e4dfc6")
    rect(d,x-1,y-1,3,3,"#9da39b")


def garage(p,t):
    im=garage_background().copy()
    d=ImageDraw.Draw(im)
    lift=(1-math.cos(min(1,p/.48)*math.pi))/2
    lift*=1-.76*(1-math.cos(min(1,max(0,(p-.67)/.33))*math.pi))/2
    y=86-round(23*lift)
    deck=y+22
    for x in [101,176]:
        d.line((x,119,x+30,deck+3),fill="#23323d",width=5)
        d.line((x,119,x+30,deck+3),fill="#df9a63",width=3)
        d.line((x+30,119,x,deck+3),fill="#bf7961",width=3)
        rect(d,x+14,(deck+121)//2,3,3,"#efe2bd")
        rect(d,x-3,119,36,4,"#35454c")
    rect(d,78,deck,138,5,"#2a3441")
    rect(d,78,deck,138,1,"#e2b079")
    # Warning beacon rotates as the hydraulic lift moves.
    beacon=(math.sin(t*7)+1)/2
    rect(d,223,20,11,3,"#303944")
    d.ellipse((224,13,232,21),fill="#9c655d")
    rect(d,224+round(5*beacon),15,3,4,"#f7c67d")
    if beacon>.70:
        d.line((235,15,240,12),fill="#e1ae72",width=2)
    # Two-door hatch viewed from the side, outlined blockwork and hard reflections.
    silhouette=[(68,y),(73,y-5),(95,y-9),(112,y-25),(156,y-25),(177,y-11),(204,y-9),(217,y-3),(220,y+9),(214,y+15),(69,y+15),(64,y+10)]
    d.polygon(silhouette, fill="#1d2b3a")
    d.polygon([(67,y+1),(77,y-3),(96,y-6),(113,y-22),(155,y-22),(175,y-8),(204,y-6),(215,y-2),(216,y+8),(211,y+11),(70,y+11)],fill="#d57465")
    d.polygon([(102,y-7),(115,y-20),(131,y-20),(130,y-7)],fill="#a4cfca")
    d.polygon([(135,y-20),(154,y-20),(169,y-7),(134,y-7)],fill="#77959b")
    rect(d,72,y+3,139,2,"#f29a76")
    d.line((132,y-5,130,y+9),fill="#99545b")
    rect(d,137,y-1,6,2,"#554c52")
    rect(d,68,y+2,6,4,"#ffae75")
    rect(d,209,y-2,7,4,CREAM)
    wheel(d,93,y+12,11,t*2.1)
    wheel(d,189,y+12,11,t*2.1)
    # Mechanic cranks the wrench around the front lug, their hand follows the tool.
    chest_x=227+round(3*math.cos(t*4))
    chest_y=133-round(lift*6)
    draw_pixel_boy(d,chest_x,chest_y,2,t=t*.7,expr="normal")
    bx,by=189,y+12
    a=.2+.55*math.sin(t*4.8)
    ax,ay=round(bx+23*math.cos(a)),round(by+23*math.sin(a))
    d.line((chest_x-12,chest_y-28,ax,ay),fill="#3a3845",width=6)
    d.line((chest_x-12,chest_y-28,ax,ay),fill="#dfac4b",width=4)
    d.line((ax,ay,bx,by),fill=INK,width=5)
    d.line((ax,ay,bx,by),fill="#c6cbb7",width=3)
    d.ellipse((bx-4,by-4,bx+4,by+4),fill="#c6cbb7")
    rect(d,bx-2,by-2,4,4,"#657882")
    rect(d,ax-1,ay-2,4,5,"#f1c497")
    stroke=(t*4.8/(2*math.pi)+.25)%1
    if stroke<.52:
        for j in range(5):
            theta=(-.15-.50*j)+stroke*.45
            rad=5+stroke*(24+j)
            xx,yy=bx+rad*math.cos(theta),by+rad*math.sin(theta)
            d.line((xx,yy,xx+4*math.cos(theta),yy+4*math.sin(theta)),fill=GOLD if j%2 else CREAM,width=1)
    return im


@lru_cache(None)
def library_background():
    im=Image.new("RGB",(320,180),"#473e4c")
    d=ImageDraw.Draw(im)
    rect(d,0,0,320,91,"#68534d")
    # Arch window, a stepped pixel silhouette of rooftops beyond its glazing.
    d.pieslice((123,7,199,61),180,360,fill="#302f41")
    rect(d,123,34,77,56,"#302f41")
    d.pieslice((128,12,194,61),180,360,fill="#e9be91")
    rect(d,128,36,67,49,"#e9be91")
    d.polygon([(128,69),(142,61),(151,66),(163,53),(177,63),(192,51),(194,52),(194,86),(128,86)],fill="#9e8e91")
    rect(d,159,12,4,75,"#65535a")
    rect(d,128,40,66,3,"#65535a")
    rect(d,128,65,66,3,"#65535a")
    rect(d,119,86,85,5,"#c09470")
    colors=["#978869","#af7961","#798887","#746779","#c69b68","#837972"]
    for x in [0,216]:
        rect(d,x,14,104,85,"#372e3a")
        for r in range(3):
            yy=39+23*r
            for i in range(18):
                xx=x+4+i*5
                hh=9+(i*7+r*3)%9
                rect(d,xx,yy-hh,3+i%2,hh,colors[(i+3*r+(x//2))%len(colors)])
                if i%3!=0: rect(d,xx,yy-3,3,1,"#dac49c")
            rect(d,x,yy,104,3,"#b38665")
            rect(d,x,yy+3,104,2,"#5f4243")
        for xx in [x,x+100]: rect(d,xx,13,4,85,"#8c6958")
        rect(d,x,11,104,4,"#b08b68")
    rect(d,0,98,320,48,"#756666")
    for y in [104,114,127,143]: rect(d,0,y,320,1,"#5e5862")
    for xx in range(-15,341,27): d.line((xx,98,xx+(xx-160)//2,146),fill="#675c61")
    # A wedge of sunset and loose spots of window light.
    d.polygon([(131,99),(189,99),(238,133),(167,133)],fill="#a38a74")
    for idx,xx in enumerate([12,77,238,290]):
        rect(d,xx,0,1,8+idx%2*3,"#b5a371")
        d.polygon([(xx-1,6),(xx+2,6),(xx+6,13),(xx-5,13)],fill="#c89e66")
        rect(d,xx-4,14,9,1,CREAM)
    return im


def library(p,t):
    im=library_background().copy()
    d=ImageDraw.Draw(im)
    # Windowpanes cast a traveling patch of light as clouds pass over the room.
    shift=round(7*math.sin(t*.85))
    for i in range(3):
        xx=137+i*15+shift
        d.polygon([(xx,99),(xx+10,99),(xx+38,123),(xx+22,123)],fill="#b49b7e")
    for xx in [179,246]:
        rect(d,xx,99,24,20,"#533e3e")
        rect(d,xx+2,98,20,9,"#a8775d")
        rect(d,xx+2,121,3,17,"#4a3c40")
        rect(d,xx+19,119,3,18,"#4a3c40")
    # Walk up to the reserved chair, recoil and scoot around to the spare seat.
    def smooth(z):
        z=min(1,max(0,z))
        return z*z*(3-2*z)
    arrive=smooth(p/.38)
    switch=smooth((p-.51)/.32)
    sit=smooth((p-.80)/.12)
    x=round(55+111*arrive-8*math.sin(math.pi*smooth((p-.37)/.16))+89*switch)
    walk=p<.38 or .52<p<.82
    stride=round(2*math.sin(t*11)) if walk else 0
    foot_y=round(133-12*switch+4*sit)-abs(stride)//2
    student=Image.new("RGBA",(48,86))
    draw_pixel_boy(ImageDraw.Draw(student),24,83,2,t=t,expr="shock" if .37<p<.56 else "happy" if sit>.5 else "normal")
    student=student.resize((33,59),Image.Resampling.NEAREST)
    im.paste(student,(x-16,foot_y-57),student)
    if walk:
        for side in [-1,1]:
            x0=x+side*3+stride*side
            rect(d,x0-2,foot_y-5,4,4,"#344761")
            rect(d,x0-2,foot_y-2,5,2,"#dedcc8")
    if .32<p<.54:
        palm=x+9+round(9*math.sin(math.pi*(p-.32)/.22))
        d.line((x+5,foot_y-15,palm,foot_y-20),fill=GOLD,width=3)
        rect(d,palm,foot_y-21,3,3,"#f1c397")
    d.polygon([(165,111),(269,111),(279,121),(156,121)],fill="#c69970")
    rect(d,156,121,124,4,"#714d47")
    for xx in [160,272]: rect(d,xx,125,3,14,"#59454a")
    for i,c in enumerate(["#6a8992","#ad7867","#a28e65"]):
        rect(d,242+i%2,110-i*3,15,3,c)
        rect(d,243+i%2,111-i*3,12,1,"#e2cd9f")
    # The seat is held by a little book with a tent card.
    d.polygon([(180,110),(185,98),(200,98),(203,110)],fill=CREAM)
    rect(d,183,108,20,2,"#c0a685")
    if .34<p<.68:
        yy=64-round(7*math.sin(math.pi*min(1,(p-.34)/.13)))
        rect(d,172,yy,58,23,INK)
        rect(d,174,yy+2,54,19,CREAM)
        d.polygon([(179,yy+21),(186,yy+21),(179,yy+29)],fill=INK)
        label(im,183,yy+2,"已占座",INK,12)
    # A breeze turns a loose sheet and, once seated, the student opens a book.
    flight=(p*2+.08)%1
    px=round(112+98*flight)
    py=round(95-30*math.sin(math.pi*flight)+3*math.sin(flight*17))
    fw=round(2+4*abs(math.cos(flight*12)))
    d.polygon([(px-fw,py-3),(px+fw,py-5),(px+fw+2,py+2),(px-fw+2,py+4)],fill="#f1d7a7")
    if sit>0:
        bx,by=249,115
        span=max(1,round(12*sit))
        d.polygon([(bx-span,by-4),(bx,by-1),(bx+span,by-4),(bx+span,by),(bx,by+2),(bx-span,by)],fill=CREAM)
        leaf=round(span*math.cos(t*5.4))
        d.polygon([(bx,by),(bx+leaf,by-7),(bx+leaf,by-4)],fill="#d4b98c")
    for i in range(7):
        xx=140+(i*19+int(t*(3+i%3)))%50
        yy=38+(i*13+int(t*1.8))%53
        d.point((xx,yy),fill="#fbe4ad")
    return im


def paint(name, phase, t):
    """Return an RGB frame. Phase is local normalized progress, t is seconds."""
    return {"contacts": contacts, "wall": wall, "garage": garage,
            "library": library}[name](min(1,max(0,phase)),t)
