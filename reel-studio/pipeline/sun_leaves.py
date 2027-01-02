"""sun.py CLIP [test frames] : real palm leaves over the wall + soft warm sunlight on him -> sun_CLIP.mp4"""
import cv2,numpy as np,onnxruntime as ort,subprocess,sys
cv2.setNumThreads(1);c=int(sys.argv[1]);test=[int(x) for x in sys.argv[2:]]
OLD=c<6;src=f'leaf_{c}.mp4' if OLD else f'clips/{c}.mp4'
so=ort.SessionOptions();so.intra_op_num_threads=1;s=ort.InferenceSession('bg/rvm_resnet50_fp32.onnx',so,providers=['CPUExecutionProvider'])
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-vf','scale=1080:1920,fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,1920,1080,3);n=len(F)
yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32);rng=np.random.default_rng(7)
def noise(sg):
    a=cv2.GaussianBlur(rng.normal(size=(240,135)).astype(np.float32),(0,0),sg);a=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_CUBIC);return a/np.abs(a).max()
# (source clip, x0,y0,x1,y1, flip) -> (dx0,dy0,dx1,dy1), brightness
CF={6:[((6,0,640,345,1160,1),(0,1165,420,1450),.62)]}
M=[((11,650,520,1080,930,1),(430,985,930,1425),.66),((11,0,660,300,1060,1),(0,1060,330,1375),.62)]
for k in range(11,16):CF[k]=M
def first(k):
    r=subprocess.run(['ffmpeg','-v','error','-i',f'clips/{k}.mp4','-vf','scale=1080:1920','-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(1920,1080,3).astype(np.float32)
LF=np.zeros((1920,1080,3),np.float32);A=np.zeros((1920,1080),np.float32)
for (k,x0,y0,x1,y1,fl),(a0,b0,a1,b1),br in CF.get(c,[]):
    p=first(k)[y0:y1,x0:x1];sky=np.clip((p.min(2)-118)/40,0,1);sky=cv2.GaussianBlur(cv2.dilate(sky,np.ones((5,5))),(0,0),1.5)[...,None]
    p=p*(1-sky)+np.array([34,52,50])*sky;p=p[:,::-1] if fl else p
    P=40;X0,Y0,X1,Y1=a0-P,b0-P,a1+P,b1+P;q=cv2.resize(p.astype(np.float32),(X1-X0,Y1-Y0),interpolation=cv2.INTER_CUBIC)*br
    full=np.zeros_like(LF);ux0,uy0=max(0,X0),max(0,Y0);ux1,uy1=min(1080,X1),min(1920,Y1);full[uy0:uy1,ux0:ux1]=q[uy0-Y0:uy1-Y0,ux0-X0:ux1-X0]
    l=full.mean(2);tex=l-cv2.GaussianBlur(l,(0,0),12);nz=noise(5)*34
    L0=-999 if a0<=0 else a0;a=np.clip((xx-L0+nz+tex)/70,0,1)*np.clip((a1-xx+nz+tex)/70,0,1)*np.clip((yy-b0+nz+tex*1.5)/75,0,1)*np.clip((b1-yy+nz*.5+tex*.6)/30,0,1)
    a=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.1);LF=LF*(1-a[...,None])+full*a[...,None];A=1-(1-A)*(1-a)
    sh=np.clip(1-np.abs(yy-b1-10)/45,0,1)*np.clip((xx-L0)/60,0,1)*np.clip((a1-xx)/60,0,1)*.35;A_s=sh if 'A_s' not in dir() else np.maximum(A_s,sh)
LFn=LF/np.maximum(A[...,None],1e-3)
S_={1:.75,2:.75,3:0,4:0,5:0,6:1}.get(c,.95);D=-1 if c<10 else 1          # sun strength, side he faces
BGW=np.array([1-.13*S_,1-.01*S_,1+.06*S_],np.float32) if c<10 else np.array([.84,.985,1.07],np.float32)
r=[np.zeros((1,1,1,1),np.float32)]*4;ds=np.array([.3],np.float32)
enc=None if test else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i',f'clips/{c}.mp4','-map','0:v','-map','1:a','-threads','1','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',f'sun_{c}.mp4'],stdin=subprocess.PIPE)
def small(a,sg):return cv2.GaussianBlur(cv2.resize(a,(135,240),interpolation=cv2.INTER_AREA),(0,0),sg/8)
for i in range(n):
    if test and i>test[-1]:break
    f=F[i];x=f[...,::-1].transpose(2,0,1)[None].astype(np.float32)/255
    for _ in range(4 if i==0 else 1):_,ph,*r=s.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=ds))
    if test and i not in test:continue
    a=np.clip((ph[0,0]-.06)/.88,0,1);a3=a[...,None];g=f.astype(np.float32)
    bg=g
    if A.any():bg=g*(1-A_s[...,None]);bg=bg*(1-A[...,None])+LFn*A[...,None]
    Lb=g.mean(2);sk=np.clip(np.maximum((g[...,0]-g[...,2]+4)/22*np.clip((Lb-95)/50,0,1),(Lb-188)/35),0,1);sk=cv2.GaussianBlur(sk,(0,0),2)[...,None]
    bg=bg*(1+(BGW-1)*(1-.85*sk))*(1-.07*sk)
    if S_:
        h=small(a,70);gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8*9;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8*9
        key=np.clip(.34+1.5*np.clip(-D*gx,0,1)+.5*np.clip(gy,0,1)-.35*np.clip(D*gx,0,1),0,1);key=cv2.resize(cv2.GaussianBlur(key,(0,0),3),(1080,1920))*np.clip(1.25-yy/2600,.5,1)
        L=g.mean(2)/255;yc=cv2.cvtColor(f,cv2.COLOR_BGR2YCrCb).astype(np.float32);skin=cv2.GaussianBlur(np.clip((yc[...,1]-137)/9,0,1)*np.clip((122-yc[...,2])/7,0,1),(0,0),2.5)
        k=(np.clip(key*(.55+1.1*L)+skin*(.10+(.30 if D>0 else .06))*(.35+key)*(.5+1.4*L),0,1)[...,None]*S_).astype(np.float32);skin=skin[...,None]
        lit=np.array([.80,1.06,1.37],np.float32);shd=np.array([1-.22*S_,1-.085*S_,1+.0*S_],np.float32)
        p=g*(shd*(1-k)+lit*k)*(1-skin*S_*np.array([.13,.0,-.03],np.float32));p=np.where(p>215,215+(p-215)*.45,p)
    else:p=g
    o=np.clip(p*a3+bg*(1-a3),0,255).astype(np.uint8)
    if test:cv2.imwrite(f'/tmp/claude-0/s/019716313497/scratchpad/f5/s_{c}_{i}.png',o)
    else:enc.stdin.write(o.tobytes())
if enc:enc.stdin.close();enc.wait()
print(c,n)
