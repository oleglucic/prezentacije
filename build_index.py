"""Pravi src/index.html (spisak prezentacija) iz presentations.json."""
import json, html
from pathlib import Path

items = json.loads(Path("presentations.json").read_text())
items.sort(key=lambda x: x["date"], reverse=True)
MONTHS = ["januar", "februar", "mart", "april", "maj", "jun", "jul", "avgust", "septembar", "oktobar", "novembar", "decembar"]
# boja po predmetu: tamne nijanse, čitljive kao tekst na papiru
COLORS = {
    "Hemija": "#2B5AA3", "Biologija": "#2F7A4A", "Fizika": "#6B3A92", "Matematika": "#A82C5F",
    "Informatika": "#1F6F78", "Istorija": "#8A5A00", "Geografija": "#4F6B1F", "Srpski": "#9A3B22",
    "Engleski": "#3D4C8C", "Filozofija": "#5E4B3C", "Sociologija": "#6E4A7E", "Psihologija": "#7A3E5B",
}
FALLBACK = ["#2B5AA3", "#A82C5F", "#6B3A92", "#8A5A00", "#2F7A4A", "#1F6F78"]


def color(s):
    return COLORS.get(s) or FALLBACK[sum(map(ord, s)) % len(FALLBACK)]


FMT = {"html": "", "pdf": "PDF", "pptx": "PowerPoint", "gslides": "Google Slides"}


def plural(n):
    if n % 10 == 1 and n % 100 != 11:
        return f"{n} slajd"
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return f"{n} slajda"
    return f"{n} slajdova"


def meta(x):
    # datum ide na kraj, da se nikad ne pojavi tačka pa zarez
    return (plural(x["slides"]) + ", " if x.get("slides") else "") + d(x["date"])


def d(s):
    y, m, dd = s.split("-")
    return f"{int(dd)}. {MONTHS[int(m) - 1]} {y}."


e = html.escape
subjects = sorted({x["subject"] for x in items})
rows = "".join(
    f'<li><a class="item" href="{e(x["file"])}" data-s="{e(x["subject"])}" style="--c:{color(x["subject"])}" '
    f'data-q="{e((x["title"] + " " + x["subject"] + " " + x.get("authors", "")).lower())}">'
    f'<span class="spot" aria-hidden="true"></span>'
    f'<span class="txt"><span class="subj">{e(x["subject"])}'
    + (f'<span class="fmt">{FMT[x.get("type", "html")]}</span>' if FMT.get(x.get("type", "html")) else "")
    + '</span>'
    f'<span class="t">{e(x["title"])}</span>'
    f'<span class="m">{meta(x)}</span>'
    + (f'<span class="a">{e(x["authors"])}</span>' if x.get("authors") else "")
    + "</span></a></li>"
    for x in items
)
chips = '<button class="chip on" data-s="" aria-pressed="true">Sve</button>' + "".join(
    f'<button class="chip" data-s="{e(s)}" style="--c:{color(s)}" aria-pressed="false"><span class="cd" aria-hidden="true"></span>{e(s)}</button>'
    for s in subjects
)
# traka u zaglavlju: po jedna mrlja za svaku prezentaciju, na visini po redosledu
n = len(items)
spots = "".join(
    f'<span style="--c:{color(x["subject"])};bottom:{18 + (i + 1) * (64 / (n + 1)):.1f}%"></span>' for i, x in enumerate(reversed(items))
)

