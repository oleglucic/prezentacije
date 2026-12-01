"""Zajednički pregledač: ista dugmad i ponašanje za HTML, PDF, PowerPoint i Google Slides.

page() pravi ceo HTML. Svaki format daje svoj "motor" (engine_js) koji definiše objekat V:
  V.n            broj slajdova (null ako format sam upravlja, npr. Google Slides)
  V.show(i)      prikaži slajd i (od 0)
  V.lum(i)       svetlina pozadine slajda 0..1 (za boju dugmića), može biti async
  V.fit()        prilagodi veličinu ekranu
"""
import html as _html

COPY = "© 2026 Oleg Lučić i koautori. Sva prava zadržana."
FONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400..800&family=Atkinson+Hyperlegible:wght@400;700&display=swap">'

CHROME_CSS = """
html,body{margin:0;height:100%;background:#0E1621;overflow:hidden;font-family:'Atkinson Hyperlegible',Verdana,sans-serif;-webkit-user-select:none;user-select:none}
#vp{position:fixed;top:0;right:0;bottom:0;left:0;overflow:hidden}
#bar{position:fixed;left:50%;bottom:calc(14px + env(safe-area-inset-bottom));transform:translateX(-50%);display:flex;align-items:center;gap:6px;padding:6px;border-radius:999px;font-size:15px;background:var(--ui-bg);color:var(--ui-fg);box-shadow:0 0 0 1px var(--ui-ring);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);opacity:0;pointer-events:none;transition:opacity .25s;z-index:5}
@media (hover:hover){body:hover #bar{opacity:1;pointer-events:auto}}
#bar.show,#bar:focus-within{opacity:1;pointer-events:auto}
#bar button,#bar a{background:transparent;color:var(--ui-fg);border:0;border-radius:999px;padding:9px 14px;font:inherit;cursor:pointer;text-decoration:none;white-space:nowrap}
#bar button:hover,#bar a:hover{background:var(--ui-hover)}
#bar button:focus-visible,#bar a:focus-visible,#fsb:focus-visible{outline:2px solid var(--ui-fg);outline-offset:2px}
#bar #num{min-width:64px;text-align:center;font-variant-numeric:tabular-nums}
#bar .ic{width:18px;height:18px;display:block}
#bar .back{display:inline-flex;align-items:center;gap:8px}
#bar #prev,#bar #next{padding:9px 11px}
#xfs{position:fixed;top:calc(14px + env(safe-area-inset-top));right:calc(14px + env(safe-area-inset-right));display:none;align-items:center;gap:10px;padding:14px 20px;border:0;border-radius:999px;font:inherit;font-size:18px;background:var(--ui-bg);color:var(--ui-fg);box-shadow:0 0 0 1px var(--ui-ring);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);cursor:pointer;z-index:6;opacity:0;transition:opacity .25s}
#xfs .ic{width:22px;height:22px}
body.fs #xfs{display:flex}
body.fs.last #xfs{opacity:1}
body.fs.static #xfs{opacity:.35}
body.fs:not(.last):not(.static) #xfs{display:none}
#fsb{position:fixed;right:calc(14px + env(safe-area-inset-right));bottom:calc(14px + env(safe-area-inset-bottom));width:46px;height:46px;border-radius:50%;border:0;display:grid;place-items:center;background:var(--ui-bg);color:var(--ui-fg);box-shadow:0 0 0 1px var(--ui-ring);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);cursor:pointer;opacity:.8;transition:opacity .2s;z-index:5}
#fsb:hover{opacity:1}
#fsb svg{width:20px;height:20px}
body.ui-dark{--ui-bg:rgba(23,34,49,.86);--ui-fg:#F1F4F1;--ui-ring:rgba(241,244,241,.18);--ui-hover:rgba(241,244,241,.14)}
body.ui-light{--ui-bg:rgba(241,244,241,.9);--ui-fg:#172231;--ui-ring:rgba(23,34,49,.2);--ui-hover:rgba(23,34,49,.08)}
#copy{padding:0 10px;opacity:.7;font-size:12px;white-space:nowrap}
@media (max-width:600px){#copy{display:none}#bar a{padding:9px 10px}#bar .lbl{display:none}}
body.fs #bar,body.fs #hint,body.fs #fsb{display:none !important}
body.fs.idle{cursor:none}
#hint{display:none;position:fixed;top:12px;left:0;right:0;text-align:center;color:#C6CFD8;font-size:14px;z-index:4}
@media (orientation:portrait) and (max-width:700px){body.paged #hint{display:block}}
#load{position:fixed;top:0;right:0;bottom:0;left:0;display:flex;align-items:center;justify-content:center;color:#C6CFD8;font-size:15px}
"""

