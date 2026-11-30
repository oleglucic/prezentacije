"""Spakuje Slides deck (project/ folder) u jedan samostalan HTML fajl sa pregledačem.
Upotreba: python3 build_deck.py <project_dir> <blob_dir> <out.html>
"""
import base64, io, json, re, sys
from pathlib import Path
from PIL import Image

proj, blobs, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
deck = json.loads((proj / "deck.json").read_text())
css = (proj / "deck.css").read_text()
fonts = "".join(f'<link rel="stylesheet" href="{f["href"]}">' for f in deck.get("faces", {}).values() if "href" in f)


def data_uri(blob_id):
    p = blobs / blob_id
    im = Image.open(p)
    buf = io.BytesIO()
    if p.stat().st_size < 120_000:
        if max(im.size) > 1400:
            im.thumbnail((1400, 1400))
        im.save(buf, "PNG", optimize=True)
        mime = "image/png"
    else:
        im = im.convert("RGB")
        im.thumbnail((1400, 1400))
        im.save(buf, "JPEG", quality=82)
        mime = "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode()


slides = []
for sid in deck["order"]:
    s = (proj / "slides" / f"{sid}.html").read_text()
    s = re.sub(r"<aside>.*?</aside>", "", s, flags=re.S)
    s = re.sub(r'src="/_blob/([0-9a-f]+)"', lambda m: f'src="{data_uri(m.group(1))}"', s)
    slides.append(s)

