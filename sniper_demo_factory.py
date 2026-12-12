import argparse, base64, concurrent.futures, html, io, json, os, random, re, shutil, threading, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageOps, ImageStat

DNA = "full-frame 50mm f/1.8 commercial automotive DSLR photo, dark obsidian studio, overhead hex white LED bars, crisp liquid reflections, blank black plate, zero people, no hands, no text, no watermark"
AUTO_SLOTS = [
    ("hero-car.webp", 1200, 760, "horizontal", "black luxury suv dark studio", f"Dramatic low three-quarter front shot of mirror-gloss jet-black luxury SUV under hex LED detailing studio ceiling, reflective dark floor, {DNA}"),
    ("hero-mobile.webp", 780, 980, "vertical", "black car headlight dark", f"Vertical editorial shot of sculpted mirror-black luxury car bonnet and sharp glowing LED DRL headlamp reflecting hex studio lights, {DNA}"),
    ("ba-before.webp", 960, 640, "horizontal", "car hood scratches paint", f"Macro studio shot of black car hood paint under bright LED inspection light showing circular wash swirl marks and dull oxidation, {DNA}"),
    ("ba-after.webp", 960, 640, "horizontal", "glossy black car reflection", f"Macro studio shot of flawless jet-black corrected car hood paint with deep liquid mirror gloss reflecting crisp hex LED bars, {DNA}"),
    ("headlight-split.webp", 960, 640, "horizontal", "car headlight close up", f"Close-up 50/50 split macro of modern car headlamp with matte yellow tape down center, left half foggy yellow oxidized, right half crystal-clear glass optics, {DNA}"),
    ("ceramic-beads.webp", 960, 640, "horizontal", "water droplets black car", f"85mm macro low-angle shot of tight spherical water droplets beading sharply across mirror-gloss black ceramic coated fender, {DNA}"),
    ("interior-rhd.webp", 960, 640, "horizontal", "black leather car interior", f"Open front right door of Indian right-hand-drive SUV showing spotless matte-black perforated leather seats, right-side steering wheel, blank stainless sill, {DNA}"),
    ("bike-tank.webp", 960, 640, "horizontal", "black classic motorcycle tank", f"Three-quarter studio close-up of Royal Enfield style jet-black glossy teardrop fuel tank and polished chrome engine fins under white LED tubes, {DNA}"),
    ("polisher-action.webp", 960, 640, "horizontal", "car polishing detailing", f"Matte-black detailing trolley holding dual-action polisher with orange foam pad and folded grey microfibers beside glossy black car, {DNA}"),
    ("foam-wash.webp", 960, 640, "horizontal", "car snow foam wash", f"Thick snowy white pre-wash foam blanketing a dark SUV inside a dramatic backlit obsidian detailing bay, {DNA}"),
    ("wheel-caliper.webp", 960, 640, "horizontal", "black car alloy wheel", f"Low-angle 85mm close-up of spotless gloss-black sport alloy wheel, metallic gold brake caliper and satin matte tyre sidewall, {DNA}"),
    ("ppf-edge.webp", 960, 640, "horizontal", "glossy black car fender", f"Clean studio close-up of ultra-clear glossy paint protection film conforming smoothly over a sculpted jet-black car fender curve, {DNA}"),
    ("handover-sunset.webp", 960, 640, "horizontal", "black suv sunset modern", f"Golden-hour exterior delivery shot of mirror-gloss obsidian SUV parked outside sleek dark architectural glass detailing studio, {DNA}"),
    ("suv-profile.webp", 960, 640, "horizontal", "black sports car side dark", f"Dramatic low side-profile silhouette of gleaming jet-black SUV inside dark architectural detailing bay with warm gold rim lighting, {DNA}"),
]

CATALOG = {
    "car_detailing": ("Car & Bike Detailing Studio", "RESTORE. PROTECT. SHINE.", [
        {"id": 1, "icon": "✨", "short": "3-Step Polish", "cat": "Exterior", "img": "ba-after.webp", "title": "3-Step Machine Polishing & Swirl Removal", "dur": "3 hrs", "price": 1499, "desc": "Multi-stage rotary & DA correction removing swirls for liquid mirror reflection."},
        {"id": 2, "icon": "🛡️", "short": "Rubbing & Wax", "cat": "Exterior", "img": "polisher-action.webp", "title": "Heavy Rubbing & Carnauba Gloss Seal", "dur": "2 hrs", "price": 999, "desc": "Clears paint oxidation and micro-scratches finished with deep carnauba wax."},
        {"id": 3, "icon": "🧼", "short": "Interior Spa", "cat": "Interior", "img": "interior-rhd.webp", "title": "Interior Deep Cleaning & Vacuum Spa", "dur": "90 mins", "price": 799, "desc": "Seat extraction, roof-liner care, AC steam & factory matte leather finish."},
        {"id": 4, "icon": "🏍️", "short": "Bike Detail", "cat": "Bikes", "img": "bike-tank.webp", "title": "Bike Full Detailing & Chrome Polish", "dur": "60 mins", "price": 499, "desc": "Tank machine polish, chrome & exhaust restoration, and UV matte shield."},
        {"id": 5, "icon": "💡", "short": "Headlight Clear", "cat": "Protection", "img": "headlight-split.webp", "title": "Headlight Restoration + Teflon Coat", "dur": "90 mins", "price": 899, "desc": "Removes yellow hazing for sharp night beams + hydrophobic Teflon gloss."},
        {"id": 6, "icon": "💎", "short": "9H Ceramic / PPF", "cat": "Flagship", "img": "ceramic-beads.webp", "title": "9H Ceramic, Graphene Coat & PPF", "dur": "5 hrs", "price": 4999, "desc": "Multi-year 115° hydrophobic shield built for Indian sun, dust & monsoon."},
    ]),
    "jewellery_store": ("Fine Jewellery Atelier", "PURE. HALLMARKED. BESPOKE.", [
        {"id": 1, "icon": "👑", "short": "22K Bridal", "cat": "Gold", "img": "hero-car.webp", "title": "Bridal 22K BIS HUID Gold Sets", "dur": "Hallmarked", "price": 0, "desc": "Handcrafted chokers, rani haars, bangles & heritage jhumkas."},
        {"id": 2, "icon": "🥈", "short": "925 Silver", "cat": "Silver", "img": "ceramic-beads.webp", "title": "925 Sterling Silver & Gifting", "dur": "Certified", "price": 999, "desc": "Hallmarked silver articles, coins & luxury velvet presentation."},
        {"id": 3, "icon": "✨", "short": "Custom Order", "cat": "Custom", "img": "ba-after.webp", "title": "Bespoke Photo-to-Gold Order", "dur": "10-14d", "price": 0, "desc": "Send any reference photo on WhatsApp; crafted to your target weight."},
        {"id": 4, "icon": "💍", "short": "18K Daily", "cat": "Daily", "img": "interior-rhd.webp", "title": "Lightweight 18K Daily Wear", "dur": "Modern", "price": 4999, "desc": "Minimalist chains, rings & diamond-finish studs for everyday elegance."},
        {"id": 5, "icon": "⚖️", "short": "Exchange", "cat": "Exchange", "img": "polisher-action.webp", "title": "Instant Karatmeter Gold Exchange", "dur": "Live Test", "price": 0, "desc": "Transparent purity verification right in front of you."},
        {"id": 6, "icon": "📹", "short": "Video Tour", "cat": "Concierge", "img": "handover-sunset.webp", "title": "Private Video Showroom Tour", "dur": "From Home", "price": 0, "desc": "Preview newest designs and weight tags live on video call."},
    ]),
}

