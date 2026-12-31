# original synthesised score and effects + Kokoro voice line
import json,sys,wave,numpy as np,soundfile as sf
M=json.load(open('timing.json'));T=M['T'];D=M['dur'];SR=48000;N=int(D*SR);X=np.zeros((N,2));rs=np.random.default_rng(3)
def add(t,s,v=1,pan=0):
    i=int(t*SR);s=s[:max(0,N-i)]
    X[i:i+len(s),0]+=s*v*np.sqrt((1-pan)/2)*1.41;X[i:i+len(s),1]+=s*v*np.sqrt((1+pan)/2)*1.41
A=lambda d:np.arange(int(d*SR))/SR
def band(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);F*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4);y=np.fft.irfft(F,len(x));return y/(np.abs(y).std()*4+1e-9)
nz=lambda d:rs.standard_normal(int(d*SR))
def boom(d=2,f0=130,f1=34,r=2.4):
    t=A(d);return np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*9))/SR)*np.exp(-t*r)*np.minimum(1,t*400)
def taiko(v=1):
    t=A(1.1);return (np.sin(2*np.pi*np.cumsum(62+70*np.exp(-t*28))/SR)*np.exp(-t*5)+band(nz(1.1),200,1800)*np.exp(-t*38)*.5)*v
def crack(d=1.4):
    t=A(d);e=np.exp(-t*7)*(rs.random(len(t))**6*3+.25);return band(nz(d)*e,900,9000)*np.exp(-t*4)+band(nz(d),60,400)*np.exp(-t*3.5)*.7
def whoosh(d,pk=.6,lo=200,hi=3500):
    k=A(d)/d;e=np.where(k<pk,(k/pk)**2.2,((1-k)/(1-pk))**1.5);return band(nz(d),lo,hi)*e
def seg(a,b,fn,v,fi=.25,fo=.25,pan=0):
    d=b-a;s=fn(d);t=A(d)[:len(s)];add(a,s*np.minimum(1,t/fi)*np.minimum(1,(d-t)/fo),v,pan)
def swell(d,fr,cut=1800):
    t=A(d);s=0
    for f in fr:
        for q in(.994,1,1.006):s=s+sum(np.sin(2*np.pi*f*q*h*t+rs.uniform(0,6))/h for h in range(1,7) if f*h<cut)
    return s/len(fr)/3
# ramen stall: warm room, then sucked into the TV
seg(0,T['01'],lambda d:band(nz(d),120,900),.05);
for q in rs.uniform(0,3.2,26):add(q,band(nz(.05),1500,5000)*np.exp(-A(.05)*90),.03,rs.uniform(-.5,.5))
def chop(d,f=11.5):
    t=A(d);return band(nz(d),60,700)*(.5+.5*np.sin(2*np.pi*f*t))**5+np.sin(2*np.pi*46*t)*(.5+.5*np.sin(2*np.pi*f*t))**4*.5