title = deck["title"]
html = f"""<!doctype html><html lang="sr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><title>{title}</title>{fonts}
<style>
html,body{{margin:0;height:100%;background:#0E1621;overflow:hidden;font-family:'Atkinson Hyperlegible',Verdana,sans-serif;-webkit-user-select:none;user-select:none}}
#vp{{position:fixed;inset:0;overflow:hidden}}
#stage{{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0}}
#stage>section{{position:absolute;inset:0;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden;display:none !important}}
#stage>section.on{{display:flex !important}}
{css}
#bar{{position:fixed;left:50%;bottom:calc(14px + env(safe-area-inset-bottom));transform:translateX(-50%);display:flex;align-items:center;gap:6px;padding:6px;border-radius:999px;font-size:15px;background:var(--ui-bg);color:var(--ui-fg);box-shadow:0 0 0 1px var(--ui-ring);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);opacity:0;pointer-events:none;transition:opacity .25s}}
@media (hover:hover){{body:hover #bar{{opacity:1;pointer-events:auto}}}}
#bar.show,#bar:focus-within{{opacity:1;pointer-events:auto}}
#bar button,#bar a{{background:transparent;color:var(--ui-fg);border:0;border-radius:999px;padding:9px 14px;font:inherit;cursor:pointer;text-decoration:none;white-space:nowrap}}
#bar button:hover,#bar a:hover{{background:var(--ui-hover)}}
#bar button:focus-visible,#bar a:focus-visible,#fsb:focus-visible{{outline:2px solid var(--ui-fg);outline-offset:2px}}
#bar span{{min-width:64px;text-align:center;font-variant-numeric:tabular-nums}}
#fsb{{position:fixed;right:calc(14px + env(safe-area-inset-right));bottom:calc(14px + env(safe-area-inset-bottom));width:46px;height:46px;border-radius:50%;border:0;display:grid;place-items:center;background:var(--ui-bg);color:var(--ui-fg);box-shadow:0 0 0 1px var(--ui-ring);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);cursor:pointer;opacity:.8;transition:opacity .2s}}
#fsb:hover{{opacity:1}}
#fsb svg{{width:20px;height:20px}}
body.ui-dark{{--ui-bg:rgba(23,34,49,.86);--ui-fg:#F1F4F1;--ui-ring:rgba(241,244,241,.18);--ui-hover:rgba(241,244,241,.14)}}
body.ui-light{{--ui-bg:rgba(241,244,241,.9);--ui-fg:#172231;--ui-ring:rgba(23,34,49,.2);--ui-hover:rgba(23,34,49,.08)}}
@media (max-width:600px){{#copy{{display:none}}#bar a{{padding:9px 10px}}}}
#copy{{padding:0 10px;opacity:.7;font-size:12px;white-space:nowrap}}
body.fs #bar,body.fs #hint,body.fs #fsb{{display:none !important}}
body.fs.idle{{cursor:none}}
@media (orientation:portrait) and (max-width:700px){{#hint{{display:block}}}}
#hint{{display:none;position:fixed;top:12px;left:0;right:0;text-align:center;color:#C6CFD8;font-size:14px}}
</style></head><body>
<div id="vp"><div id="stage">{''.join(slides)}</div></div>
<div id="hint">Okreni telefon za veći prikaz</div>
<button id="fsb" aria-label="Ceo ekran" title="Ceo ekran (F)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button>
<div id="bar"><a href="../index.html">← Sve prezentacije</a><button id="prev" aria-label="Prethodni slajd">‹</button><span id="num"></span><button id="next" aria-label="Sledeći slajd">›</button><button id="fs">Ceo ekran</button><small id="copy">© 2026 Oleg Lučić i koautori. Sva prava zadržana.</small></div>
<script>
const S=[...document.querySelectorAll('#stage>section')],st=document.getElementById('stage'),num=document.getElementById('num'),bar=document.getElementById('bar');
let i=Math.max(0,Math.min(S.length-1,(parseInt(location.hash.slice(1))||1)-1));
function fit(){{const W=document.documentElement.clientWidth,H=document.documentElement.clientHeight,k=Math.min(W/1920,H/1080);st.style.transform=`translate(${{(W-1920*k)/2}}px,${{(H-1080*k)/2}}px) scale(${{k}})`;}}
function lum(c){{const m=c.match(/[\\d.]+/g);if(!m)return 1;const [r,g,b]=m.map(Number).map(v=>{{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)}});return .2126*r+.7152*g+.0722*b}}
function theme(){{const bg=getComputedStyle(S[i]).backgroundColor;const d=lum(bg)<.35;document.body.classList.toggle('ui-dark',!d);document.body.classList.toggle('ui-light',d)}}
function show(n){{i=Math.max(0,Math.min(S.length-1,n));S.forEach((s,j)=>s.classList.toggle('on',j===i));theme();num.textContent=(i+1)+' / '+S.length;history.replaceState(null,'','#'+(i+1));}}
addEventListener('resize',fit);fit();show(i);
function fsc(){{document.body.classList.toggle('fs',!!(document.fullscreenElement||document.webkitFullscreenElement))}}document.addEventListener('fullscreenchange',fsc);document.addEventListener('webkitfullscreenchange',fsc);
let it;addEventListener('mousemove',()=>{{document.body.classList.remove('idle');clearTimeout(it);it=setTimeout(()=>document.body.classList.add('idle'),1500)}});
document.getElementById('prev').onclick=e=>{{e.stopPropagation();show(i-1)}};
document.getElementById('next').onclick=e=>{{e.stopPropagation();show(i+1)}};
function toggleFs(){{const d=document.documentElement;(document.fullscreenElement||document.webkitFullscreenElement)?(document.exitFullscreen||document.webkitExitFullscreen).call(document):(d.requestFullscreen||d.webkitRequestFullscreen).call(d)}}
const canFs=!!(document.documentElement.requestFullscreen||document.documentElement.webkitRequestFullscreen);if(!canFs){{document.getElementById('fsb').style.display='none';document.getElementById('fs').style.display='none'}}
document.getElementById('fsb').onclick=e=>{{e.stopPropagation();toggleFs()}};
document.getElementById('fs').onclick=e=>{{e.stopPropagation();toggleFs()}};
addEventListener('keydown',e=>{{if(['ArrowRight','PageDown',' ','Enter'].includes(e.key))show(i+1);if(['ArrowLeft','PageUp','Backspace'].includes(e.key))show(i-1);if(e.key==='Home')show(0);if(e.key==='End')show(S.length-1);if(e.key==='f')document.getElementById('fs').click();}});
let x0=null;addEventListener('touchstart',e=>{{x0=e.touches[0].clientX}},{{passive:true}});
addEventListener('touchend',e=>{{if(x0===null)return;const dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>40)show(i+(dx<0?1:-1));else if(!document.body.classList.contains('fs')){{bar.classList.add('show');setTimeout(()=>bar.classList.remove('show'),2500)}}x0=null}});
addEventListener('click',e=>{{if(e.target.closest('#bar,#fsb'))return;if(matchMedia('(hover:hover)').matches)show(i+(e.clientX>innerWidth/3?1:-1));}});
</script></body></html>"""
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(html)
print(out, len(html) // 1024, "KB")
