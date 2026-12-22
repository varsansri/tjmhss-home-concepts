"""Cuts students out of the plain-wall photos (background removal only).
Run: python tools/cutout.py"""
import cv2, numpy as np
from pathlib import Path
R=Path(__file__).resolve().parent.parent
# hand-marked areas (photo pixels): KEEP = clothes/cards close to the wall colour, DROP = wall gaps
KEEP={214:[[(305,477),(340,472),(388,490),(388,560),(375,596),(252,590),(278,535)],[(450,408),(600,440),(628,495),(590,560),(560,560),(465,470)],
 [(532,797),(612,797),(612,918),(532,918)],[(690,517),(750,545),(765,590),(752,680),(668,682),(669,590)],
 [(782,417),(810,440),(955,412),(970,460),(880,640),(830,520),(775,470)],[(1050,502),(1083,540),(1102,626),(1012,626),(1007,600)],
 [(1101,532),(1124,532),(1124,666),(1101,655)],[(1425,510),(1490,503),(1513,550),(1531,612),(1498,575),(1420,572)],
 [(916,768),(974,768),(987,884),(932,887)],[(1241,832),(1323,832),(1323,958),(1241,958)],[(762,490),(808,466),(856,490),(848,550),(772,550)],
 [(1240,460),(1362,458),(1370,500),(1300,560),(1255,520)]],
221:[[(262,425),(350,412),(440,500),(512,502),(518,560),(440,600),(448,858),(155,850),(132,800),(152,700),(300,690),(300,612),(215,610),(112,590),(165,470)],
 [(535,520),(625,438),(765,490),(785,560),(760,600),(798,815),(522,838),(590,780),(590,700),(518,690),(516,600)],
 [(785,500),(850,437),(960,432),(1005,442),(1000,560),(1046,735),(1030,762),(832,768),(812,600),(785,560)],
 [(1092,462),(1160,447),(1250,432),(1338,462),(1355,580),(1338,610),(1338,798),(1112,775),(1112,642),(1083,630),(1088,520)],
 [(1435,442),(1560,352),(1696,470),(1690,668),(1665,680),(1648,798),(1392,788),(1402,640),(1500,600),(1435,500)],[(1366,680),(1402,684),(1383,778),(1342,764)]]}
DROP={221:[[(985,240),(1118,240),(1118,415),(1082,450),(1072,478),(1022,415),(985,395)],[(1062,775),(1090,785),(1090,1199),(1058,1199),(1060,900)]]}
# boxes (x0,y0,x1,y1) where any bright pixel is wall
BRIGHT={214:[(735,140,806,240),(905,60,1000,212),(640,690,692,930),(1212,408,1238,470),(1046,690,1085,870)],
 221:[(1003,420,1030,482),(1025,440,1090,492),(1052,690,1104,815),(798,825,824,1199),(1050,790,1094,1199)]}
def seg(img):
    try:
        import mediapipe as mp
        with mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0) as s:
            return s.process(cv2.cvtColor(img,cv2.COLOR_BGR2RGB)).segmentation_mask
    except Exception as e: print("no segmenter:",e); return None
def cut(n):
    im=cv2.imread(str(R/f"assets/photos/p{n}.jpg")); h,w=im.shape[:2]
    lab=cv2.cvtColor(cv2.GaussianBlur(im,(0,0),2),cv2.COLOR_BGR2LAB).astype(np.float32)
    # wall model: smooth 2nd-order fit over the top strip and the sides
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32); yy/=h; xx/=w
    s=np.zeros((h,w),bool); s[:int(h*.10)]=1; s[:int(h*.8),:int(w*.06)]=1; s[:int(h*.8),int(w*.94):]=1
    A=lambda m:np.stack([np.ones(m.sum()),xx[m],yy[m],xx[m]*yy[m],xx[m]**2,yy[m]**2],1)
    full=np.ones((h,w),bool); d=np.zeros((h,w),np.float32)
    for c in range(3):
        k=np.linalg.lstsq(A(s),lab[...,c][s],rcond=None)[0]
        d+=((lab[...,c]-(A(full)@k).reshape(h,w))*(1 if c==0 else 2.2))**2
    d=np.sqrt(d); m=np.full((h,w),cv2.GC_PR_BGD,np.uint8)
    m[d>26]=cv2.GC_PR_FGD; m[d>60]=cv2.GC_FGD; m[d<9]=cv2.GC_PR_BGD
    sg=seg(im)
    if sg is not None: m[(sg>.9)&(d>14)]=cv2.GC_FGD; m[(sg<.05)&(d<26)]=cv2.GC_BGD
    m[:int(h*.03)]=cv2.GC_BGD
    for q in DROP.get(n,[]): cv2.fillPoly(m,[np.array(q)],cv2.GC_BGD)
    for q in KEEP.get(n,[]): cv2.fillPoly(m,[np.array(q)],cv2.GC_FGD)
    L=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    for x0,y0,x1,y1 in BRIGHT.get(n,[]): m[y0:y1,x0:x1][L[y0:y1,x0:x1]>135]=cv2.GC_BGD
    f=.5; si=cv2.resize(im,None,fx=f,fy=f,interpolation=cv2.INTER_AREA); sm=cv2.resize(m,(si.shape[1],si.shape[0]),interpolation=cv2.INTER_NEAREST)
    cv2.grabCut(si,sm,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
    a=((sm==1)|(sm==3)).astype(np.uint8)
    nc,lb,st,_=cv2.connectedComponentsWithStats(a); a=np.isin(lb,[i for i in range(1,nc) if st[i,4]>a.size*.01]).astype(np.uint8)
    nc,lb,st,_=cv2.connectedComponentsWithStats(1-a); 
    for i in range(1,nc):
        if st[i,4]<a.size*.0006 and st[i,1]>a.shape[0]*.36: a[lb==i]=1
    a=cv2.resize(a.astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); a=cv2.GaussianBlur(a,(0,0),1.6)
    a=np.clip((a-.52)/.36,0,1)   # pull the edge in so no wall shows
    solid=(a>.98).astype(np.uint8); blur=cv2.GaussianBlur(im.astype(np.float32)*solid[...,None],(0,0),4); wt=cv2.GaussianBlur(solid.astype(np.float32),(0,0),4)[...,None]
    fg=np.where(a[...,None]<.98,blur/np.maximum(wt,1e-3),im)   # recolour edge pixels from inside
    for x0,y0,x1,y1 in BRIGHT.get(n,[]): a[y0:y1,x0:x1]*=np.clip((175-L[y0:y1,x0:x1].astype(np.float32))/50,0,1)
    ys,xs=np.where(a>.5); x0,x1,y0,y1=max(xs.min()-6,0),min(xs.max()+6,w),max(ys.min()-6,0),min(ys.max()+1,h)
    out=np.dstack([np.clip(fg,0,255),a*255]).astype(np.uint8)[y0:y1,x0:x1]
    cv2.imwrite(str(R/f"assets/cutouts/c{n}.png"),out); print(n,out.shape); return out
if __name__=="__main__":
    import sys
    for n in [int(x) for x in sys.argv[1:]] or [214,221]:
        o=cut(n); al=o[...,3:]/255.; p=(o[...,:3]*al+np.array((20,160,245))*(1-al)).astype(np.uint8)
        cv2.imwrite(str(R/f"_shots/cut{n}.jpg"),cv2.resize(p,None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA))
