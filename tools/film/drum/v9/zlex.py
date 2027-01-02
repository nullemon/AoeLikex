"""English word list for ZipVoice: every word of the lines with its sounds (espeak-ng), a space sign after each. -> zl/tokens.txt zl/lexicon.txt"""
from eng8 import *; import glob,espeakng_loader
from phonemizer.backend.espeak.wrapper import EspeakWrapper
EspeakWrapper.set_library(espeakng_loader.get_library_path()); EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
from phonemizer import phonemize
D=T+'sherpa-onnx-zipvoice-distill-int8-zh-en-emilia/'*2; EXTRA={}
def lex(texts,lang='en-us',fix={}):
    os.makedirs(S+'v8w/zl',exist_ok=True); open(S+'v8w/zl/tokens.txt','w').write(open(D+'tokens.txt').read().rstrip('\n')+'\n▁\t3\n'); L={}
    for t in texts:
        for p in re.split(r'[.,!?;:"]+',t):
            w=p.split()
            if not w: continue
            f=phonemize(p.strip(),language=lang,backend='espeak',with_stress=True).split()
            if len(f)!=len(w): f=[phonemize(x,language=lang,backend='espeak',with_stress=True).strip().replace(' ','') for x in w]
            for a,b in zip(w,f): L.setdefault(a,b)
    L.update(fix); open(S+'v8w/zl/lexicon.txt','w').write(''.join(f"{k} {' '.join(v)} ▁\n" for w,v in L.items() for k in {w,w.lower()})); return L
def zip2(th=1,debug=False,**c):
    return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(zipvoice=so.OfflineTtsZipvoiceModelConfig(tokens=S+'v8w/zl/tokens.txt',encoder=D+'encoder.int8.onnx',decoder=D+'decoder.int8.onnx',vocoder=T+'vocos_24khz.onnx',data_dir=D+'espeak-ng-data',lexicon=S+'v8w/zl/lexicon.txt',**c),num_threads=th,debug=debug)))
