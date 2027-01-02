import sys,os,numpy as np,soundfile as sf,sherpa_onnx as so,re
S='/tmp/claude-0/s/392602148302/scratchpad/'; sys.path[:0]=[S+'v7w',S+'v8w']; from try_ import asr,hear,RS,T,eng; from meas import meas
ME,MSR=sf.read(S+'v7w/me.wav')
REF=[(0,7.1,"Some stories begin with a crime. This one begins with a quiet road on a cold winter night."),(7.5,15.5,"For more than twenty years people have asked the same question, and every year the answer feels a little further away."),(15.7,22.35,"But the truth has a way of waiting patiently until someone is ready to listen.")]
def zip_():
    d=T+'sherpa-onnx-zipvoice-distill-int8-zh-en-emilia/'*2; return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(zipvoice=so.OfflineTtsZipvoiceModelConfig(tokens=d+'tokens.txt',encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',vocoder=T+'vocos_24khz.onnx',data_dir=d+'espeak-ng-data',lexicon=d+'lexicon.txt'),num_threads=1)))
def spk():
    E=[so.SpeakerEmbeddingExtractor(so.SpeakerEmbeddingExtractorConfig(model=T+m,num_threads=1)) for m in ('wespeaker_en_voxceleb_resnet34_LM.onnx','3dspeaker_speech_eres2net_sv_en_voxceleb_16k.onnx')]
    def e(y,sr):
        o=[]
        for x in E: s=x.create_stream(); s.accept_waveform(16000,RS(y,sr)); s.input_finished(); v=np.array(x.compute(s)); o.append(v/np.linalg.norm(v))
        return o
    return e
def trim(y,sr,a=.0045): e=np.sqrt(np.convolve(y*y,np.ones(240)/240,'same')); on=np.flatnonzero(e>e.max()*.03); return y[max(0,on[0]-int(.02*sr)):on[-1]+int(.06*sr)]
def say(E,kind,text,ref,seed,speed=1.,steps=None,temp=.7):
    a,b,t=REF[ref]; g=so.GenerationConfig(); g.reference_audio=ME[int(a*MSR):int(b*MSR)].astype('f4'); g.reference_sample_rate=MSR; g.speed=speed
    if kind=='zip': g.reference_text=t; g.num_steps=steps or 8; g.extra={'seed':str(seed)}
    else: g.num_steps=steps or 8; g.extra={'temperature':str(temp),'seed':str(seed)}; 
    if kind!='zip' and ref==3: pass
    o=E.generate(text,g); return trim(np.array(o.samples,float),o.sample_rate),o.sample_rate
