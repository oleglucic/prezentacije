#!/usr/bin/env python3
"""Dodaje prezentaciju na sajt.

  python3 dodaj.py IZVOR --naslov "Naslov" --predmet Hemija --datum 2026-12-01 [--autori "Ime, Ime"] [--slug ime-fajla]

IZVOR može biti:
  - fajl .pdf
  - fajl .pptx / .ppt / .odp  (pretvara se u PDF, original ostaje za preuzimanje)
  - link na Google Slides
  - folder Claude Slides prezentacije (u njemu je deck.json), uz --slike FOLDER sa slikama (_blob)

Posle dodavanja: PREZ_LOZINKA=... ./encrypt.sh
"""
import argparse, base64, io, json, re, shutil, subprocess, sys, tempfile, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from alati.viewer import page

ROOT = Path(__file__).parent
LUM_JS = "function lumOf(c){const m=c.match(/[\\d.]+/g);if(!m)return 1;const [r,g,b]=m.slice(0,3).map(Number).map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*r+.7152*g+.0722*b}"


def slugify(s):
    s = s.replace("đ", "dj").replace("Đ", "Dj")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60]


# ---------- HTML prezentacija (Claude Slides) ----------
def build_html_deck(proj: Path, blobs: Path, title: str):
    from PIL import Image
    deck = json.loads((proj / "deck.json").read_text())
    css = (proj / "deck.css").read_text()
    fonts = "".join(f'<link rel="stylesheet" href="{f["href"]}">' for f in deck.get("faces", {}).values() if "href" in f)

    def data_uri(bid):
        p = blobs / bid
        im = Image.open(p)
        buf = io.BytesIO()
        if p.stat().st_size < 120_000:
            if max(im.size) > 1400:
                im.thumbnail((1400, 1400))
            im.save(buf, "PNG", optimize=True); mime = "image/png"
        else:
            im = im.convert("RGB"); im.thumbnail((1400, 1400))
            im.save(buf, "JPEG", quality=82); mime = "image/jpeg"
        return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode()

    slides = []
    for sid in deck["order"]:
        s = (proj / "slides" / f"{sid}.html").read_text()
        s = re.sub(r"<aside>.*?</aside>", "", s, flags=re.S)
        s = re.sub(r'src="/_blob/([0-9a-f]+)"', lambda m: f'src="{data_uri(m.group(1))}"', s)
        slides.append(s)
    stage_css = """#stage{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0}
#stage>section{position:absolute;top:0;left:0;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden;display:none !important}
#stage>section.on,#stage>section.leave{display:flex !important}
#stage>section.on{z-index:2}#stage>section.leave{z-index:1;pointer-events:none}
@keyframes tfi{from{opacity:0}}@keyframes tfo{to{opacity:0}}
@keyframes tpi{from{transform:translateX(100%)}}@keyframes tpo{to{transform:translateX(-100%)}}
@keyframes tpib{from{transform:translateX(-100%)}}@keyframes tpob{to{transform:translateX(100%)}}
#stage>section.in-fade{animation:tfi .5s ease both}#stage>section.out-fade{animation:tfo .5s ease both}
#stage>section.in-push{animation:tpi .6s cubic-bezier(.65,0,.35,1) both}#stage>section.out-push{animation:tpo .6s cubic-bezier(.65,0,.35,1) both}
#stage>section.in-pushb{animation:tpib .6s cubic-bezier(.65,0,.35,1) both}#stage>section.out-pushb{animation:tpob .6s cubic-bezier(.65,0,.35,1) both}
@media (prefers-reduced-motion:reduce){#stage *,#stage>section{animation:none !important}}
""" + css
    js = LUM_JS + """
const S=[...document.querySelectorAll('#stage>section')],st=document.getElementById('stage');
const V={n:S.length,ready:Promise.resolve(),
 cur:-1,t:null,
 show(i){const p=this.cur;this.cur=i;if(p===i)return;const T=['on','leave','in-fade','out-fade','in-push','out-push','in-pushb','out-pushb'];
  S.forEach(s=>s.classList.remove(...T));clearTimeout(this.t);
  if(p<0){S[i].classList.add('on');return}
  const fwd=i>p,from=fwd?S[p]:S[i];let k=(from.dataset.transition||'fade');if(k!=='push')k='fade';if(k==='push'&&!fwd)k='pushb';
  S[p].classList.add('leave','out-'+k);S[i].classList.add('on','in-'+k);
  this.t=setTimeout(()=>{S[p].classList.remove('leave','out-'+k);S[i].classList.remove('in-'+k)},650)},
 lum(i){return lumOf(getComputedStyle(S[i]).backgroundColor)},
 fit(){const W=document.documentElement.clientWidth,H=document.documentElement.clientHeight,k=Math.min(W/1920,H/1080);st.style.transform=`translate(${(W-1920*k)/2}px,${(H-1080*k)/2}px) scale(${k})`}};
"""
    return page(title, f'<div id="stage">{"".join(slides)}</div>', js, css=stage_css, head=fonts), len(slides)


