// Décline les images raster depuis les originaux générés (scripts/generate-art.py) : node scripts/render-assets.mjs
import { createRequire } from "node:module";
import { mkdir, readFile } from "node:fs/promises";
import { pathToFileURL } from "node:url";

const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch();
const page = await browser.newPage();
await mkdir("icons", { recursive: true });
const iconSource = `data:image/webp;base64,${(await readFile("assets/icon-source.webp")).toString("base64")}`;

async function icon(size, out, { inset = 0, radius = 0 } = {}) {
  await page.setViewportSize({ width: size, height: size });
  await page.setContent(`<style>*{margin:0}body{background:#0b0f0d;width:${size}px;height:${size}px;overflow:hidden}
    img{display:block;width:100%;height:100%;object-fit:cover;transform:scale(${1 + inset});border-radius:${radius}%}</style><img src="${iconSource}">`);
  await page.waitForFunction(() => document.images[0].complete);
  await page.screenshot({ path: out, omitBackground: radius > 0 });
}

await icon(48, "icons/favicon-48.png", { inset: 0.18 });
await icon(192, "icons/icon-192.png", { inset: 0.1 });
await icon(512, "icons/icon-512.png", { inset: 0.1 });
await icon(512, "icons/icon-maskable-512.png");
await icon(180, "icons/apple-touch-icon.png", { inset: 0.1 });

await page.setViewportSize({ width: 1200, height: 630 });
await page.goto(pathToFileURL("assets/og-image.html").href);
await page.waitForLoadState("networkidle");
await page.screenshot({ path: "og-image.png" });

await browser.close();
console.log("ASSETS_OK");
