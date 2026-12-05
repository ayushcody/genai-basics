# genai-basics explainer videos: style and pipeline

One video per chapter, about 2 minutes, 6 scenes, 1280x720, 15 fps.

## Look
- Swiss motion graphics, but in real 3D (three.js), not slides. Full-frame scenes, a camera move in every scene, real components (conveyors, gates, vector clouds, robot arm, cores), not labeled boxes.
- Palette: paper #F4F2EC, floor #E9E6DD, ink #141414, red #E8261A, greys #555555 / #777777, off-white #f7f5ef, steel #b8bcc2.
- Font: Helvetica/Arial bold. Top-left header "GENAI BASICS / CH n / SCENE TAG" (14px, letter-spaced, tag in red), top-right "0n / 06" in red, bottom caption 30px weight 800 on a paper-colored box.
- Light: hemisphere light, one shadowing directional light (1024 map), a warm red point light as rim. ACES tone mapping, fog 22..60.
- Components: label "chips" (box with a text face, see chip() in head.html), red icosahedron "model core" with a black wireframe shell, steel gates for validators, glass boxes (opacity .2) for containers, torus tracks for loops.
- Labels must stay in frame: fit() in head.html pulls the camera back until every label corner is inside the frame (and above the caption band). tex() auto-shrinks label text to fit its face. Keep label text short.

## Voice
- Gemini TTS model gemini-2.5-flash-preview-tts, voice Charon, with this style prefix (Indian-English male narrator, quick): see STYLE in videos/tools/tts.py. One request per scene.
- Free tier limits per key: 3 requests per minute, 10 per day. Rotate keys on a 429 (tts.py does this). Some phrasings return finishReason OTHER with no audio: reword that scene and retry.
- Scene video length = narration length + 1.2 s. Narration starts 0.6 s into each scene, then 0.6 s of tail padding. Background: a quiet generated sine pulse bed at volume 0.07, limited.
- Captions: narration split at punctuation into phrases (mk.py), timed by character share of the clip.

## Pipeline (see videos/tools)
1. Write the 6 narration strings in sN.json. Generate audio: KEYFILES="file1 file2" KOFF=n python3 tts.py sN.json outdir i   for i in 0..5
2. python3 mk.py sN.json outdir   (dur.json, caps.json)
3. Write scene bodies in scN.js (if(n==k){tag=...; ...; cam.position.set(...); cam.lookAt(...)}) and python3 build.py N scN.js to make animN.html (needs npm i three puppeteer-core in the same folder).
4. Serve the folder (python3 -m http.server 8765) and render: OUT=/tmp/vidN/fr DUR=... CAPS=... PAGE=animN.html LIM=100 node render.mjs 15. It resumes; rerun until it prints done (rr.sh wraps this). About 170-300 frames per 100 s on one CPU.
5. assemble.sh N makes hq.mp4 (x264 crf 21) and wa.mp4 (960px crf 27).
6. Check frames by eye: labels complete, caption readable, audio length equals video length.

No API keys are stored in this repo.
