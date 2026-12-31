import torch,sys,json,time,os
from diffusers import StableDiffusionXLPipeline,EulerDiscreteScheduler
torch.set_num_threads(4)
import transformers;transformers.logging.set_verbosity_error()
J=json.load(open(sys.argv[1]))
p=StableDiffusionXLPipeline.from_single_file('/home/user/m/ani/animagine-xl-4.0-opt.safetensors',config='/home/user/m/anicfg',torch_dtype=torch.bfloat16,local_files_only=True)
FULL='--full' in sys.argv
if not FULL: p.load_lora_weights('/home/user/m/light',weight_name='sdxl_lightning_8step_lora.safetensors')
if not FULL: p.fuse_lora();p.unload_lora_weights()
from diffusers import EulerAncestralDiscreteScheduler as EA
p.scheduler=EA.from_config(p.scheduler.config) if FULL else EulerDiscreteScheduler.from_config(p.scheduler.config,timestep_spacing='trailing')
p.unet.to(memory_format=torch.channels_last);p.vae.to(memory_format=torch.channels_last);p.vae.enable_tiling()
from diffusers import StableDiffusionXLImg2ImgPipeline as I2I
from PIL import Image
q2=I2I(**p.components);q2.set_progress_bar_config(disable=True);p.set_progress_bar_config(disable=True)
N="lowres, bad anatomy, bad hands, text, error, watermark, logo, signature, username, extra digits, worst quality, low quality, blurry"
S=", dark blue theme, night, anime screencap, masterpiece, high score, great score, absurdres"
for job in J:
  n,q,seeds=job[:3]
  for s in seeds:
    t=time.time();g=torch.Generator().manual_seed(s);kw=dict(negative_prompt=N+(','+job[5] if len(job)>5 else ''),num_inference_steps=8,guidance_scale=2.0,generator=g)
    if len(job)>3 and job[3]: im=q2(q+S,image=Image.open(job[3]).convert('RGB').resize((1280,704)),strength=job[4],**kw).images[0]
    else: im=p(q+S,width=1280,height=704,**kw).images[0]
    im.save(f'k/{n}_{s}.png');print(n,s,round(time.time()-t),flush=True)
