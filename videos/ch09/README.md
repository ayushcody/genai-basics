# Ch 9 and 10 explainer videos (3D, Swiss style)

Render: three.js scenes in headless Chrome (swiftshader), one JPEG per frame at 15 fps, 1280x720.
Voice: Gemini TTS (gemini-2.5-flash-preview-tts), voice Charon, one request per chapter, prompt asks for a male Indian English narrator, brisk pace. Key comes from the GEMINI_API_KEY environment variable.
Palette: background #F4F2EC, ink #141414, red #E8261A. Text chips are canvas textures on boxes. Captions are sentence level, timed by character share of the audio.

Steps per chapter N (9 or 10), run in this folder with npm i three puppeteer-core:
1. GEMINI_API_KEY=... python3 tts.py N   (reads sN.json, writes voN.wav)
2. python3 plan.py N                      (writes planN.json: scene and caption timing)
3. python3 -m http.server 8766 & node render.mjs N 0 99999   (frames into frN/)
4. python3 snap.py N                      (snaps scene cuts to audio pauses, muxes the MP4)
Scene definitions are in anim.html (SC['9_1'] ... SC['10_5']). Scene timing is split by script length, then cuts are snapped to the nearest pause within 2.5 s.