CHROME_JS = """
const bar=document.getElementById('bar'),num=document.getElementById('num');
let i=0;
function setTheme(l){const d=l<.35;document.body.classList.toggle('ui-dark',!d);document.body.classList.toggle('ui-light',d)}
async function go(n){if(!V.n)return;i=Math.max(0,Math.min(V.n-1,n));await V.show(i);num.textContent=(i+1)+' / '+V.n;B.classList.toggle('last',i===V.n-1);history.replaceState(null,'','#'+(i+1));setTheme(await V.lum(i))}
function fsc(){document.body.classList.toggle('fs',!!(document.fullscreenElement||document.webkitFullscreenElement))}
document.addEventListener('fullscreenchange',fsc);document.addEventListener('webkitfullscreenchange',fsc);
let it,xt;const B=document.body;
addEventListener('mousemove',()=>{B.classList.remove('idle');clearTimeout(it);it=setTimeout(()=>B.classList.add('idle'),1500)});
document.getElementById('xfs').onclick=e=>{e.stopPropagation();(document.exitFullscreen||document.webkitExitFullscreen).call(document)};
function toggleFs(){const d=document.documentElement;(document.fullscreenElement||document.webkitFullscreenElement)?(document.exitFullscreen||document.webkitExitFullscreen).call(document):(d.requestFullscreen||d.webkitRequestFullscreen).call(d)}
if(!(document.documentElement.requestFullscreen||document.documentElement.webkitRequestFullscreen)){document.getElementById('fsb').style.display='none';document.getElementById('fs').style.display='none'}
document.getElementById('fsb').onclick=e=>{e.stopPropagation();toggleFs()};
document.getElementById('fs').onclick=e=>{e.stopPropagation();toggleFs()};
document.getElementById('prev').onclick=e=>{e.stopPropagation();go(i-1)};
document.getElementById('next').onclick=e=>{e.stopPropagation();go(i+1)};
addEventListener('keydown',e=>{if(['ArrowRight','PageDown',' ','Enter'].includes(e.key))go(i+1);if(['ArrowLeft','PageUp','Backspace'].includes(e.key))go(i-1);if(e.key==='Home')go(0);if(e.key==='End')go(V.n-1);if(e.key==='f')toggleFs()});
let x0=null;addEventListener('touchstart',e=>{x0=e.touches[0].clientX},{passive:true});
let lastTouch=0;
addEventListener('touchend',e=>{lastTouch=Date.now();if(x0===null||e.target.closest('#bar,#fsb,#xfs'))return;const x=e.changedTouches[0].clientX,dx=x-x0;x0=null;
 if(Math.abs(dx)>40&&V.n){go(i+(dx<0?1:-1));return}
 const w=innerWidth;if(V.n&&x<w*.25){go(i-1);return}if(V.n&&x>w*.75){go(i+1);return}
 if(!B.classList.contains('fs')){bar.classList.add('show');setTimeout(()=>bar.classList.remove('show'),2500)}});
addEventListener('click',e=>{if(Date.now()-lastTouch<800)return;if(e.target.closest('#bar,#fsb,#xfs,a,iframe'))return;if(V.n&&matchMedia('(hover:hover)').matches)go(i+(e.clientX>innerWidth/3?1:-1))});
addEventListener('resize',()=>V.fit());
window.__ok=true;
(async()=>{await V.ready;const l=document.getElementById('load');if(l)l.remove();V.fit();
 window.__ok=true;
 if(V.n){document.body.classList.add('paged');go((parseInt(location.hash.slice(1))||1)-1)}
 else{['prev','next','num'].forEach(x=>document.getElementById(x).style.display='none');B.classList.add('static');setTheme(V.staticLum||0)}})();
"""

