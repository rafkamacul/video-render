#!/usr/bin/env python3
import math, subprocess, sys, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W,H,FPS=720,1280,24
TOTAL=125.2
VO_END=124.1
import os
os.makedirs("output",exist_ok=True)
OUT="output/stickman-a4-messy-room.mp4"
DIR="."
INK=(45,38,34); RED=(215,60,50); GREEN=(60,150,95); BLUE=(70,120,190); YELLOW=(245,185,40); PINK=(240,140,160); GRAY=(150,155,160)
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(s): return ImageFont.truetype(FB,s)

SEGMENTS=[
"There is a kind of person who cannot sit down while something is still out of place.",
"The day is finished. They are exhausted. But they cannot stop. Not until the kitchen counters are wiped. Not until the cushions sit straight. Not until everything is exactly where it belongs.",
"People around them assume they simply love cleaning.",
"That is not what this is. Not even close.",
"So what is happening inside the mind of someone who cannot rest in a mess, and what does it reveal about who they really are?",
"Quick pause. If you enjoy simple breakdowns of real human psychology, follow along, tap like, and comment the word seen, so I know this found the right people.",
"Now, let's clear up the biggest misunderstanding. Most of us assume this is just a personality quirk, that they were simply born tidy. But tidiness is not the real goal here. Rest is.",
"Two patterns show up again and again in people like this.",
"The first is constant environment scanning. For them, the brain does not switch off just because the body sat down. The mess stays switched on in the mind.",
"Every unfinished thing registers as an open task. Psychology has known for a long time that unfinished tasks stay mentally active, quietly asking to be completed.",
"For these people, every piece of mess is an open loop, and an open loop does not let the nervous system rest.",
"The second pattern is environment as emotional safety. For many of them, order is not a preference. It is a requirement. The space outside directly shapes the feeling inside. A cluttered room does not just look wrong. It feels unsafe.",
"And the moment the space is clean, the whole nervous system finally exhales.",
"Which leads to the most comforting idea of all. For these people, tidying is not a chore. It is the thing they do so their mind can finally be still. They are not really cleaning the room. They are calming their mind.",
"So tell me below: can you relax in a messy room, or does everything have to be tidy first?",
"I read every comment. See you in the next one.",
]
words_total=sum(len(s.split()) for s in SEGMENTS)
BOUNDS=[]; acc=0.3
for s in SEGMENTS:
    dur=(VO_END-0.3)*len(s.split())/words_total
    BOUNDS.append((acc,acc+dur)); acc+=dur
KEYWORDS={"CANNOT","EXHAUSTED","STOP","WIPED","STRAIGHT","BELONGS","CLEANING","MIND","REST","MESS","PSYCHOLOGY","SEEN","MISUNDERSTANDING","QUIRK","TIDY","GOAL","PATTERNS","SCANNING","BRAIN","UNFINISHED","OPEN","LOOP","NERVOUS","SAFETY","ORDER","REQUIREMENT","UNSAFE","EXHALES","CHORE","STILL","CALMING","RELAX","COMMENT"}

def lerp(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))

def bg(d,top=(250,232,205),bot=(243,214,178),floor=(205,160,115),split=False):
    for y in range(0,980,4):
        d.rectangle([0,y,W,y+4],fill=lerp(top,bot,y/980))
    d.rectangle([0,980,W,H],fill=floor)
    for x in range(-200,W,120):
        d.line([x,1280,x+260,980],fill=lerp(floor,(170,125,85),0.5),width=3)
    if split:
        d.rectangle([360,0,W,980],fill=(252,238,205))
        d.rectangle([0,0,360,980],fill=(205,205,212))
        d.rectangle([360,980,W,H],fill=(215,175,125))
    # rug
    d.ellipse([90,990,630,1140],fill=(232,190,150),outline=(200,150,110),width=4)
    d.ellipse([150,1015,570,1115],outline=(205,160,120),width=3)

