// Turn the data of both sides (an API response, DB rows) into pages whose changed lines are coloured and grouped. See README.md.

const linesOf = (value) => (typeof value === "string" ? value : JSON.stringify(value, null, 2)).split("\n");

// Longest common subsequence of lines, ignoring a trailing comma; returns [{ kind: "same" | "del" | "add", text, other? }].
export function diffLines(beforeLines, afterLines) {
  const bare = (line) => line.replace(/,$/, "");
  const before = beforeLines.map(bare);
  const after = afterLines.map(bare);
  const m = before.length;
  const n = after.length;
  const table = Array.from({ length: m + 1 }, () => new Uint32Array(n + 1));
  for (let i = m - 1; i >= 0; i--)
    for (let j = n - 1; j >= 0; j--)
      table[i][j] = before[i] === after[j] ? table[i + 1][j + 1] + 1 : Math.max(table[i + 1][j], table[i][j + 1]);
  const out = [];
  let i = 0;
  let j = 0;
  while (i < m && j < n) {
    if (before[i] === after[j]) {
      out.push({ kind: "same", text: beforeLines[i++], other: afterLines[j++] });
    } else if (table[i + 1][j] >= table[i][j + 1]) out.push({ kind: "del", text: beforeLines[i++] });
    else out.push({ kind: "add", text: afterLines[j++] });
  }
  while (i < m) out.push({ kind: "del", text: beforeLines[i++] });
  while (j < n) out.push({ kind: "add", text: afterLines[j++] });
  return out;
}

// Each run of changed lines is one hunk; both sides share its number.
export function sidesOf(before, after) {
  const main = [];
  const branch = [];
  let hunk = 0;
  let inHunk = false;
  for (const line of diffLines(linesOf(before), linesOf(after))) {
    if (line.kind === "same") {
      inHunk = false;
      main.push({ text: line.text });
      branch.push({ text: line.other });
      continue;
    }
    if (!inHunk) hunk += 1;
    inHunk = true;
    (line.kind === "del" ? main : branch).push({ text: line.text, kind: line.kind, hunk });
  }
  return { main, branch, hunks: hunk };
}

const escape = (text) => text.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c]);

export function pageOf(lines, title) {
  const rows = [];
  for (let k = 0; k < lines.length; k++) {
    const line = lines[k];
    if (!line.hunk) {
      rows.push(`<div class="l">${escape(line.text) || " "}</div>`);
      continue;
    }
    const group = [];
    while (k < lines.length && lines[k].hunk === line.hunk) group.push(lines[k++]);
    k--;
    const sign = line.kind === "del" ? "-" : "+";
    rows.push(`<div id="hunk-${line.hunk}">${group.map((g) => `<div class="l ${g.kind}">${sign} ${escape(g.text)}</div>`).join("")}</div>`);
  }
  return `<!DOCTYPE html><meta charset="utf-8"><style>
body{margin:0;background:#fff;font:15px/1.6 Menlo,"DejaVu Sans Mono",monospace;color:#1d2939}
#doc{display:inline-block;min-width:900px;padding:24px 40px 32px}
[id^=hunk-]{margin:10px 0}
h1{font:600 15px -apple-system,sans-serif;color:#475467;margin:0 0 12px}
.l{white-space:pre;padding:0 8px}.del{background:#fee4e2;color:#912018}.add{background:#dcfae6;color:#085d3a}
</style><div id="doc"><h1>${escape(title)}</h1>${rows.join("")}</div>`;
}
