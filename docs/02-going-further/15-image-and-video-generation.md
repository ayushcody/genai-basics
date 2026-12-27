# 15. Image and video generation

Chapter 13 covered models that read images and audio. This chapter is about models that make them: you describe what you want, and the model produces a picture or a short clip. The machinery is different, but the working habits are the ones you already know: iterate, change one thing at a time, and check the output instead of trusting it.

## How image generation works

Most modern image models are **diffusion models** (or close relatives called flow models). Training teaches the model to take a noisy image and remove a little of the noise. Generation runs that in reverse:

1. Start from pure random noise.
2. The model predicts a slightly cleaner image, guided by your prompt.
3. Repeat for a fixed number of steps until the picture is sharp.

Two details explain most of what you see in practice:

- **The model works in a latent space.** It does not denoise pixels directly. An encoder compresses images into a much smaller grid of numbers (the latent), the model works there, and a decoder turns the result back into pixels. This is why generation is fast enough to be useful, and why small details like hands and text sometimes come out warped: fine detail is exactly what the compression throws away.
- **The prompt steers every step.** The text is turned into an embedding (chapter 9) and the model conditions each denoising step on it. Vague prompt, vague picture.

You do not need to build any of this. You need to know what the knobs mean:

| Knob | What it changes |
| --- | --- |
| Steps | More denoising steps: finer detail, slower, and past a point no visible gain |
| Guidance scale | How hard the model follows the prompt. Too low ignores you; too high gives harsh, overcooked images |
| Seed | The starting noise. Hold the seed, model and settings fixed while you change one thing, and runs stay close enough to compare what that change did |
| Size / aspect | The latent grid shape. Generate close to your target size; upscaling later adds no real detail |

## Prompting for images

An LLM prompt is a conversation. An image prompt is closer to a shot list. The parts that do the work:

- **Subject**: what is in the frame, one clear subject first.
- **Setting**: where it is, the time of day, the background.
- **Style**: photo, watercolor, flat vector, 3D render. Naming a medium does more than adjectives.
- **Lighting and camera**: "soft window light", "overhead shot", "35mm portrait". These are the strongest single upgrade to most prompts.
- **Negative prompt**: many tools let you list what to leave out ("no text, no watermark, no extra fingers").

Compare "a nice picture of a robot" with "a small warehouse robot scanning shelves, side view, flat vector illustration, two colors, clean white background". The second gives the model a decision on every knob instead of leaving each one to chance.

Iterate the way chapter 5 taught you: change one part at a time and keep the seed fixed, so you can see what each word does. `examples/02-going-further/prompt_spec.py` builds prompts from these parts, flags vague ones, and generates one-knob-at-a-time variants for you.

## Editing instead of regenerating

Most real work is not one-shot generation:

- **Image-to-image**: start from an existing image plus a prompt. A strength knob decides how much changes. Low strength retouches; high strength reimagines.
- **Inpainting**: mask the region you want changed and describe the replacement. The rest of the image stays fixed. This is how you fix the warped hand instead of rolling the dice again.
- **Reference images**: give the model a face, product or style to stay consistent with. This is how teams keep a character or a product identical across fifty images.

Notice the pattern: each of these narrows what the model is allowed to change. Good image work is mostly about constraining the model, not about finding magic words.

## Video generation

Video models generate a short clip, usually a few seconds, from a prompt and sometimes a starting frame. Everything above applies, plus two problems of its own:

- **Temporal consistency**: each frame must agree with the last. When it fails, objects morph, faces drift, and hands appear and vanish. Shorter clips and slower motion fail less.
- **Cost and time**: a few seconds of video can cost as much as hundreds of images and take minutes to render. Prototype with stills. Only pay for video once the still version of the shot looks right.

Storyboards first, clips second: generate one still per shot, check them, then animate the keepers. This is also how the explainer videos for this course were made.

## Misuse and disclosure

The same tools make deepfakes cheap, so two rules matter:

1. **Do not make fake media of real people without their consent**, and do not pass generated media off as real footage. Many jurisdictions now have laws against non-consensual deepfakes, separate from any platform's rules.
2. **Disclose generated media when you publish it.** Some tools embed provenance metadata (C2PA) that records how the media was made. Prefer tools that add it, and keep it intact.

Chapter 12's principle applies here too: capability is not permission.

## Key takeaways

- Image models denoise random noise into a picture inside a compressed latent space; the prompt steers every step.
- Prompt like a shot list: subject, setting, style, lighting, camera, negatives. Change one knob at a time with a fixed seed.
- Prefer editing (image-to-image, inpainting, references) over regenerating: constrain what the model may change.
- Video adds temporal consistency problems and real cost. Prototype in stills.
- No fake media of real people without consent; disclose generated media when you publish.