def window(d,x=470,y=150,w=190,h=260,night=True):
    d.rounded_rectangle([x,y,x+w,y+h],10,fill=(70,85,120) if night else (190,220,240),outline=(150,110,75),width=8)
    d.line([x+w/2,y,x+w/2,y+h],fill=(150,110,75),width=6)
    d.line([x,y+h/2,x+w,y+h/2],fill=(150,110,75),width=6)
    if night:
        d.ellipse([x+w-70,y+30,x+w-25,y+75],fill=(250,240,200))
        for sx,sy in [(30,50),(70,110),(40,180),(130,200)]:
            d.ellipse([x+sx,y+sy,x+sx+6,y+sy+6],fill=(255,255,230))
    d.polygon([(x-18,y-10),(x+28,y-10),(x+18,y+h+16),(x-8,y+h+16)],fill=(215,150,120))
    d.polygon([(x+w-28,y-10),(x+w+18,y-10),(x+w+8,y+h+16),(x+w-18,y+h+16)],fill=(215,150,120))

def lamp(d,x=105,y=560,glow=True):
    if glow:
        for r in (170,130,90):
            d.ellipse([x-r,y-r,x+r,y+r],fill=(252,236,195))
    d.line([x,y+40,x,980],fill=(120,85,55),width=8)
    d.polygon([(x-55,y+45),(x+55,y+45),(x+35,y-45),(x-35,y-45)],fill=(250,205,130),outline=(180,130,80))
    d.ellipse([x-45,975,x+45,992],fill=(120,85,55))

def sofa(d,x=150,y=760,w=420,color=(196,130,95),cushion_tilt=0):
    d.rounded_rectangle([x,y-130,x+w,y+120],36,fill=color,outline=INK,width=5)
    d.rounded_rectangle([x-35,y-40,x+45,y+150],30,fill=lerp(color,(0,0,0),0.12),outline=INK,width=5)
    d.rounded_rectangle([x+w-45,y-40,x+w+35,y+150],30,fill=lerp(color,(0,0,0),0.12),outline=INK,width=5)
    d.rounded_rectangle([x+30,y+40,x+w/2-8,y+130],20,fill=lerp(color,(255,255,255),0.15),outline=INK,width=4)
    d.rounded_rectangle([x+w/2+8,y+40,x+w-30,y+130],20,fill=lerp(color,(255,255,255),0.15),outline=INK,width=4)
    # cushions
    d.rounded_rectangle([x+55,y-70,x+150,y+35],18,fill=(120,170,160),outline=INK,width=4)
    cx,cy=x+w-105,y-18
    pts=[]
    for dx,dy in [(-48,-52),(48,-52),(48,52),(-48,52)]:
        a=math.radians(cushion_tilt)
        pts.append((cx+dx*math.cos(a)-dy*math.sin(a),cy+dx*math.sin(a)+dy*math.cos(a)))
    d.polygon(pts,fill=(245,200,110),outline=INK,width=4)
    d.line([x+40,y+150,x+40,y+185],fill=INK,width=8); d.line([x+w-40,y+150,x+w-40,y+185],fill=INK,width=8)

def shelf(d,x=40,y=180):
    d.rectangle([x,y,x+130,y+430],fill=(165,115,75),outline=INK,width=5)
    cols=[RED,BLUE,GREEN,YELLOW,PINK,(150,110,190)]
    for r in range(4):
        yy=y+18+r*105
        bx=x+12
        for i in range(5):
            bw=16+((r*7+i*13)%10)
            d.rectangle([bx,yy+((i*11)%14),bx+bw,yy+82],fill=cols[(r+i)%6],outline=INK,width=2)
            bx+=bw+4
        d.line([x+6,yy+86,x+124,yy+86],fill=(120,80,50),width=6)

def plant(d,x=640,y=900,s=1.0):
    d.polygon([(x-32*s,y),(x+32*s,y),(x+24*s,y+70*s),(x-24*s,y+70*s)],fill=(200,120,80),outline=INK,width=4)
    for a in (-50,-25,0,25,50):
        ex=x+math.sin(math.radians(a))*75*s; ey=y-95*s+abs(a)*0.7*s
        d.line([x,y,x+ (ex-x)*0.5,(y+ey)/2],fill=(70,140,80),width=5)
        d.ellipse([ex-20*s,ey-14*s,ex+20*s,ey+14*s],fill=(95,175,105),outline=(60,120,70),width=3)

