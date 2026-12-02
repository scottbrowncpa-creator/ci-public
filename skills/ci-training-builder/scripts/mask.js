// On-screen masking for training captures. build_mask.py fills the three lists and the factor, then paste the
// result into the browser console (or inject it) before each screenshot. It rewrites visible text only, never saves,
// and keeps watching the page for new rows. Reload the tab to undo.
(() => {
"use strict";
const PEOPLE = __PEOPLE__;        // ["First Last", ...]
const VENDORS = __VENDORS__;      // ["Vendor Name", ...]
const PLACES = __PLACES__;        // [["Real School Name", "Sample School"], ...]
const FACTOR = __FACTOR__;        // every dollar amount is multiplied by this
if (window.__trainMask) { window.__trainMask.run(); return "re-run"; }
const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const hash = s => { let x = 7; for (const c of s) x = (x * 31 + c.charCodeAt(0)) >>> 0; return x; };
const LET = "ABCDEFGHJKLMNPQRSTUVWXYZ";
const reps = [];
// longest names first, so "Acme Supply Co" is replaced before "Acme"
for (const v of VENDORS.slice().sort((a, b) => b.length - a.length))
  reps.push([new RegExp("(^|[^\\w])" + esc(v) + "(?![\\w])", "gi"), "$1Vendor " + LET[hash(v) % LET.length]]);
PEOPLE.forEach((p, i) => {
  const parts = p.trim().split(/\s+/);
  reps.push([new RegExp("\\b" + esc(p) + "\\b", "gi"), "Staff " + (i + 1)]);
  if (parts.length >= 2)   // "Last, First" and "First L." forms
    reps.push([new RegExp("\\b" + esc(parts[parts.length - 1]) + ",\\s*" + esc(parts[0]) + "\\b", "gi"), "Staff " + (i + 1)],
              [new RegExp("\\b" + esc(parts[0]) + "\\s+" + esc(parts[parts.length - 1][0]) + "\\.", "g"), "Staff " + (i + 1)]);
});
for (const [a, b] of PLACES.slice().sort((x, y) => y[0].length - x[0].length)) reps.push([new RegExp(esc(a), "gi"), b]);
reps.push([/[\w.+-]+@[\w-]+\.[\w.]+/g, "staff@example.org"]);
reps.push([/\(?\d{3}\)?[\s.-]?\d{3}-\d{4}/g, "(555) 555-0100"]);
const money = /(-?\(?\$?)(\d{1,3}(?:,\d{3})+|\d+)(\.\d{2})(\)?)/g;   // 1,234.56  $1,234.56  (1,234.56)
const fmt = (n, cents) => n.toLocaleString("en-US", {minimumFractionDigits: cents ? 2 : 0, maximumFractionDigits: cents ? 2 : 0});
function maskText(s) {
  let t = s;
  for (const [re, to] of reps) t = t.replace(re, to);
  t = t.replace(money, (m, pre, whole, cents, post) => pre + fmt(Math.round(parseFloat(whole.replace(/,/g, "") + cents) * FACTOR * 100) / 100, true) + post);
  return t;
}
const done = new WeakMap();   // node -> the text we left in it; equal means already masked, so amounts never scale twice
const SKIP = new Set(["SCRIPT", "STYLE", "NOSCRIPT", "TEXTAREA"]);
function run(root) {
  const w = document.createTreeWalker(root || document.body, NodeFilter.SHOW_TEXT,
    {acceptNode: n => SKIP.has(n.parentNode && n.parentNode.nodeName) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT});
  let n;
  while ((n = w.nextNode())) {
    if (done.get(n) === n.nodeValue) continue;
    const t = maskText(n.nodeValue);
    if (t !== n.nodeValue) n.nodeValue = t;
    done.set(n, n.nodeValue);
  }
  document.querySelectorAll("input").forEach(i => {
    if (!i.value || done.get(i) === i.value) return;
    const t = maskText(i.value); if (t !== i.value) i.value = t;
    done.set(i, i.value);
  });
}
const mo = new MutationObserver(() => run());
mo.observe(document.body, {childList: true, subtree: true, characterData: true});
window.__trainMask = {run, maskText, stop: () => mo.disconnect()};
run();
return "masking on";
})();
