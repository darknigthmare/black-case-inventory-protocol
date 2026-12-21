#!/usr/bin/env python3
"""Génère les illustrations hors sprites via l'API d'images OpenAI.

- assets/icon-source.webp : original de l'icône d'application (déclinée par scripts/render-assets.mjs)
- art/keyart.webp : illustration de l'écran titre et de l'image de partage
- art/emblem.webp, art/seal.webp : emblème du jeu et sceau de rang (fond transparent)
- art/contracts/<id>.webp : illustration de chaque contrat
- art/textures/<nom>.webp : grain d'écran, mousse de mallette, acier du coffre, coque et sol des cadres
- art/ui/<nom>.webp : pictogrammes d'interface, générés en une planche 4 × 4 puis découpés
- art/manual/<nom>.webp : pictogrammes du manuel, planche 4 × 2 découpée
Usage : python3 scripts/generate-art.py [nom ...]   Sans argument : les images absentes.
Nécessite curl, Pillow, NumPy et SciPy.
"""
import base64, io, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as nd

MODEL = "gpt-image-2.6-sunburst"
SCENE = ("Moody cinematic environment illustration for a tactical survival game contract card, low-key lighting, "
         "dark green-black palette with a single warm gold accent light, gritty realistic, wide shot. "
         "No people, no weapons, no text, no letters, no logos. Scene: ")
# nom -> (taille, fichier, qualité WebP, largeur max, transparent, prompt)
ART = {
    "icon": ("1024x1024", "assets/icon-source.webp", 92, None, False,
             "App icon artwork, full-bleed square, no rounded corners: a matte black hard-shell tactical carrying case seen "
             "from the front, closed, with a small embossed brushed-gold 3 by 3 square grid emblem in the center, rim lit with "
             "warm gold light against a very dark green-black background. The case and emblem stay well inside the central "
             "70 percent of the image. Clean, bold, readable at small sizes, premium game app icon. No text, no letters, no "
             "logo other than the grid emblem."),
    "keyart": ("1536x1024", "art/keyart.webp", 80, None, False,
               "Key art illustration for a tactical inventory packing game: top-down view of an open matte black hard-shell "
               "case on a dark worn metal workbench, its interior is a foam grid neatly packed with survival gear: a first-aid "
               "spray, a sprig of green medicinal herb, a vial of amber herbal mixture, a cyan access keycard, a glowing teal "
               "cryogenic sample canister, a tactical radio, a field battery, a ration pouch, composite armor plates. Moody "
               "low-key lighting, single warm gold overhead light, dark green-black palette, gritty realistic survival-horror "
               "atmosphere, cinematic. Empty dark area on the left third for a title. No text, no letters, no logos, no people."),
    "emblem": ("1024x1024", "art/emblem.webp", 90, 256, True,
               "Game logo emblem only: a 3 by 3 grid of small square tiles rotated 45 degrees into a diamond, made of brushed "
               "and slightly worn gold metal with bevelled edges, the center tile solid and glowing softly, the eight outer "
               "tiles are open square frames. Centered, front view, isolated on a fully transparent background. No text, "
               "no letters, no extra shapes."),
    "seal": ("1024x1024", "art/seal.webp", 88, 256, True,
             "A blank circular embossed brass inspection seal stamp, worn gold metal medallion with a notched outer rim and a "
             "raised ring, the center is a smooth empty flat disc with no symbol. Front view, centered, isolated on a fully "
             "transparent background. No text, no letters, no numbers, no symbols."),
}
CONTRACTS = {
    "protocol-01": "a quiet military supply checkpoint room, a steel table with an open empty black case next to a storage locker, inspection lamp",
    "protocol-02": "a long dim concrete service corridor marked with a large painted letter-free stripe, flickering ceiling lights, crates along the walls",
    "protocol-03": "a high observation post at dusk overlooking a foggy forested valley, a tripod-mounted pair of binoculars at the window",
    "protocol-04": "a field infirmary corner, a cot with a stained blanket, scattered medical supplies and bandages under a hanging lamp",
    "protocol-05": "an overcrowded storage room with stacked shelves and crates filled to the ceiling, narrow passage, dust in the light",
    "protocol-06": "a secure vault with a hexagonal sealed containment module glowing faint violet on a pedestal, heavy blast door",
    "protocol-07": "a technician workbench with precision optical lenses, small tools, magnifier lamp and calibration charts",
    "protocol-08": "a rain-soaked loading dock at night with a single armored van, empty pallets and safety markings on the ground",
    "protocol-09": "a large armory-style equipment cage room with two heavy locked hard cases on a floor, wire mesh walls",
    "protocol-10": "a cold laboratory with frosted cryogenic storage tanks emitting teal light and drifting cold vapor",
    "protocol-11": "a red emergency-lit industrial zone with warning beacons, hazard barriers and smoke, extraction helipad in the distance",
    "protocol-12": "a pitch-black underground command bunker with a single gold lamp over a black hard-shell case on a metal table",
    "protocol-13": "a modern high-tech outfitting bay with open black hard cases with precision-cut grey foam inserts on a steel bench, wall lockers with rail-mount accessory pouches, cold white LED strips and one gold work lamp",
    "random": "a dark warehouse aisle with many identical unmarked crates and a single swinging gold lamp, sense of chance",
    "sandbox": "a calm spacious workshop with a large open empty foam-grid case on a workbench, neat tool wall, warm light",
}
UI_ICONS = ["help", "sound", "mute", "fullscreen", "scan", "rotate", "transfer", "load",
            "heal", "attach", "contracts", "undo", "autosort", "reset", "validate", "close"]