def heart(d,cx,cy,s,color=PINK):
    pts=[]
    for i in range(50):
        t=i/50*2*math.pi
        pts.append((cx+16*math.sin(t)**3*s/16,cy-(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))*s/16))
    d.polygon(pts,fill=color,outline=INK,width=4)

def brain(d,cx,cy,s=1.0):
    d.ellipse([cx-110*s,cy-75*s,cx+30*s,cy+70*s],fill=(248,180,195),outline=INK,width=5)
    d.ellipse([cx-30*s,cy-85*s,cx+115*s,cy+65*s],fill=(250,195,205),outline=INK,width=5)
    for dx,dy,r in [(-60,-30,26),(-10,10,30),(45,-35,24),(60,25,20),(-45,35,20)]:
        d.arc([cx+(dx-r)*s,cy+(dy-r)*s,cx+(dx+r)*s,cy+(dy+r)*s],20,300,fill=(205,110,135),width=max(3,int(5*s)))

def stick(d,x,ground,h=380,mood="neutral",pose="stand",shirt=GRAY,kind="main",bob=0,sit=False):
    y=ground+bob; hr=h*0.155; hcy=y-h+hr
    hip=y-h*0.40; sh=hcy+hr+h*0.05
    if sit:
        hip=y-h*0.30; sh=hip-h*0.34; hcy=sh-hr-h*0.04
        d.line([x,hip,x+h*0.30,hip+6],fill=INK,width=10)
        d.line([x+h*0.30,hip+6,x+h*0.30,y],fill=INK,width=10)
        d.line([x-14,hip,x+h*0.24,hip+16],fill=INK,width=9)
        d.line([x+h*0.24,hip+16,x+h*0.24,y],fill=INK,width=9)
    elif pose=="walk":
        d.line([x,hip,x-h*0.18,y],fill=INK,width=10); d.line([x,hip,x+h*0.20,y-h*0.07],fill=INK,width=10)
    else:
        d.line([x,hip,x-h*0.15,y],fill=INK,width=10); d.line([x,hip,x+h*0.15,y],fill=INK,width=10)
    # shirt torso
    d.polygon([(x-h*0.13,sh),(x+h*0.13,sh),(x+h*0.11,hip+8),(x-h*0.11,hip+8)],fill=shirt,outline=INK,width=4)
    if kind=="prof":
        d.polygon([(x-h*0.16,sh-4),(x-h*0.02,sh-4),(x-h*0.05,hip+h*0.16),(x-h*0.18,hip+h*0.16)],fill=(252,252,250),outline=INK,width=4)
        d.polygon([(x+h*0.16,sh-4),(x+h*0.02,sh-4),(x+h*0.05,hip+h*0.16),(x+h*0.18,hip+h*0.16)],fill=(252,252,250),outline=INK,width=4)
    ay=sh+8
    if pose=="point":
        d.line([x,ay,x+h*0.36,ay-h*0.05],fill=INK,width=9); d.line([x,ay,x-h*0.20,ay+h*0.24],fill=INK,width=9)
    elif pose=="open":
        d.line([x,ay,x-h*0.32,ay+h*0.14],fill=INK,width=9); d.line([x,ay,x+h*0.32,ay+h*0.14],fill=INK,width=9)
    elif pose=="wipe":
        d.line([x,ay,x+h*0.34,ay+h*0.20],fill=INK,width=9); d.line([x,ay,x-h*0.18,ay+h*0.26],fill=INK,width=9)
        d.ellipse([x+h*0.30,ay+h*0.16,x+h*0.42,ay+h*0.26],fill=(255,255,255),outline=BLUE,width=4)
    elif pose=="shrug":
        d.line([x,ay,x-h*0.30,ay-h*0.10],fill=INK,width=9); d.line([x,ay,x+h*0.30,ay-h*0.10],fill=INK,width=9)
    elif pose=="wave":
        d.line([x,ay,x+h*0.30,ay-h*0.30],fill=INK,width=9); d.line([x,ay,x-h*0.20,ay+h*0.24],fill=INK,width=9)
    elif pose=="down_point":
        d.line([x,ay,x+h*0.26,ay+h*0.32],fill=INK,width=9); d.line([x,ay,x-h*0.24,ay+h*0.18],fill=INK,width=9)
    elif pose=="tea":
        d.line([x,ay,x+h*0.26,ay+h*0.16],fill=INK,width=9); d.line([x,ay,x-h*0.22,ay+h*0.24],fill=INK,width=9)
        d.rounded_rectangle([x+h*0.22,ay+h*0.10,x+h*0.36,ay+h*0.22],8,fill=(255,255,255),outline=INK,width=4)
        d.arc([x+h*0.33,ay+h*0.12,x+h*0.42,ay+h*0.20],270,90,fill=INK,width=4)
    else:
        d.line([x,ay,x-h*0.24,ay+h*0.24],fill=INK,width=9); d.line([x,ay,x+h*0.24,ay+h*0.24],fill=INK,width=9)
    # head
    d.ellipse([x-hr,hcy-hr,x+hr,hcy+hr],fill=(255,255,255),outline=INK,width=7)
    if kind=="main":
        for dx in (-14,0,14):
            d.arc([x+dx-12,hcy-hr-16,x+dx+12,hcy-hr+14],200,340,fill=INK,width=4)
    if kind=="woman":
        d.arc([x-hr-4,hcy-hr-6,x+hr+4,hcy+hr*0.9],180,360,fill=INK,width=14)
        d.line([x-hr,hcy-10,x-hr-4,hcy+hr*1.1],fill=INK,width=10)
        d.line([x+hr,hcy-10,x+hr+4,hcy+hr*1.1],fill=INK,width=10)
    if kind in("partner","prof"):
        for sgn in (-1,1):
            d.ellipse([x+sgn*hr*0.38-20,hcy-22,x+sgn*hr*0.38+20,hcy+18],outline=INK,width=5)
        d.line([x-8,hcy-4,x+8,hcy-4],fill=INK,width=5)
    if kind=="prof":
        for dx in (-20,0,20):
            d.line([x+dx,hcy-hr+4,x+dx*1.4,hcy-hr-18],fill=INK,width=4)
    ey=hcy-2
    if mood=="happy":
        for sgn in (-1,1):
            d.arc([x+sgn*hr*0.38-14,ey-12,x+sgn*hr*0.38+14,ey+8],180,360,fill=INK,width=5)
        d.arc([x-hr*0.38,ey,x+hr*0.38,ey+hr*0.72],15,165,fill=INK,width=6)
    elif mood in("sad","tired"):
        for sgn in (-1,1):
            d.line([x+sgn*hr*0.55,ey-14,x+sgn*hr*0.18,ey-5],fill=INK,width=5)
            d.ellipse([x+sgn*hr*0.38-5,ey+2,x+sgn*hr*0.38+5,ey+12],fill=INK)
        d.arc([x-hr*0.32,ey+hr*0.30,x+hr*0.32,ey+hr*0.9],200,340,fill=INK,width=5)
        d.ellipse([x+hr*0.75,hcy-6,x+hr*0.75+13,hcy+16],fill=(140,200,240),outline=BLUE,width=3)
    elif mood=="calm":
        for sgn in (-1,1):
            d.arc([x+sgn*hr*0.38-14,ey-8,x+sgn*hr*0.38+14,ey+10],15,165,fill=INK,width=5)
        d.arc([x-hr*0.3,ey+4,x+hr*0.3,ey+hr*0.6],15,165,fill=INK,width=5)
    else:
        for sgn in (-1,1):
            d.ellipse([x+sgn*hr*0.38-5,ey-5,x+sgn*hr*0.38+5,ey+5],fill=INK)
        d.line([x-hr*0.25,ey+hr*0.45,x+hr*0.25,ey+hr*0.45],fill=INK,width=5)
    return hcy

