from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, subprocess, os, random
SS=2; W,H=720*SS,1280*SS; FPS=30; DUR=20; N=FPS*DUR
GROUND=1000*SS; INK=(35,32,30)
def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p,sz*SS)
def ease(a,b,t):
    t=max(0,min(1,t)); t=t*t*(3-2*t); return a+(b-a)*t
def seg(d,p1,p2,w=3.2,seed=0):
    # hand-drawn: 3 slightly offset strokes, tapered by drawing circles along
    rnd=random.Random(seed)
    for k in range(3):
        ox=rnd.uniform(-1.2,1.2)*SS; oy=rnd.uniform(-1.2,1.2)*SS
        d.line([p1[0]+ox,p1[1]+oy,p2[0]+ox,p2[1]+oy],fill=INK,width=int(w*SS*0.62))
    # round joints
    for p in (p1,p2):
        r=w*SS*0.55; d.ellipse([p[0]-r,p[1]-r,p[0]+r,p[1]+r],fill=INK)
def limb(d,pts,w=3.2,seed=0):
    for i in range(len(pts)-1): seg(d,pts[i],pts[i+1],w,seed+i*7)
def head(d,cx,cy,r,look=0,sad=0,blink=False,seed=1):
    rnd=random.Random(seed)
    for k in range(3):
        ox=rnd.uniform(-1,1)*SS; oy=rnd.uniform(-1,1)*SS
        d.ellipse([cx-r+ox,cy-r+oy,cx+r+ox,cy+r+oy],outline=INK,width=int(2.6*SS))
    for dx in (-0.35,0,0.35):
        seg(d,(cx+dx*r,cy-r*0.92),(cx+(dx-0.18)*r,cy-r*1.22),2.4,seed+3)
    ex=cx+look*r*0.28; ey=cy+r*0.05
    for dx in (-0.22,0.24):
        if blink:
            seg(d,(ex+dx*r-7*SS,ey),(ex+dx*r+7*SS,ey),2.6,seed+5)
        else:
            rr=4.2*SS; d.ellipse([ex+dx*r-rr,ey-rr,ex+dx*r+rr,ey+rr],fill=INK)
    my=cy+r*0.42
    if sad>0.5:
        d.arc([cx-r*0.28,my,cx+r*0.3,my+r*0.42],start=205,end=335,fill=INK,width=int(2.6*SS))
        # raised inner brows
        seg(d,(ex-r*0.38,ey-r*0.34),(ex-r*0.08,ey-r*0.44),2.4,seed+8)
        seg(d,(ex+r*0.42,ey-r*0.34),(ex+r*0.12,ey-r*0.44),2.4,seed+9)
    else:
        d.arc([cx-r*0.26,my-r*0.3,cx+r*0.3,my+r*0.18],start=25,end=155,fill=INK,width=int(2.6*SS))
def person(d,x,hgt,look=0,sad=0,blink=False,walk=0,arms=None,sit=False,lean=0,seed=10):
    # hgt total height px
    r=hgt*0.13
    bob=abs(math.sin(walk))*hgt*0.02 if walk else 0
    hip_y=GROUND-(hgt*0.16 if sit else hgt*0.46)-bob
    sh_y=GROUND-(hgt*0.52 if sit else hgt*0.80)-bob
    hip=(x+lean*hgt*0.04,hip_y); sh=(x+lean*hgt*0.10,sh_y)
    head_c=(sh[0]+look*r*0.25,sh_y-r*1.05)
    # legs
    if sit:
        for s in (-1,1):
            knee=(hip[0]+s*hgt*0.17,GROUND-hgt*0.15); foot=(hip[0]+s*hgt*0.22,GROUND)
            limb(d,[hip,knee,foot],3.0,seed+s)
    else:
        for s in (-1,1):
            ph=walk+(0 if s>0 else math.pi)
            fx=x+math.sin(ph)*hgt*0.17 if walk else x+s*hgt*0.085
            fy=GROUND-(max(0,math.cos(ph))*hgt*0.05 if walk else 0)
            knee=((hip[0]+fx)/2+ (hgt*0.03 if walk else 0),(hip_y+fy)/2)
            limb(d,[hip,knee,(fx,fy)],3.0,seed+s)
    limb(d,[hip,sh],3.4,seed+20)
    if arms:
        for i,arm in enumerate(arms): limb(d,[sh]+arm,3.0,seed+30+i*11)
    head(d,head_c[0],head_c[1],r,look,sad,blink,seed)
    return sh,head_c
def phone(d,x,y):
    d.rounded_rectangle([x-17*SS,y-32*SS,x+17*SS,y+32*SS],radius=7*SS,outline=INK,width=int(2.6*SS),fill=(250,250,248))
    for i,yy in enumerate((-18,-6,6)):
        seg(d,(x-9*SS,y+yy*SS),(x+(9-i*4)*SS,y+yy*SS),2.0,50+i)
def tablet(d,x,y):
    d.rounded_rectangle([x-52*SS,y-38*SS,x+52*SS,y+38*SS],radius=8*SS,outline=INK,width=int(2.8*SS),fill=(250,250,248))
    seg(d,(x-34*SS,y-16*SS),(x+34*SS,y-16*SS),2.0,60)
    seg(d,(x-34*SS,y),(x+20*SS,y),2.0,61)
