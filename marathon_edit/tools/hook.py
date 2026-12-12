# Hook frames: regenerate clean blurred background (removes old burned title), blur race bib, add yellow title from 0.3 s
import cv2, json, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, boxes_f, outdir, nframes = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
boxes=json.load(open(boxes_f)); FPS=30; BAND=(590,1395)
ANTON='/root/.local/share/fonts/Anton-Regular.ttf'
LINES=["FINISH-KU 50 METRE","MUNNAADI ENNA NADANDHUCHU?"]; YEL=(255,212,0,255); TOP=180
def title_layer():
    W,H=1080,420; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    size=104
    while True:
        f=ImageFont.truetype(ANTON,size)
        if max(d.textlength(l,font=f) for l in LINES)<=960: break
        size-=2
    y=0; pos=[]
    for l in LINES:
        bb=d.textbbox((0,0),l,font=f); w=bb[2]-bb[0]; pos.append(((W-w)//2-bb[0],y-bb[1],l)); y+=bb[3]-bb[1]+22
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh)
    for x,yy,l in pos: ds.text((x+5,yy+7),l,font=f,fill=(16,27,56,230))
    sh=sh.filter(ImageFilter.GaussianBlur(6)); im=Image.alpha_composite(im,sh); d=ImageDraw.Draw(im)
    for x,yy,l in pos: d.text((x,yy),l,font=f,fill=YEL,stroke_width=5,stroke_fill=(16,27,56,255))
    return im, size
T,size=title_layer(); print('title font px',size)
cap=cv2.VideoCapture(src)
for i in range(nframes):
    ok,f=cap.read(); assert ok
    clip=f[BAND[0]:BAND[1]].copy()
    if i<len(boxes):
        x,y,w,h=boxes[i]; x0,y0=max(0,x),max(BAND[0],y); x1,y1=min(1080,x+w),min(BAND[1],y+h)
        if x1>x0 and y1>y0:
            r=f[y0:y1,x0:x1]; s=max(1,(x1-x0)//8)
            p=cv2.resize(cv2.resize(r,(max(1,(x1-x0)//s),max(1,(y1-y0)//s))),(x1-x0,y1-y0),interpolation=cv2.INTER_NEAREST)
            p=cv2.GaussianBlur(p,(0,0),max(4,(x1-x0)/10))
            m=np.zeros((y1-y0,x1-x0),np.float32); cv2.ellipse(m,((x1-x0)//2,(y1-y0)//2),((x1-x0)//2,(y1-y0)//2),0,0,360,1,-1)
            m=cv2.GaussianBlur(m,(0,0),max(2,(x1-x0)/25))[...,None]
            clip[y0-BAND[0]:y1-BAND[0],x0:x1]=(p*m+r*(1-m)).astype(np.uint8)
    sc=1920/clip.shape[0]; bg=cv2.resize(clip,(int(1080*sc),1920)); ox=(bg.shape[1]-1080)//2; bg=bg[:,ox:ox+1080]
    bg=cv2.GaussianBlur(cv2.resize(bg,(270,480)),(0,0),9); bg=cv2.resize(bg,(1080,1920))
    bg=(bg*0.55).astype(np.uint8); bg[BAND[0]:BAND[1]]=clip
    im=Image.fromarray(cv2.cvtColor(bg,cv2.COLOR_BGR2RGB)).convert('RGBA')
    t=i/FPS
    if t>=0.3:
        k=min(1,(t-0.3)/0.2); s=1.08-0.08*(1-(1-k)**3)
        L=T.resize((int(T.width*s),int(T.height*s)),Image.LANCZOS)
        a=L.getchannel('A').point(lambda v:int(v*k)); L.putalpha(a)
        im.alpha_composite(L,((1080-L.width)//2,TOP-(L.height-T.height)//2 if s>1 else TOP))
    im.convert('RGB').save(f'{outdir}/h{i:04d}.png')