def bubble(d,cx,cy,r=95):
    for dx,dy,rr in [(-70,10,55),(0,-35,70),(75,5,58),(0,35,75)]:
        d.ellipse([cx+dx-rr,cy+dy-rr*0.8,cx+dx+rr,cy+dy+rr*0.8],fill=(255,255,255),outline=INK,width=5)
    d.ellipse([cx-30,cy+r,cx-6,cy+r+24],fill=(255,255,255),outline=INK,width=4)
    d.ellipse([cx-52,cy+r+34,cx-34,cy+r+52],fill=(255,255,255),outline=INK,width=4)

def caption(d,idx,t):
    start,end=BOUNDS[idx]; text=SEGMENTS[idx]
    chunks=[]; total=0
    for sent in re.split(r'[.?:]',text):
        w=sent.replace(","," ").split()
        if w: total+=len(w); chunks+=[w[i:i+3] for i in range(0,len(w),3)]
    acc=start; cur=chunks[-1]
    for ch in chunks:
        dur=(end-start)*len(ch)/total
        if acc<=t<acc+dur: cur=ch; break
        acc+=dur
    f=font(46); words=[re.sub(r"[^A-Za-z'-]","",w).lower() for w in cur]
    kw=max(range(len(words)),key=lambda i:len(words[i]))
    widths=[d.textlength(w,font=f) for w in words]; sp=d.textlength(" ",font=f)
    x=(W-sum(widths)-sp*(len(words)-1))/2; y=1175
    for i,(w,ww) in enumerate(zip(words,widths)):
        for dx,dy in [(-3,0),(3,0),(0,-3),(0,3),(-2,-2),(2,2)]:
            d.text((x+dx,y+dy),w,font=f,fill=(0,0,0))
        d.text((x,y),w,font=f,fill=YELLOW if i==kw else (255,255,255))
        x+=ww+sp

