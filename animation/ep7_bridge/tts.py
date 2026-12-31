import json,numpy as np,onnxruntime as ort,soundfile as sf,sys
from phonemizer.backend.espeak.wrapper import EspeakWrapper
import espeakng_loader;EspeakWrapper.set_library(espeakng_loader.get_library_path());EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
from phonemizer import phonemize
V=json.load(open('/home/user/m/kok/tokenizer.json'))['model']['vocab']
o=ort.SessionOptions();o.intra_op_num_threads=1
s=ort.InferenceSession('/home/user/m/kok/onnx/model.onnx',o)
for i,txt in enumerate(["For your troops' safety...","Back down."]):
  ph=phonemize(txt,language='en-us',backend='espeak',with_stress=True,preserve_punctuation=True,strip=True)
  ph=ph.replace('ɚ','əɹ').replace('ɐ','ə').replace('oʊ','O').replace('aʊ','W').replace('eɪ','A').replace('aɪ','I').replace('r','ɹ')
  ids=[V[c] for c in ph if c in V];print(ph)
  for v in ['am_onyx','bm_lewis','am_michael','am_fenrir']:
    st=np.fromfile(f'/home/user/m/kok/voices/{v}.bin',dtype=np.float32).reshape(-1,1,256)[len(ids)]
    a=s.run(None,{'input_ids':np.array([[0]+ids+[0]],dtype=np.int64),'style':st,'speed':np.array([.82],dtype=np.float32)})[0].squeeze()
    sf.write(f'tts_{v}_{i}.wav',a,24000);print(v,i,len(a)/24000,float(abs(a).max()))
