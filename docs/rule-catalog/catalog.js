"use strict";
const filter = document.getElementById("catalog-filter");
const query = document.getElementById("catalog-query");
const status = document.getElementById("catalog-status");
const tables = [...document.querySelectorAll(".inventory .tablewrap")].map(panel => ({
  panel, rows: [...panel.querySelectorAll("tbody tr")].map(el => ({el, text: fold(el.textContent)}))
}));
function fold(s) {
  return s.normalize("NFD").replace(/\p{M}/gu, "").toLocaleLowerCase("en");
}
function find() {
  const words = fold(query.value).trim().split(/\s+/).filter(Boolean);
  let total = 0;
  for (const table of tables) {
    let shown = 0;
    for (const row of table.rows) {
      const match = words.every(word => row.text.includes(word));
      row.el.hidden = !match;
      shown += Number(match);
    }
    table.panel.hidden = !shown;
    total += shown;
  }
  status.textContent = total === 0 ? "No matching entries. Try a sūtra number, predicate name, or a shorter term."
    : `${total} ${total === 1 ? "entry" : "entries"} ${words.length ? "match" : "across all tables"}`;
}
query.addEventListener("input", find);
document.getElementById("catalog-clear").addEventListener("click", () => {
  query.value = "";
  find();
  query.focus();
});
filter.hidden = false;
