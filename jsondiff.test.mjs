import assert from "node:assert/strict";
import { test } from "node:test";
import { pageOf, sidesOf } from "./jsondiff.mjs";

test("a changed value is one hunk numbered the same on both sides", () => {
  const { main, branch, hunks } = sidesOf({ id: 1, status: "repair" }, { id: 1, status: "done", doneAt: "2026-12-20" });
  assert.equal(hunks, 1);
  assert.deepEqual(main.filter((l) => l.hunk).map((l) => [l.kind, l.text.trim()]), [["del", '"status": "repair"']]);
  assert.deepEqual(branch.filter((l) => l.hunk).map((l) => l.kind), ["add", "add"]);
});

test("separate changes get separate numbers", () => {
  const { hunks } = sidesOf({ a: 1, b: 2, c: 3 }, { a: 9, b: 2, c: 8 });
  assert.equal(hunks, 2);
});

test("equal data has no hunk", () => {
  assert.equal(sidesOf([1, 2], [1, 2]).hunks, 0);
});

test("the page escapes HTML and wraps each hunk", () => {
  const html = pageOf(sidesOf({ a: "<b>" }, { a: "x" }).main, "GET /a");
  assert.match(html, /id="hunk-1"/);
  assert.match(html, /&lt;b&gt;/);
});

test("a line that only gains a trailing comma is not a change", () => {
  const { branch } = sidesOf({ a: 1 }, { a: 1, b: 2 });
  assert.deepEqual(branch.filter((l) => l.hunk).map((l) => l.text.trim()), ['"b": 2']);
});
