# Punch-in renderer: per-frame crop/scale with eased keyframes (src_time, zoom, center_x, center_y)
import cv2, sys, json
src,t0,t1,outdir,keys=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4],json.loads(sys.argv[5])
cap=cv2.VideoCapture(src); FPS=30; cap.set(cv2.CAP_PROP_POS_FRAMES,round(t0*FPS))
def at(t):
    if t<=keys[0][0]: return keys[0][1:]
    for a,b in zip(keys,keys[1:]):
        if a[0]<=t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]); u=u*u*(3-2*u); return [a[i]+(b[i]-a[i])*u for i in (1,2,3)]
    return keys[-1][1:]
n=round((t1-t0)*FPS)
for i in range(n):
    ok,f=cap.read(); assert ok
    z,cx,cy=at(t0+i/FPS); w,h=1080/z,1920/z
    x0=min(max(cx-w/2,0),1080-w); y0=min(max(cy-h/2,0),1920-h)
    M=cv2.getAffineTransform(*[__import__('numpy').float32(p) for p in ([[x0,y0],[x0+w,y0],[x0,y0+h]],[[0,0],[1080,0],[0,1920]])])
    cv2.imwrite(f'{outdir}/p{i:04d}.png',cv2.warpAffine(f,M,(1080,1920),flags=cv2.INTER_LANCZOS4))
print(n)
