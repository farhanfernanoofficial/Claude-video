import sys
from PIL import Image, ImageFilter, ImageChops
import numpy as np
A=Image.open(sys.argv[1]).convert('RGB'); M=Image.open(sys.argv[2]).convert('L')
w,h=A.size
M=M.point(lambda v:255 if v>128 else 0).filter(ImageFilter.GaussianBlur(1.5))
near=np.asarray(A.filter(ImageFilter.GaussianBlur(5)),dtype=np.float32)
far=np.asarray(A.filter(ImageFilter.GaussianBlur(16)),dtype=np.float32)
y=np.linspace(0,1,h)[:,None,None]
g=np.clip((0.62-y)/0.45,0,1)   # top of frame (farther) gets more blur
bg=near*(1-g)+far*g
a=np.asarray(A,dtype=np.float32); m=(np.asarray(M,dtype=np.float32)/255.0)[:,:,None]
out=a*m+bg*(1-m)
# subtle warm vignette
yy,xx=np.mgrid[0:h,0:w]; d=np.sqrt(((xx-w*0.5)/(w*0.75))**2+((yy-h*0.55)/(h*0.7))**2)
out*=np.clip(1.08-0.45*d**2,0.55,1.0)[:,:,None]
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(sys.argv[3],quality=94)
