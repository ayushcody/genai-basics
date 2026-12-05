import json,sys,base64,urllib.request,urllib.error,wave,os,time
sys.path.insert(0,'.');from scripts import CH5,CH6
ch=sys.argv[1];S={'5':CH5,'6':CH6}[ch]
key=open(os.environ['KEY_FILE']).read().strip()
out=f"vo{ch}.wav"
STYLE="Narrate the following in a clear Indian English accent, as a confident young male Indian tech educator. Quick, energetic pace, crisp articulation, natural Indian English intonation. Leave a brief pause between paragraphs. Text:\n\n"
text=STYLE+"\n\n".join(S)
body={"contents":[{"parts":[{"text":text}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Charon"}}}}}
for attempt in range(5):
    req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent",json.dumps(body).encode(),{"Content-Type":"application/json","x-goog-api-key":key})
    try:
        d=json.load(urllib.request.urlopen(req,timeout=180));break
    except urllib.error.HTTPError as e:
        print("HTTP",e.code,e.read()[:300]);
        if e.code==429: time.sleep(45*(attempt+1)); continue
        sys.exit(1)
else: sys.exit(2)
pcm=base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
w=wave.open(out,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(pcm);w.close()
print("ok",len(pcm)/48000,"s")
