import json,sys,base64,urllib.request,wave,os,time
ch=sys.argv[1]; model=sys.argv[2] if len(sys.argv)>2 else "gemini-2.5-flash-preview-tts"
key=os.environ['GEMINI_API_KEY']
S=json.load(open('narr.json'))[ch]
text="Read this as a calm, confident male narrator with a clear Indian English accent, at a brisk, quick pace. Leave a clear pause of about one second between paragraphs:\n\n"+"\n\n".join(S)
body={"contents":[{"parts":[{"text":text}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Charon"}}}}}
req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",json.dumps(body).encode(),{"Content-Type":"application/json","x-goog-api-key":key})
import random,re
r=None
for attempt in range(40):
    try:
        r=json.load(urllib.request.urlopen(req,timeout=180))
        if "content" in r["candidates"][0]:
            break
        print("nocontent",json.dumps(r)[:200],flush=True); time.sleep(10+random.random()*10); continue
    except urllib.error.HTTPError as e:
        msg=e.read().decode()
        if e.code==429 and "PerDay" in msg:
            print("DAILY QUOTA",flush=True);sys.exit(2)
        m=re.search(r"retry in ([0-9.]+)s",msg)
        wait=(float(m.group(1)) if m else 30)+random.random()*20
        print("429 wait",int(wait),flush=True);time.sleep(wait)
else:
    sys.exit(1)
pcm=base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
w=wave.open(f"voice{ch}.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(pcm);w.close()
print("ok",len(pcm)/48000,"s")
