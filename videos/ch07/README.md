# Chapter 7 video: Glossary and resources

Source for docs/01-foundations/07-glossary-and-resources.md. Drive copy: https://drive.google.com/file/d/16KE_JuImNGczf-kn6dlN2q7SL5MIO5s3/view

## How this video was made

Pipeline (one chapter, six scenes, about 2 minutes):

1. `scripts.py`: narration text, one string per scene (`CH7`, `CH8`).
2. `tts.py N`: ONE Gemini TTS request per chapter (`gemini-2.5-flash-preview-tts`, voice `Charon`). The prompt asks for a male Indian English narrator, quick and clear pace, short pause between scene paragraphs. Set `GEMINI_API_KEY` in the environment. Output `voN.wav` (24 kHz mono). One request per chapter keeps the free-tier quota (about 10 per day per key) usable.
3. `align.py N`: finds the pauses in the audio with ffmpeg `silencedetect`, snaps the five scene cuts to the pauses nearest the character-proportional guess, and splits each scene narration into timed captions. Writes `tmN.json`.
4. `anim.html` (built by `build.py` from `head.html` + `scenes.js`): three.js scene per chapter and scene number, drawn as `window.draw(chapter, scene, t, caption)`. Real 3D, no flat slides. Everything is built from the same components: chips (text on a box, cached canvas textures), tubes, glass boxes, steel and ink materials.
5. `render.mjs N`: puppeteer-core + headless Chrome with SwiftShader (software GL), 1280x720, 20 fps, JPEG frames, resumable (skips frames that exist).
6. `mux.sh N NAME`: ffmpeg frames + wav to H.264/AAC MP4.

## Style

- Swiss motion graphics look: cream background `#F4F2EC`, ink `#141414`, red `#E8261A`, greys `#555`, `#777`, `#b8bcc2`.
- Helvetica/Arial bold labels on chips; chip text auto-shrinks to fit.
- HUD: top-left `GENAI BASICS / CH n / TAG`, top-right `0s / 06`, bottom caption on a cream strip, 30 px, weight 800.
- Camera: perspective fov 36, slow lerp between two positions per scene, pulled back 7 to 8 units so labels stay inside the frame.
- Check first and last frame of every scene for clipped labels before rendering the whole chapter.
