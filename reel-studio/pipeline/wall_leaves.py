"""Hide the ugly wall behind him with his own real palm leaves (static tripod shots, wall on the left).
Run inside reel-studio/work/<TOPIC>/ : wall_masks.py N first (writes mask_N.npy), then wall_leaves.py N [test seconds...] -> leaf_N.mp4.
Face, hair and sky stay untouched; hands are kept with a clean-plate difference. Set TOP, W and the source clips (sc) for each shoot."""
import cv2,numpy as np,subprocess,sys
c=int(sys.argv[1]);test=[float(x) for x in sys.argv[2:]]
S='./'
X1,Y0,Y1=640,1040,1600                      # work area (left side only)
v=cv2.VideoCapture(f'clips/{c}.mp4');fps=30;F=[]
raw=subprocess.run(['ffmpeg','-v','error','-i',f'clips/{c}.mp4','-vf','scale=1080:1920,fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,1920,1080,3);n=len(F)
mk=np.load(f'mask_{c}.npy').astype(np.float32)/255;M={i:mk[i] for i in range(min(n,len(mk)))};n=len(M)
# clean plate of the static background (work area)
big=lambda k:cv2.resize(mk[k],(1080,1920))[Y0:Y1,:X1]
ids=list(range(0,n,max(1,n//40)));st=np.stack([F[k][Y0:Y1,:X1] for k in ids]).astype(np.float32);ms=np.stack([cv2.dilate(big(k),np.ones((25,25)))>.06 for k in ids])
st[ms]=np.nan
import warnings;warnings.filterwarnings('ignore')
PL=np.nanmedian(st,0);known=np.isfinite(PL[...,0])&((~ms).sum(0)>=2);PL=np.nan_to_num(PL);del st
# leaves from this clip's own palm (left of his head)
f0=F[0].astype(np.float32);sc=2 if c<3 else 3
_,q=cv2.VideoCapture(f'clips/{sc}.mp4').read();q=cv2.resize(q,(1080,1920)).astype(np.float32)
W=335 if c<3 else 232;src=cv2.resize(q[520:520+int(560*W/360),0:W],(360,560),interpolation=cv2.INTER_CUBIC)
lum=src.mean(2,keepdims=True);sky=np.clip((src[...,:1]-88)/45,0,1);sky=cv2.GaussianBlur(sky,(0,0),1.5)[...,None]
leaf=src*(1-sky)+np.array([30,46,40])*sky
leaf=np.concatenate([leaf[:,::-1],leaf],1)[:,:X1]
yy,xx=np.mgrid[0:Y1-Y0,0:X1].astype(np.float32)
leaf=leaf*np.array([.60,.70,.68] if c<3 else [.53,.67,.70])*(1-.35*np.clip((yy-300)/220,0,1))[...,None]
TOP={1:1125,2:1125,3:1070,4:1070,5:1070}[c]-Y0
rng=np.random.default_rng(4);j=cv2.GaussianBlur(rng.normal(size=(1,X1)).astype(np.float32),(0,0),9)[0];j=j/abs(j).max()
top=TOP-38+j*46;bot=1508-Y0+j[::-1]*16
lm=leaf.mean(2);tex=(lm-cv2.GaussianBlur(lm,(0,0),12))*1.0
A=np.clip((yy-top[None]+tex*1.6)/80,0,1)*np.clip((bot[None]-yy+tex*.6)/26,0,1)
A=cv2.GaussianBlur(A,(0,0),1.2)
# contact shadow on the sand
sh=np.clip(1-np.abs(yy-bot[None]-8)/42,0,1)*.4
def guided(I,p,r=9,e=60.):
    b=lambda x:cv2.boxFilter(x,-1,(2*r+1,2*r+1));mi,mp=b(I),b(p);a=(b(I*p)-mi*mp)/(b(I*I)-mi*mi+e);q=mp-a*mi;return b(a)*I+b(q)
def frame(i):
    ks=[k for k in(i-1,i,i+1) if k in M];m=np.median([M[k] for k in ks],0) if len(ks)==3 else M[i]
    m=np.maximum(np.minimum(M[i],1)*.0+m,0)
    m=cv2.resize(m.astype(np.float32),(1080,1920))[Y0:Y1,:X1];f=F[i][Y0:Y1,:X1].astype(np.float32)
    g=np.clip(guided(f.mean(2),m),0,1)
    d=cv2.GaussianBlur(np.abs(f-PL).max(2),(0,0),2.2);d=np.clip((d-22)/16,0,1)*known
    d=cv2.morphologyEx(cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((9,9))),cv2.MORPH_CLOSE,np.ones((21,21)));g=np.maximum(g,d*.75);p=np.clip((g-.25)/.5,0,1)[...,None]
    bg=f*(1-sh[...,None]);bg=bg*(1-A[...,None])+leaf*A[...,None]
    o=F[i].copy();o[Y0:Y1,:X1]=np.clip(f*p+bg*(1-p),0,255);return o
if test:
    r=[]
    for t in test:
        i=min(n-1,int(t*30));r+=[F[i][300:1700],frame(i)[300:1700]]
    cv2.imwrite(S+f'L{c}.png',np.concatenate([cv2.resize(x,(480,622)) for x in r],1))
else:
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i',f'clips/{c}.mp4','-map','0:v','-map','1:a','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',f'leaf_{c}.mp4'],stdin=subprocess.PIPE)
    for i in range(n):e.stdin.write(frame(i).tobytes())
    e.stdin.close();e.wait();print(c,n)
