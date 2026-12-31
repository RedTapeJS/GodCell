# vid.py emb.pt jobs.json : jobs=[[name,embkey,image,W,H,frames,seed],...]
import torch,json,sys,time,numpy as np,os
from PIL import Image
from diffusers import WanImageToVideoPipeline,WanTransformer3DModel,AutoencoderKLWan,UniPCMultistepScheduler
from diffusers.utils import export_to_video
import tae;TA=tae.load();torch.set_num_threads(4);M='/home/user/m/wan';E=torch.load(sys.argv[1]);J=json.load(open(sys.argv[2]))
tr=WanTransformer3DModel.from_pretrained(M,subfolder='transformer',torch_dtype=torch.bfloat16)
vae=AutoencoderKLWan.from_pretrained(M,subfolder='vae',torch_dtype=torch.bfloat16)
p=WanImageToVideoPipeline(tokenizer=None,text_encoder=None,vae=vae,transformer=tr,scheduler=UniPCMultistepScheduler.from_pretrained(M,subfolder='scheduler',flow_shift=5.0),expand_timesteps=True)
for n,k,im,W,H,F,s in J:
  if os.path.exists(f'v/{n}.mp4'):continue
  t=time.time()
  with torch.inference_mode():
    lat=p(image=Image.open(im).convert('RGB').resize((W,H),3),prompt_embeds=E[k],height=H,width=W,num_frames=F,guidance_scale=1.0,num_inference_steps=4,generator=torch.Generator().manual_seed(s),output_type='latent').frames
    t1=time.time()
    torch.save(lat,f'v/{n}.pt');v=tae.decode(TA,lat)
  export_to_video(list(v),f'v/{n}.mp4',fps=24,quality=9);print(n,round(t1-t),round(time.time()-t1),flush=True)
