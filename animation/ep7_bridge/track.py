import cv2,numpy as np,json
c=cv2.VideoCapture('v/00.mp4');p=np.array([1150*832/1280,388*448/704]);o=[]
while 1:
    ok,f=c.read()
    if not ok:break
    h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV);m=((h[:,:,0]>82)&(h[:,:,0]<108)&(h[:,:,1]>120)&(h[:,:,2]>130)).astype(np.uint8)
    n,l,s,ce=cv2.connectedComponentsWithStats(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5))))
    b=[(np.hypot(*(ce[i]-p)),i) for i in range(1,n) if s[i,4]>250]
    if b and min(b)[0]<40:i=min(b)[1];p=ce[i];sz=s[i,2:4].tolist()
    o.append([p[0]*1280/832,p[1]*704/448,sz[0]*1280/832,sz[1]*704/448])
a=np.array(o);k=np.ones(5)/5
for j in range(4):a[:,j]=np.convolve(np.pad(a[:,j],2,'edge'),k,'valid')
json.dump(a.tolist(),open('tv.json','w'));print(a[::8].round())
