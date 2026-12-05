# Chapter 5 video: evaluation and safety

Output: `ch05-evaluation-and-safety.mp4` (1280x720, 15 fps, about 90 s).

How it is made (same recipe for chapter 6):
- Scenes: `scenes.html` draws 6 real-3D scenes with Three.js in headless Chrome (SwiftShader). Call `window.draw(chapter, scene, t, caption)`.
- Look: Swiss style. Red #E8261A, black #141414, off-white #F4F2EC. Helvetica. Caption bar at the bottom, tag top-left, counter top-right.
- Voice: `tts.py` makes one Gemini TTS request per chapter (voice Charon, with an Indian English male, quick-pace instruction in the prompt). Set `KEY_FILE` to a file holding the API key. Do not commit keys.
- Timing: `plan.py` splits the narration into phrases, spreads them over the speech by character count, and snaps each cut to the nearest quiet moment. Output is `timing.json`.
- Render: `render.mjs` (needs three and puppeteer-core, served on port 8766 by `python3 -m http.server`); `run.sh` wraps one chunk.
- Mux: `mux.sh` encodes frames, adds the voice and a light synthetic bed with ffmpeg.
- Narration text: `narration.py`.
