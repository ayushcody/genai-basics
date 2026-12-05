import json,sys,base64,urllib.request,urllib.error,wave,os,time
key=os.environ['GEMINI_API_KEY']
ch=sys.argv[1]; S=json.load(open(f's{ch}.json'))
txt=" ".join(S)
style="Read this as a male narrator with a natural Indian English accent, confident, brisk and energetic pace, clear diction, short natural pauses between sentences: "
body={"contents":[{"parts":[{"text":style+txt}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Charon"}}}}}
for a in range(6):
    req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent",json.dumps(body).encode(),{"Content-Type":"application/json","x-goog-api-key":key})
    try:
        r=json.load(urllib.request.urlopen(req,timeout=180));break
    except urllib.error.HTTPError as e:
        print(e.code,e.read()[:300]);
        if e.code in(429,500,503):time.sleep(45*(a+1));continue
        sys.exit(1)
d=base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data'])
w=wave.open(f'vo{ch}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(d);w.close();print('ok',len(d)/48000)