def ensure_assets(slug, cat, force=False):
    adir, sdir = Path("demos") / slug / "assets", Path(slug) / "assets"
    adir.mkdir(parents=True, exist_ok=True); sdir.mkdir(parents=True, exist_ok=True)
    logos = sorted([p for p in Path(".").rglob("logo.svg") if ".git" not in p.parts and p.stat().st_size > 80], key=lambda p: len(str(p)))
    if logos:
        for d in (adir, sdir):
            if logos[0].resolve() != (d / "logo.svg").resolve(): shutil.copy2(logos[0], d / "logo.svg")
    for f in sdir.glob("*.*"):
        if f.suffix.lower() in (".webp", ".jpg") and (not (adir / f.name).exists() or f.stat().st_size > (adir / f.name).stat().st_size):
            shutil.copy2(f, adir / f.name)

    slots = AUTO_SLOTS if cat == "car_detailing" else [(fn, w, h, ori, f"{cat.replace('_',' ')} luxury", f"Luxury {cat.replace('_',' ')} flagship showcase, {DNA}") for fn, w, h, ori, _, _ in AUTO_SLOTS]
    missing = [s for s in slots if force or not ((adir / s[0]).exists() and (adir / s[0]).stat().st_size > 4000)]
    if not missing:
        print(f"ASSETS READY: {len(slots)}/{len(slots)} WebP visuals found for {slug}.", flush=True)
        return

    print(f"AUTO-ASSET ENGINE: Generating {len(missing)} missing WebP visuals for {slug}...", flush=True)
    hf_tok = os.environ.get("HF_TOKEN", "").strip()
    cf_acc, cf_tok = os.environ.get("CF_ACCOUNT_ID", "").strip(), os.environ.get("CF_API_TOKEN", "").strip()
    px_key = os.environ.get("PIXABAY_API_KEY", "").strip()
    lock, st = threading.Lock(), {"hf": True, "cf": True, "px": set()}

    def to_webp(raw, w, h):
        im = Image.open(io.BytesIO(raw)); im.load()
        if im.width < 360 or im.height < 360 or ImageStat.Stat(im.convert("L")).stddev[0] < 13: raise ValueError("bad")
        buf = io.BytesIO(); ImageOps.fit(im.convert("RGB"), (w, h), method=Image.Resampling.LANCZOS).save(buf, format="WEBP", quality=82, method=6)
        return buf.getvalue()

    def build_one(slot):
        fn, w, h, ori, q, prompt = slot
        data = None
        if hf_tok and st["hf"]:
            try:
                req = urllib.request.Request("https://router.huggingface.co/hf-inference/models/black-forest-labs/FLUX.1-schnell", data=json.dumps({"inputs": prompt}).encode(), headers={"Authorization": f"Bearer {hf_tok}", "Content-Type": "application/json"})
                data = to_webp(urllib.request.urlopen(req, timeout=45).read(), w, h)
            except Exception as e:
                if "402" in str(e) or "429" in str(e): st["hf"] = False
        if not data and cf_acc and cf_tok and st["cf"]:
            try:
                req = urllib.request.Request(f"https://api.cloudflare.com/client/v4/accounts/{cf_acc}/ai/run/@cf/black-forest-labs/flux-1-schnell", data=json.dumps({"prompt": prompt, "steps": 4}).encode(), headers={"Authorization": f"Bearer {cf_tok}", "Content-Type": "application/json"})
                raw = urllib.request.urlopen(req, timeout=35).read()
                if raw.lstrip().startswith(b"{"): raw = base64.b64decode(json.loads(raw.decode())["result"]["image"])
                data = to_webp(raw, w, h)
            except Exception: st["cf"] = False
        if not data:
            for m in ("flux", "turbo"):
                try:
                    u = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}?width={w}&height={h}&model={m}&nologo=true&seed={random.randint(1000,999999)}"
                    data = to_webp(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=45).read(), w, h); break
                except Exception: continue
        if not data and px_key:
            try:
                hits = json.loads(urllib.request.urlopen(f"https://pixabay.com/api/?key={urllib.parse.quote(px_key)}&q={urllib.parse.quote(q)}&image_type=photo&orientation={ori}&per_page=12", timeout=15).read().decode()).get("hits", [])
                for hit in hits:
                    pid = str(hit.get("id"))
                    with lock:
                        if pid in st["px"] or not hit.get("largeImageURL"): continue
                        st["px"].add(pid)
                    data = to_webp(urllib.request.urlopen(urllib.request.Request(hit["largeImageURL"], headers={"User-Agent": "Mozilla/5.0"}), timeout=15).read(), w, h); break
            except Exception: pass
        if data:
            for d in (adir, sdir): (d / fn).write_bytes(data)
            print(f"AUTO-OK {fn} ({len(data)//1024} KB)", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        list(ex.map(build_one, missing))

CINEMA_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{background:var(--bg);color:var(--ink);font-family:var(--bf,Inter,sans-serif);padding-bottom:92px;overflow-x:hidden;transition:background .3s,color .3s}
.hud{position:fixed;top:0;left:0;height:3px;width:0;background:linear-gradient(90deg,var(--ac),var(--ac2));z-index:1200}
.sw{position:sticky;top:0;z-index:1000;background:rgba(5,6,9,.9);backdrop-filter:blur(12px);padding:7px 10px;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:6px;border-bottom:1px solid rgba(255,255,255,.1);font-family:Inter,sans-serif}
.hero{position:relative;min-height:90svh;display:flex;flex-direction:column;justify-content:space-between;overflow:hidden;background:#040508;color:#f8fafc}
.hero-bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;animation:ken 18s ease-in-out infinite alternate;will-change:transform}
@keyframes ken{0%{transform:scale(1.01)}100%{transform:scale(1.09)}}
.hero-vig{position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,5,8,.76) 0%,rgba(4,5,8,.22) 38%,rgba(4,5,8,.96) 94%)}
.hero-sweep{position:absolute;inset:0;background:linear-gradient(115deg,transparent 35%,rgba(212,175,106,.16) 50%,transparent 65%);transform:translateX(-100%);animation:sweep 6.5s ease-in-out infinite;pointer-events:none}
@keyframes sweep{0%,55%{transform:translateX(-110%)}100%{transform:translateX(120%)}}
.hero-in{position:relative;z-index:2;max-width:1020px;width:100%;margin:0 auto;padding:16px;display:flex;flex-direction:column;justify-content:space-between;min-height:90svh}
.nav{display:flex;justify-content:space-between;align-items:center;gap:10px}
.logo-pill{display:inline-flex;align-items:center;padding:5px 10px;border-radius:12px;background:rgba(4,5,8,.78);border:1px solid rgba(212,175,106,.38)}
.logo-pill img{height:42px;max-width:190px;object-fit:contain;display:block}
.hbottom{padding-bottom:12px;max-width:740px}
.ist{font-size:10.5px;font-weight:800;letter-spacing:.16em;text-transform:uppercase;display:inline-flex;align-items:center;gap:6px;background:rgba(4,5,8,.72);border:1px solid rgba(255,255,255,.16);padding:5px 11px;border-radius:99px;margin-bottom:10px}
.hero h1{font-family:var(--hf,Cinzel,serif);font-size:clamp(2.1rem,6.5vw,4rem);line-height:1.04;letter-spacing:-.02em;margin-bottom:10px;text-shadow:0 8px 30px rgba(0,0,0,.6)}
.hero p{color:#cbd5e1;font-size:14.5px;line-height:1.55;max-width:580px}
.hctas{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}
.btn-ghost{display:inline-flex;align-items:center;gap:6px;padding:11px 18px;border-radius:99px;border:1px solid rgba(255,255,255,.32);background:rgba(4,5,8,.55);color:#fff;text-decoration:none;font-weight:700;font-size:13px}
.kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:18px;max-width:520px}
.kpi{background:rgba(8,11,18,.78);border:1px solid rgba(212,175,106,.28);border-radius:14px;padding:10px 12px}
.kpi b{display:block;font-family:var(--hf,Cinzel,serif);font-size:20px;color:var(--ac)}
.kpi span{font-size:10px;color:#cbd5e1;text-transform:uppercase;letter-spacing:.08em}
.wrap{max-width:1020px;margin:0 auto;padding:18px 16px}
.reel{display:flex;gap:11px;overflow-x:auto;scroll-snap-type:x mandatory;padding:6px 0 12px;-webkit-overflow-scrolling:touch}
.reel::-webkit-scrollbar{display:none}
.rcard{flex:0 0 230px;scroll-snap-align:start;position:relative;border-radius:16px;overflow:hidden;border:1px solid var(--line);cursor:pointer;background:#0a0d14}
.rcard img{width:100%;height:152px;object-fit:cover;display:block;transition:transform .35s ease}
.rcard:hover img{transform:scale(1.06)}
.rcard span{position:absolute;left:8px;bottom:8px;background:rgba(4,5,8,.84);color:#f8fafc;font-size:10.5px;font-weight:800;padding:4px 9px;border-radius:99px;border:1px solid rgba(212,175,106,.38)}
.chain{position:relative;padding-left:22px}
.rail{position:absolute;left:7px;top:12px;bottom:12px;width:2px;background:var(--line)}
.rfill{width:100%;height:0;background:linear-gradient(180deg,var(--ac),var(--ac2));box-shadow:0 0 12px var(--ac)}
.csec{position:relative;margin-top:30px}
.cdot{position:absolute;left:-20px;top:12px;width:12px;height:12px;border-radius:50%;background:var(--bg);border:2px solid var(--line);transition:.3s}
.csec.lit .cdot{background:var(--ac);border-color:#fff;transform:scale(1.25);box-shadow:0 0 14px var(--ac)}
.stag{font-size:10px;letter-spacing:.22em;color:var(--ac);font-weight:800;text-transform:uppercase;display:block;margin-bottom:4px}
.csec h2{font-family:var(--hf,Cinzel,serif);font-size:clamp(1.45rem,4vw,2.2rem);margin-bottom:12px}
.bar{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:12px}
.pill{background:var(--card);color:var(--ink);border:1px solid var(--line);padding:8px 13px;border-radius:11px;font-size:11.5px;font-weight:700;cursor:pointer;transition:transform .12s}
.pill:active,.scard:active,.m-shimmer:active{transform:scale(.96)}
.pill.on{background:var(--ac);color:#050608;border-color:var(--ac)}
.ba-box{position:relative;height:280px;border-radius:18px;overflow:hidden;border:1px solid var(--line);touch-action:none;user-select:none;background:#06080d}
@media(min-width:720px){.ba-box{height:380px}}
.ba-box img{width:100%;height:100%;object-fit:cover;display:block}
.ba-before{position:absolute;inset:0;clip-path:inset(0 50% 0 0)}
.ba-tag{position:absolute;top:12px;background:rgba(4,5,8,.86);color:#fff;font-size:10px;font-weight:800;padding:5px 10px;border-radius:6px;letter-spacing:.08em}
.ba-tag.l{left:12px}.ba-tag.r{right:12px;color:var(--ac)}
.ba-knob{position:absolute;top:0;bottom:0;width:2px;background:var(--ac);transform:translateX(-50%)}
.ba-knob span{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);background:var(--ac);color:#040508;width:38px;height:38px;border-radius:50%;display:grid;place-items:center;font-weight:900;font-size:14px;box-shadow:0 4px 18px rgba(0,0,0,.6)}
.sgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(265px,1fr));gap:13px}
.scard{background:var(--card);border:1px solid var(--line);border-radius:18px;overflow:hidden;cursor:pointer;transition:transform .2s,border-color .2s}
.scard.picked{border-color:var(--ac);box-shadow:0 0 0 1.5px var(--ac)}
.simg{position:relative;height:155px;overflow:hidden}
.simg img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .4s}
.scard:hover .simg img{transform:scale(1.06)}
.sprice{position:absolute;right:10px;bottom:10px;background:rgba(4,5,8,.88);color:var(--ac);border:1px solid rgba(212,175,106,.45);padding:5px 11px;border-radius:99px;font-size:12.5px;font-weight:800}
.sbadge{position:absolute;left:10px;top:10px;background:rgba(4,5,8,.82);color:#fff;padding:4px 9px;border-radius:99px;font-size:10px;font-weight:700}
.sbody{padding:14px}.sbody h3{font-family:var(--hf,Cinzel,serif);font-size:18px;margin-bottom:5px}
.sbody p{font-size:12.5px;color:var(--muted);line-height:1.48}.sfoot{margin-top:10px;font-size:11px;font-weight:800;color:var(--ac)}
.split2{display:grid;grid-template-columns:repeat(auto-fit,minmax(265px,1fr));gap:13px}
.spot{position:relative;border-radius:18px;overflow:hidden;border:1px solid var(--line);min-height:230px;cursor:pointer}
.spot img{width:100%;height:245px;object-fit:cover;display:block}
.spot-ov{position:absolute;inset:0;background:linear-gradient(180deg,transparent 35%,rgba(4,5,8,.94) 100%);display:flex;flex-direction:column;justify-content:flex-end;padding:16px;color:#fff}
.spot-ov b{color:var(--ac);font-size:10px;letter-spacing:.18em;text-transform:uppercase}
.spot-ov h3{font-family:var(--hf,Cinzel,serif);font-size:20px;margin:3px 0}
.spot-ov p{font-size:12px;color:#cbd5e1}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(205px,1fr));gap:11px}
.step{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden}
.step img{width:100%;height:128px;object-fit:cover;display:block}
.step div{padding:12px}.step span{font-size:10px;font-weight:800;letter-spacing:.14em;color:var(--ac)}
.step h4{font-family:var(--hf,Cinzel,serif);font-size:17px;margin:3px 0}.step p{font-size:12px;color:var(--muted)}
.loc{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:16px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px}
.dock{position:fixed;bottom:0;left:0;right:0;background:rgba(5,6,9,.94);backdrop-filter:blur(12px);border-top:1px solid rgba(212,175,106,.35);padding:11px 16px;display:flex;justify-content:space-between;align-items:center;z-index:95;color:#f8fafc}
.dock small{display:block;color:#94a3b8;font-size:10px;letter-spacing:.1em}
.dock b{color:var(--ac);font-size:15px;display:inline-block}
.pop{animation:pp 320ms cubic-bezier(.34,1.56,.64,1)}@keyframes pp{0%{transform:scale(.86)}55%{transform:scale(1.15)}100%{transform:scale(1)}}
.lb{position:fixed;inset:0;background:rgba(2,3,6,.95);z-index:2000;display:none;flex-direction:column;justify-content:center;align-items:center;padding:16px}
.lb.open{display:flex}.lb img{max-width:100%;max-height:76vh;border-radius:14px;border:1px solid rgba(212,175,106,.4)}
.lb-cap{color:#e2e8f0;font-size:13px;font-weight:700;margin-top:12px;text-align:center}
.lb-bar{display:flex;gap:12px;margin-top:12px}
.lb-btn{background:rgba(255,255,255,.12);color:#fff;border:1px solid rgba(255,255,255,.22);padding:8px 16px;border-radius:99px;font-weight:800;cursor:pointer}
.rev{opacity:0;transform:translateY(16px);transition:opacity .55s ease,transform .55s cubic-bezier(.16,1,.3,1)}
.rev.in{opacity:1;transform:none}
body[data-ui="brutalism"] .scard,body[data-ui="brutalism"] .step{border:3px solid #09090b;border-radius:0;box-shadow:5px 5px 0 #09090b;background:#fff;color:#09090b}
body[data-ui="claymorphism"] .scard,body[data-ui="claymorphism"] .step{border-radius:26px;box-shadow:0 14px 24px rgba(0,0,0,.45),inset 0 5px 10px rgba(255,255,255,.1)}
body[data-ui="minimalism"]{--bg:#fafaf9;--card:#ffffff;--ink:#0f172a;--muted:#57534e;--line:#e7e5e4}
body[data-ui="neumorphism"]{--bg:#e8edf3;--card:#e8edf3;--ink:#0f172a;--muted:#475569;--line:#d5dce5}
body[data-ui="neumorphism"] .scard,body[data-ui="neumorphism"] .step{box-shadow:8px 8px 16px #c5ccd6,-8px -8px 16px #fff;border-radius:22px}
"""

CINEMA_JS = r"""
const CFG = JSON.parse(document.getElementById('site-config').textContent);
const isAuto = CFG.cat === 'car_detailing';
const VEHS = isAuto ? [['Bike / Scooter', 0.65], ['Hatchback', 1.0], ['Sedan', 1.15], ['SUV / Luxury', 1.35]] : [['Standard', 1.0]];
const STYLES = ['cinema-obsidian','minimalism','claymorphism','neumorphism','brutalism'];
let vIdx = isAuto ? 1 : 0, picked = new Set([1]), lensMode = 0, lbIdx = 0;
const priceFor = b => (!b || b <= 0) ? 0 : Math.round((b * VEHS[vIdx][1]) / 50) * 50;

const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) e.target.classList.add('in'); }), {threshold: 0.08});
document.querySelectorAll('.rev').forEach(el => io.observe(el));

window.addEventListener('scroll', () => {
  const d = document.documentElement, vh = window.innerHeight;
  const hb = document.getElementById('hud');
  if (hb) hb.style.width = (Math.min(1, d.scrollTop / Math.max(1, d.scrollHeight - vh)) * 100) + '%';
  const ch = document.getElementById('chain'), rf = document.getElementById('rfill');
  if (ch && rf) {
    const r = ch.getBoundingClientRect();
    rf.style.height = (Math.max(0, Math.min(1, (vh * 0.62 - r.top) / Math.max(1, r.height))) * 100).toFixed(1) + '%';
  }
  document.querySelectorAll('.csec').forEach(s => s.classList.toggle('lit', s.getBoundingClientRect().top < vh * 0.68));
}, {passive: true});

(function initIST() {
  const h = new Date(new Date().toLocaleString('en-US', {timeZone: 'Asia/Kolkata'})).getHours();
  const open = h >= 9 && h < 20;
  document.querySelectorAll('[data-ist]').forEach(el => {
    el.textContent = open ? '● STUDIO OPEN NOW • 9AM–8PM IST' : '● OPENS 9:00 AM IST • DAILY';
    el.style.color = open ? '#4ade80' : '#fbbf24';
  });
})();

(function initBA() {
  const box = document.getElementById('ba-box'); if (!box) return;
  const top = box.querySelector('.ba-before'), knob = box.querySelector('.ba-knob');
  let drag = false;
  const mv = x => {
    if (lensMode !== 0) return;
    const r = box.getBoundingClientRect();
    const p = Math.max(6, Math.min(94, ((x - r.left) / r.width) * 100));
    top.style.clipPath = `inset(0 ${100 - p}% 0 0)`; knob.style.left = p + '%';
  };
  box.addEventListener('pointerdown', e => { drag = true; box.setPointerCapture(e.pointerId); mv(e.clientX); });
  box.addEventListener('pointermove', e => { if (drag) mv(e.clientX); });
  box.addEventListener('pointerup', () => drag = false);
})();

window.setLens = m => {
  lensMode = m;
  document.querySelectorAll('[data-lbtn]').forEach((b, i) => b.classList.toggle('on', i === m));
  const after = document.getElementById('ba-after'), bef = document.getElementById('ba-bef'), kn = document.getElementById('ba-kn');
  const tl = document.getElementById('ba-tl'), tr = document.getElementById('ba-tr');
  if (m === 0) {
    after.src = CFG.lens[0]; bef.style.display = ''; kn.style.display = ''; tl.textContent = 'BEFORE: SWIRLS'; tr.textContent = 'AFTER: MIRROR';
  } else if (m === 1) {
    after.src = CFG.lens[1]; bef.style.display = 'none'; kn.style.display = 'none'; tl.textContent = '50/50 HEADLIGHT'; tr.textContent = 'YELLOW → CRYSTAL';
  } else {
    after.src = CFG.lens[2]; bef.style.display = 'none'; kn.style.display = 'none'; tl.textContent = '9H CERAMIC COAT'; tr.textContent = '115° WATER BEADING';
  }
};

window.openLB = i => {
  lbIdx = (i + CFG.gallery.length) % CFG.gallery.length;
  document.getElementById('lb-img').src = CFG.gallery[lbIdx][0];
  document.getElementById('lb-cap').textContent = CFG.gallery[lbIdx][1];
  document.getElementById('lb').classList.add('open');
};
window.closeLB = () => document.getElementById('lb').classList.remove('open');

function render(pop) {
  const sb = document.getElementById('style-bar');
  if (sb) sb.innerHTML = STYLES.map(s => `<button type="button" class="pill ${(document.body.dataset.ui||'cinema-obsidian')===s?'on':''}" onclick="setUI('${s}')">${s.replace('-',' ')}</button>`).join('');
  const vb = document.getElementById('veh-bar');
  if (vb) { vb.style.display = isAuto ? 'flex' : 'none'; vb.innerHTML = VEHS.map((v, i) => `<button type="button" class="pill ${i===vIdx?'on':''}" onclick="setVeh(${i})">${v[0]}</button>`).join(''); }
  const sg = document.getElementById('srv-grid');
  if (sg) sg.innerHTML = CFG.services.map(s => {
    const p = priceFor(s.price), on = picked.has(s.id);
    return `<div class="scard ${on?'picked':''}" onclick="togSrv(${s.id})"><div class="simg"><img src="${s.photo}" alt="${s.title}" loading="lazy" decoding="async"><span class="sbadge">${s.icon} ${s.cat} • ${s.dur}</span><span class="sprice">${p>0?'₹'+p.toLocaleString('en-IN'):'Custom'}</span></div><div class="sbody"><h3>${s.title}</h3><p>${s.desc}</p><div class="sfoot">${on?'✓ Selected in Package':'+ Tap to Add'}</div></div></div>`;
  }).join('');
  const sel = CFG.services.filter(s => picked.has(s.id)), tot = sel.reduce((a, s) => a + priceFor(s.price), 0);
  const el = document.getElementById('est-total');
  if (el) {
    el.textContent = tot > 0 ? `₹${tot.toLocaleString('en-IN')} (${sel.length} selected)` : `${sel.length} selected`;
    if (pop) { el.classList.remove('pop'); void el.offsetWidth; el.classList.add('pop'); }
  }
  const txt = encodeURIComponent(`Hi ${CFG.name}, I saw your website.\n${isAuto?'Vehicle: '+VEHS[vIdx][0]+'\n':''}Services: ${sel.map(s=>s.title).join(', ')}\n${tot>0?'Estimated Total: ₹'+tot+'\n':''}Please confirm today's studio slot.`);
  document.querySelectorAll('[data-wa]').forEach(a => a.href = `https://wa.me/${CFG.phone}?text=${txt}`);
}
window.setUI = s => { document.body.dataset.ui = s; render(false); };
window.setVeh = i => { vIdx = i; render(true); };
window.togSrv = id => { if (picked.has(id) && picked.size > 1) picked.delete(id); else picked.add(id); render(true); };
render(false);
"""

def build_client(biz, cat, city, raw_phone, reg, force_assets=False):
    slug = re.sub(r"[^a-z0-9]+", "-", biz.lower()).strip("-") or "drive-shine"
    if slug == "drive-shine": city = "Balitikuri (Sekhpara), Near HP Petrol Pump, Howrah 711113"
    digits = re.sub(r"\D+", "", raw_phone or "6292070697")
    phone = digits if digits.startswith("91") else "91" + digits[-10:]
    ensure_assets(slug, cat, force=force_assets)

    label, motto, raw_srvs = CATALOG.get(cat, CATALOG["car_detailing"])
    adir = Path("demos") / slug / "assets"
    def im(fn):
        if (adir / fn).exists() and (adir / fn).stat().st_size > 4000: return f"../assets/{fn}?v=15"
        jfn = fn.replace(".webp", ".jpg")
        if (adir / jfn).exists() and (adir / jfn).stat().st_size > 4000: return f"../assets/{jfn}?v=15"
        return "https://images.unsplash.com/photo-1607860108855-64acf2078ed9?auto=format&fit=crop&w=1000&q=80"

    services = [{**s, "photo": im(s["img"])} for s in raw_srvs]
    gallery = [
        (im("hero-car.webp"), "Mirror-Gloss Detailing Studio Bay"),
        (im("ceramic-beads.webp"), "9H Ceramic Coating • 115° Water Beading"),
        (im("headlight-split.webp"), "50/50 Headlight Restoration • Yellow to Crystal"),
        (im("interior-rhd.webp"), "Indian RHD Leather Cabin Deep Extraction"),
        (im("bike-tank.webp"), "Royal Enfield & Superbike Tank Chrome Polish"),
        (im("foam-wash.webp"), "Snow Foam Pre-Wash Decontamination"),
        (im("polisher-action.webp"), "3-Stage Rotary & DA Machine Correction"),
        (im("wheel-caliper.webp"), "Alloy Wheel, Caliper & Satin Tyre Dressing"),
        (im("ppf-edge.webp"), "Ultra-Clear Paint Protection Film (PPF)"),
        (im("handover-sunset.webp"), "Golden-Hour Mirror Gloss Handover"),
        (im("suv-profile.webp"), "Obsidian Studio Side-Profile Finish"),
        (im("ba-after.webp"), "Swirl-Free Corrected Clear Coat"),
    ]
    eb, ec = html.escape(biz), html.escape(city)
    map_u = f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(biz + ' ' + city)}"
    cfg_j = json.dumps({"name": biz, "cat": cat, "city": city, "phone": phone, "services": services, "gallery": gallery, "lens": [im("ba-after.webp"), im("headlight-split.webp"), im("ceramic-beads.webp")]}, ensure_ascii=False).replace("</script>", "<\\/script>")

    reel_h = '<div class="reel">' + "".join(f'<div class="rcard" onclick="openLB({i})"><img src="{u}" alt="{t}" loading="lazy" decoding="async"><span>{t.split("•")[0].strip()}</span></div>' for i, (u, t) in enumerate(gallery)) + "</div>"
    steps_h = '<div class="steps">' + "".join(f'<div class="step rev"><img src="{im(fn)}" alt="{t}" loading="lazy" decoding="async"><div><span>{st}</span><h4>{t}</h4><p>{d}</p></div></div>' for st, t, d, fn in [
        ("STAGE 01", "Snow Foam & Clay", "Safe decontamination before any machine pad touches paint.", "foam-wash.webp"),
        ("STAGE 02", "3-Stage Correction", "Swirl & oxidation removal with calibrated rotary/DA pads.", "polisher-action.webp"),
        ("STAGE 03", "Alloys & RHD Cabin", "Deep seat extraction, matte dressing & alloy restoration.", "wheel-caliper.webp"),
        ("STAGE 04", "9H Ceramic & PPF", "Multi-year hydrophobic shield checked in Howrah daylight.", "handover-sunset.webp"),
    ]) + "</div>"

    worlds = [
        ("professional", "1. Obsidian Cinema", "cinema-obsidian", ":root{--bg:#050608;--card:#0b0e16;--ink:#f8fafc;--muted:#94a3b8;--line:rgba(212,175,106,.24);--ac:#d4af6a;--ac2:#f59e0b;--hf:'Cormorant Garamond',serif}", "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@400;600;700&display=swap", False),
        ("expert", "2. Daylight Atelier", "minimalism", ":root{--bg:#f7f6f2;--card:#ffffff;--ink:#0f172a;--muted:#475569;--line:#e2e8f0;--ac:#b45309;--ac2:#0f172a;--hf:'Plus Jakarta Sans',sans-serif}", "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;700;800&display=swap", False),
        ("world-class", "3. Apex Flagship", "cinema-obsidian", ":root{--bg:#040508;--card:#0a0e18;--ink:#f8fafc;--muted:#94a3b8;--line:rgba(212,175,106,.26);--ac:#f59e0b;--ac2:#38bdf8;--hf:Cinzel,serif}", "https://fonts.googleapis.com/css2?family=Cinzel:wght@700&family=Inter:wght@400;600;700&display=swap", True),
    ]

    out_dir = Path("demos") / slug
    for fld, wlbl, ui, vcss, gfont, show_sw in worlds:
        links = "".join(f'<span style="background:var(--ac);color:#040508;font-weight:800;padding:5px 11px;border-radius:99px;font-size:11px">{l}</span>' if f == fld else f'<a href="../{f}/" style="color:#e2e8f0;text-decoration:none;padding:5px 11px;border-radius:99px;font-size:11px;border:1px solid rgba(255,255,255,.22)">{l}</a>' for f, l, *_ in worlds)
        sw_bar = f'<div class="sw"><span style="color:var(--ac);font-size:11px;font-weight:800">{eb.upper()}</span>{links}</div>'
        st_bar = '<div style="margin-bottom:14px"><span class="stag">LIVE UI STYLE SWITCHER</span><div id="style-bar" class="bar"></div></div>' if show_sw else ""

        body = f'''<div id="hud" class="hud"></div>{sw_bar}
        <header class="hero">
          <picture><source media="(max-width:640px)" srcset="{im("hero-mobile.webp")}"><img class="hero-bg" src="{im("hero-car.webp")}" alt="{eb}" fetchpriority="high"></picture>
          <div class="hero-vig"></div><div class="hero-sweep"></div>
          <div class="hero-in">
            <div class="nav"><a href="#top" class="logo-pill"><img src="../assets/logo.svg?v=15" alt="{eb}" onerror="this.outerHTML='<b style=color:#d4af6a>{eb}</b>'"></a><a class="m-shimmer" href="tel:+{phone}">Call {html.escape(phone[-10:])}</a></div>
            <div class="hbottom">
              <div class="ist" data-ist></div>
              <h1>SHOWROOM MIRROR.<br>ZERO SWIRLS.</h1>
              <p>{eb} — {html.escape(label)} in {ec}. 3-Step Polishing, Interior Spa, Bike Chrome, Headlight Clarity &amp; 9H Ceramic/PPF.</p>
              <div class="hctas"><a class="m-shimmer" href="#menu">Build INR Package ↓</a><a class="btn-ghost" href="#lens">Before / After Lens</a></div>
              <div class="kpis"><div class="kpi"><b>1,200+</b><span>Vehicles Restored</span></div><div class="kpi"><b>9H</b><span>Ceramic Shield</span></div><div class="kpi"><b>Same-Day</b><span>Handover Bay</span></div></div>
            </div>
          </div>
        </header>
        <div class="wrap">
          {st_bar}
          <span class="stag">VISUAL SHOWCASE • TAP ANY PHOTO FOR FULLSCREEN HD</span>
          {reel_h}
          <div id="chain" class="chain"><div class="rail"><div id="rfill" class="rfill"></div></div>
            <section id="lens" class="csec lit"><span class="cdot"></span><span class="stag">01 • OPTICAL PROOF</span><h2>Drag to Compare: Haze → Liquid Mirror</h2>
              <div class="bar"><button type="button" class="pill on" data-lbtn onclick="setLens(0)">Paint Swirl Correction</button><button type="button" class="pill" data-lbtn onclick="setLens(1)">50/50 Headlight</button><button type="button" class="pill" data-lbtn onclick="setLens(2)">9H Ceramic Beading</button></div>
              <div id="ba-box" class="ba-box rev"><img id="ba-after" src="{im("ba-after.webp")}" alt="After"><div id="ba-bef" class="ba-before"><img src="{im("ba-before.webp")}" alt="Before"></div><span id="ba-tl" class="ba-tag l">BEFORE: SWIRLS</span><span id="ba-tr" class="ba-tag r">AFTER: MIRROR</span><div id="ba-kn" class="ba-knob" style="left:50%"><span>↔</span></div></div>
            </section>
            <section id="menu" class="csec"><span class="cdot"></span><span class="stag">02 • PHOTO-FIRST RATE BUILDER</span><h2>Select Vehicle &amp; Services</h2><div id="veh-bar" class="bar"></div><div id="srv-grid" class="sgrid"></div></section>
            <section class="csec"><span class="cdot"></span><span class="stag">03 • CAR CABIN &amp; BIKE SPECIALISTS</span><h2>Crafted for Indian Roads</h2>
              <div class="split2"><div class="spot rev" onclick="openLB(3)"><img src="{im("interior-rhd.webp")}" alt="RHD Cabin" loading="lazy"><div class="spot-ov"><b>INDIAN RHD INTERIORS</b><h3>Factory-Matte Leather &amp; Steam Spa</h3><p>Zero greasy polish. Deep seat extraction &amp; fresh AC vents.</p></div></div>
              <div class="spot rev" onclick="openLB(4)"><img src="{im("bike-tank.webp")}" alt="Bike Chrome" loading="lazy"><div class="spot-ov"><b>BIKES &amp; CRUISERS</b><h3>Tank Mirror Polish &amp; Chrome Revival</h3><p>Royal Enfield, sports &amp; commuter detailing from ₹499.</p></div></div></div>
            </section>
            <section class="csec"><span class="cdot"></span><span class="stag">04 • INSIDE THE STUDIO</span><h2>4-Stage Cinema Craft</h2>{steps_h}</section>
            <section class="csec"><span class="cdot"></span><span class="stag">05 • VISIT THE STUDIO</span><h2>Balitikuri, Howrah</h2>
              <div class="loc rev"><div><b style="color:var(--ac)">{eb} — {html.escape(label)}</b><p style="font-size:12.5px;color:var(--muted);margin-top:4px">{ec} • Mon–Sun 9:00 AM – 8:00 PM IST</p></div><a class="m-shimmer" href="{map_u}" target="_blank">Google Maps →</a></div>
            </section>
          </div>
        </div>
        <div class="dock"><div><small>LIVE STUDIO ESTIMATE</small><b id="est-total"></b></div><a class="m-shimmer" data-wa href="#">Book on WhatsApp →</a></div>
        <div id="lb" class="lb" onclick="if(event.target===this)closeLB()"><img id="lb-img" src="" alt="Preview"><div id="lb-cap" class="lb-cap"></div><div class="lb-bar"><button class="lb-btn" onclick="openLB(lbIdx-1)">‹ Prev</button><button class="lb-btn" onclick="closeLB()">Close ×</button><button class="lb-btn" onclick="openLB(lbIdx+1)">Next ›</button></div></div>'''

        doc = f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{eb} — {wlbl}</title><link rel="preconnect" href="https://fonts.googleapis.com"><link href="{gfont}" rel="stylesheet"><link rel="stylesheet" href="../../../ui-lib/magic-cinematic.css?v=15"><style>{vcss}{CINEMA_CSS}</style></head><body data-ui="{ui}">{body}<script id="site-config" type="application/json">{cfg_j}</script><script>{CINEMA_JS}</script></body></html>'
        dest = out_dir / fld; dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(doc, encoding="utf-8")
        assert len(doc) > 10000 and "logo.svg" in doc and "three.module.js" not in doc, f"QA FAIL: {fld}"
        print(f"QA PASS: demos/{slug}/{fld}/index.html ({len(doc)} bytes)", flush=True)

    hub_css = "*{box-sizing:border-box;margin:0;padding:0}body{background:#040508;color:#f8fafc;font-family:Inter,sans-serif;padding:22px 16px;max-width:920px;margin:0 auto}.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:16px}.top img{height:46px}.hero{width:100%;height:230px;object-fit:cover;border-radius:18px;border:1px solid rgba(212,175,106,.35);margin-bottom:16px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}.card{background:#0b0e16;border:1px solid rgba(255,255,255,.12);border-radius:18px;padding:18px}.card a{display:block;text-align:center;margin-top:12px;padding:11px;border-radius:99px;font-weight:800;text-decoration:none;font-size:13px;color:#040508}"
    (out_dir / "index.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{eb} — Cinema Brand Worlds</title><style>{hub_css}</style></head><body><div class="top"><img src="assets/logo.svg?v=15" alt="{eb}"><span style="color:#d4af6a;font-size:11px;font-weight:800">{motto}</span></div><img class="hero" src="assets/hero-car.webp?v=15" alt="{eb}"><h1>{eb}</h1><p style="color:#94a3b8;font-size:13px;margin:6px 0 16px">{ec}</p><div class="grid"><div class="card" style="border-top:3px solid #d4af6a"><small style="color:#d4af6a;font-weight:800">01 • OBSIDIAN CINEMA</small><h3 style="margin:6px 0">Full-Bleed Dark Luxury</h3><a href="professional/" style="background:#d4af6a">Open World 01 →</a></div><div class="card" style="border-top:3px solid #4ade80"><small style="color:#4ade80;font-weight:800">02 • DAYLIGHT ATELIER</small><h3 style="margin:6px 0">Porsche Ivory Gallery</h3><a href="expert/" style="background:#4ade80">Open World 02 →</a></div><div class="card" style="border-top:3px solid #f59e0b"><small style="color:#f59e0b;font-weight:800">03 • APEX FLAGSHIP</small><h3 style="margin:6px 0">14-Photo Cinema + Switcher</h3><a href="world-class/" style="background:#f59e0b">Open World 03 →</a></div></div></body></html>', encoding="utf-8")
    reg[:] = [r for r in reg if r.get("slug") != slug]
    reg.append({"slug": slug, "business_name": biz, "category": cat, "city_area": city, "phone": phone, "updated": datetime.now(timezone.utc).strftime("%d %b %Y")})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--business-name", default="Drive & Shine"); ap.add_argument("--category", default="car_detailing")
    ap.add_argument("--city-area", default="Balitikuri, Howrah"); ap.add_argument("--phone", default="6292070697")
    ap.add_argument("--force-assets", action="store_true")
    args = ap.parse_args()
    Path("data").mkdir(exist_ok=True); reg_p = Path("data/demos_registry.json")
    reg = json.loads(reg_p.read_text(encoding="utf-8")) if reg_p.exists() else []
    build_client(args.business_name.strip() or "Drive & Shine", args.category, args.city_area, args.phone, reg, force_assets=args.force_assets)
    reg_p.write_text(json.dumps(reg, indent=2), encoding="utf-8")
    rcss = "body{font-family:Inter,sans-serif;background:#040508;color:#f8fafc;padding:22px 16px;max-width:860px;margin:0 auto}.c{background:#0b0e16;border:1px solid rgba(255,255,255,.12);border-radius:16px;padding:16px;margin-bottom:12px}.r{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}.r a{text-align:center;padding:10px 6px;border-radius:9px;background:rgba(255,255,255,.08);color:#fff;text-decoration:none;font-size:12px;font-weight:700}.r a.h{background:#d4af6a;color:#040508}"
    cards = "".join(f'<div class="c"><small style="color:#d4af6a;font-weight:800">{html.escape(r.get("category","").upper())}</small><h3 style="margin:4px 0">{html.escape(r["business_name"])}</h3><p style="color:#94a3b8;font-size:13px">{html.escape(r["city_area"])}</p><div class="r"><a href="demos/{r["slug"]}/professional/">1. Cinema</a><a href="demos/{r["slug"]}/expert/">2. Daylight</a><a class="h" href="demos/{r["slug"]}/world-class/">3. Flagship</a></div></div>' for r in reversed(reg))
    Path("index.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cinema Brand Studios</title><style>{rcss}</style></head><body><h2 style="margin-bottom:16px">Cinema Brand Studios</h2>{cards}</body></html>', encoding="utf-8")
    print("SUCCESS | Sub-1s Cinema Automotive Flagship Built & QA Verified.", flush=True)

if __name__ == "__main__":
    main()
