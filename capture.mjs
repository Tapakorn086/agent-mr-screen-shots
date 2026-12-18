// Take the screenshots of both sides and note where the numbered boxes go. See README.md.
import { chromium } from "@playwright/test";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const SCALE = 2; // compose.py expects 2x screenshots
const SETTLE_MS = 700;

async function boxOf(page, selector, index) {
  const target = page.locator(selector).first();
  await target.waitFor({ state: "visible" });
  const box = await target.boundingBox();
  return { ...box, label: String(index + 1) };
}

async function takeShot({ page, url, side, shot, folder, viewport }) {
  await page.setViewportSize({ ...viewport, height: shot.height ?? viewport.height });
  await shot.open({ page, url, side });
  await page.mouse.move(viewport.width / 2, 1);
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(SETTLE_MS);
  const selectors = shot.marks?.[side] ?? [];
  const boxes = [];
  for (const [index, selector] of selectors.entries()) boxes.push(await boxOf(page, selector, index));
  await page.screenshot({ path: join(folder, `${shot.name}-${side}.png`) });
  return boxes;
}

const readJson = (path, fallback) => (existsSync(path) ? JSON.parse(readFileSync(path, "utf8")) : fallback);
const sidesOf = (shot, config) => shot.sides ?? Object.keys(config.urls);

async function main() {
  const [dir, only] = process.argv.slice(2);
  if (!dir) throw new Error("usage: node capture.mjs <folder with shots.config.mjs> [name,name]");
  const folder = resolve(dir);
  const { default: config } = await import(pathToFileURL(join(folder, "shots.config.mjs")).href);
  const viewport = config.viewport ?? { width: 1440, height: 1000 };
  const wanted = only ? only.split(",") : config.shots.map((shot) => shot.name);
  const unknown = wanted.filter((name) => !config.shots.some((shot) => shot.name === name));
  if (unknown.length) throw new Error(`no such shot: ${unknown.join(", ")}`);

  const boxesPath = join(folder, "boxes.json");
  const boxes = readJson(boxesPath, {});
  const failures = [];
  const browser = await chromium.launch();
  try {
    for (const [side, url] of Object.entries(config.urls)) {
      const shots = config.shots.filter((shot) => wanted.includes(shot.name) && sidesOf(shot, config).includes(side));
      if (!shots.length) continue;
      const context = await browser.newContext({ viewport, deviceScaleFactor: SCALE, locale: "th-TH", timezoneId: "Asia/Bangkok" });
      context.setDefaultTimeout(10_000);
      await config.setup?.({ context, side, url });
      for (const shot of shots) {
        const key = `${shot.name}-${side}`;
        const page = await context.newPage();
        try {
          boxes[key] = await takeShot({ page, url, side, shot, folder, viewport });
          console.log("captured", key);
        } catch (error) {
          failures.push(key);
          await page.screenshot({ path: join(folder, `error-${key}.png`) }).catch(() => {});
          console.error(`FAILED ${key}: ${error.message}\n  see error-${key}.png`);
        }
        await page.close();
      }
      await context.close();
    }
  } finally {
    await browser.close();
  }
  writeFileSync(boxesPath, `${JSON.stringify(boxes, null, 1)}\n`);
  const plan = config.shots.map((shot) => ({ name: shot.name, sides: sidesOf(shot, config), crop: shot.crop, mark: shot.mark }));
  writeFileSync(join(folder, "shots.json"), `${JSON.stringify(plan, null, 1)}\n`);
  if (failures.length) process.exitCode = 1;
}

await main();
