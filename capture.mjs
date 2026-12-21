// Take the screenshots of both sides and note where the numbered boxes go. See README.md.
import { chromium } from "@playwright/test";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { pageOf, sidesOf as linesBySide } from "./jsondiff.mjs";

const SCALE = 2; // compose.py expects 2x screenshots
const SETTLE_MS = 700;
const FROZEN_AT = "2026-01-01T09:00:00+07:00";

// Same clock, no motion and the same "random" numbers on both sides, so only the work itself differs.
async function freeze(context, options) {
  if (options === false) return;
  await context.clock.setFixedTime(new Date(options?.time ?? FROZEN_AT));
  await context.addInitScript(() => {
    let seed = 20260101;
    Math.random = () => ((seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296);
    const css = "*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important;scroll-behavior:auto!important}";
    const add = () => document.head?.append(Object.assign(document.createElement("style"), { textContent: css }));
    if (document.head) add();
    else document.addEventListener("DOMContentLoaded", add);
  });
}

// A mark is a selector, or { sel, note } to write the note under the image.
async function boxOf(page, mark, index) {
  const selector = typeof mark === "string" ? mark : mark.sel;
  const target = page.locator(selector).first();
  await target.waitFor({ state: "visible" });
  const box = await target.boundingBox();
  return { ...box, label: String(index + 1), ...(mark.note ? { note: mark.note } : {}) };
}

// viewport: [{ name, width, height }, ...] gives one shot per size, named <shot>-<size>.
function perViewport(config) {
  if (!Array.isArray(config.viewport)) return { viewport: config.viewport ?? { width: 1440, height: 1000 }, shots: config.shots };
  const shots = config.shots.flatMap((shot) =>
    config.viewport.map(({ name, ...size }) => ({ ...shot, name: `${shot.name}-${name}`, base: shot.name, viewport: size })),
  );
  return { viewport: config.viewport[0], shots };
}

async function takeShot({ page, url, side, shot, folder, viewport: fallback }) {
  const viewport = shot.viewport ?? fallback;
  await page.setViewportSize({ ...viewport, height: shot.height ?? viewport.height });
  await shot.open({ page, url, side });
  await page.mouse.move(viewport.width / 2, 1);
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(SETTLE_MS);
  const selectors = shot.marks === "auto" ? [] : (shot.marks?.[side] ?? []);
  const boxes = [];
  for (const [index, selector] of selectors.entries()) boxes.push(await boxOf(page, selector, index));
  await page.screenshot({ path: join(folder, `${shot.name}-${side}.png`) });
  return boxes;
}

// A shot with json(): render each side's data as a page with the changed lines boxed, then crop to it.
async function dataShot({ browser, shot, values, folder, viewport, boxes }) {
  const sides = Object.keys(values);
  const lines = linesBySide(values.main ?? values.branch, values.branch ?? values.main);
  if (sides.length === 2 && !lines.hunks) console.warn(`WARNING ${shot.name}: both sides have the same data`);
  const context = await browser.newContext({ viewport, deviceScaleFactor: SCALE });
  let right = 0;
  let bottom = 0;
  for (const side of sides) {
    const page = await context.newPage();
    const html = pageOf(sides.length === 2 ? lines[side] : linesBySide(values[side], values[side])[side], shot.title ?? shot.name);
    await page.setContent(html);
    const doc = await page.locator("#doc").boundingBox();
    await page.setViewportSize({ width: Math.max(viewport.width, Math.ceil(doc.width)), height: Math.ceil(doc.height) });
    right = Math.max(right, doc.width);
    bottom = Math.max(bottom, doc.height);
    const hunks = await page.locator("[id^=hunk-]").evaluateAll((els) => els.map((el) => `#${el.id}`));
    const found = [];
    for (const selector of hunks) {
      const box = await page.locator(selector).boundingBox();
      found.push({ ...box, label: selector.slice("#hunk-".length) });
    }
    boxes[`${shot.name}-${side}`] = found;
    await page.screenshot({ path: join(folder, `${shot.name}-${side}.png`), fullPage: true });
    await page.close();
    console.log("captured", `${shot.name}-${side}`);
  }
  await context.close();
  shot.crop ??= [0, 0, Math.ceil(right), Math.ceil(bottom)];
}

// A shot with steps: open once, then run each step on the same page and shoot it as <shot>-<n>.
async function flowShot({ page, url, side, shot, folder, viewport, boxes }) {
  await page.setViewportSize({ ...viewport, height: shot.height ?? viewport.height });
  await shot.open?.({ page, url, side });
  for (const [index, step] of shot.steps.entries()) {
    const key = `${shot.name}-${index + 1}-${side}`;
    await step.run({ page, url, side });
    await page.mouse.move(viewport.width / 2, 1);
    await page.waitForTimeout(SETTLE_MS);
    const found = [];
    for (const [n, mark] of (step.marks?.[side] ?? []).entries()) found.push(await boxOf(page, mark, n));
    await page.screenshot({ path: join(folder, `${key}.png`) });
    boxes[key] = found;
    console.log("captured", key);
  }
}

const stepsOf = (shot, sides) =>
  shot.steps.map((step, index) => ({ name: `${shot.name}-${index + 1}`, sides, crop: step.crop ?? shot.crop, mark: shot.mark, width: (shot.viewport ?? { width: 1440 }).width, flow: shot.name, step: step.name }));

const readJson = (path, fallback) => (existsSync(path) ? JSON.parse(readFileSync(path, "utf8")) : fallback);
const sidesOf = (shot, config) => shot.sides ?? Object.keys(config.urls);

async function main() {
  const [dir, only] = process.argv.slice(2);
  if (!dir) throw new Error("usage: node capture.mjs <folder with shots.config.mjs> [name,name]");
  const folder = resolve(dir);
  const { default: config } = await import(pathToFileURL(join(folder, "shots.config.mjs")).href);
  const expanded = perViewport(config);
  const { viewport } = expanded;
  config.shots = expanded.shots;
  const asked = only ? only.split(",") : null;
  const wanted = config.shots.filter((shot) => !asked || asked.includes(shot.name) || asked.includes(shot.base)).map((shot) => shot.name);
  const unknown = (asked ?? []).filter((name) => !config.shots.some((shot) => shot.name === name || shot.base === name));
  if (unknown.length) throw new Error(`no such shot: ${unknown.join(", ")}`);

  const boxesPath = join(folder, "boxes.json");
  const boxes = readJson(boxesPath, {});
  const failures = [];
  const data = {};
  const browser = await chromium.launch();
  try {
    for (const [side, url] of Object.entries(config.urls)) {
      const shots = config.shots.filter((shot) => wanted.includes(shot.name) && sidesOf(shot, config).includes(side));
      if (!shots.length) continue;
      const context = await browser.newContext({ viewport, deviceScaleFactor: SCALE, locale: "th-TH", timezoneId: "Asia/Bangkok" });
      context.setDefaultTimeout(10_000);
      await freeze(context, config.freeze);
      await config.setup?.({ context, side, url });
      for (const shot of shots) {
        const key = `${shot.name}-${side}`;
        if (shot.json) {
          try {
            (data[shot.name] ??= {})[side] = await shot.json({ request: context.request, url, side });
            console.log("fetched", key);
          } catch (error) {
            failures.push(key);
            console.error(`FAILED ${key}: ${error.message}`);
          }
          continue;
        }
        const page = await context.newPage();
        try {
          if (shot.steps) await flowShot({ page, url, side, shot, folder, viewport: shot.viewport ?? viewport, boxes });
          else boxes[key] = await takeShot({ page, url, side, shot, folder, viewport });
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
    for (const shot of config.shots.filter((s) => s.json && data[s.name])) {
      if (failures.some((key) => key.startsWith(`${shot.name}-`))) continue;
      await dataShot({ browser, shot, values: data[shot.name], folder, viewport, boxes });
    }
  } finally {
    await browser.close();
  }
  writeFileSync(boxesPath, `${JSON.stringify(boxes, null, 1)}\n`);
  const plan = config.shots.flatMap((shot) => shot.steps ? stepsOf(shot, sidesOf(shot, config)) : ({ name: shot.name, sides: sidesOf(shot, config), crop: shot.crop, mark: shot.mark, width: (shot.viewport ?? viewport).width, auto: shot.marks === "auto" || undefined, data: Boolean(shot.json) || undefined }));
  writeFileSync(join(folder, "shots.json"), `${JSON.stringify(plan, null, 1)}\n`);
  if (failures.length) process.exitCode = 1;
}

await main();
