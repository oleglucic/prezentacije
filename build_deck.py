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
<meta name="robots" content="noindex,nofollow"><title>{title}</title>{fonts}
<style>
html,body{{margin:0;height:100%;background:#0E1621;overflow:hidden;font-family:'Atkinson Hyperlegible',Verdana,sans-serif;-webkit-user-select:none;user-select:none}}
#stage{{position:absolute;left:50%;top:50%;width:1920px;height:1080px;transform-origin:0 0}}
#stage>section{{position:absolute;inset:0;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden;display:none !important}}
#stage>section.on{{display:flex !important}}
{css}
#bar{{position:fixed;left:0;right:0;bottom:0;display:flex;justify-content:center;align-items:center;gap:12px;padding:10px 12px calc(10px + env(safe-area-inset-bottom));color:#C6CFD8;font-size:15px;opacity:0;transition:opacity .3s}}
body:hover #bar,#bar.show{{opacity:1}}
#bar button{{background:rgba(241,244,241,.12);color:#F1F4F1;border:0;border-radius:8px;padding:8px 14px;font:inherit;cursor:pointer}}
#bar a{{color:#C6CFD8;margin-right:auto;text-decoration:none}}
#bar span{{min-width:64px;text-align:center}}
#copy{{margin-left:auto;color:rgba(198,207,216,.6);font-size:12px}}
body.fs #bar,body.fs #hint{{display:none !important}}
body.fs.idle{{cursor:none}}
@media (orientation:portrait) and (max-width:700px){{#hint{{display:block}}}}
#hint{{display:none;position:fixed;top:12px;left:0;right:0;text-align:center;color:#C6CFD8;font-size:14px}}
</style></head><body>
<div id="stage">{''.join(slides)}</div>
<div id="hint">Okreni telefon za veći prikaz</div>
<div id="bar"><a href="../index.html">← Sve prezentacije</a><button id="prev" aria-label="Prethodni slajd">‹</button><span id="num"></span><button id="next" aria-label="Sledeći slajd">›</button><button id="fs">Ceo ekran</button><small id="copy">© 2026 Oleg Lučić i koautori. Sva prava zadržana.</small></div>
<script>
const S=[...document.querySelectorAll('#stage>section')],st=document.getElementById('stage'),num=document.getElementById('num'),bar=document.getElementById('bar');
let i=Math.max(0,Math.min(S.length-1,(parseInt(location.hash.slice(1))||1)-1));
function fit(){{const k=Math.min(innerWidth/1920,innerHeight/1080);st.style.transform=`scale(${{k}}) translate(-50%,-50%)`;}}
function show(n){{i=Math.max(0,Math.min(S.length-1,n));S.forEach((s,j)=>s.classList.toggle('on',j===i));num.textContent=(i+1)+' / '+S.length;history.replaceState(null,'','#'+(i+1));}}
addEventListener('resize',fit);fit();show(i);
function fsc(){{document.body.classList.toggle('fs',!!(document.fullscreenElement||document.webkitFullscreenElement))}}document.addEventListener('fullscreenchange',fsc);document.addEventListener('webkitfullscreenchange',fsc);
let it;addEventListener('mousemove',()=>{{document.body.classList.remove('idle');clearTimeout(it);it=setTimeout(()=>document.body.classList.add('idle'),1500)}});
document.getElementById('prev').onclick=e=>{{e.stopPropagation();show(i-1)}};
document.getElementById('next').onclick=e=>{{e.stopPropagation();show(i+1)}};
document.getElementById('fs').onclick=e=>{{e.stopPropagation();const d=document.documentElement;document.fullscreenElement?document.exitFullscreen():(d.requestFullscreen||d.webkitRequestFullscreen||(()=>{{}})).call(d)}};
addEventListener('keydown',e=>{{if(['ArrowRight','PageDown',' ','Enter'].includes(e.key))show(i+1);if(['ArrowLeft','PageUp','Backspace'].includes(e.key))show(i-1);if(e.key==='Home')show(0);if(e.key==='End')show(S.length-1);if(e.key==='f')document.getElementById('fs').click();}});
let x0=null;addEventListener('touchstart',e=>{{x0=e.touches[0].clientX}},{{passive:true}});
addEventListener('touchend',e=>{{if(x0===null)return;const dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>40)show(i+(dx<0?1:-1));else if(!document.body.classList.contains('fs')){{bar.classList.add('show');setTimeout(()=>bar.classList.remove('show'),2500)}}x0=null}});
addEventListener('click',e=>{{if(e.target.closest('#bar'))return;if(matchMedia('(hover:hover)').matches)show(i+(e.clientX>innerWidth/3?1:-1));}});
</script></body></html>"""
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(html)
print(out, len(html) // 1024, "KB")
