# Interpolate manual bib keyframes (frame-coords, 1080x1920) -> per-frame boxes; refine with green detection
import cv2, json, sys, numpy as np
Y0=590
K=[ # frame, cx, cy(crop), w, h
 (0,430,330,110,80),(6,420,336,110,70),(12,392,318,110,70),(18,390,330,110,80),(24,400,326,130,80),
 (30,400,332,130,80),(36,410,330,140,85),(42,392,310,140,90),(48,530,310,150,90),(54,526,322,170,95),(59,560,370,200,140),
 (60,630,472,230,140),(66,610,452,360,200),(72,555,674,320,300),(76,540,700,330,320)]
def interp(f):
    seg=[k for k in K]
    for a,b in zip(seg,seg[1:]):
        if a[0]<=f<=b[0]:
            if b[0]==60 and f<60: b=a  # no blending across the cut
            t=(f-a[0])/max(1,b[0]-a[0]); return [a[i]+(b[i]-a[i])*t for i in range(1,5)]
    return list(seg[-1][1:])
cap=cv2.VideoCapture(sys.argv[1]); out=[]
for f in range(int(sys.argv[2])):
    ok,img=cap.read()
    cx,cy,w,h=interp(f); cy+=Y0
    x0,y0,x1,y1=cx-w/2,cy-h/2,cx+w/2,cy+h/2
    hsv=cv2.cvtColor(img,cv2.COLOR_BGR2HSV); m=cv2.inRange(hsv,(55,110,80),(90,255,255))
    X0,Y0b,X1,Y1=[int(max(0,v)) for v in (x0-w*.4,y0-h*.4,x1+w*.4,y1+h*.4)]
    sub=m[Y0b:Y1,X0:X1]; ys,xs=np.nonzero(sub)
    if len(xs)>40:
        x0=min(x0,X0+np.percentile(xs,2)); x1=max(x1,X0+np.percentile(xs,98))
        y0=min(y0,Y0b+np.percentile(ys,2)); y1=max(y1,Y0b+np.percentile(ys,98))
    p=0.15*max(w,h)
    out.append([int(x0-p),int(y0-p),int(x1-x0+2*p),int(y1-y0+2*p)])
json.dump(out,open(sys.argv[3],'w')); print(out[::6])
