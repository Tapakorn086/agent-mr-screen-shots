// Draft shots.config.mjs from the pages a Next.js branch changed. See README.md.
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const PAGE = /(?:^|\/)app\/(.*?)\/?page\.(?:tsx|jsx|ts|js)$/;

// app/(group)/vehicles/[id]/@modal/page.tsx -> { route: "/vehicles/1", dynamic: true }
export function routeOf(path) {
  const match = PAGE.exec(path);
  if (!match) return null;
  let dynamic = false;
  const parts = match[1]
    .split("/")
    .filter((part) => part && !/^\(.*\)$/.test(part) && !part.startsWith("@"))
    .map((part) => {
      if (!/^\[.*\]$/.test(part)) return part;
      dynamic = true;
      return "1";
    });
  return { route: `/${parts.join("/")}`, dynamic };
}

export function testidsOf(patch) {
  const ids = [];
  for (const line of patch.split("\n")) {
    if (!line.startsWith("+") || line.startsWith("+++")) continue;
    for (const match of line.matchAll(/data-testid=["'{`]+([\w-]+)/g)) if (!ids.includes(match[1])) ids.push(match[1]);
  }
  return ids;
}

const nameOf = (route, index) => `${index + 1}-${route.replace(/^\//, "").replace(/\W+/g, "-") || "home"}`;

export function configText(pages) {
  const shots = pages.map((page, index) => {
    const lines = [`    {`, `      name: ${JSON.stringify(nameOf(page.route, index))},`];
    if (page.added) lines.push(`      sides: ["branch"], // new page`);
    const todo = page.dynamic ? " // TODO: use the id of a record that exists in the test data" : "";
    lines.push(`      open: ({ page, url }) => page.goto(url + ${JSON.stringify(page.route)}),${todo}`);
    if (page.testids.length) {
      const selectors = JSON.stringify(page.testids.map((id) => `[data-testid=${id}]`));
      lines.push(page.added ? `      marks: { branch: ${selectors} },` : `      marks: { main: [], branch: ${selectors} }, // TODO: the main side`);
    } else lines.push(`      marks: "auto", // TODO: or selectors of what changed`);
    lines.push(`    },`);
    return lines.join("\n");
  });
  return `// Drafted by draft.mjs from the branch diff. Check every TODO before make shots.
export default {
  urls: { main: "http://localhost:3000", branch: "http://localhost:3001" }, // TODO: where each side runs
  // setup: async ({ context, url }) => {}, // TODO: sign in if the pages need it
  shots: [
${shots.join("\n")}
  ],
};
`;
}

function main() {
  const [dir, repo = ".", base = "main"] = process.argv.slice(2);
  if (!dir) throw new Error("usage: node draft.mjs <folder> [<repo>] [<base branch>]");
  const git = (...args) => execFileSync("git", ["-C", resolve(repo), ...args], { encoding: "utf8" });
  const pages = [];
  for (const row of git("diff", "--name-status", `${base}...HEAD`).trim().split("\n").filter(Boolean)) {
    const [status, path] = row.split("\t");
    const found = status !== "D" && routeOf(path);
    if (!found) continue;
    pages.push({ ...found, added: status === "A", testids: testidsOf(git("diff", "-U0", `${base}...HEAD`, "--", path)) });
  }
  if (!pages.length) {
    console.log(`no app/**/page file changed between ${base} and HEAD; nothing written`);
    return;
  }
  const folder = resolve(dir);
  mkdirSync(folder, { recursive: true });
  const target = existsSync(join(folder, "shots.config.mjs")) ? "shots.draft.mjs" : "shots.config.mjs";
  writeFileSync(join(folder, target), configText(pages));
  console.log(`wrote ${join(folder, target)} with ${pages.length} shot(s)`);
}

if (process.argv[1] === fileURLToPath(import.meta.url)) main();
