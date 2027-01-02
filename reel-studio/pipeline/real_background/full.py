"""full.py CLIP [first last] -> clip on both store backgrounds (bg_B_N.mp4, bg_D_N.mp4)"""
import cv2,numpy as np,onnxruntime as ort,subprocess,sys
from comp import *
from fix import relight,yy
cv2.setNumThreads(1);BG['D']=('B97261.jpg',330/640)
c=int(sys.argv[1]);test=[int(x) for x in sys.argv[2:]]
so=ort.SessionOptions();so.intra_op_num_threads=1
s=ort.InferenceSession('rvm_resnet50_fp32.onnx',so,providers=['CPUExecutionProvider'])
mk=np.load(f'../mask_{c}.npy');n=len(mk);NECK={1:640,2:660,3:700,4:700,5:700,6:690}[c]
P={}
ds=np.array([.3],np.float32)
# static background plate of the original shot (half size), to recognise leftovers of the garden
_raw=subprocess.run(['ffmpeg','-v','error','-i',f'../clips/{c}.mp4','-vf','scale=540:960,fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
_F=np.frombuffer(_raw,np.uint8).reshape(-1,960,540,3);_r=[np.zeros((1,1,1,1),np.float32)]*4;_A=[]
for _f in _F:
    _,_p,*_r=s.run(None,dict(src=_f[...,::-1].transpose(2,0,1)[None].astype(np.float32)/255,r1i=_r[0],r2i=_r[1],r3i=_r[2],r4i=_r[3],downsample_ratio=np.array([.6],np.float32)));_A.append((_p[0,0]*255).astype(np.uint8))
_id=[i for i in range(0,min(n,len(_F)),max(1,n//24))]
_S=np.stack([_F[i] for i in _id]).astype(np.float32);_M=np.stack([cv2.dilate(np.maximum(mk[i],_A[i]),np.ones((19,19)))>20 for i in _id]);_S[_M]=np.nan
import warnings;warnings.filterwarnings('ignore')
PLT=np.nanmedian(_S,0);KN=(np.isfinite(PLT[...,0])&((~_M).sum(0)>=2)).astype(np.float32);PLT=np.nan_to_num(PLT);del _S,_M,_F,_raw
for k in 'BD':
    b=load(k,9 if k=='B' else 8)
    if k=='D':b=np.clip(b*np.array([.97,1,1.04])*1.10,0,255)
    m=b.reshape(-1,3).mean(0);P[k]=(b.astype(np.float32),cv2.GaussianBlur(b.astype(np.float32),(0,0),28),(1+.16*(m/m.mean()-1)).astype(np.float32),{'B':.93,'D':.95}[k])
def lowblur(a,sg,f=8):return cv2.resize(cv2.GaussianBlur(cv2.resize(a,(1080//f,1920//f),interpolation=cv2.INTER_AREA),(0,0),sg/f),(1080,1920))
w=np.clip((yy-NECK)/60,0,1);EL=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))
def clean(a,F,i,f):
    m=cv2.resize(mk[max(0,i-2):i+3].max(0).astype(np.float32)/255,(1080,1920))
    lim=np.clip(lowblur(cv2.dilate(m,np.ones((13,13))),4,2)*1.6,0,1)
    g=np.clip((F[...,1]-np.maximum(F[...,0],F[...,2]*.93)-2)/10,0,1);y=np.clip((F[...,1]-F[...,0]-38)/20,0,1)*np.clip((F[...,1]*1.22-F[...,2])/12,0,1)
    leaf=np.clip(2*cv2.GaussianBlur(np.maximum(g,y),(0,0),5),0,1)
    d=np.abs(cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA).astype(np.float32)-PLT).max(2);bgn=KN*(1-np.clip((cv2.GaussianBlur(d,(0,0),1.5)-16)/16,0,1))
    bgn=cv2.resize(cv2.morphologyEx(bgn,cv2.MORPH_OPEN,np.ones((5,5))),(1080,1920));tight=np.clip((cv2.erode(m,np.ones((21,21)))-.35)/.3,0,1)
    b=a*(1-leaf*(1-lim))*(1-bgn*(1-tight))
    h=np.clip((b-.42)/.45,0,1);h=h*h*(3-2*h);h=np.clip((cv2.GaussianBlur(cv2.morphologyEx(h,cv2.MORPH_OPEN,EL),(0,0),1.4)-.2)/.7,0,1)
    return np.clip((b-.12)/.8,0,1)*(1-w)+h*w
def comp1(F,a,k):
    b,wr,tint,gain=P[k];a3=a[...,None];p=F*tint*gain;g=p.mean(2,keepdims=True);p=g+(p-g)*.92
    e=(np.clip((1-lowblur(a,9,2))*2,0,1)*a)[...,None]*.22;p=p*(1-e)+wr*e
    return np.clip(p*a3+b*(1-.16*lowblur(a,70)[...,None])*(1-a3),0,255).astype(np.uint8)
E={} if test else {k:subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i',f'../clips/{c}.mp4','-map','0:v','-map','1:a','-threads','1','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',f'bg_{k}_{c}.mp4'],stdin=subprocess.PIPE) for k in 'BD'}
dec=subprocess.Popen(['ffmpeg','-v','error','-i',f'../clips/{c}.mp4','-vf','scale=1080:1920,fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
r=[np.zeros((1,1,1,1),np.float32)]*4
for i in range(n):
    q=dec.stdout.read(1080*1920*3)
    if len(q)<1080*1920*3:break
    f=np.frombuffer(q,np.uint8).reshape(1920,1080,3);x=f[...,::-1].transpose(2,0,1)[None].astype(np.float32)/255
    if i==0:                                   # settle the recurrent state on the first frame
        for _ in range(4):_,_,*r=s.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=ds))
    if test and i>test[-1]:break
    fg,ph,*r=s.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=ds))
    if test and i not in test:continue
    F=(fg[0].transpose(1,2,0)[...,::-1]*255).astype(np.float32);a=clean(ph[0,0],F,i,f).astype(np.float32);F=relight(F,c in(3,4,5)).astype(np.float32)
    for k in 'BD':
        o=comp1(F,a,k)
        if test:cv2.imwrite(f't_{k}_{c}_{i}.png',o)
        else:E[k].stdin.write(o.tobytes())
for p in E.values():p.stdin.close();p.wait()
print(c,i+1)
