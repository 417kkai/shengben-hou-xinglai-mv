"""Render the local FLAC and edited shot list using the pixel-rpg-mv scene engine."""
import argparse
import bisect
import json
import math
import os
import re
import shutil
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw
from fonts import font_path

ROOT = Path(__file__).resolve().parent
ENGINE = ROOT / "vendor/pixel-rpg-mv/scripts"
sys.path.insert(0, str(ENGINE))
import pixel_rpg_engine as rpg
rpg.FONT_PATH = font_path("bitmap")
import duel
import extra
import gags
import motion
import scenes
import title_art

FPS = 24
DURATION = 172.090354
BASE = {"dorm":0, "desk":1, "bus":2, "letter":3, "wake":4, "gate":5}
CARDS = {"title","end"}
NAVY = (30,31,48)
GOLD = (255,214,128)
CREAM = (247,237,212)
MUTED = (174,169,182)


def sequence():
    rows = json.loads((ROOT / "timeline.json").read_text(encoding="utf-8"))
    return [{"start_s":b, "end_s":rows[i+1][0] if i+1<len(rows) else DURATION,
             "type":name, "place":place, "transition":effect}
            for i,(b,name,place,effect) in enumerate(rows)]


def timecode(tc):
    h,m,s = tc.replace(",",".").split(":")
    return int(h)*3600 + int(m)*60 + float(s)


def subtitles(path):
    blocks = re.split(r"\n\s*\n",path.read_text(encoding="utf-8-sig").strip())
    cues = []
    for block in blocks:
        _, times, *lines = block.splitlines()
        a,b = [timecode(i.strip()) for i in times.split("-->")]
        line = " ".join(lines).strip()
        cues.append((a,b,line))
    return cues


def illustration(sc, local, duration, t):
    name = sc["type"]
    p = max(0,min(1,local/duration))
    if name in BASE:
        im = scenes.paint(BASE[name],p,t)
    elif name in CARDS:
        im = title_art.paint(name,p,t)
        if name=="end" and local>=1:
            credit="动画借鉴  pixel-rpg-mv-skill"
            visible=min(1,(local-1)/.45)
            w=rpg.measure_px_text(credit,12)+12
            plate=Image.new("RGB",(w,17),(37,38,57))
            rpg.draw_px_text(plate,(5,-1),credit,(235,224,191),12)
            im.paste(plate.crop((0,0,max(1,round(w*visible)),17)),(8,157))
    elif name in {"contacts","wall","garage","library"}:
        if name=="contacts":
            p=(.68+.32*p) if sc["start_s"]>100 else .80*p
        im = gags.paint(name,p,t)
    elif name in {"brag","versus","friends"}:
        im = duel.paint(name,p,t)
    else:
        im = extra.paint(name,p,t)
    if name=="bus" and t>159:
        # Sunset darkens the final ride before the matching nighttime save screen.
        im=Image.blend(im,Image.new("RGB",im.size,(51,39,72)),.14+.39*p)
    return motion.accents(im,t)


@lru_cache(maxsize=512)
def line_mask(line):
    for size in (16,15,14,13,12,11,10,9):
        mask = rpg._render_bitmap_mask(line,size).getbbox()
        if mask and mask[2]-mask[0] <= 290:
            return rpg._render_bitmap_mask(line,size).crop(mask)
    raise ValueError(f"Subtitle exceeds available width: {line}")


def subpanel(im, sc, t, cue):
    d = ImageDraw.Draw(im)
    d.rectangle((0,146,319,179),fill=NAVY)
    d.line((0,146,319,146),fill=(93,87,104))
    # The small location readout stays distinct from the recording's sung text.
    lab = sc["place"]
    d.rectangle((7,150,8,154),fill=GOLD)
    rpg.draw_px_text(im,(13,145),lab,(204,193,170),11)
    timestamp = f"{int(t)//60:02d}:{int(t)%60:02d}"
    rpg.draw_px_text(im,(286,146),timestamp,MUTED,9)
    if cue:
        a,b,line = cue
        mask = line_mask(line)
        x = (320-mask.width)//2
        y = 166-mask.height//2
        im.paste(CREAM,(x,y,x+mask.width,y+mask.height),mask)
        extent = round(mask.width*min(1,max(0,(t-a)/max(.1,b-a))))
        if extent:
            im.paste(GOLD,(x,y,x+extent,y+mask.height),mask.crop((0,0,extent,mask.height)))
    else:
        for i in range(17):
            height = 1+round((1+math.sin(i*.92+t*5.25))*2)
            d.line((136+3*i,168-height,136+3*i,168+height),fill=(160,153,148) if i%4 else GOLD)
    d.line((0,178,319,178), fill=(56,54,70))
    d.line((0,178,round(t/DURATION*319),178),fill=(216,170,108))