# ---------- PDF (i PowerPoint pretvoren u PDF) ----------
PDF_CSS = "#cv{position:absolute;left:0;top:0;background:#fff;box-shadow:0 0 0 1px rgba(255,255,255,.04)}"
PDF_JS = """
import * as pdfjsLib from '../lib/pdf.min.mjs';
pdfjsLib.GlobalWorkerOptions.workerSrc = new URL('../lib/pdf.worker.min.mjs', location.href).href;
const bytes = Uint8Array.from(atob(document.getElementById('pdf').textContent.trim()), c => c.charCodeAt(0));
const cv = document.getElementById('cv'), ctx = cv.getContext('2d');
let doc, cur = 0, task = null; const lums = {};
async function render(){
  const p = await doc.getPage(cur + 1);
  const W = document.documentElement.clientWidth, H = document.documentElement.clientHeight;
  const v1 = p.getViewport({scale: 1}), k = Math.min(W / v1.width, H / v1.height), dpr = Math.min(window.devicePixelRatio || 1, 2.5);
  const vp = p.getViewport({scale: k * dpr});
  if (task) { try { task.cancel(); } catch (e) {} }
  const off = document.createElement('canvas'); off.width = vp.width; off.height = vp.height;
  task = p.render({canvasContext: off.getContext('2d'), viewport: vp});
  try { await task.promise; } catch (e) { return; }
  cv.width = vp.width; cv.height = vp.height; ctx.drawImage(off, 0, 0);
  const w = vp.width / dpr, h = vp.height / dpr;
  Object.assign(cv.style, {width: w + 'px', height: h + 'px', left: (W - w) / 2 + 'px', top: (H - h) / 2 + 'px'});
  const px = ctx.getImageData(Math.floor(vp.width * .5), Math.floor(vp.height - 4), 1, 1).data;
  const lin = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); };
  lums[cur] = .2126 * lin(px[0]) + .7152 * lin(px[1]) + .0722 * lin(px[2]);
}
const V = {n: 0,
  ready: (async () => { doc = await pdfjsLib.getDocument({data: bytes}).promise; V.n = doc.numPages; })(),
  async show(i){ cur = i; await render(); },
  lum(i){ return lums[i] || 0; },
  fit(){ if (doc) render(); }};
"""
DL_JS = """
document.getElementById('dl').addEventListener('click', e => {
  e.preventDefault(); e.stopPropagation();
  const b = Uint8Array.from(atob(document.getElementById('orig').textContent.trim()), c => c.charCodeAt(0));
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([b])); a.download = document.getElementById('dl').dataset.name; a.click();
});
"""


def build_pdf(pdf: Path, title: str, original: Path | None = None):
    b64 = base64.b64encode(pdf.read_bytes()).decode()
    body = f'<canvas id="cv"></canvas><script type="text/plain" id="pdf">{b64}</script>'
    extra, js = "", PDF_JS
    if original:
        ob = base64.b64encode(original.read_bytes()).decode()
        body += f'<script type="text/plain" id="orig">{ob}</script>'
        ext = original.suffix.lower()
        extra = f'<a id="dl" href="#" data-name="{slugify(title)}{ext}">Preuzmi {ext}</a>'
        js += DL_JS
    pages = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout).group(1))
    return page(title, body, js, css=PDF_CSS, extra_buttons=extra, module=True), pages


