import sys,cv2,numpy as np,subprocess,onnxruntime as ort
from rembg import new_session,remove
c=sys.argv[1]
so=ort.SessionOptions();so.intra_op_num_threads=1
s=new_session('u2net_human_seg',sess_opts=so) if 0 else new_session('u2net_human_seg')
raw=subprocess.run(['ffmpeg','-v','error','-i',f'clips/{c}.mp4','-vf','scale=540:960,fps=30','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,960,540,3)
np.save(f'mask_{c}.npy',np.stack([np.asarray(remove(f,session=s,only_mask=True)) for f in F]));print(c,len(F))
