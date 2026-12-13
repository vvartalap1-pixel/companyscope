const input = document.getElementById("company");
const button = document.getElementById("searchBtn");
const days = document.getElementById("days");
const statusBox = document.getElementById("status");
const results = document.getElementById("results");

function safeDate(value) {
  if (!value) return "Date unavailable";
  const d = new Date(value);
  return isNaN(d) ? value : d.toLocaleString([], {dateStyle:"medium", timeStyle:"short"});
}
function esc(s="") {
  return String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
function sentimentClass(s) {
  if ((s||"").includes("positive")) return "pos";
  if ((s||"").includes("negative")) return "neg";
  return "";
}
function render(data) {
  if (!data.articles.length) {
    results.innerHTML = `<div class="empty"><div class="empty-icon">⌕</div><h2>No matching articles found</h2><p>Try the company's full legal name, common name or ticker.</p></div>`;
    return;
  }
  results.innerHTML = data.articles.map(a => `
    <article class="article">
      <div class="article-top"><span class="source">${esc(a.source || a.provider || "News source")}</span><span class="date">${esc(safeDate(a.published))}</span></div>
      <h3><a href="${esc(a.url)}" target="_blank" rel="noopener noreferrer">${esc(a.title)}</a></h3>
      ${a.summary ? `<p class="summary">${esc(a.summary.slice(0,360))}</p>` : ""}
      <div class="article-bottom"><span class="sentiment ${sentimentClass(a.sentiment)}">${esc(a.sentiment || "Unclassified")}</span><a class="open" href="${esc(a.url)}" target="_blank" rel="noopener noreferrer">OPEN ORIGINAL ↗</a></div>
    </article>`).join("");
}
async function search() {
  const company = input.value.trim();
  if (company.length < 2) { statusBox.textContent = "Please enter at least 2 characters."; input.focus(); return; }
  button.disabled = true; button.textContent = "Searching…";
  statusBox.textContent = `Searching public sources for ${company}…`;
  results.innerHTML = "";
  try {
    const res = await fetch(`/api/search?company=${encodeURIComponent(company)}&days=${days.value}`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Search failed");
    render(data);
    statusBox.textContent = `${data.count} articles found for “${data.company}”. Searched ${safeDate(data.searched_at)}.`;
    if (data.errors?.length) statusBox.textContent += " Some sources were temporarily unavailable.";
  } catch (e) {
    statusBox.textContent = `Could not complete search: ${e.message}. Please try again.`;
    results.innerHTML = `<div class="empty"><h2>Search temporarily unavailable</h2><p>Check your connection and retry.</p></div>`;
  } finally {
    button.disabled = false; button.textContent = "Search news";
  }
}
button.addEventListener("click", search);
input.addEventListener("keydown", e => { if (e.key === "Enter") search(); });
if ("serviceWorker" in navigator) window.addEventListener("load", () => navigator.serviceWorker.register("/sw.js").catch(()=>{}));
