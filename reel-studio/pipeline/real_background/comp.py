import cv2,numpy as np
BG={'A':('B61931.jpg',300/640),'B':('B906722.jpg',205/640),'C':('B730681.jpg',215/640)}
def load(k,sg=9):
    f,x=BG[k];b=cv2.imread(f).astype(np.float32);h,w=b.shape[:2];cw=int(h*9/16);x0=min(int(x*w),w-cw)
    b=cv2.resize(b[:,x0:x0+cw],(1080,1920),interpolation=cv2.INTER_CUBIC);b=np.clip(b,0,255)
    lin=(b/255)**2.2;hi=1+2.5*np.clip((lin.mean(2,keepdims=True)-.6)/.4,0,1)     # lens-like blur in linear light
    r=int(sg*2)|1;K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r)).astype(np.float32);K/=K.sum()
    q=cv2.filter2D(lin*hi,-1,K)/cv2.filter2D(np.repeat(hi,3,2).astype(np.float32),-1,K)
    b=255*np.clip(q,0,1)**(1/2.2)
    m=b.reshape(-1,3).mean(0);g=m.mean();b=b*(1+ .35*(g/m-1))                       # calmer cast
    b=b*(.92 if k!='C' else .86)
    return b+np.random.default_rng(1).normal(0,2.2,b.shape[:2])[...,None]
def blend(fg,a,b,k):
    a=a[...,None];wr=cv2.GaussianBlur(b,(0,0),28);m=b.reshape(-1,3).mean(0);tint=(m/m.mean())
    p=fg*(1+.16*(tint-1))*{'A':.95,'B':.93,'C':.98}[k]
    g=p.mean(2,keepdims=True);p=g+(p-g)*.92
    inner=cv2.GaussianBlur(a[...,0],(0,0),9)[...,None];edge=np.clip((1-inner)*2,0,1)*a
    p=p*(1-.22*edge)+wr*.22*edge
    sh=cv2.GaussianBlur(a[...,0],(0,0),70)[...,None];b=b*(1-.16*sh)
    return np.clip(p*a+b*(1-a),0,255).astype(np.uint8)
