# comp.py out_dir [start end | t1,t2..]: composites the scene, 1920x1080 @24
import cv2,numpy as np,sys,os,json,subprocess
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H,FPS=1920,1080,24
ease=lambda x:x*x*(3-2*x)
# id, duration, fps the source plays at, zoom from/to, pan from/to (fraction of spare)
SH=[('00',3.6,14),('01',3.4,14),('02',3.2,16),('03',2.2,14),('04',1.7,20),('05',2.6,18),('06',3.0,14),('07',2.5,20),('08',2.0,24),('imp',.5,24),('rush',.95,24),('10',2.1,24),('white',.75,24),('C',1.7,14),('F',1.7,14),('11',2.9,14),('12',2.6,14),('13',3.7,13),('K',2.9,14),('black',1.1,24),('logo',2.6,24)]
T={};t=0
for n,d,_ in SH:T[n]=t;t+=d
DUR=t
if __name__=='__main__' and sys.argv[1]=='timing':json.dump({'T':T,'dur':DUR},open('timing.json','w'));print(DUR);sys.exit()
FALL={'00':'k/00_1.png','01':'k/01_1.png','02':'k/02d.png','03':'k/03_1.png','04':'k/04_1.png','05':'k/05_1.png','06':'k/06_1.png','07':'k/07_1.png','08':'k/hero_a.png','10':'k/10_1.png','11':'k/11g.png','12':'k/12_1.png','C':'k/C_1.png','F':'k/F_2.png','13':'k/13b.png','K':'k/K_1.png'}
_c={}
def src(n):
    if n in _c:return _c[n]
    if len(_c)>1:_c.pop(next(iter(_c)))
    f=[]
    if os.path.exists(f'v/{n}.mp4'):
        c=cv2.VideoCapture(f'v/{n}.mp4')
        while 1:
            ok,x=c.read()
            if not ok:break
            f.append(x)
        # hold the grade of the key drawing: the model drifts darker and harsher
        k=cv2.resize(cv2.imread(FALL[n]),(f[0].shape[1],f[0].shape[0])).astype(np.float32);km,ks=k.mean((0,1)),k.std((0,1))
        for i,x in enumerate(f):
            y=x.astype(np.float32);f[i]=np.clip(y*.3+((y-y.mean((0,1)))/(y.std((0,1))+1e-3)*ks+km)*.7,0,255).astype(np.uint8)
    if not f:f=[cv2.imread(FALL[n])]
    _c[n]=f;return f
def cam(im,z=1.,dx=0,dy=0,rot=0):
    h,w=im.shape[:2];s=max(W/w,H/h)*z;dx,dy=dx*1.,dy*1.;M=cv2.getRotationMatrix2D((w/2,h/2),rot,s);M[0,2]+=W/2-w/2+dx;M[1,2]+=H/2-h/2+dy
    return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def sharp(a):
    b=cv2.GaussianBlur(a,(0,0),2.2);return cv2.addWeighted(a,1.32,b,-.32,0)
rs0=np.random.default_rng(7)
def noise(seed,oct=5):
    r=np.random.default_rng(seed);o=np.zeros((540,1920),np.float32)
    for k in range(oct):
        g=r.random((3*2**k+1,8*2**k)).astype(np.float32);g[:,-1]=g[:,0];o+=cv2.resize(g,(1920,540),interpolation=cv2.INTER_CUBIC)/2**k
    o-=o.min();return o/o.max()
NZ=[noise(i) for i in(1,2)]
def smoke(a,t,amt,col=(150,125,112),sp=140,lo=.45,where=None):
    """drifting two layer cel smoke"""
    m=0
    for i,n in enumerate(NZ):
        q=cv2.resize(np.roll(n,-int(t*sp*(1+.7*i))%1920,axis=1),(W,H));m=m+q*.5
    m=np.clip((m-lo)/.32,0,1);m=(np.floor(m*4)/4*.55+m*.45)*amt
    m=m if where is None else m*where;m=cv2.GaussianBlur(m,(0,0),2)[:,:,None];return a*(1-m)+np.array(col,np.float32)*m
def bolt(p0,p1,r,dep=6,j=.22):
    P=[np.array(p0,float),np.array(p1,float)]
    for _ in range(dep):
        Q=[P[0]]
        for a,b in zip(P,P[1:]):
            d=b-a;m=(a+b)/2+np.array([-d[1],d[0]])*r.uniform(-j,j);Q+=[m,b]
        P=Q
    return np.array(P,np.int32)
