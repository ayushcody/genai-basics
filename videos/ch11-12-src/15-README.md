# Chapter explainer videos: source (Ch 11 and 12)

How the Ch 11 and Ch 12 videos were made. Same recipe can be reused for other chapters.

- `narr.json`: narration, one string per scene (6 scenes per chapter), written from the chapter text only.
- `tts.py`: one Gemini TTS request per chapter (`gemini-2.5-flash-tts`, voice Charon) with an instruction for a calm male narrator with a clear Indian English accent at a brisk pace. Reads the key from the `GEMINI_API_KEY` environment variable. Free tier is about 3 requests per minute and a small daily cap, so the script retries on 429. Usage: `GEMINI_API_KEY=... python3 tts.py 11`.
- `timing.py`: finds scene and caption boundaries by snapping a proportional estimate to the quietest audio near each sentence end. Writes `timing.json`.
- `index.html`: all scenes in three.js (light Swiss style: off-white floor, black and red `#E8261A`, Helvetica, text chips as 3D boxes, one function per scene). `window.draw(chapter, seconds)` renders one frame and the caption overlay.
- `render.js`: puppeteer-core plus headless Chrome (software WebGL) screenshots frames at 15 fps, 960x540, resumable. `node render.js 11 8800 100000` (chapter, port, time budget in ms).
- Encode: `ffmpeg -framerate 15 -i f11/%05d.jpg -i voice11.wav ... -c:v libx264 -crf 24 -pix_fmt yuv420p -c:a aac` with a very quiet sine bed mixed under the voice.

Setup: `npm i three puppeteer-core`, Chrome at `/usr/bin/google-chrome`, serve the folder with `python3 -m http.server`.
