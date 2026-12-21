#!/usr/bin/env python3
"""Génère via Meshy (text-to-image) les sprites refusés par la modération d'OpenAI.

Chaque planche réunit plusieurs objets sur fond blanc ; elle est découpée en sprites
détourés (sprites/<icone>.webp). Coût : 6 crédits Meshy par planche.
Usage : python3 scripts/generate-sheet-sprites.py [planche ...]   (planches : P, A, B, M, SG, C, PDW, AM, SUP, SC4, HOLO, GRIP, TUBE, MAG, LAS)
Nécessite curl, Pillow, NumPy et SciPy. L'authentification Meshy est fournie par l'environnement.
"""
import json, subprocess, sys, time, io
import numpy as np
from PIL import Image
from scipy import ndimage as nd

API = "https://api.meshy.ai/openapi/v1/text-to-image"
STYLE = ("Gritty realistic tactical survival video game render, muted olive, gunmetal and worn metal tones, "
         "soft top lighting, crisp silhouettes. Plain flat pure white background, objects well separated with "
         "wide empty white space between them, nothing touching or overlapping, no shadows, no text, no labels, "
         "no logo, no brand markings.")
# Planche -> (format, prompt, icônes dans l'ordre de lecture : lignes puis colonnes)
SHEETS = {
    "P": ("16:9", "Video game inventory item icon: a compact generic semi-automatic pistol, side view, muzzle pointing right, centered with margin.", ["pistol"]),
    "A": ("16:9", "Video game inventory sprite sheet, five items stacked vertically in five separate horizontal rows, each item in side view, "
          "muzzle or blade pointing right: row 1 a heavy large-frame revolver with long barrel; row 2 a long pump-action shotgun with wooden furniture; "
          "row 3 a long bolt-action hunting carbine with dark synthetic stock; row 4 a compact submachine gun with folding stock and straight magazine; "
          "row 5 a fixed-blade field knife with dark grip, lying horizontally.", ["magnum", "shotgun", "rifle", "smg", "knife"]),
    "B": ("1:1", "Video game inventory sprite sheet, four items arranged in a 2 by 2 grid: top left a small tan cardboard box of heavy revolver "
          "cartridges with open lid showing large brass rounds; top right a classic olive drab fragmentation hand grenade with lever and pull ring; "
          "bottom left a light grey cylindrical stun flash grenade with perforated body, pull ring and lever; bottom right a curved rectangular "
          "olive directional training mine on small folding legs.", ["magnumAmmo", "grenade", "flash", "mine"]),
    # Armes modernes et accessoires indépendants (une image par objet ; les variantes montées partagent l'image de l'arme)
    "M": ("16:9", "Video game inventory sprite sheet, two items stacked vertically in two separate horizontal rows, side view, muzzle pointing right: "
          "row 1 a modern semi-automatic marksman rifle with black polymer skeletonized thumbhole stock, long slim ventilated handguard, "
          "top rail with no optic, short 10-round magazine; row 2 the exact same rifle fitted with a long 4x telescopic sight on the rail.",
          ["marksman", "marksmanScoped"]),
    "SG": ("16:9", "Video game inventory item icon: a modern Italian-style dual-mode combat shotgun, black, perforated metal heat shield over "
           "the barrel, pump fore-end, pistol grip, folding metal stock folded over the top, side view, muzzle pointing right, centered with margin.",
           ["combatShotgun"]),
    "C": ("16:9", "Video game inventory sprite sheet, two items stacked vertically in two separate horizontal rows, side view, muzzle pointing right: "
          "row 1 a modern black tactical carbine with collapsible stock, free-float rail handguard, curved magazine, no optic, no grip; "
          "row 2 the exact same carbine fitted with a compact holographic red dot sight on top and a vertical foregrip under the handguard.",
          ["carbine", "carbineKitted"]),
    "PDW": ("16:9", "Video game inventory item icon: a compact futuristic bullpup personal defense weapon, black polymer, horizontal translucent "
            "magazine on top, integrated thumbhole trigger guard, side view, muzzle pointing right, centered with margin.", ["pdw"]),
    "AM": ("16:9", "Video game inventory sprite sheet, two items side by side with wide space between: left a small olive green cardboard box "
           "of slim brass rifle cartridges with open lid; right a small dark grey plastic box of short pointed bottleneck cartridges with open lid.",
           ["ammo556", "ammo57"]),
    "SUP": ("16:9", "Video game inventory item icon: a matte black cylindrical pistol suppressor, side view, horizontal, centered with margin.", ["suppressor"]),
    "SC4": ("16:9", "Video game inventory item icon: a long black 4x rifle telescopic sight with two mounting rings, side view, horizontal, centered with margin.", ["scope4"]),
    "HOLO": ("1:1", "Video game inventory item icon: a compact black holographic red dot weapon sight with rectangular glass window, three-quarter view, centered with margin.", ["holo"]),
    "GRIP": ("1:1", "Video game inventory item icon: a black polymer vertical foregrip with rail clamp, side view, upright, centered with margin.", ["foregrip"]),
    "TUBE": ("16:9", "Video game inventory item icon: a long slim black shotgun magazine extension tube with a small barrel clamp bracket near one end and a sling loop on the end cap, thinner than a suppressor, side view, horizontal, centered with margin.", ["tubeExt"]),
    "MAG": ("1:1", "Video game inventory item icon: a long straight black extended submachine gun magazine, side view, upright, centered with margin.", ["extMag"]),
    "LAS": ("1:1", "Video game inventory item icon: a compact black tactical laser aiming module with rail clamp and small lens, three-quarter view, isolated on pure white, centered with margin.", ["laser"]),
}