def car(d,x,y,s=1.0):
    d.rounded_rectangle([x-36*s*SS,y-15*s*SS,x+36*s*SS,y+9*s*SS],radius=int(9*s*SS),outline=INK,width=int(2.6*SS),fill=(250,250,248))
    d.rounded_rectangle([x-19*s*SS,y-31*s*SS,x+13*s*SS,y-13*s*SS],radius=int(7*s*SS),outline=INK,width=int(2.6*SS),fill=(250,250,248))
    for dx in (-21,21):
        d.ellipse([x+(dx-8)*s*SS,y+1*s*SS,x+(dx+8)*s*SS,y+17*s*SS],outline=INK,width=int(2.6*SS),fill=(250,250,248))
def text(d,xy,s,sz=42):
    d.text(xy,s,font=font(sz),fill=INK,anchor="mm")
# paper bg
bg=Image.new("RGB",(W,H),(252,251,247))
rnd=random.Random(7); bd=ImageDraw.Draw(bg)
for _ in range(2600):
    x,y=rnd.uniform(0,W),rnd.uniform(0,H); bd.point((x,y),fill=(242,240,233))
import os
os.makedirs("output",exist_ok=True)
out="output/stickman-screen-time-v2.mp4"
proc=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W//SS}x{H//SS}","-r",str(FPS),"-i","-",
 "-f","lavfi","-i","sine=frequency=329.63:duration=20","-f","lavfi","-i","sine=frequency=493.88:duration=20",
 "-filter_complex","[1:a][2:a]amix=inputs=2,volume=0.045,afade=t=in:d=1,afade=t=out:st=17:d=3[a]",
 "-map","0:v","-map","[a]","-c:v","libx264","-pix_fmt","yuv420p","-crf","19","-preset","veryfast","-c:a","aac","-shortest",out],stdin=subprocess.PIPE)
for i in range(N):
    t=i/FPS
    im=bg.copy(); d=ImageDraw.Draw(im)
    # ground sketch line + shadow
    seg(d,(40*SS,GROUND),(680*SS,GROUND),2.6,99)
    # kid x
    if t<2.2: kid_x=ease(590,425,t/2.2)*SS; walk=t*7
    elif t<9: kid_x=425*SS; walk=0
    elif t<12.5: kid_x=ease(425,535,(t-9)/3.5)*SS; walk=(t-9)*5.2
    else: kid_x=535*SS; walk=0
    dad_x=205*SS
    blink=(t%3.4)<0.12
    # dad
    dsh_y=GROUND-0.80*430*SS
    arms_d=[[(dad_x+52*SS,dsh_y+72*SS),(dad_x+88*SS,dsh_y+98*SS)],
            [(dad_x+34*SS,dsh_y+88*SS),(dad_x+82*SS,dsh_y+112*SS)]]
    person(d,dad_x,430*SS,look=0.8,sad=0,blink=blink,arms=arms_d,lean=0.5,seed=10)
    phone(d,dad_x+96*SS,dsh_y+92*SS)
    # kid
    sad=1 if t>=7 else 0; sit=t>=13.2
    kh=265*SS
    if t<7:
        ksh_y=GROUND-0.80*kh
        wave=math.sin(t*5)*10*SS if t>2.2 else 0
        arms_k=[[(kid_x-42*SS,ksh_y+34*SS),(kid_x-82*SS,ksh_y-6*SS+wave)],
                [(kid_x+40*SS,ksh_y+62*SS),(kid_x+54*SS,ksh_y+118*SS)]]
        person(d,kid_x,kh,look=-0.7,sad=0,blink=blink,walk=walk,arms=arms_k,seed=40)
        car(d,kid_x-94*SS,ksh_y-20*SS+wave,0.95)
    elif not sit:
        ksh_y=GROUND-0.80*kh
        arms_k=[[(kid_x-36*SS,ksh_y+66*SS),(kid_x-44*SS,ksh_y+124*SS)],
                [(kid_x+36*SS,ksh_y+66*SS),(kid_x+44*SS,ksh_y+124*SS)]]
        person(d,kid_x,kh,look=0.3,sad=1,blink=blink,walk=walk,arms=arms_k,lean=0.7,seed=40)
        car(d,448*SS,GROUND-16*SS,0.95)
    else:
        ksh_y=GROUND-0.52*kh
        arms_k=[[(kid_x-44*SS,ksh_y+52*SS),(kid_x-52*SS,ksh_y+92*SS)],
                [(kid_x+44*SS,ksh_y+52*SS),(kid_x+52*SS,ksh_y+92*SS)]]
        person(d,kid_x,kh,look=0.2,sad=1,blink=blink,arms=arms_k,sit=True,lean=0.5,seed=40)
        tablet(d,kid_x,ksh_y+88*SS)
        car(d,448*SS,GROUND-16*SS,0.95)
    if t<12.8:
        d.rounded_rectangle([548*SS,GROUND-13*SS,656*SS,GROUND+1*SS],radius=5*SS,outline=INK,width=int(2.6*SS),fill=(250,250,248))
    if (2.6<t<4.4) or (5.2<t<7):
        text(d,(kid_x-6*SS,545*SS),"Dad!",46)
    if 7.6<t<9.6:
        text(d,(dad_x+52*SS,452*SS),"In a minute!!",42)
    if t>15:
        s="Our screen time matters too!"
        n=int(min(1,(t-15)/2.5)*len(s))
        text(d,(W//2,350*SS),s[:n],44)
    # fade in/out
    small=im.resize((W//SS,H//SS),Image.LANCZOS)
    if t<0.6:
        small=Image.blend(Image.new("RGB",small.size,(252,251,247)),small,t/0.6)
    proc.stdin.write(small.tobytes())
proc.stdin.close(); proc.wait(); print("done")