def title(d):
    lines=["psychology of people who","can't rest in a messy room"]
    f=font(40)
    for i,l in enumerate(lines):
        w=d.textlength(l,font=f); x=(W-w)/2; y=42+i*52
        for dx,dy in [(-3,0),(3,0),(0,-3),(0,3)]:
            d.text((x+dx,y+dy),l,font=f,fill=(0,0,0))
        d.text((x,y),l,font=f,fill=(255,255,255))

def draw(t):
    idx=next((i for i,(a,b) in enumerate(BOUNDS) if a<=t<b),15)
    a,b=BOUNDS[idx]; p=(t-a)/(b-a)
    img=Image.new("RGB",(W,H),(250,232,205)); d=ImageDraw.Draw(img)
    bob=math.sin(t*2.4)*4
    if idx==0:
        bg(d); window(d); lamp(d); sofa(d,cushion_tilt=28)
        d.rounded_rectangle([300,905,470,935],8,fill=(165,115,75),outline=INK,width=4)
        d.rectangle([400,862,442,905],fill=(255,255,255),outline=INK,width=4)
        d.arc([436,870,458,898],270,90,fill=INK,width=4)
        stick(d,300,1010,400,"tired","stand",bob=bob)
        for r in (30,55,80):
            if (t*1.5)%1> r/120:
                d.arc([465-r,830-r,465+r,830+r],200,340,fill=RED,width=5)
        title(d)
    elif idx==1:
        bg(d); window(d,60,150); shelf(d,560,180)
        # kitchen counter
        d.rectangle([60,760,430,980],fill=(240,220,190),outline=INK,width=5)
        d.rectangle([50,735,445,770],fill=(190,140,95),outline=INK,width=5)
        for i in range(3):
            d.rectangle([90+i*105,800,170+i*105,930],outline=(180,140,100),width=4)
        mx=250+math.sin(t*1.6)*90
        stick(d,mx,1010,400,"tired","wipe",bob=abs(math.sin(t*5))*5)
        sofa(d,400,830,300,cushion_tilt=int(20*(1-p)))
        for i in range(3):
            d.ellipse([520+i*55,1015,560+i*55,1040],fill=(90,90,110),outline=INK,width=3)
    elif idx==2:
        bg(d); window(d); lamp(d); sofa(d)
        stick(d,255,925,360,"neutral","stand",shirt=(110,175,120),kind="partner",sit=True)
        stick(d,545,1010,400,"tired","wipe",bob=bob)
        bubble(d,255,430,105)
        d.rectangle([205,395,240,455],fill=BLUE,outline=INK,width=4)
        d.line([222,395,222,368],fill=INK,width=6); d.rectangle([208,352,238,370],fill=RED,outline=INK,width=3)
        d.line([285,455,285,385],fill=(165,115,75),width=8)
        for dx in (-22,-8,8,22): d.line([285,455,285+dx,490],fill=YELLOW,width=6)
    elif idx==3:
        bg(d,top=(252,238,218)); lamp(d,120,520); sofa(d,220,850,420)
        stick(d,360,1030,470,"tired","stand",bob=bob)
        s=62+math.sin(t*3)*7; heart(d,360,640,s)
        d.arc([150,300,570,720],200,340,fill=PINK,width=6)
    elif idx==4:
        bg(d); window(d); shelf(d,40,200); sofa(d,180,850,400,cushion_tilt=18)
        stick(d,360,1030,420,"neutral","open",bob=bob)
        brain(d,255,330,0.85)
        f=font(150); d.text((470,215)," ?".strip(),font=f,fill=YELLOW,stroke_width=6,stroke_fill=INK)
        for i in range(6):
            ang=t*1.5+i*math.pi/3; sx=360+math.cos(ang)*235; sy=340+math.sin(ang)*120
            d.polygon([(sx,sy-16),(sx+5,sy-5),(sx+16,sy),(sx+5,sy+5),(sx,sy+16),(sx-5,sy+5),(sx-16,sy),(sx-5,sy-5)],fill=YELLOW,outline=INK)
    elif idx==5:
        bg(d); lamp(d,90,540); plant(d,640,905)
        d.rounded_rectangle([330,250,665,640],16,fill=(255,252,244),outline=INK,width=6)
        brain(d,430,380,0.55)
        d.ellipse([540,300,600,375],fill=YELLOW,outline=INK,width=5)
        d.rectangle([558,375,582,398],fill=GRAY,outline=INK,width=4)
        f=font(80); d.text((585,430),"?",font=f,fill=BLUE,stroke_width=4,stroke_fill=INK)
        stick(d,200,1030,430,"happy","open",bob=bob)
        for i,(col,dx) in enumerate([(RED,430),(BLUE,520),(GREEN,610)]):
            yy=760-((t*55+i*70)%190)
            if i==0: heart(d,dx,yy,34)
            elif i==1:
                d.ellipse([dx-30,yy-30,dx+30,yy+30],fill=BLUE,outline=INK,width=4)
                d.line([dx-16,yy,dx+16,yy],fill=(255,255,255),width=8); d.line([dx,yy-16,dx,yy+16],fill=(255,255,255),width=8)
            else:
                d.rounded_rectangle([dx-38,yy-26,dx+38,yy+26],16,fill=(255,255,255),outline=GREEN,width=5)
                for k in range(3): d.ellipse([dx-18+k*18,yy-5,dx-8+k*18,yy+5],fill=GREEN)
    elif idx==6:
        bg(d,top=(240,235,220)); shelf(d,560,190); plant(d,90,905)
        d.rounded_rectangle([250,230,650,650],12,fill=(70,105,90),outline=(140,95,60),width=12)
        d.ellipse([385,320,515,450],fill=(250,240,215),outline=INK,width=5)
        d.rectangle([425,385,475,470],fill=GRAY,outline=INK,width=4)
        d.line([370,305,530,485],fill=RED,width=14); d.line([530,305,370,485],fill=RED,width=14)
        f=font(44); d.text((330,540),"born tidy?",font=f,fill=(255,255,255))
        stick(d,175,1030,430,"neutral","point",shirt=(240,240,240),kind="prof",bob=bob)
    elif idx==7:
        bg(d); lamp(d,100,540); window(d,480,150)
        for i,col in enumerate([(250,205,120),(170,215,190)]):
            x0=330+i*170
            d.polygon([(x0,980),(x0+90,980),(x0+55,430),(x0+35,430)],fill=col,outline=INK,width=4)
            d.ellipse([x0+5,380,x0+85,460],fill=YELLOW,outline=INK,width=4)
        stick(d,200,1030,450,"happy","point",shirt=(240,240,240),kind="prof",bob=bob)
        # two fingers emphasis
        d.line([200+450*0.36,1030-450+450*0.155+450*0.05+8-450*0.05,200+450*0.40,470],fill=INK,width=7)
    elif idx==8:
        bg(d); window(d); shelf(d,40,190); sofa(d,170,830,400,cushion_tilt=22)
        stick(d,300,930,380,"tired","stand",sit=True)
        for i in range(3):
            r=90+((t*90+i*80)%240)
            d.arc([300-r,610-r,300+r,610+r],-55,55,fill=(90,190,140),width=6)
        # highlighted mess: dishes, laundry, crooked frame
        d.rectangle([520,300,640,410],fill=(255,250,240),outline=INK,width=5)
        d.line([535,380,560,330,590,365,625,325],fill=BLUE,width=5)
        d.ellipse([520,880,640,960],fill=(170,190,230),outline=INK,width=4)
        d.ellipse([555,845,625,905],fill=(240,200,210),outline=INK,width=4)
        for i in range(3): d.ellipse([90+i*18,905-i*16,190+i*18,940-i*16],fill=(255,255,255),outline=INK,width=4)
        for cx,cy in [(580,355),(580,900),(140,905)]:
            d.ellipse([cx-58,cy-58,cx+58,cy+58],outline=RED,width=5)
    elif idx==9:
        bg(d,top=(252,240,222)); lamp(d,95,540)
        brain(d,400,520,1.9)
        for i in range(9):
            ang=t*1.2+i*2*math.pi/9; cx=400+math.cos(ang)*185; cy=520+math.sin(ang)*150
            d.arc([cx-34,cy-34,cx+34,cy+34],(t*160+i*40)%360,(t*160+i*40+270)%360,fill=[RED,BLUE,GREEN,YELLOW][i%4],width=8)
            d.rectangle([cx-16,cy-11,cx+16,cy+11],fill=(255,255,255),outline=INK,width=3)
        stick(d,150,1030,360,"tired","open",bob=bob)
    elif idx==10:
        bg(d); shelf(d,40,190); sofa(d,380,850,320,cushion_tilt=15)
        brain(d,470,430,1.15)
        for i in range(6):
            ang=-t*1.6+i*math.pi/3; cx=470+math.cos(ang)*215; cy=430+math.sin(ang)*175
            d.arc([cx-36,cy-36,cx+36,cy+36],0,285,fill=[RED,BLUE,GREEN][i%3],width=8)
        # moon out of reach
        d.ellipse([585,170,665,250],fill=YELLOW,outline=INK,width=5)
        d.ellipse([615,160,685,240],fill=(250,232,205))
        stick(d,190,1030,430,"neutral","point",shirt=(240,240,240),kind="prof",bob=bob)
        stick(d,560,1030,360,"tired","wave",bob=-bob)
    elif idx==11:
        bg(d,split=True)
        sofa(d,20,820,300,color=(150,150,160),cushion_tilt=30)
        sofa(d,400,820,300,color=(205,145,100),cushion_tilt=0)
        for i in range(7):
            x=45+i*45; y=960+((i*37)%50)
            d.rectangle([x,y,x+38,y+26],fill=(235,230,220),outline=INK,width=3)
        # storm cloud left, sun right
        for dx,dy,r in [(-60,0,55),(0,-30,70),(65,0,55)]:
            d.ellipse([180+dx-r,300+dy-r*0.7,180+dx+r,300+dy+r*0.7],fill=(120,125,140),outline=INK,width=4)
        for i in range(6):
            x=110+i*28; yy=400+((t*120+i*35)%90)
            d.line([x,yy,x-8,yy+26],fill=BLUE,width=5)
        d.ellipse([500,235,600,335],fill=YELLOW,outline=INK,width=5)
        stick(d,360,1040,440,"tired" if p<0.5 else "calm","stand",bob=bob)
    elif idx==12:
        bg(d); window(d); lamp(d); sofa(d,cushion_tilt=0); plant(d,645,900)
        stick(d,360,935,390,"calm","tea",sit=True,bob=math.sin(t*1.4)*2)
        for i in range(3):
            r=35+((t*45+i*38)%115)
            d.arc([455-r,640-r,455+r,640+r],-60,70,fill=(170,210,230),width=6)
        for i in range(8):
            ang=i*math.pi/4+t*0.4; sx=360+math.cos(ang)*270; sy=560+math.sin(ang)*300
            d.polygon([(sx,sy-14),(sx+4,sy-4),(sx+14,sy),(sx+4,sy+4),(sx,sy+14),(sx-4,sy+4),(sx-14,sy),(sx-4,sy-4)],fill=YELLOW,outline=INK)
    elif idx==13:
        bg(d); window(d); lamp(d); sofa(d,cushion_tilt=int(24*(1-min(1,p*2))))
        if p<0.45:
            stick(d,520,1030,410,"neutral","wipe",bob=bob)
        else:
            stick(d,360,935,390,"calm","tea",sit=True)
            heart(d,360,600,55+math.sin(t*2.6)*6)
    elif idx==14:
        bg(d); lamp(d,95,540); window(d,490,150); sofa(d,180,860,380)
        stick(d,330,1035,440,"happy","down_point",bob=bob)
        cols=[(255,255,255),(255,225,190),(205,235,255),(225,255,220),(255,215,225)]
        for i in range(7):
            cx=110+i*88; cy=330+math.sin(t*2+i)*22-((i%3)*55)
            d.rounded_rectangle([cx-42,cy-30,cx+42,cy+30],18,fill=cols[i%5],outline=INK,width=4)
            d.polygon([(cx-8,cy+28),(cx+14,cy+28),(cx-2,cy+48)],fill=cols[i%5],outline=INK)
            for k in range(3): d.ellipse([cx-20+k*18,cy-5,cx-10+k*18,cy+5],fill=GRAY)
    else:
        bg(d,top=(245,225,200),bot=(235,205,170)); window(d,480,140); plant(d,90,905)
        d.rectangle([190,800,610,845],fill=(165,115,75),outline=INK,width=5)
        d.line([230,845,230,1010],fill=INK,width=9); d.line([570,845,570,1010],fill=INK,width=9)
        lamp(d,545,640)
        stick(d,320,1010,420,"happy","wave" if p>0.55 else "point",bob=bob)
        d.rounded_rectangle([395,735,485,810],10,fill=(60,70,90),outline=INK,width=5)
        d.rectangle([407,747,473,798],fill=(210,235,250))
        for i in range(3): d.line([415,760+i*14,465,760+i*14],fill=BLUE,width=4)
    caption(d,idx,t)
    return img

def main():
    cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
         "-r",str(FPS),"-i","-","-i",f"{DIR}/voiceover-fast.mp3","-i",f"{DIR}/music.mp3",
         "-filter_complex",f"[1:a]apad,atrim=0:{TOTAL}[vo];[2:a]atrim=0:{TOTAL},volume=0.10,afade=t=out:st={TOTAL-4}:d=4[mus];[vo][mus]amix=inputs=2:duration=first:normalize=0[aout]",
         "-map","0:v","-map","[aout]","-t",str(TOTAL),
         "-c:v","libx264","-pix_fmt","yuv420p","-profile:v","high","-crf","21","-preset","veryfast",
         "-c:a","aac","-b:a","160k","-movflags","+faststart",OUT]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(int(TOTAL*FPS)):
        proc.stdin.write(draw(i/FPS).tobytes())
    proc.stdin.close(); proc.wait()
    print("rc",proc.returncode,OUT); sys.exit(proc.returncode)

if __name__=="__main__": main()