def lightning(a,bolts,th=7,k=1.):
    g=np.zeros((H,W),np.uint8);c=g.copy()
    for b in bolts:cv2.polylines(g,[b],False,255,th*4,cv2.LINE_AA);cv2.polylines(c,[b],False,255,th,cv2.LINE_AA)
    G=cv2.GaussianBlur(g,(0,0),22).astype(np.float32)[:,:,None]/255*k;E=cv2.GaussianBlur(g,(0,0),2).astype(np.float32)[:,:,None]/255*k;C=c.astype(np.float32)[:,:,None]/255*k
    a=a+G*np.array([255,90,170])*.9;a=a*(1-E*.75)+np.array([250,110,150])*E*.75;return a*(1-C)+255*C
def lines(r,cx,cy,n=170,r0=.38,wd=.012):
    m=np.zeros((H,W),np.uint8)
    for _ in range(n):
        an=r.uniform(0,2*np.pi);w=r.uniform(.15,1)*wd;q=r.uniform(r0,r0+.35)*W*.55;R=W*1.3
        P=[(cx+np.cos(an)*q,cy+np.sin(an)*q*.62),(cx+np.cos(an-w)*R,cy+np.sin(an-w)*R),(cx+np.cos(an+w)*R,cy+np.sin(an+w)*R)]
        cv2.fillPoly(m,[np.array(P,np.int32)],255,cv2.LINE_AA)
    return m.astype(np.float32)[:,:,None]/255
def ink(a,th=95,inv=False):
    g=cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY);g=cv2.GaussianBlur(g,(0,0),1.5);m=(g>th).astype(np.float32)
    if inv:m=1-m
    return cv2.GaussianBlur(m,(0,0),1)[:,:,None]*245+6