def curl(*args, data=None):
    out = subprocess.run(["curl", "-s", "--max-time", "120", *args], input=data, capture_output=True, check=True).stdout
    return out

def generate(aspect, prompt):
    body = json.dumps({"ai_model": "nano-banana-2", "aspect_ratio": aspect, "prompt": f"{prompt} {STYLE}"}).encode()
    task = json.loads(curl("-X", "POST", API, "-H", "Content-Type: application/json", "--data-binary", "@-", data=body))["result"]
    while True:
        info = json.loads(curl(f"{API}/{task}"))
        if info["status"] in ("SUCCEEDED", "FAILED", "CANCELED"):
            break
        time.sleep(5)
    if info["status"] != "SUCCEEDED":
        raise SystemExit(f"{task}: {info['status']} {info.get('task_error')}")
    return Image.open(io.BytesIO(curl(info["image_urls"][0]))).convert("RGB")

def cut(image, count):
    """Détoure le fond blanc et renvoie les `count` objets dans l'ordre de lecture."""
    im = np.array(image).astype(int)
    low, spread = im.min(axis=2), im.max(axis=2) - im.min(axis=2)
    labels, _ = nd.label((low > 205) & (spread < 18))
    border = set(np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))) - {0}
    bg = np.isin(labels, list(border))
    holes, _ = nd.label((low > 228) & (spread < 12) & ~bg)  # trous fermés : crosse, pontet…
    sizes = nd.sum(np.ones_like(holes), holes, range(1, holes.max() + 1))
    bg |= np.isin(holes, [i + 1 for i, size in enumerate(sizes) if size > 600])
    fg = nd.binary_opening(~bg, iterations=1)
    comps, _ = nd.label(nd.binary_dilation(fg, iterations=6))
    objs = sorted(((i + 1, s) for i, s in enumerate(nd.find_objects(comps))),
                  key=lambda o: -(o[1][0].stop - o[1][0].start) * (o[1][1].stop - o[1][1].start))[:count]
    objs.sort(key=lambda o: (o[1][0].start // 60, o[1][1].start))
    for cid, (ys, xs) in objs:
        alpha = (nd.gaussian_filter((fg & (comps == cid)).astype(float), 0.7) * 255).clip(0, 255)
        yield Image.fromarray(np.dstack([im, alpha]).astype(np.uint8)[ys, xs], "RGBA")

# La carabine de la planche A est dessinée avec sa lunette : elle sert de visuel « lunette OX-2 montée »
# (rifleScoped) et la carabine nue (rifle) s'obtient en effaçant la lunette au-dessus du boîtier.
# Zone (y max, x min, x max) en pixels de la planche découpée : à réajuster après une régénération.
RIFLE_SCOPE_ERASE = (58, 250, 560)

def save(icon, sprite):
    sprite = sprite.crop(sprite.getchannel("A").point(lambda a: 255 if a > 24 else 0).getbbox())
    sprite.thumbnail((512, 512), Image.LANCZOS)
    sprite.save(f"sprites/{icon}.webp", "WEBP", quality=86, method=6)
    print(f"{icon}: {sprite.size}")

if __name__ == "__main__":
    for key in sys.argv[1:] or SHEETS:
        aspect, prompt, icons = SHEETS[key]
        sheet = generate(aspect, prompt)
        sheet.save(f"/tmp/sheet-{key}.png")
        sprites = list(cut(sheet, len(icons)))
        if len(sprites) != len(icons):
            raise SystemExit(f"Planche {key} : {len(sprites)} objets détectés, {len(icons)} attendus")
        for icon, sprite in zip(icons, sprites):
            if icon == "rifle":
                save("rifleScoped", sprite)
                pixels = np.array(sprite)
                y, x0, x1 = RIFLE_SCOPE_ERASE
                pixels[:y, x0:x1, 3] = 0
                sprite = Image.fromarray(pixels, "RGBA")
            save(icon, sprite)