ART["ui"] = ("1024x1024", None, 90, None, True,
             "A user interface icon sheet: 16 simple bold line icons arranged in a strict 4 by 4 grid, each icon centered in its "
             "own equal square cell with generous empty space around it, no cell borders. All icons drawn as clean thick rounded "
             "strokes in solid flat warm gold color, consistent stroke width, tactical military HUD style, no shading, no gradient, "
             "no text, no letters, no numbers. Fully transparent background. "
             "Row 1 left to right: a question mark; a musical note; a speaker with a cross (muted); four corner brackets (fullscreen). "
             "Row 2: a crosshair reticle (scan target); a circular clockwise arrow (rotate); two horizontal arrows pointing opposite "
             "ways (swap); a plus sign. Row 3: a medical cross; a plug connector (attach); a clipboard list (contracts); a curved "
             "arrow turning back left (undo). Row 4: a 3 by 3 grid of small squares (auto arrange); a circular counter-clockwise "
             "arrow with a dot center (reset); a check mark; a diagonal cross (close).")

MANUAL_ICONS = ["move", "rotate", "transfer", "optimize", "validate", "mobile", "score", "save"]
ART["manual"] = ("1536x1024", None, 90, None, True,
                 "A field manual pictogram sheet: 8 simple bold line icons arranged in a strict grid of 4 columns and 2 rows, "
                 "each icon centered in its own equal square cell with generous empty space around it, no cell borders. All icons "
                 "drawn as clean thick rounded strokes in solid flat warm gold color, consistent stroke width, tactical military "
                 "HUD style, no shading, no gradient, no text, no letters, no numbers. Fully transparent background. "
                 "Row 1 left to right: a pointing hand dragging a small square block onto a grid; a rectangle block with a "
                 "curved rotation arrow around it; a block moving between two side-by-side grids with an arrow; a compact "
                 "stack of tightly packed blocks with a small upward sparkle. Row 2: a shield with a check mark; a smartphone "
                 "with a fingertip touching the screen; a ribbon medal with a star; a floppy disk.")

TEXTURE = ("Seamless tileable flat texture, viewed straight on from above, evenly lit with no vignette, no perspective, "
           "no objects, no text, no logos, fills the entire frame edge to edge. Material: ")
TEXTURES = {
    "grain": "fine monochrome analog film grain noise on mid grey, uniform random grain, very subtle",
    "foam": "black protective egg-crate convex foam lining of a hard case, small regular rounded bumps, dark charcoal, slightly dusty",
    "steel": "dark worn gunmetal steel plate with faint brushed lines, tiny scratches and subtle green-grey patina",
    "shell": "matte black textured polymer hard-case shell surface with fine pebbled grain and faint scuffs",
    "concrete": "dark stained concrete floor with fine cracks and faint oily patches, very dark green-grey",
}
for tex, material in TEXTURES.items():
    ART[tex] = ("1024x1024", f"art/textures/{tex}.webp", 72, 512 if tex == "grain" else 768, False, TEXTURE + material + ".")

