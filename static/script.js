const $ = id => document.getElementById(id);
const storageKey = "shortify-codes-v1";
let codes = [];
try { const saved = JSON.parse(localStorage.getItem(storageKey) || "[]"); if (Array.isArray(saved)) codes = saved.filter(x => typeof x === "string").slice(0,100); } catch {}
let latest = "";
async function request(path, options) {
  const res = await fetch(path, options);
  if (!res.ok) {
    let detail;
    try { detail = (await res.json()).detail; } catch {}
    throw new Error(typeof detail === "string" ? detail : res.status === 422 ? "Please enter a valid HTTP or HTTPS URL." : "Request failed. Please try again.");
  }
  return res.json();
}
const post = (path, data) => request(path, {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});
function notify(text, error=false) { $("message").textContent = text; $("message").className = error ? "error" : "success"; }
function remember(code) {
  codes = [code, ...codes.filter(x=>x!==code)].slice(0,100);
  try { localStorage.setItem(storageKey, JSON.stringify(codes)); } catch {}
}
async function copy(text, button) {
  try {
    if (navigator.clipboard && window.isSecureContext) await navigator.clipboard.writeText(text);
    else { const t=document.createElement("textarea"); t.value=text; document.body.append(t); t.select(); const ok=document.execCommand("copy"); t.remove(); if (!ok) throw Error(); }
    const previous = button.textContent; button.textContent="Copied!"; setTimeout(()=>button.textContent=previous,1200);
  } catch { notify("Copy failed. Select and copy the short link manually.",true); }
}
$("shorten-form").addEventListener("submit", async e => {
  e.preventDefault(); const btn=$("submit"); btn.disabled=true; btn.textContent="Shortening…"; notify(""); $("result").hidden=true;
  try {
    const data=await post("/shorten",{long_url:$("long-url").value.trim()});
    latest=data.short_url; $("short-link").textContent=latest; $("short-link").href=latest; $("result").hidden=false;
    remember(data.short_code); notify("Your link is ready."); await refresh();
  } catch(err) { notify(err.message,true); }
  finally { btn.disabled=false; btn.textContent="Shorten link ↗"; }
});
$("copy").addEventListener("click",()=>copy(latest,$("copy")));
function cell(row, value, className) { const td=row.insertCell(); td.textContent=value; if(className) td.className=className; return td; }
function button(text, fn) { const b=document.createElement("button"); b.type="button"; b.className="secondary"; b.textContent=text; b.addEventListener("click",()=>fn(b)); return b; }
async function refresh() {
  $("refresh").disabled=true; $("history-error").textContent="";
  try {
    const links=await post("/api/links",{codes});
    $("links").replaceChildren(); $("empty").hidden=links.length!==0; $("link-count").textContent=links.length; $("click-count").textContent=links.reduce((a,x)=>a+x.clicks,0);
    for (const link of links) {
      const row=$("links").insertRow();
      const anchor=document.createElement("a"); anchor.href=link.short_url; anchor.textContent=link.short_url; anchor.target="_blank"; anchor.rel="noopener"; row.insertCell().append(anchor);
      const destination=cell(row,link.long_url,"destination"); destination.title=link.long_url;
      cell(row,link.clicks); const actions=row.insertCell(); actions.className="actions";
      actions.append(button("Copy",b=>copy(link.short_url,b)),button("Stats",()=>showStats(link.short_code)));
    }
  } catch(err) { $("history-error").textContent=err.message; }
  finally { $("refresh").disabled=false; }
}
async function showStats(code) {
  $("detail-code").textContent="Short code: "+code; $("detail-content").textContent="Loading…"; $("detail").showModal();
  try {
    const data=await request("/analytics/"+encodeURIComponent(code));
    const content=$("detail-content"); content.replaceChildren();
    const summary=document.createElement("h3"); summary.textContent=data.total_clicks+" total clicks"; content.append(summary);
    if (!data.time_stats.length) { const p=document.createElement("p"); p.textContent="No clicks yet."; content.append(p); }
    for (const x of data.time_stats) { const line=document.createElement("div"); line.className="stat-row"; const date=document.createElement("span"); date.textContent=x.day+" (UTC)"; const count=document.createElement("strong"); count.textContent=x.clicks; line.append(date,count); content.append(line); }
  } catch(err) { $("detail-content").textContent=err.message; }
}
$("close-detail").addEventListener("click",()=>$("detail").close());
$("refresh").addEventListener("click",refresh);
refresh();
