import json,sys,base64,urllib.request,urllib.error,wave,os,glob
sys.path.insert(0,'/tmp/w')
import scripts
key=os.environ['GEMINI_API_KEY']
ch=sys.argv[1];S=getattr(scripts,'CH'+ch);out=f"/tmp/w/vo{ch}.wav"
style="Read the following as a male Indian English narrator with a natural Indian accent, like a confident Indian tech educator. Speak at a quick, energetic, clear pace, with a short pause between paragraphs. Text: \n\n"
body={"contents":[{"parts":[{"text":style+"\n\n".join(S)}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Charon"}}}}}
req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent",json.dumps(body).encode(),{"Content-Type":"application/json","x-goog-api-key":key})
try: d=json.load(urllib.request.urlopen(req,timeout=110))
except urllib.error.HTTPError as e: print("HTTP",e.code,e.read()[:600]);sys.exit(1)
pcm=base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
w=wave.open(out,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(pcm);w.close()
print("ok",len(pcm)/48000,"s")
