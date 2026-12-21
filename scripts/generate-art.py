#!/usr/bin/env python3
"""Génère les illustrations hors sprites via l'API d'images OpenAI.

- assets/icon-source.webp : original de l'icône d'application (déclinée par scripts/render-assets.mjs)
- art/keyart.webp : illustration de l'écran titre et de l'image de partage
Usage : python3 scripts/generate-art.py [icon|keyart ...]   Nécessite curl et Pillow.
"""
import base64, io, json, subprocess, sys
from PIL import Image

MODEL = "gpt-image-2.6-sunburst"
ART = {
    "icon": ("1024x1024", "assets/icon-source.webp", 92,
             "App icon artwork, full-bleed square, no rounded corners: a matte black hard-shell tactical carrying case seen "
             "from the front, closed, with a small embossed brushed-gold 3 by 3 square grid emblem in the center, rim lit with "
             "warm gold light against a very dark green-black background. The case and emblem stay well inside the central "
             "70 percent of the image. Clean, bold, readable at small sizes, premium game app icon. No text, no letters, no "
             "logo other than the grid emblem."),
    "keyart": ("1536x1024", "art/keyart.webp", 80,
               "Key art illustration for a tactical inventory packing game: top-down view of an open matte black hard-shell "
               "case on a dark worn metal workbench, its interior is a foam grid neatly packed with survival gear: a first-aid "
               "spray, a sprig of green medicinal herb, a vial of amber herbal mixture, a cyan access keycard, a glowing teal "
               "cryogenic sample canister, a tactical radio, a field battery, a ration pouch, composite armor plates. Moody "
               "low-key lighting, single warm gold overhead light, dark green-black palette, gritty realistic survival-horror "
               "atmosphere, cinematic. Empty dark area on the left third for a title. No text, no letters, no logos, no people."),
}

for name in sys.argv[1:] or ART:
    size, out, quality, prompt = ART[name]
    body = json.dumps({"model": MODEL, "prompt": prompt, "size": size, "quality": "high", "n": 1}).encode()
    res = subprocess.run(["curl", "-s", "--max-time", "400", "https://api.openai.com/v1/images/generations",
                          "-H", "Authorization: Bearer dummy", "-H", "Content-Type: application/json",
                          "--data-binary", "@-"], input=body, capture_output=True, check=True)
    data = json.loads(res.stdout)
    if "data" not in data:
        raise SystemExit(f"{name}: {data.get('error', data)}")
    Image.open(io.BytesIO(base64.b64decode(data["data"][0]["b64_json"]))).convert("RGB").save(out, "WEBP", quality=quality, method=6)
    print(f"{name}: {out}")