def build_office(src: Path, title: str):
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", td, str(src)], check=True, capture_output=True, timeout=300)
        pdf = Path(td) / (src.stem + ".pdf")
        return build_pdf(pdf, title, original=src)


# ---------- Google Slides ----------
GS_CSS = "#gs{position:absolute;border:0;background:#0E1621}"
GS_JS = """
const f = document.getElementById('gs');
const V = {n: null, staticLum: 0, ready: Promise.resolve(),
  fit(){ const W = document.documentElement.clientWidth, H = document.documentElement.clientHeight, k = Math.min(W / 16, H / 9), w = 16 * k, h = 9 * k;
    Object.assign(f.style, {width: w + 'px', height: h + 'px', left: (W - w) / 2 + 'px', top: (H - h) / 2 + 'px'}); }};
"""


def build_gslides(url: str, title: str):
    m = re.search(r"/presentation/d/e/([\w-]+)", url)
    if m:
        embed = f"https://docs.google.com/presentation/d/e/{m.group(1)}/embed?start=false&loop=false&delayms=60000"
    else:
        m = re.search(r"/presentation/d/([\w-]+)", url)
        if not m:
            sys.exit("Ne prepoznajem Google Slides link.")
        embed = f"https://docs.google.com/presentation/d/{m.group(1)}/embed?start=false&loop=false&delayms=60000"
    body = f'<iframe id="gs" src="{embed}" allowfullscreen allow="fullscreen" title="{title}"></iframe>'
    return page(title, body, GS_JS, css=GS_CSS), None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("izvor"); ap.add_argument("--naslov", required=True); ap.add_argument("--predmet", required=True)
    ap.add_argument("--datum", required=True, help="GGGG-MM-DD"); ap.add_argument("--autori", default="")
    ap.add_argument("--slug"); ap.add_argument("--slike", help="folder sa slikama za Claude Slides prezentaciju")
    a = ap.parse_args()
    src = a.izvor
    if re.match(r"https?://docs\.google\.com/presentation", src):
        html, n = build_gslides(src, a.naslov); kind = "gslides"
    else:
        p = Path(src)
        if p.is_dir() and (p / "deck.json").exists():
            html, n = build_html_deck(p, Path(a.slike or p / "_blob"), a.naslov); kind = "html"
        elif p.suffix.lower() == ".pdf":
            html, n = build_pdf(p, a.naslov); kind = "pdf"
        elif p.suffix.lower() in (".pptx", ".ppt", ".odp"):
            html, n = build_office(p, a.naslov); kind = "pptx"
        else:
            sys.exit("Nepoznat format: " + src)
    slug = a.slug or slugify(f"{a.predmet} {a.naslov}")
    out = ROOT / "src" / "p" / f"{slug}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    db = ROOT / "presentations.json"
    items = json.loads(db.read_text()) if db.exists() else []
    items = [x for x in items if x["file"] != f"p/{slug}.html"]
    items.append({"file": f"p/{slug}.html", "title": a.naslov, "subject": a.predmet, "date": a.datum,
                  "authors": a.autori, "slides": n, "type": kind})
    db.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n")
    lib = ROOT / "lib"
    if kind in ("pdf", "pptx") and not (lib / "pdf.min.mjs").exists():
        lib.mkdir(parents=True, exist_ok=True)
        for f in ("pdf.min.mjs", "pdf.worker.min.mjs"):
            shutil.copy(ROOT / "node_modules/pdfjs-dist/build" / f, lib / f)
    subprocess.run([sys.executable, str(ROOT / "build_index.py")], check=True, cwd=ROOT)
    print(f"Dodato: {a.naslov} ({kind}, {out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
