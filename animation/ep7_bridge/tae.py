import torch,torch.nn as nn,torch.nn.functional as F
from safetensors.torch import load_file
c=lambda a,b,**k:nn.Conv2d(a,b,3,padding=1,**k)
class Clamp(nn.Module):
    def forward(s,x):return torch.tanh(x/3)*3
class Mem(nn.Module):
    def __init__(s,a,b):super().__init__();s.conv=nn.Sequential(c(a*2,b),nn.ReLU(),c(b,b),nn.ReLU(),c(b,b));s.skip=nn.Conv2d(a,b,1,bias=False) if a!=b else nn.Identity()
    def forward(s,x):
        p=torch.cat([torch.zeros_like(x[:1]),x[:-1]]);return F.relu(s.conv(torch.cat([x,p],1))+s.skip(x))
class Grow(nn.Module):
    def __init__(s,n,k):super().__init__();s.conv=nn.Conv2d(n,n*k,1,bias=False);s.n=n
    def forward(s,x):x=s.conv(x);return x.reshape(-1,s.n,*x.shape[2:])
def load(p='/home/user/m/tae/taew2_2.safetensors'):
    n=[256,128,64,64];L=[Clamp(),c(48,n[0]),nn.ReLU()]
    for i,g in enumerate((1,2,2)):L+=[Mem(n[i],n[i]) for _ in range(3)]+[nn.Upsample(scale_factor=2),Grow(n[i],g),c(n[i],n[i+1],bias=False)]
    L+=[nn.ReLU(),c(64,12)];m=nn.Sequential(*L);sd={k[8:]:v.float() for k,v in load_file(p).items() if k.startswith('decoder.')};m.load_state_dict(sd);return m.eval()
def decode(m,lat): # 1,C,T,H,W normalised -> T,H,W,3
    with torch.inference_mode():
        x=lat[0].float().permute(1,0,2,3)
        for l in m:x=l(x)
        return F.pixel_shuffle(x,2).clamp(0,1)[3:].permute(0,2,3,1).numpy()