def beam(a,x0,x1,y1,w,k):
    m=np.zeros((H,W),np.float32);cv2.fillPoly(m,[np.array([[x0-14,-20],[x0+14,-20],[x1+w,y1],[x1-w,y1]],np.int32)],1);m=cv2.GaussianBlur(m,(0,0),26)[:,:,None]*k
    return a+(255-a)*m*np.array([.75,.62,.55])
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);VIG=(1-.42*np.clip((((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)/2,0,1)**1.3)[:,:,None]
FONT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',44)
def sub(a,s):
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)[:,:,::-1]);d=ImageDraw.Draw(im);d.text((W/2,H-118),s,font=FONT,fill=(255,255,255),stroke_width=5,stroke_fill=(8,8,16),anchor='mm');return np.asarray(im)[:,:,::-1].astype(np.float32)
LOGO=cv2.imread('logo.png',cv2.IMREAD_UNCHANGED)
def frame(i):
    t=i/FPS;n=[k for k in T if T[k]<=t+1e-6][-1];d=dict((a,b) for a,b,_ in SH)[n];fp=dict((a,c) for a,_,c in SH)[n];u=t-T[n];k=min(1,u/d);r=np.random.default_rng(i);r2=np.random.default_rng(i//2+900)
    z,dx,dy,rot=1.03,0,0,0;shake=0
    def S(m,**kw):
        f=src(m);j=int(u*fp);L=len(f);
        if j>=L:j=L-1 if L<3 else L-1-min(L-1,(j-L+1)//2)%max(1,L//3)
        return sharp(cam(f[j],**kw)).astype(np.float32)
    if n=='00':
        e=ease(np.clip((u-1.3)/2.3,0,1))**1.6;Z=1.03*(9.5**e);tv=json.load(open('tv.json'));px,py,tw,th=tv[min(int(u*fp),len(tv)-1)]  # push into the TV
        q=1-(1/(9.5**e)-1/9.5)/(1-1/9.5);s=1.5*Z
        a=S('00',z=Z,dx=-(px-640)*s*q,dy=-(py-352)*s*q)
        # bridge broadcast on the screen
        cx=W/2+(px-640)*s*(1-q);cy=H/2+(py-352)*s*(1-q);w,h=tw*1.04*s,th*1.06*s;b=src2()
        M=np.float32([[w/b.shape[1],0.0,cx-w/2],[0,h/b.shape[0],cy-h/2]]);v=cv2.warpAffine(b,M,(W,H),flags=cv2.INTER_AREA if s<4 else cv2.INTER_LINEAR).astype(np.float32);mk=cv2.warpAffine(np.ones(b.shape[:2],np.float32),M,(W,H));mk=cv2.GaussianBlur(mk,(0,0),max(1,s*.9))[:,:,None]
        scan=(.86+.14*np.sin(yy*np.pi/2.5+u*30))[:,:,None];fl=1.1+.12*np.sin(u*47)
        a=a*(1-mk*.94)+(v*scan*fl+np.array([32,18,8]))*mk*.94
        if u>d-.13:a=a*.35+r.random((H//4,W//4)).repeat(4,0).repeat(4,1)[:,:,None]*200
    elif n=='01':
        a=S(n,z=1.04+.10*k,dx=-60*k,dy=20*k);a=beam(a,330+260*k,820+420*np.sin(u*1.1),1000,150,.42)
        a=smoke(a,t,.22,sp=70)
        if u<.1:a=a*.5+r.random((H//4,W//4)).repeat(4,0).repeat(4,1)[:,:,None]*150
    elif n=='02':a=S(n,z=1.06+.10*ease(k),dy=-95);a=smoke(a,t,.9,sp=110,lo=.18,col=(150,138,142),where=np.exp(-(((xx-W*.52)/520)**2+((yy-H*.40)/250)**2)));a=smoke(a,t,.22,sp=230);a=beam(a,1500-500*k,1100-500*k,900,190,.2)
    elif n=='03':a=S(n,z=1.03+.05*k,dx=30-50*k);a=smoke(a,t,.12,sp=260)
    elif n=='04':a=S(n,z=1.12-.06*k,dy=-40*k);a=smoke(a,t,.38,sp=420)
    elif n=='05':a=S(n,z=1.03+.06*k);a=smoke(a,t,.20,sp=200)
    elif n=='06':
        a=S(n,z=1.02+.22*ease(k),dx=-60*ease(k),dy=70*ease(k));a=beam(a,1900-900*k,1250-120*k,1080,210,.33);a=smoke(a,t,.60,sp=190,lo=.38);a=smoke(a,t+9,.97,sp=260,lo=.12,col=(112,96,74),where=np.clip((yy-H*.60)/(H*.16),0,1)*.95)
    elif n=='07':
        g=np.exp(-u*3.2);a=S(n,z=1.28-.22*ease(min(1,u/1.0)),dy=88+90*(1-ease(min(1,u/1.0))));a=smoke(a,t*4,.95*g,sp=900,lo=.25)
        m=lines(r2,W*.45,H*.45,70,.45,.006);a=a+(255-a)*m*.35*g;shake=14*g
    elif n=='08':
        a=S(n,z=1.03+.45*k**3,dy=150*k**3);e=k
        if r2.random()<.35+.6*e:
            c=(W*.53+r2.uniform(-60,60),H*.42);a=lightning(a,[bolt(c,(r2.uniform(0,W),r2.choice([-20,H+20])),r2) for _ in range(1+int(3*e))],5,.9);a*=1.06
        shake=3+16*e**2
    elif n=='imp':   # inked black and white impact frames, 2 frames each
        j=int(u*FPS)//2;b=cam(src('08')[-1],1.75+.12*j,dx=-40,dy=250);b=b.astype(np.float32)
        a=ink(b,100,inv=j%2==1).repeat(3,2) if j<5 else np.full((H,W,3),6.,np.float32)
        m=lines(np.random.default_rng(50+j),W*.53,H*.45,120,.30,.014);a=np.abs(a-m*250) if j<5 else a
        if j==3:a=a*np.array([1.,.35,.62])
        if j==5:a=lightning(a,[bolt((-40,H*.62),(W+40,H*.40),np.random.default_rng(5),7,.12)],16)
    elif n=='rush':  # one streak of violet light down the bridge
        c=(W*.5+70*np.sin(u*9),H*.46);base=cam(src('10')[0],1.9+2.2*k,dx=-300*k).astype(np.float32);a=cv2.blur(base,(1,1))*.45
        for q in range(4):a=a*.6+cam(np.clip(a,0,255).astype(np.uint8),1.08+.05*q).astype(np.float32)*.42
        a=a*(1-lines(r,*c,120,.22,.02)*.8);a=a+lines(r,*c,130,.18,.011)*np.array([255,150,205])
        p=k*1.15;tip=(W*(.5+.55*np.sin(p*7)*(1-p*.2)),H*(.45+.55*p**2));a=lightning(a,[bolt((W*.5,H*.42),tip,r2,5,.42),bolt((W*.5,H*.42),(tip[0]+240,tip[1]+90),r,5,.45)],int(5+9*p));shake=26
    elif n=='10':
        g=np.exp(-u*2.2);a=S(n,z=1.35-.25*(1-g),rot=2.5*g);R=u*1900;m=np.zeros((H,W),np.float32);cv2.ellipse(m,(int(W*.68),int(H*.74)),(int(R)+2,int(R*.34)+2),0,0,360,1,int(26+60*g));m=cv2.GaussianBlur(m,(0,0),9)[:,:,None];a=a+(255-a)*m*.8*g
        a=a+(255-a)*lines(r2,W*.68,H*.72,110,.35,.010)*.65*g
        if u<1.1 and i%4<2:a=lightning(a,[bolt((W*.68,H*.74),(r2.uniform(0,W),r2.uniform(-50,H*.3)),r2) for _ in range(3)],6)
        if i-round(T[n]*FPS) in(4,5):a=ink(a,110,True).repeat(3,2)
        shake=38*g
        if k>.78:a=a+(255-a)*ease((k-.78)/.22)
    elif n=='white':a=np.full((H,W,3),250.,np.float32)*(1-.0*k)
    elif n=='C':a=S(n,z=1.12-.07*ease(k),dx=40*(1-k),dy=62);a=smoke(a,t,.16,sp=80);w=max(0,1-u/.7);a=a+(250-a)*w**1.6
    elif n=='F':a=S(n,z=1.2+.05*k,dx=20*k-60,dy=95);a=smoke(a,t,.30,sp=90)
    elif n=='11':a=S(n,z=1.20-.12*ease(k),dy=-130+25*k);a=smoke(a,t,.42*(1-.6*k),sp=45,lo=.42)
    elif n=='12':a=S(n,z=1.03+.07*ease(k),dy=-20*k)*1.3;a=smoke(a,t,.12,sp=60)
    elif n=='13':a=S(n,z=1.03+.05*k);a=smoke(a,t,.16,sp=60)
    elif n=='K':a=S(n,z=1.03+.12*ease(k),dy=-15*k);a=smoke(a,t,.14,sp=60)
    elif n=='black':a=np.zeros((H,W,3),np.float32)
    else:
        a=np.zeros((H,W,3),np.float32);o=ease(np.clip(u/.12,0,1))*ease(np.clip((d-u)/.5,0,1));s=760/LOGO.shape[1]*(1+.03*k);M=np.float32([[s,0,W/2-LOGO.shape[1]*s/2],[0,s,H/2-LOGO.shape[0]*s/2]]);L=cv2.warpAffine(LOGO,M,(W,H),flags=cv2.INTER_AREA).astype(np.float32)
        if u<.35:a=lightning(a,[bolt((W/2,H/2),(r2.uniform(0,W),r2.choice([-20,H+20])),r2) for _ in range(4)],5,1-u/.35)
        m=L[:,:,3:]/255*o;a=a*(1-m)+L[:,:,:3]*m
    if shake:a=cv2.warpAffine(a,np.float32([[1.03,0,-.015*W+r.uniform(-1,1)*shake],[0,1.03,-.015*H+r.uniform(-1,1)*shake]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    if n not in('white','black','logo','imp'):
        lum=cv2.resize(np.clip(a-165,0,255),(W//4,H//4));a=a+cv2.resize(cv2.GaussianBlur(lum,(0,0),12),(W,H))*.55
        a=a*VIG
    if n=='13' and .5<u<3.5:a=sub(a,"For your troops' safety,")
    if n=='K' and .35<u<2.5:a=sub(a,"back down.")
    a=a+cv2.resize(r.normal(0,3.2,(H//2,W//2)).astype(np.float32),(W,H))[:,:,None]*(n not in('black',))
    a[:70]=0;a[-70:]=0
    return np.clip(a,0,255).astype(np.uint8)
_b=None
def src2():
    global _b
    if _b is None:_b=cv2.imread('k/01_1.png')
    return _b
if __name__=='__main__':
    o=sys.argv[1];os.makedirs(o,exist_ok=True)
    if len(sys.argv)==3:
        for q in sys.argv[2].split(','):
            nm,_,f=q.partition('@');tt=(T[nm]+float(f or 0)) if nm in T else float(nm);cv2.imwrite(f'{o}/{q}.jpg',frame(int(round(tt*FPS))))
    else:
        for i in range(int(sys.argv[2]),int(sys.argv[3])):cv2.imwrite(f'{o}/{i:05d}.jpg',frame(i),[1,95])
