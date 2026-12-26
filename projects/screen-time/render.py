import os
os.makedirs("output",exist_ok=True)
from PIL import Image, ImageDraw, ImageFont
import math, subprocess, os
W,H=720,1280; FPS=24; DUR=20; N=FPS*DUR
GROUND=980
def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf","/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
def ease(a,b,t):
    t=max(0,min(1,t)); t=t*t*(3-2*t); return a+(b-a)*t
def stick(d,x,scale=1.0,head_tilt=0,arm_l=None,arm_r=None,leg_spread=26,sit=False,sad=0):
    # head
    r=52*scale; hy=GROUND-(300*scale if not sit else 170*scale)
    hx=x+head_tilt*20
    d.ellipse([hx-r,hy-r,hx+r,hy+r],outline="black",width=5)
    # hair tufts
    for dx in (-18,0,18):
        d.line([hx+dx*scale,hy-r+4,hx+(dx-8)*scale,hy-r-16*scale],fill="black",width=4)
    # eyes looking down-ish
    ey=hy+2*scale
    d.ellipse([hx+14*scale-4,ey-4,hx+14*scale+4,ey+4],fill="black")
    d.ellipse([hx+34*scale-4,ey-4,hx+34*scale+4,ey+4],fill="black")
    # mouth: smile to sad
    my=hy+26*scale
    if sad>0.5:
        d.arc([hx+12*scale,my,hx+38*scale,my+22*scale],start=200,end=340,fill="black",width=4)
    else:
        d.arc([hx+12*scale,my-14*scale,hx+38*scale,my+10*scale],start=20,end=160,fill="black",width=4)
    neck=(x,hy+r)
    hip=(x,GROUND-(140*scale if not sit else 60*scale))
    d.line([neck,hip],fill="black",width=5)
    # arms: each as (elbow, hand) or None default down
    sh=(x,hy+r+26*scale)
    for arm,side in [(arm_l,-1),(arm_r,1)]:
        if arm is None:
            elbow=(x+side*38*scale,sh[1]+70*scale); hand=(x+side*48*scale,sh[1]+140*scale)
        else:
            elbow,hand=arm
        d.line([sh,elbow,hand],fill="black",width=5,joint="curve")
    if sit:
        for side in (-1,1):
            knee=(x+side*55*scale,GROUND-55*scale); foot=(x+side*70*scale,GROUND)
            d.line([hip,knee,foot],fill="black",width=5,joint="curve")
    else:
        for side in (-1,1):
            d.line([hip,(x+side*leg_spread*scale,GROUND)],fill="black",width=5)
    return sh
def phone(d,x,y,ang=0):
    d.rounded_rectangle([x-16,y-30,x+16,y+30],radius=6,outline="black",width=4,fill="white")
    d.line([x-9,y-18,x+9,y-18],fill="black",width=3)
    d.line([x-9,y-6,x+5,y-6],fill="black",width=3)
def tablet(d,x,y):
    d.rounded_rectangle([x-48,y-34,x+48,y+34],radius=8,outline="black",width=5,fill="white")
def car(d,x,y):
    d.rounded_rectangle([x-34,y-16,x+34,y+8],radius=8,outline="black",width=4,fill="white")
    d.rounded_rectangle([x-18,y-30,x+14,y-14],radius=6,outline="black",width=4,fill="white")
    for dx in (-20,20):
        d.ellipse([x+dx-8,y+2,x+dx+8,y+18],outline="black",width=4,fill="white")
def text(d,xy,s,sz=40,anchor="mm"):
    d.text(xy,s,font=font(sz),fill="black",anchor=anchor)
proc=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
 "-f","lavfi","-i","sine=frequency=392:duration=20","-f","lavfi","-i","sine=frequency=523.25:duration=20",
 "-filter_complex","[1:a][2:a]amix=inputs=2,volume=0.05,afade=t=out:st=17:d=3[a]",
 "-map","0:v","-map","[a]","-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-preset","veryfast","-c:a","aac","-shortest",
 "output/stickman-screen-time.mp4"],stdin=subprocess.PIPE)
for i in range(N):
    t=i/FPS
    im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im)
    d.line([30,GROUND,W-30,GROUND],fill="black",width=4)
    dad_x=210; 
    # kid position timeline
    if t<2: kid_x=ease(560,400,t/2)
    elif t<9: kid_x=400
    elif t<12: kid_x=ease(400,520,(t-9)/3)
    else: kid_x=520
    bob=math.sin(t*6)*4 if t<2 else 0
    # dad arms holding phone
    sh_y=GROUND-300+52+26
    dad_arm_r=((dad_x+55,sh_y+65),(dad_x+85,sh_y+95))
    dad_arm_l=((dad_x+30,sh_y+80),(dad_x+78,sh_y+105))
    stick(d,dad_x,1.0,head_tilt=0.6,arm_l=dad_arm_l,arm_r=dad_arm_r,sad=0)
    phone(d,dad_x+92,sh_y+82)
    # kid
    sad=1 if t>=7 else 0
    sit=t>=13.5
    if t<7:
        # holding car up toward dad
        ksh_y=GROUND-0.62*300+0.62*52+0.62*26+bob
        arm_l=((kid_x-45,ksh_y+20),(kid_x-78,ksh_y-25+bob))
        stick(d,kid_x,0.62,head_tilt=-0.3,arm_l=arm_l,sad=0)
        car(d,kid_x-88,ksh_y-38+bob)
    elif t<13.5:
        stick(d,kid_x,0.62,head_tilt=0.5,sad=1)
        car(d,430,GROUND-14)
    else:
        ksh_y=GROUND-0.62*170+0.62*52+0.62*26
        arm_l=((kid_x-40,ksh_y+45),(kid_x-55,ksh_y+85))
        arm_r=((kid_x+40,ksh_y+45),(kid_x+55,ksh_y+85))
        stick(d,kid_x,0.62,head_tilt=0.4,arm_l=arm_l,arm_r=arm_r,sit=True,sad=1)
        tablet(d,kid_x,ksh_y+72)
        car(d,430,GROUND-14)
    # tablet on floor before pickup
    if t<12.5:
        d.rounded_rectangle([545,GROUND-12,655,GROUND+2],radius=5,outline="black",width=4,fill="white")
    # texts
    if 2.5<t<4.5 or 5<t<7:
        text(d,(kid_x-10,560),"Dad!",44)
    if 7.5<t<9.5:
        text(d,(dad_x+40,470),"In a minute!!",40)
    if t>15:
        s="Our screen time matters too!"
        n=int(min(1,(t-15)/2.5)*len(s))
        text(d,(W//2,360),s[:n],42)
    proc.stdin.write(im.tobytes())
proc.stdin.close(); proc.wait()
print("done")