def mirror_tile(img):
    """Rend une texture aléatoire raccordable : 2 × 2 copies en miroir (aucune couture au bord)."""
    w, h = img.size
    tile = Image.new(img.mode, (w * 2, h * 2))
    tile.paste(img, (0, 0))
    tile.paste(img.transpose(Image.FLIP_LEFT_RIGHT), (w, 0))
    tile.paste(img.transpose(Image.FLIP_TOP_BOTTOM), (0, h))
    tile.paste(img.transpose(Image.ROTATE_180), (w, h))
    return tile.resize((w, h), Image.LANCZOS)

SHEETS = {"ui": ("art/ui", UI_ICONS), "manual": ("art/manual", MANUAL_ICONS)}

def cut_sheet(name, sheet, quality):
    """Découpe une planche 4 colonnes en pictogrammes carrés de 96 px (utilisés comme masques CSS)."""
    folder, icons = SHEETS[name]
    os.makedirs(folder, exist_ok=True)
    cw, ch = sheet.width // 4, sheet.height // -(-len(icons) // 4)
    for index, icon in enumerate(icons):
        x, y = index % 4 * cw, index // 4 * ch
        tile = sheet.crop((x, y, x + cw, y + ch))
        tile = tile.crop(tile.getchannel("A").point(lambda a: 255 if a > 24 else 0).getbbox())
        side = max(tile.size) + 8
        square = Image.new("RGBA", (side, side))
        square.paste(tile, ((side - tile.width) // 2, (side - tile.height) // 2))
        square.resize((96, 96), Image.LANCZOS).save(f"{folder}/{icon}.webp", "WEBP", quality=quality, method=6)
    return f"{name}: {folder}/ ({len(icons)} pictogrammes)"

for cid, scene in CONTRACTS.items():
    ART[cid] = ("1536x1024", f"art/contracts/{cid}.webp", 72, 768, False, SCENE + scene + ".")

def generate(name):
    size, out, quality, width, transparent, prompt = ART[name]
    payload = {"model": MODEL, "prompt": prompt, "size": size, "quality": "high", "n": 1}
    if transparent:
        payload["background"] = "transparent"
    res = subprocess.run(["curl", "-s", "--max-time", "400", "https://api.openai.com/v1/images/generations",
                          "-H", "Authorization: Bearer dummy", "-H", "Content-Type: application/json",
                          "--data-binary", "@-"], input=json.dumps(payload).encode(), capture_output=True, check=True)
    data = json.loads(res.stdout)
    if "data" not in data:
        return f"{name}: ÉCHEC {data.get('error', data)}"
    img = Image.open(io.BytesIO(base64.b64decode(data["data"][0]["b64_json"])))
    img = img.convert("RGBA") if transparent else img.convert("RGB")
    if name in SHEETS:
        return cut_sheet(name, img, quality)
    if name == "emblem":  # ne garder que le métal doré : retire le halo gris et le fond des cases
        px = np.array(img).astype(int)
        gold = (px[..., :3].max(-1) - px[..., :3].min(-1) > 40) & (px[..., 3] > 40)
        px[..., 3] = np.where(nd.binary_dilation(gold, iterations=2), px[..., 3], 0)
        img = Image.fromarray(px.astype(np.uint8), "RGBA")
    if transparent:
        img = img.crop(img.getchannel("A").point(lambda a: 255 if a > 24 else 0).getbbox())
    if width:
        img.thumbnail((width, width), Image.LANCZOS)
    if name == "grain":  # seul le grain est répété : le miroir ne s'y voit pas
        img = mirror_tile(img).convert("L")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out, "WEBP", quality=quality, method=6)
    return f"{name}: {out} {img.size}"

if __name__ == "__main__":
    names = sys.argv[1:] or [n for n, spec in ART.items() if not os.path.exists(spec[1] or f"{SHEETS[n][0]}/{SHEETS[n][1][0]}.webp")]
    with ThreadPoolExecutor(6) as pool:
        for line in pool.map(generate, names):
            print(line, flush=True)
