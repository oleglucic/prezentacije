"""Pravi src/index.html (spisak prezentacija) iz presentations.json."""
import json, html
from pathlib import Path

items = json.loads(Path("presentations.json").read_text())
items.sort(key=lambda x: x["date"], reverse=True)
months = ["januar", "februar", "mart", "april", "maj", "jun", "jul", "avgust", "septembar", "oktobar", "novembar", "decembar"]

def d(s):
    y, m, dd = s.split("-")
    return f"{int(dd)}. {months[int(m) - 1]} {y}."

subjects = sorted({x["subject"] for x in items})
rows = "".join(
    f'<a class="item" href="{html.escape(x["file"])}" data-s="{html.escape(x["subject"])}" '
    f'data-q="{html.escape((x["title"] + " " + x["subject"] + " " + x.get("authors", "")).lower())}">'
    f'<span class="subj">{html.escape(x["subject"])}</span>'
    f'<span class="t">{html.escape(x["title"])}</span>'
    f'<span class="m">{d(x["date"])} · {x["slides"]} slajdova</span></a>'
    for x in items
)
chips = '<button class="chip on" data-s="">Sve</button>' + "".join(
    f'<button class="chip" data-s="{html.escape(s)}">{html.escape(s)}</button>' for s in subjects
)

page = f"""<!doctype html><html lang="sr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>Prezentacije</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400..800&family=Atkinson+Hyperlegible:wght@400;700&display=swap">
<style>
:root{{--ink:#172231;--paper:#F1F4F1;--body:#4A5462;--line:#DDE3DD}}
body{{margin:0;background:var(--paper);color:var(--ink);font-family:'Atkinson Hyperlegible',Verdana,sans-serif}}
main{{max-width:760px;margin:0 auto;padding:48px 20px 64px}}
h1{{font-family:'Bricolage Grotesque',Verdana,sans-serif;font-size:44px;margin:0 0 24px;letter-spacing:-.02em}}
input{{width:100%;box-sizing:border-box;font:inherit;font-size:18px;padding:14px 16px;border:2px solid var(--line);border-radius:14px;background:#fff;color:var(--ink)}}
input:focus{{outline:none;border-color:var(--ink)}}
.chips{{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0 24px}}
.chip{{font:inherit;font-size:15px;padding:8px 14px;border-radius:999px;border:0;background:#E3E8E3;color:var(--ink);cursor:pointer}}
.chip.on{{background:var(--ink);color:var(--paper)}}
.item{{display:grid;gap:4px;padding:20px 22px;margin-bottom:12px;background:#fff;border-radius:22px 22px 22px 6px;text-decoration:none;color:inherit}}
.item:hover,.item:focus{{outline:2px solid var(--ink)}}
.subj{{font-size:14px;font-weight:700;color:#2B5AA3}}
.t{{font-family:'Bricolage Grotesque',Verdana,sans-serif;font-size:24px;font-weight:600}}
.m{{font-size:15px;color:var(--body)}}
#empty{{display:none;color:var(--body)}}
footer{{margin-top:40px;font-size:13px;color:var(--body);line-height:1.5}}
</style></head><body><main>
<h1>Prezentacije</h1>
<input id="q" type="search" placeholder="Pretraži po naslovu, predmetu ili autoru" aria-label="Pretraga prezentacija">
<div class="chips">{chips}</div>
<div id="list">{rows}</div>
<p id="empty">Nema prezentacija za ovu pretragu.</p>
<footer>© 2026 Oleg Lučić i koautori navedeni uz svaku prezentaciju. Sva prava zadržana. Sadržaj nije dozvoljeno kopirati, menjati ni objavljivati bez dozvole autora. Slike pripadaju svojim autorima.</footer>
</main><script>
const q=document.getElementById('q'),items=[...document.querySelectorAll('.item')],chips=[...document.querySelectorAll('.chip')];let subj='';
function f(){{const t=q.value.trim().toLowerCase();let n=0;items.forEach(a=>{{const ok=(!subj||a.dataset.s===subj)&&(!t||a.dataset.q.includes(t));a.style.display=ok?'':'none';n+=ok}});document.getElementById('empty').style.display=n?'none':'block'}}
q.oninput=f;chips.forEach(c=>c.onclick=()=>{{subj=c.dataset.s;chips.forEach(x=>x.classList.toggle('on',x===c));f()}});
</script></body></html>"""
Path("src").mkdir(exist_ok=True)
Path("src/index.html").write_text(page)
print("src/index.html", len(items), "prezentacija")