seg(.4,T['01'],lambda d:band(chop(d),500,2500),.05,fi=1.5,fo=.1)
add(T['01']-1.6,whoosh(1.7,.93),.35);add(T['01']-.13,band(nz(.24),1500,12000),.16)
add(T['01'],boom(2.2,110,38),.7)
seg(T['01'],T['04'],chop,.24,fi=.1,fo=1.2,pan=.2);seg(T['04'],T['07'],lambda d:band(chop(d),40,260),.20,fi=.5,fo=.2,pan=-.2)
seg(T['01'],T['imp'],lambda d:band(nz(d),150,900)*(.7+.3*np.sin(2*np.pi*.23*A(d))),.10,fi=1,fo=.05)
# score: low drone climbing to the hit, D minor
seg(T['01'],T['03'],lambda d:swell(d,[36.71,73.42,110]),.085,fi=1.5,fo=.4)
seg(T['03'],T['06'],lambda d:swell(d,[36.71,73.42,116.54,146.83]),.09,fi=.4,fo=.4)
seg(T['06'],T['07'],lambda d:swell(d,[34.65,69.3,138.59,146.83]),.10,fi=.4,fo=.2)
seg(T['07'],T['imp'],lambda d:swell(d,[36.71,73.42,146.83,174.61,220,293.66],3500)*(.5+.5*(A(d)/d)),.17,fi=.05,fo=.03)
for n in('02','03','04','05'):add(T[n],taiko(),.5)
for h in range(3):add(T['03']+.5+h*.9,boom(.35,70,48,12),.35);add(T['03']+.68+h*.9,boom(.3,62,44,14),.25)
add(T['04']+.1,band(nz(.25),200,1500)*np.exp(-A(.25)*22),.25)            # boot on metal
add(T['04']+.1,sum(np.sin(2*np.pi*f*A(.9))*np.exp(-A(.9)*7) for f in(212,341,533)),.05)
add(T['05'],np.sin(2*np.pi*1760*A(.3))*np.exp(-A(.3)*18),.05);add(T['05']+.12,np.sin(2*np.pi*2349*A(.3))*np.exp(-A(.3)*18),.05)
add(T['05']+1.2,whoosh(.8,.4,600,5000),.12)
seg(T['06'],T['07'],lambda d:band(nz(d),300,1300)*np.maximum(0,np.sin(2*np.pi*.42*A(d)))**2,.10)       # respirator breath
add(T['07']-.7,whoosh(2.4,.32,120,3000),.75);add(T['07'],boom(2,120,36),.8);add(T['07'],taiko(),.7)
t0=T['08'];b=[0,.5,.9,1.2,1.42,1.6,1.74,1.86]
for q in b:add(t0+q,taiko(),.45+.12*q)
for q in(.1,.75,1.25,1.65):add(t0+q,crack(.7),.32,rs.uniform(-.6,.6))
seg(t0,T['imp'],lambda d:band(nz(d),800,8000)*(A(d)/d)**3,.35,fi=.1,fo=.01)
X[int(T['imp']*SR):int(T['rush']*SR)]*=0                                  # held breath on the inked frames
add(T['imp'],crack(.45)*np.minimum(1,(.45-A(.45))*30),.9)
add(T['rush'],crack(1.6),.9);add(T['rush'],whoosh(1.1,.7,300,7000),.9);add(T['rush'],boom(1.2,300,50,3),.7)
add(T['10'],boom(3.2,190,28,1.5),1.35);add(T['10'],band(nz(2.6),60,1500)*np.exp(-A(2.6)*1.6),.8);add(T['10']+.04,crack(1.8),.8,-.4);add(T['10']+.09,crack(1.6),.7,.4)
for q in rs.uniform(.3,1.8,26):add(T['10']+q,band(nz(.12),200,2500)*np.exp(-A(.12)*rs.uniform(25,60)),rs.uniform(.08,.3),rs.uniform(-.8,.8))
i=int((T['white']+.06)*SR);n=int(.12*SR);X[i-n:i]*=np.linspace(1,0,n)[:,None];X[i:]*=0      # the sound drops out
t=A(4.5);add(T['white']+.06,np.sin(2*np.pi*3950*t)*np.exp(-t*.9)*np.minimum(1,t*8),.035)
seg(T['11'],T['black'],lambda d:band(nz(d),120,600),.05,fi=1.8,fo=.05)
for q in rs.uniform(.6,3.4,9):add(T['11']+q,band(nz(.06),900,4000)*np.exp(-A(.06)*70),.05,rs.uniform(-.8,.8))
def note(f,d=3.5):t=A(d);return sum(np.sin(2*np.pi*f*h*t)*np.exp(-t*(1.1+h*.7))/h**1.6 for h in range(1,7))*np.minimum(1,t*250)
for q,f in((.9,293.66),(2.0,349.23),(3.1,329.63),(4.5,220),(5.7,233.08)):add(T['11']+q,note(f),.10,-.15)
seg(T['12'],T['black'],lambda d:swell(d,[36.71,73.42,110,146.83],900),.05,fi=2.5,fo=.04)
for h in range(3):add(T['12']+.3+h*.95,boom(.35,68,46,12),.4);add(T['12']+.5+h*.95,boom(.3,60,42,14),.28)
add(T['12'],whoosh(.4,.3,300,2500),.12)
# voice through the respirator
def voice(p):
    v,sr=sf.read(p);v=v/abs(v).max();pt=.90;m=int(len(v)*SR/sr/pt);v=np.interp(np.arange(m)*pt*sr/SR,np.arange(len(v)),v)
    low=np.interp(np.arange(m)*.5,np.arange(m),v)*0
    F=np.fft.rfft(v);f=np.fft.rfftfreq(m,1/SR);cup=1+1.3*np.exp(-((f-420)/170)**2)+.7*np.exp(-((f-1150)/260)**2);F*=cup/(1+(f/3800)**4)*(f**4/(f**4+75**4));y=np.fft.irfft(F,m)
    for dl,g in((.0031,.38),(.0052,.25)):k=int(dl*SR);y[k:]+=y[:-k]*g
    y=np.tanh(y/abs(y).max()*1.6);return y/abs(y).max()
V=sys.argv[2] if len(sys.argv)>2 else 'am_onyx'
def say(t,p,g):
    y=voice(p);add(t,y,g)
    for dl,q,pn in((.09,.16,-.6),(.17,.12,.6),(.31,.08,-.4),(.47,.05,.4)):add(t+dl,band(y,200,1800)*2.2*g,q*.5,pn)
    return len(y)/SR
br=lambda d:band(nz(d),500,2600)*np.sin(np.pi*A(d)/d)**2
add(T['13']+.0,br(.5),.07);d1=say(T['13']+.55,f'tts_{V}_0.wav',.62);d2=say(T['K']+.45,f'tts_{V}_1.wav',.66);print('voice',d1,d2)
i=int(T['black']*SR);n=int(.35*SR);X[i:i+n]*=np.linspace(1,0,n)[:,None]**2;X[i+n:]*=0
add(T['logo'],boom(2.6,150,36,1.6),1);add(T['logo'],crack(1.2),.5);add(T['logo'],swell(2.6,[36.71,73.42,110,146.83,220],2500)*np.exp(-A(2.6)*1.3),.13)
for dl,g in((.031,.16),(.053,.12),(.089,.09),(.137,.06),(.211,.04)):k=int(dl*SR);X[k:]+=X[:-k][:,::-1].copy()*g
X=np.tanh(X*1.15);X*=.89/np.abs(X).max();n=int(.4*SR);X[-n:]*=np.linspace(1,0,n)[:,None]
sf.write(sys.argv[1],X,SR)
