import cv2,numpy as np
H,W=704,1280
# squad: the backlit coat figure repeated across the road, each one varied
a=cv2.imread('k/02c_1.png').astype(np.float32)
x0,x1,y0,y1=640,760,475,672;p=a[y0:y1,x0:x1].copy()
g=p.astype(np.uint8);m=np.full(g.shape[:2],cv2.GC_PR_BGD,np.uint8);lum=g.max(2);m[lum<62]=cv2.GC_PR_FGD;m[:4]=m[-4:]=0;m[:,:4]=m[:,-4:]=0
cv2.grabCut(g,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK);al=np.isin(m,(1,3)).astype(np.uint8)
n,l,s,_=cv2.connectedComponentsWithStats(al);al=(l==1+np.argmax(s[1:,4])).astype(np.float32);cv2.imwrite('k/_m.png',al*255)
def put(o,x,foot,s,fl,sx=1.):
    q,b=(p[:,::-1],al[:,::-1]) if fl else (p,al);q=cv2.resize(q,None,fx=s*sx,fy=s,interpolation=cv2.INTER_CUBIC);b=cv2.GaussianBlur(cv2.resize(b,(q.shape[1],q.shape[0])),(0,0),.8)
    h,w=b.shape;X=int(x-w/2);Y=int(foot-h);xa,xb=max(0,X),min(W,X+w);ya,yb=max(0,Y),min(H,Y+h)
    B=b[ya-Y:yb-Y,xa-X:xb-X,None];o[ya:yb,xa:xb]=o[ya:yb,xa:xb]*(1-B)+q[ya-Y:yb-Y,xa-X:xb-X]*B
o=a.copy()
for x,f,s,fl,sx in((470,664,.98,0,1.05),(880,662,.95,1,1.0),(265,690,1.22,1,1.0),(1080,694,1.25,0,.96)):put(o,x,f,s,fl,sx)
cv2.imwrite('k/02d.png',np.clip(o,0,255).astype(np.uint8))
# aftermath: fallen team in silhouette against the light
b=cv2.imread('k/02c_2.png').astype(np.float32);gray=b.mean(2,keepdims=True);b=(gray*.62+b*.38)*np.array([1.32,.98,.82])
def fallen(o,x,y,s,f,k):
    m=np.zeros((H*2,W*2),np.uint8);P=lambda *q:np.array([[int(2*(x+f*u*s)),int(2*(y+v*s))] for u,v in q])
    cv2.fillPoly(m,[P((-46,0),(-40,-13),(-14,-20),(12,-22),(30,-17),(36,-4),(40,2),(-46,3))],255)          # torso and coat
    if k%3==0:cv2.fillPoly(m,[P((-44,2),(-62,-20),(-72,-18),(-96,2),(-84,3),(-68,-8),(-58,3))],255)         # bent knee
    else:cv2.fillPoly(m,[P((-40,-11),(-100,-6),(-112,-10),(-114,3),(-40,3))],255)
    c=P((47,-7))[0];cv2.ellipse(m,tuple(int(v) for v in c),(int(20*s),int(18*s)),0,0,360,255,-1);cv2.fillPoly(m,[P((40,-17),(50,-21),(60,-14),(58,-2),(44,2))],255)
    if k%2==0:cv2.fillPoly(m,[P((18,0),(44,2),(84,0),(92,3),(16,5))],255)
    m=cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),.7)[:,:,None]
    e=np.clip(m-np.roll(m,2,0),0,1)*np.exp(-((np.arange(W)-640)/420.)**2)[None,:,None]
    return o*(1-m)+np.array([26,17,15.])*m+e*np.array([255,205,170])*.75
o=b
for i,(x,y,s,f) in enumerate(((500,612,.62,1),(800,610,.6,-1),(395,634,.95,-1),(905,636,.98,1),(250,668,1.35,1),(1050,672,1.4,-1),(690,628,.5,1))):o=fallen(o,x,y,s,f,i)
cv2.imwrite('k/11g.png',np.clip(o,0,255).astype(np.uint8))
