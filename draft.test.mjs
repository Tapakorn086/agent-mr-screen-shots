import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { configText, routeOf, testidsOf } from "./draft.mjs";

test("a page file becomes its route; groups and slots drop out, ids become 1", () => {
  assert.deepEqual(routeOf("src/app/(main)/vehicles/[id]/@modal/page.tsx"), { route: "/vehicles/1", dynamic: true });
  assert.deepEqual(routeOf("app/page.tsx"), { route: "/", dynamic: false });
  assert.equal(routeOf("src/components/Button.tsx"), null);
});

test("only added data-testid values are picked", () => {
  const patch = '+++ b/page.tsx\n+<button data-testid="repair-save-button">\n-<p data-testid="old-one">\n+<p data-testid={"repair-note"}>';
  assert.deepEqual(testidsOf(patch), ["repair-save-button", "repair-note"]);
});

test("a new page shoots only the branch; a dynamic route gets a TODO", () => {
  const text = configText([{ route: "/repair/new", added: true, dynamic: false, testids: ["x"] }, { route: "/vehicles/1", added: false, dynamic: true, testids: [] }]);
  assert.match(text, /name: "1-repair-new",\n {6}sides: \["branch"\]/);
  assert.match(text, /marks: \{ branch: \["\[data-testid=x\]"\] \}/);
  assert.match(text, /url \+ "\/vehicles\/1"\),.*TODO/);
  assert.match(text, /marks: "auto"/);
});

test("end to end on a git repo; an existing config is not overwritten", () => {
  const repo = mkdtempSync(join(tmpdir(), "draft-"));
  const git = (...args) => execFileSync("git", ["-C", repo, "-c", "user.name=t", "-c", "user.email=t@t", ...args]);
  git("init", "-q", "-b", "main");
  mkdirSync(join(repo, "app/vehicles"), { recursive: true });
  writeFileSync(join(repo, "app/vehicles/page.tsx"), "<p/>\n");
  git("add", "."), git("commit", "-qm", "a");
  git("checkout", "-qb", "feat");
  writeFileSync(join(repo, "app/vehicles/page.tsx"), '<p data-testid="vehicle-status"/>\n');
  git("commit", "-qam", "b");
  const out = join(repo, "mr");
  execFileSync("node", ["draft.mjs", out, repo]);
  assert.match(readFileSync(join(out, "shots.config.mjs"), "utf8"), /vehicle-status/);
  execFileSync("node", ["draft.mjs", out, repo]);
  assert.ok(existsSync(join(out, "shots.draft.mjs")));
});
