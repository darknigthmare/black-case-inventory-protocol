// Régénère les images raster depuis les sources vectorielles : node scripts/render-assets.mjs
import { createRequire } from "node:module";
import { mkdir, readFile } from "node:fs/promises";
import { pathToFileURL } from "node:url";

const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch();
const page = await browser.newPage();
await mkdir("icons", { recursive: true });

async function svgToPng(source, size, out) {
  const svg = await readFile(source, "utf8");
  await page.setViewportSize({ width: size, height: size });
  await page.setContent(`<style>*{margin:0}svg{display:block;width:${size}px;height:${size}px}</style>${svg}`);
  await page.screenshot({ path: out, omitBackground: true });
}

await svgToPng("icon.svg", 192, "icons/icon-192.png");
await svgToPng("icon.svg", 512, "icons/icon-512.png");
await svgToPng("assets/icon-maskable.svg", 512, "icons/icon-maskable-512.png");
await svgToPng("assets/icon-maskable.svg", 180, "icons/apple-touch-icon.png");

await page.setViewportSize({ width: 1200, height: 630 });
await page.goto(pathToFileURL("assets/og-image.html").href);
await page.screenshot({ path: "og-image.png" });

await browser.close();
console.log("ASSETS_OK");