class Director:
    def __init__(self, cues):
        self.shots=sequence()
        self.starts=[r["start_s"] for r in self.shots]
        self.cues=cues
        self.cue_starts=[r[0] for r in cues]
        self.last_frames={}
        # Reuse the project's scene registry and single-bit Chinese glyph engine.
        for sc in self.shots:
            rpg.SCENE_MAP[sc["type"]]=illustration

    def art(self,i,t):
        sc=self.shots[i]
        return rpg.SCENE_MAP[sc["type"]](sc,t-sc["start_s"],sc["end_s"]-sc["start_s"],t)

    def frame(self,fi):
        t=fi/FPS
        i=max(0,bisect.bisect_right(self.starts,t)-1)
        sc=self.shots[i]
        im=self.art(i,t)
        p=(t-sc["start_s"])*4.2
        crt=sc["transition"]=="glitch"
        if crt: p=(t-sc["start_s"])/.46
        if i>0 and p<1 and sc["transition"] in {"shutter","glitch"}:
            if i not in self.last_frames:
                self.last_frames[i]=self.art(i-1,sc["start_s"]-1/FPS)
            old=self.last_frames[i]
            if crt:
                im=motion.collapse(old,im,p)
            else:
                for row,y in enumerate(range(0,146,11)):
                    right=round(320*(1-min(1,max(0,(p*1.5-(row%4)*.14)))))
                    if right<=0:continue
                    x=0 if row%2 else 320-right
                    im.paste(old.crop((x,y,x+right,min(146,y+11))),(x,y))
        if sc["type"] not in CARDS:
            j=bisect.bisect_right(self.cue_starts,t)-1
            cue=self.cues[j] if j>=0 and t<self.cues[j][1] else None
            subpanel(im,sc,t,cue)
        return im


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--audio",type=Path,required=True)
    ap.add_argument("--subs",type=Path,default=ROOT/"work/song.srt")
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--ffmpeg",default=shutil.which("ffmpeg"),help="FFmpeg executable (defaults to PATH)")
    args=ap.parse_args()
    if not args.ffmpeg:
        ap.error("Install FFmpeg on PATH or supply --ffmpeg with its executable path.")
    if not args.audio.is_file():
        ap.error("The audio file supplied with --audio could not be found.")
    director=Director(subtitles(args.subs))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    tmp=args.output.with_suffix(".rendering.mp4")
    # Keep the source performance intact. A gain reduction gives the AAC encode headroom.
    cmd=[args.ffmpeg,"-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
         "-s","320x180","-r",str(FPS),"-i","pipe:0","-i",str(args.audio),"-map","0:v","-map","1:a:0",
         "-vf","scale=1280:720:flags=neighbor:out_color_matrix=bt709,format=yuv420p","-c:v","libx264","-crf","15",
         "-preset","fast","-colorspace","bt709","-color_trc","bt709","-color_primaries","bt709",
         "-c:a","aac","-b:a","320k","-af","volume=-3.6dB","-movflags","+faststart",
         "-metadata","title=升本后醒来 · 像素 RPG MV","-metadata","artist=上饶天选之子",str(tmp)]
    n=math.ceil(DURATION*FPS)
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        try:
            for fi in range(n):
                proc.stdin.write(director.frame(fi).tobytes())
                if fi and fi%720==0: print(f"{fi}/{n}",flush=True)
        finally:
            proc.stdin.close()
        if proc.wait(): raise RuntimeError("Encoding failed")
    os.replace(tmp,args.output)
    print(f"Encoded {n} frames.",flush=True)

if __name__=="__main__":
    main()
