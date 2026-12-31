import cv2,numpy as np
MK='/home/user/NomadeHelpBot/reel-studio/work/Jan05/mask_%d.npy'
yy=np.arange(1920,dtype=np.float32)[:,None]
def clean(a,F,m,neck):
    """a: matte, m: second mask (0..1, any size), neck: y where hair ends"""
    m=cv2.resize(m,(1080,1920));lim=np.clip(cv2.GaussianBlur(cv2.dilate(m,np.ones((13,13))),(0,0),3)*1.6,0,1)
    green=np.clip((F[...,1]-np.maximum(F[...,0],F[...,2]*.93)-2)/10,0,1);yel=np.clip((F[...,1]-F[...,0]-38)/20,0,1)*np.clip((F[...,1]*1.22-F[...,2])/12,0,1)
    leaf=cv2.GaussianBlur(np.maximum(green,yel).astype(np.float32),(0,0),5)*(1-cv2.GaussianBlur(cv2.erode(m,np.ones((9,9))),(0,0),2)) 
    b=np.minimum(a,lim)*(1-np.clip(leaf*2,0,1))
    hard=np.clip((b-.45)/.45,0,1);hard=hard*hard*(3-2*hard);hard=np.clip((cv2.GaussianBlur(cv2.morphologyEx(hard,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))),(0,0),1.4)-.2)/.7,0,1)
    soft=np.clip((np.minimum(a,np.maximum(lim,.0))-.12)/.8,0,1);w=np.clip((yy-neck)/60,0,1)
    return (soft*(1-w)+hard*w).astype(np.float32)
def relight(F,sun):
    if not sun:return F
    p=F*np.array([1.09,.99,.93],np.float32);L=p.mean(2);lo=cv2.GaussianBlur(L,(0,0),26);t=118.
    g=np.where(lo>t,(t+(lo-t)*.45)/np.maximum(lo,1),1);return p*g[...,None]
