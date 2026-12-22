# Poly Haven sky (CC0) turned so its sun stands at our azimuth 100, stored as half floats: skyprep.py
import cv2,numpy as np;im=cv2.imread('/root/w/dl/kloofendal_48d_partly_cloudy_puresky.hdr',-1)[...,::-1];h,w,_=im.shape;l=im.sum(-1);y,x=np.unravel_index(np.argmax(cv2.GaussianBlur(l,(0,0),4)),l.shape);print(im.shape,'sun az',x/w*360,'el',90-y/h*180)
# column c holds azimuth: ours grows clockwise from +Y (uptown); the panorama grows to the right, which is also clockwise
az=100;im=np.roll(im,int(round(az/360*w))-x,1);np.save('/root/w/scene/sky.npy',im[:h//2+40].astype(np.float16));t=im[:h//2+40,::4][::4];np.save('/root/w/scene/sky_s.npy',t)
v=np.roll(im,w//8,1)[h//2-1100:h//2+10,:w//4+0];print(np.percentile(v,[1,50,99],axis=(0,1)));cv2.imwrite('/root/w/out/skyv.png',(np.clip(v/ np.percentile(v,99.5),0,1)**(1/2.2)*255)[::2,::2,::-1])