ICON = lambda d: f'<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{d}"/></svg>'
BACK = ICON("M19 12H5M11 6l-6 6 6 6")
PREV = ICON("M15 6l-6 6 6 6")
NEXT = ICON("M9 6l6 6-6 6")
EXIT = ICON("M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5")
FS_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>'


def page(title, body, engine_js, css="", head="", extra_buttons="", module=False):
    t = _html.escape(title)
    return f"""<!doctype html><html lang="sr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<title>{t}</title>{FONTS}{head}
<style>{CHROME_CSS}{css}</style></head><body class="ui-dark">
<div id="load">Učitavam…</div>
<script>
(function(){{
 window.__ok=false;var done=false;
 function rescue(){{
  if(window.__ok||done)return;done=true;
  var l=document.getElementById('load');if(l&&l.parentNode)l.parentNode.removeChild(l);
  var st=document.getElementById('stage');if(!st)return;
  var S=st.querySelectorAll('section'),i=0;
  function fit(){{var W=document.documentElement.clientWidth,H=document.documentElement.clientHeight,k=Math.min(W/1920,H/1080);
   var t='translate('+((W-1920*k)/2)+'px,'+((H-1080*k)/2)+'px) scale('+k+')';st.style.transform=t;st.style.webkitTransform=t;}}
  function show(n){{i=Math.max(0,Math.min(S.length-1,n));for(var j=0;j<S.length;j++){{var c=S[j].className.split(' '),o=[];for(var q=0;q<c.length;q++){{var x=c[q];if(x&&x!=='on'&&x!=='leave'&&x.indexOf('in-')!==0&&x.indexOf('out-')!==0)o.push(x);}}if(j===i)o.push('on');S[j].className=o.join(' ');}}
   var num=document.getElementById('num');if(num)num.textContent=(i+1)+' / '+S.length;}}
  fit();show(0);window.addEventListener('resize',fit);
  document.addEventListener('keydown',function(e){{var k=e.keyCode;if(k===39||k===34||k===32||k===13)show(i+1);if(k===37||k===33||k===8)show(i-1);}});
  document.addEventListener('click',function(e){{var t=e.target;while(t&&t!==document.body){{if(t.id==='bar'||t.id==='fsb'||t.id==='xfs')return;t=t.parentNode;}}show(i+(e.clientX>window.innerWidth/3?1:-1));}});
  var p=document.getElementById('prev'),n=document.getElementById('next');
  if(p)p.onclick=function(e){{e.stopPropagation();show(i-1)}};if(n)n.onclick=function(e){{e.stopPropagation();show(i+1)}};
  var fb=document.getElementById('fsb');if(fb)fb.onclick=function(e){{e.stopPropagation();var d=document.documentElement;(d.requestFullscreen||d.webkitRequestFullscreen||d.webkitRequestFullScreen||function(){{}}).call(d);}};
 }}
 window.addEventListener('error',function(){{setTimeout(rescue,1500)}});
 setTimeout(rescue,4000);
}})();
</script>

<div id="vp">{body}</div>
<div id="hint">Okreni telefon za veći prikaz</div>
<button id="fsb" aria-label="Ceo ekran" title="Ceo ekran (F)">{FS_ICON}</button>
<button id="xfs" aria-label="Izađi iz celog ekrana">{EXIT}<span>Izađi</span></button>
<div id="bar"><a href="../index.html" class="back">{BACK}<span class="lbl">Sve prezentacije</span></a><button id="prev" aria-label="Prethodni slajd">{PREV}</button><span id="num"></span><button id="next" aria-label="Sledeći slajd">{NEXT}</button>{extra_buttons}<button id="fs">Ceo ekran</button><small id="copy">{COPY}</small></div>
<script{' type="module"' if module else ''}>
{engine_js}
{CHROME_JS}
</script></body></html>"""
