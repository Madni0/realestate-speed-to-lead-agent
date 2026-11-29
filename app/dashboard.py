"""Live dashboard: GET /dashboard shows processed leads, refreshing every second."""
from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Speed-to-Lead Dashboard</title>
<style>
  :root { --bg:#0b1220; --card:#111a2e; --line:#1f2a44; --text:#e2e8f0; --mute:#94a3b8;
          --teal:#2dd4bf; --hot:#ef4444; --warm:#f59e0b; --cold:#3b82f6; }
  * { box-sizing:border-box; margin:0; padding:0; }
  body { background:var(--bg); color:var(--text); font:15px/1.5 Inter,system-ui,sans-serif; padding:32px 40px; }
  header { display:flex; justify-content:space-between; align-items:flex-end; margin-bottom:24px; }
  h1 { font-size:26px; } .sub { color:var(--mute); font-size:14px; }
  .stats { display:flex; gap:12px; }
  .stat { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:10px 18px; min-width:110px; }
  .stat b { display:block; font-size:24px; } .stat span { color:var(--mute); font-size:12px; text-transform:uppercase; letter-spacing:.05em; }
  .grid { display:grid; grid-template-columns: 1.1fr 1fr; gap:20px; }
  .card { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px; }
  table { width:100%; border-collapse:collapse; }
  th { text-align:left; color:var(--mute); font-size:12px; text-transform:uppercase; letter-spacing:.05em; padding:8px; border-bottom:1px solid var(--line); }
  td { padding:12px 8px; border-bottom:1px solid var(--line); }
  tr.lead { cursor:pointer; animation: pop .5s ease; } tr.sel { background:#16223b; }
  @keyframes pop { from { background:#1d3b3a; } to { background:transparent; } }
  .pill { font-size:12px; font-weight:700; padding:3px 10px; border-radius:20px; border:1.5px solid; text-transform:uppercase; }
  .hot { color:var(--hot); } .warm { color:var(--warm); } .cold { color:var(--cold); }
  .alert { color:var(--teal); font-size:12px; font-weight:600; }
  .empty { color:var(--mute); padding:40px; text-align:center; }
  h2 { font-size:16px; margin-bottom:10px; } .label { color:var(--mute); font-size:12px; text-transform:uppercase; letter-spacing:.05em; margin:14px 0 6px; }
  .reply { background:#0d1729; border-left:3px solid var(--teal); padding:10px 12px; border-radius:6px; }
  ul { list-style:none; } li { padding:3px 0; color:#cbd5e1; }
  .note { color:var(--mute); font-size:12px; margin-top:16px; }
</style></head>
<body>
<header>
  <div><h1>Speed-to-Lead Dashboard</h1><div class="sub">Every lead scored, replied to and planned automatically</div></div>
  <div class="stats">
    <div class="stat"><b id="n">0</b><span>Leads</span></div>
    <div class="stat"><b id="h" class="hot">0</b><span>Hot</span></div>
    <div class="stat"><b id="a">0</b><span>Agent alerts</span></div>
    <div class="stat"><b id="t">-</b><span>Avg reply</span></div>
  </div>
</header>
<div class="grid">
  <div class="card"><table><thead><tr><th>Lead</th><th>Score</th><th>Tier</th><th>Reply</th><th></th></tr></thead>
    <tbody id="rows"><tr><td colspan="5" class="empty">Waiting for leads...</td></tr></tbody></table></div>
  <div class="card" id="detail"><div class="empty">Select a lead to see the details</div></div>
</div>
<div class="note">Sample data for demonstration.</div>
<script>
let leads = [], sel = null, seen = new Set();
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function fmt(d){ return new Date(d).toLocaleString([], {weekday:"short", hour:"2-digit", minute:"2-digit"}); }
function render(){
  document.getElementById("n").textContent = leads.length;
  document.getElementById("h").textContent = leads.filter(l=>l.tier==="hot").length;
  document.getElementById("a").textContent = leads.filter(l=>l.agent_alerted).length;
  document.getElementById("t").textContent = leads.length ?
    (leads.reduce((s,l)=>s+l.response_seconds,0)/leads.length*1000).toFixed(1)+" ms" : "-";
  const rows = document.getElementById("rows");
  if (!leads.length) return;
  rows.innerHTML = leads.map(l => `<tr class="lead ${l.id===sel?'sel':''}" data-id="${l.id}" style="${seen.has(l.id)?'animation:none':''}">
    <td>${esc(l.lead.name)}</td><td><b>${l.score}</b>/100</td>
    <td><span class="pill ${l.tier}">${l.tier}</span></td>
    <td>${(l.response_seconds*1000).toFixed(1)} ms</td>
    <td>${l.agent_alerted ? '<span class="alert">Agent alerted</span>' : ''}</td></tr>`).join("");
  leads.forEach(l => seen.add(l.id));
  rows.querySelectorAll("tr.lead").forEach(r => r.onclick = () => { sel = r.dataset.id; render(); });
  const d = leads.find(l => l.id === sel);
  if (d) document.getElementById("detail").innerHTML = `
    <h2>${esc(d.lead.name)} <span class="pill ${d.tier}">${d.tier} · ${d.score}/100</span></h2>
    <div class="sub">${esc(d.lead.intent)} · ${esc(d.lead.timeline)} · ${esc(d.lead.location || "")}</div>
    <div class="label">Why this score</div><ul>${d.reasons.map(r=>`<li>${esc(r)}</li>`).join("")}</ul>
    <div class="label">Instant reply sent</div><div class="reply">${esc(d.reply)}</div>
    <div class="label">Follow-up plan</div><ul>${d.follow_ups.map(f=>`<li>${fmt(f.send_at)} · <b>${esc(f.channel)}</b> · ${esc(f.note)}</li>`).join("")}</ul>`;
}
async function poll(){ try { leads = await (await fetch("/leads")).json(); render(); } catch(e) {} }
poll(); setInterval(poll, 700);
</script></body></html>"""


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    return PAGE
