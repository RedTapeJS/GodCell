# encode prompts: enc.py shots.json -> emb.pt
import torch,json,sys,gc
from transformers import AutoTokenizer,UMT5EncoderModel
S=json.load(open(sys.argv[1]));M='/home/user/m/wan'
tk=AutoTokenizer.from_pretrained(M+'/tokenizer');te=UMT5EncoderModel.from_pretrained(M+'/text_encoder',dtype=torch.bfloat16).eval()
o={}
with torch.inference_mode():
  for n,q in S.items():
    b=tk([q],padding='max_length',max_length=128,truncation=True,return_tensors='pt');L=int(b.attention_mask.sum())
    e=te(b.input_ids,b.attention_mask).last_hidden_state[0].clone();e[L:]=0;o[n]=torch.cat([e,e.new_zeros(384,e.shape[1])])[None];print(n,flush=True)
torch.save(o,sys.argv[2]);print('ok',list(o))
