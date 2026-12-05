# usage: KEYFILES="path1 path2" KOFF=n python3 tts.py script.json outdir sceneIndex(0-based)
# Gemini TTS, voice Charon + Indian-English male style prompt, key rotation on 429. Never prints keys.
import json,sys,base64,urllib.request,urllib.error,wave,os,glob
ks=[]
for f in os.environ['KEYFILES'].split():
    ks+= [x.strip() for x in open(f).read().replace('\n',',').split(',') if x.strip()]
off=int(os.environ.get('KOFF','0'))
S=json.load(open(sys.argv[1]));od=sys.argv[2];i=int(sys.argv[3]);out=f"{od}/vo{i+1}.wav"
if os.path.exists(out):sys.exit(0)
STYLE="Read this as a male Indian English narrator with a clear Indian accent, like a confident Bengaluru tech presenter. Quick, energetic, crisp pace, no long pauses, but still clear: "
body={"contents":[{"parts":[{"text":STYLE+S[i]}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Charon"}}}}}
def call(key):
  req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent",json.dumps(body).encode(),{"Content-Type":"application/json","x-goog-api-key":key})
  return json.load(urllib.request.urlopen(req,timeout=120))
d=None
for j in range(len(ks)):
  try:
    d=call(ks[(off+j)%len(ks)])
    if "content" in d["candidates"][0]:break
    print(i+1,"nocontent",d["candidates"][0].get("finishReason"));d=None;break
  except urllib.error.HTTPError as e:
    print(i+1,"key",(off+j)%len(ks),"HTTP",e.code)
if d is None:sys.exit(1)
pcm=base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
w=wave.open(out,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(pcm);w.close()
print(i+1,"ok",len(pcm)/48000,"s")
