"""Build and critique image prompts: the shot-list method from chapter 15.

An image prompt works best as a shot list: subject, setting, style,
lighting, camera, negatives. build_prompt() assembles the parts,
specificity() flags vague prompts, and variants() changes one knob at
a time so you can see what each word does (keep the seed fixed).

Runs offline: no model calls anywhere in this file.
"""

PARTS = ("subject", "setting", "style", "lighting", "camera")

STYLE_WORDS = {
    "photo", "photograph", "watercolor", "oil painting", "vector", "illustration",
    "3d render", "render", "pixel art", "sketch", "anime", "isometric", "clay",
    "line art", "collage", "blueprint", "infographic",
}

LIGHT_CAMERA_HINTS = {
    "light", "lit", "lighting", "shadow", "golden hour", "shot", "view",
    "lens", "mm", "close-up", "closeup", "overhead", "portrait", "wide angle",
    "macro", "aerial",
}

VAGUE_ADJECTIVES = {
    "nice", "good", "beautiful", "pretty", "cool", "awesome", "amazing",
    "great", "lovely", "epic",
}


def build_prompt(spec):
    """Assemble a prompt from shot-list parts. Unknown keys are ignored."""
    parts = [spec[k].strip() for k in PARTS if spec.get(k) and spec[k].strip()]
    prompt = ", ".join(parts)
    negatives = [n.strip() for n in spec.get("negative", []) if n.strip()]
    if negatives:
        prompt += (", " if prompt else "") + ", ".join(f"no {n}" for n in negatives)
    return prompt


def specificity(prompt):
    """Return a list of problems. An empty list means the prompt is specific enough."""
    problems = []
    words = prompt.lower().split()
    if not words:
        return ["empty prompt"]
    if len(words) < 8:
        problems.append("very short: add a setting, a style, or lighting")
    vague = sorted(VAGUE_ADJECTIVES & {w.strip(".,!") for w in words})
    if vague:
        problems.append(
            f"vague adjective(s): {', '.join(vague)}; name a style, light or material instead"
        )
    if not any(s in prompt.lower() for s in STYLE_WORDS):
        problems.append("no medium or style named (photo, watercolor, flat vector, 3D render, ...)")
    if not any(s in prompt.lower() for s in LIGHT_CAMERA_HINTS):
        problems.append("no lighting or camera direction (soft window light, overhead shot, ...)")
    return problems


def variants(spec, alternatives):
    """Yield (label, prompt) pairs that change one part at a time.

    alternatives maps a part name to a list of replacement values, e.g.
    {"lighting": ["dramatic rim light", "overcast daylight"]}.
    """
    yield ("base", build_prompt(spec))
    for part, options in alternatives.items():
        if part not in PARTS:
            raise ValueError(f"unknown part: {part!r} (use one of {', '.join(PARTS)})")
        for value in options:
            changed = dict(spec, **{part: value})
            yield (f"{part}={value}", build_prompt(changed))


if __name__ == "__main__":
    spec = {
        "subject": "a small warehouse robot scanning shelves",
        "setting": "clean white background",
        "style": "flat vector illustration, two colors",
        "lighting": "soft even light",
        "camera": "side view",
        "negative": ["text", "watermark"],
    }
    base = build_prompt(spec)
    print("BASE:", base)
    print("problems:", specificity(base) or "none")
    print("problems with 'a nice picture of a robot':")
    for p in specificity("a nice picture of a robot"):
        print(" -", p)
    print("\nONE KNOB AT A TIME (keep the seed fixed):")
    for label, prompt in variants(spec, {"lighting": ["dramatic rim light"], "camera": ["overhead shot"]}):
        print(f"  {label}: {prompt}")
