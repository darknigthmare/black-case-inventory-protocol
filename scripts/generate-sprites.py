#!/usr/bin/env python3
"""Génère les sprites raster des objets via l'API d'images OpenAI.

Usage : python3 scripts/generate-sprites.py [icone ...]
Sans argument, génère les sprites absents de sprites/. Nécessite curl et Pillow.
"""
import base64, io, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

MODEL = "gpt-image-2.6-sunburst"
OUT = "sprites"
STYLE = ("Game inventory sprite of a single object, centered with generous empty margin around it. "
         "Style: gritty realistic tactical survival game item render, muted military olive, gunmetal and worn "
         "metal tones, soft top lighting, crisp silhouette readable at small size on a dark grid. "
         "Isolated object on a fully transparent background, no ground shadow, no frame, no text, no letters, "
         "no numbers, no logo, no brand markings.")
L, P, S = "1536x1024", "1024x1536", "1024x1024"
SPRITES = {
    "pistol": (L, "a compact generic semi-automatic pistol, side view, muzzle pointing right"),
    "magnum": (L, "a heavy large-frame revolver with long barrel and visible cylinder, side view, muzzle pointing right"),
    "shotgun": (L, "a long pump-action shotgun with wooden furniture, side view, muzzle pointing right, very elongated horizontal composition"),
    "rifle": (L, "a long bolt-action hunting carbine with a dark synthetic stock, side view, muzzle pointing right, very elongated horizontal composition"),
    "smg": (L, "a compact submachine gun with folding stock and straight magazine, side view, muzzle pointing right"),
    "knife": (L, "a fixed-blade field combat knife with dark grip, lying horizontally, blade pointing right, very elongated horizontal composition"),
    "ammo": (L, "a small olive cardboard box of pistol cartridges, open lid showing brass rounds, wide flat box"),
    "shells": (L, "a small red cardboard box of shotgun shells, open lid showing red plastic shells with brass bases, wide flat box"),
    "ammoLong": (L, "a small green ammunition box of long rifle cartridges, open lid showing pointed brass rifle rounds, wide flat box"),
    "magnumAmmo": (L, "a small tan box of heavy revolver cartridges, open lid showing large brass rounds seen from the top, wide flat box"),
    "herb": (P, "a freshly cut sprig of green medicinal plant with broad leaves, tied at the stem with twine, upright vertical composition"),
    "catalyst": (P, "a cut sprig of plant with dark stem and clusters of glossy deep red berries, tied at the stem with twine, upright vertical composition"),
    "mixedHerb": (P, "a small glass vial with cork stopper filled with a glowing amber-green herbal mixture, leaves inside, upright vertical composition"),
    "spray": (P, "a tall white first-aid spray canister with a plain green cross label and nozzle cap, upright vertical composition"),
    "ration": (S, "a compact vacuum-sealed military food ration pouch, olive and khaki"),
    "grenade": (S, "a classic fragmentation hand grenade with lever and pull ring, olive drab"),
    "flash": (S, "a cylindrical stun flash grenade with perforated body, pull ring and lever, light grey"),
    "mine": (L, "a curved rectangular directional anti-personnel mine on small folding legs, olive drab, no text"),
    "scope": (L, "a compact rifle telescopic scope with lens caps, side view, horizontal"),
    "armor": (L, "a set of two grey composite ballistic armor plates stacked slightly offset, three-quarter view"),
    "battery": (S, "a heavy rugged teal-grey field battery pack with two terminals and carry handle"),
    "keycard": (L, "a blank cyan security access keycard with a chip and magnetic stripe, slightly angled, no text"),
    "relic": (S, "a sealed hexagonal sci-fi containment module, dark metal with violet glowing seams and clamps"),
    "sample": (P, "a cryogenic sample canister, reinforced glass cylinder with metal caps, frosted interior glowing teal, upright vertical composition"),
    "radio": (S, "a rugged military handheld tactical radio with antenna, dials and speaker grille, olive"),
    "antenna": (P, "a telescopic long-range radio relay antenna with a threaded base connector and coiled cable, upright vertical composition"),
    "coolant": (S, "a small pressurized cryogenic coolant cartridge, frosted steel cylinder with a teal glowing gauge window and valve"),
    "straps": (L, "a pair of folded olive nylon carrying straps with black buckles and metal clips, horizontal composition"),
    "powerCell": (S, "a compact rugged spare power cell module, teal-grey casing with connector pins and a small charge indicator"),
    "toolkit": (L, "a closed rugged rust-orange metal technician toolbox with handle and latches"),
}

def generate(name):
    size, subject = SPRITES[name]
    body = json.dumps({"model": MODEL, "prompt": f"{STYLE} Subject: {subject}.", "size": size,
                       "background": "transparent", "quality": "medium", "n": 1})
    res = subprocess.run(["curl", "-s", "--max-time", "300", "https://api.openai.com/v1/images/generations",
                          "-H", "Authorization: Bearer dummy", "-H", "Content-Type: application/json",
                          "--data-binary", "@-"], input=body.encode(), capture_output=True, check=True)
    data = json.loads(res.stdout)
    if "data" not in data:
        return f"{name}: ÉCHEC {data.get('error', data)}"
    img = Image.open(io.BytesIO(base64.b64decode(data["data"][0]["b64_json"]))).convert("RGBA")
    alpha = img.getchannel("A").point(lambda a: 255 if a > 24 else 0)
    img = img.crop(alpha.getbbox())  # rogne au contenu opaque
    img.thumbnail((512, 512), Image.LANCZOS)
    img.save(f"{OUT}/{name}.webp", "WEBP", quality=86, method=6)
    return f"{name}: {img.size}"

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[1:] or [n for n in SPRITES if not os.path.exists(f"{OUT}/{n}.webp")]
    with ThreadPoolExecutor(6) as pool:
        for line in pool.map(generate, names):
            print(line, flush=True)