page = f"""<!doctype html><html lang="sr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>Prezentacije</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400..800&family=Atkinson+Hyperlegible:wght@400;700&display=swap">
<style>
:root{{--ink:#172231;--paper:#F1F4F1;--body:#4A5462;--line:#C9D0CA}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--paper);color:var(--ink);font-family:'Atkinson Hyperlegible',Verdana,sans-serif}}
main{{max-width:720px;margin:0 auto;padding:56px 20px 72px}}
header{{display:grid;grid-template-columns:1fr 40px;gap:24px;align-items:stretch;margin-bottom:40px}}
.hd{{display:flex;align-items:flex-end}}
h1{{font-family:'Bricolage Grotesque',Verdana,sans-serif;font-size:clamp(44px,9vw,72px);line-height:.95;letter-spacing:-.03em;margin:0 0 14px}}
.by{{margin:0;color:var(--body);font-size:17px}}
.strip{{position:relative;background:#fff;border-radius:3px;min-height:150px}}
.strip::before{{content:"";position:absolute;left:0;right:0;top:12%;border-top:2px dashed var(--line)}}
.strip::after{{content:"";position:absolute;left:0;right:0;bottom:12%;border-top:2px solid var(--line)}}
.strip span{{position:absolute;left:50%;width:22px;height:11px;margin-left:-11px;border-radius:50%;background:var(--c);opacity:.85}}
.search{{display:flex;align-items:center;border-bottom:2px solid var(--ink);margin-bottom:18px}}
.search input{{flex:1;border:0;background:transparent;font:inherit;font-size:19px;padding:10px 0;color:var(--ink);outline:none;-webkit-appearance:none}}
.search input::placeholder{{color:#8A938C}}
.chips{{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 28px}}
.chip{{display:inline-flex;align-items:center;gap:8px;font:inherit;font-size:15px;padding:7px 14px;border-radius:999px;border:1.5px solid var(--line);background:transparent;color:var(--ink);cursor:pointer}}
.chip .cd{{width:10px;height:10px;border-radius:50%;background:var(--c)}}
.chip.on{{background:var(--ink);border-color:var(--ink);color:var(--paper)}}
.chip:focus-visible,.item:focus-visible{{outline:2px solid var(--ink);outline-offset:3px}}
ul{{list-style:none;margin:0;padding:0}}
.item{{display:grid;grid-template-columns:44px 1fr;gap:18px;align-items:start;padding:22px 24px 22px 18px;margin-bottom:12px;background:#fff;border-radius:28px 28px 28px 6px;text-decoration:none;color:inherit;transition:transform .15s ease}}
.item:hover{{transform:translateX(4px)}}
.spot{{width:44px;height:26px;margin-top:4px;border-radius:50%;background:var(--c);opacity:.85}}
.txt{{display:grid;gap:3px}}
.subj{{font-size:14px;font-weight:700;color:var(--c);display:flex;gap:10px;align-items:center}}
.fmt{{font-weight:400;color:var(--body);border:1px solid var(--line);border-radius:999px;padding:1px 8px;font-size:12px}}
.t{{font-family:'Bricolage Grotesque',Verdana,sans-serif;font-size:25px;font-weight:600;line-height:1.15}}
.m,.a{{font-size:15px;color:var(--body)}}
#empty{{display:none;color:var(--body)}}
footer{{margin-top:48px;padding-top:20px;border-top:1px solid var(--line);font-size:13px;color:var(--body);line-height:1.55}}
@media (prefers-reduced-motion:reduce){{.item{{transition:none}}}}
</style></head><body><main>
<header><div class="hd"><h1>Prezentacije</h1></div><div class="strip" aria-hidden="true">{spots}</div></header>
<label class="search"><input id="q" type="search" placeholder="Traži po naslovu, predmetu ili autoru" aria-label="Pretraga prezentacija"></label>
<div class="chips" role="group" aria-label="Predmeti">{chips}</div>
<ul id="list">{rows}</ul>
<p id="empty">Nijedna prezentacija ne odgovara pretrazi.</p>
<footer>© 2026 Oleg Lučić i koautori navedeni uz svaku prezentaciju. Sva prava zadržana. Sadržaj nije dozvoljeno kopirati, menjati ni objavljivati bez dozvole autora. Slike pripadaju svojim autorima.</footer>
</main><script>
const q=document.getElementById('q'),items=[...document.querySelectorAll('.item')],chips=[...document.querySelectorAll('.chip')];let subj='';
function f(){{const t=q.value.trim().toLowerCase();let n=0;items.forEach(a=>{{const ok=(!subj||a.dataset.s===subj)&&(!t||a.dataset.q.includes(t));a.parentNode.style.display=ok?'':'none';n+=ok}});document.getElementById('empty').style.display=n?'none':'block'}}
q.oninput=f;chips.forEach(c=>c.onclick=()=>{{subj=c.dataset.s;chips.forEach(x=>{{x.classList.toggle('on',x===c);x.setAttribute('aria-pressed',x===c)}});f()}});
</script></body></html>"""
Path("src").mkdir(exist_ok=True)
Path("src/index.html").write_text(page)
print("src/index.html", len(items), "prezentacija")
