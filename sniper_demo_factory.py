import argparse, html, json, os, re, shutil
from datetime import datetime, timezone
from pathlib import Path
import requests

CATALOG = {
    "car_detailing": (
        "Car & Bike Detailing Studio",
        "RESTORE. PROTECT. SHINE.",
        ("https://images.unsplash.com/photo-1607860108855-64acf2078ed9?auto=format&fit=crop&w=1200&q=80",
         "https://images.unsplash.com/photo-1601362840469-51e4d8d58785?auto=format&fit=crop&w=1000&q=80",
         "https://images.unsplash.com/photo-1552519507-da3b142c6e3d?auto=format&fit=crop&w=1000&q=80"),
        [
            {"id": 1, "icon": "✨", "short": "Car Polish", "cat": "Exterior", "img": "hero-bay.jpg", "title": "3-Step Machine Polishing", "dur": "3 hrs", "price": 1499, "desc": "Swirl & scratch removal for deep mirror reflection."},
            {"id": 2, "icon": "🛡️", "short": "Rubbing & Wax", "cat": "Exterior", "img": "step-3-polish.jpg", "title": "Heavy Rubbing & Wax Seal", "dur": "2 hrs", "price": 999, "desc": "Removes dull oxidation with hydrophobic carnauba gloss."},
            {"id": 3, "icon": "🧼", "short": "Interior Spa", "cat": "Interior", "img": "car-bay.jpg", "title": "Interior Deep Clean & Vacuum", "dur": "90 mins", "price": 799, "desc": "Seat extraction, roof-liner care, AC steam & matte finish."},
            {"id": 4, "icon": "🏍️", "short": "Bike Polish", "cat": "Bikes", "img": "bike-bay.jpg", "title": "Bike Full Detailing & Chrome", "dur": "60 mins", "price": 499, "desc": "Tank machine polish, chrome shine & UV matte shield."},
            {"id": 5, "icon": "💡", "short": "Headlight Clear", "cat": "Protection", "img": "step-1-inspect.jpg", "title": "Headlight Clear + Teflon Coat", "dur": "90 mins", "price": 899, "desc": "Restores yellow foggy lenses + smooth Teflon protection."},
            {"id": 6, "icon": "💎", "short": "9H Ceramic / PPF", "cat": "Flagship", "img": "step-4-handover.jpg", "title": "9H Ceramic, Graphene & PPF", "dur": "5 hrs", "price": 4999, "desc": "Multi-year mirror shield built for Indian sun & monsoon."},
        ],
    ),
    "jewellery_store": (
        "Fine Jewellery Atelier",
        "PURE. HALLMARKED. BESPOKE.",
        ("https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?auto=format&fit=crop&w=1200&q=80",
         "https://images.unsplash.com/photo-1601121141461-9d6647bca1ed?auto=format&fit=crop&w=1000&q=80",
         "https://images.unsplash.com/photo-1599643478518-a788e5dc4c36?auto=format&fit=crop&w=1000&q=80"),
        [
            {"id": 1, "icon": "👑", "short": "22K Bridal", "cat": "Gold", "img": "hero-bay.jpg", "title": "Bridal 22K BIS HUID Gold", "dur": "Hallmarked", "price": 0, "desc": "Handcrafted chokers, rani haars, bangles & jhumkas."},
            {"id": 2, "icon": "🥈", "short": "925 Silver", "cat": "Silver", "img": "car-bay.jpg", "title": "925 Sterling Silver Gifting", "dur": "Certified", "price": 999, "desc": "Hallmarked silver coins & signature velvet boxes."},
            {"id": 3, "icon": "✨", "short": "Photo-to-Gold", "cat": "Custom", "img": "bike-bay.jpg", "title": "Custom Photo-to-Gold Craft", "dur": "10-14d", "price": 0, "desc": "Send any design on WhatsApp; crafted to target weight."},
            {"id": 4, "icon": "💍", "short": "18K Daily", "cat": "Daily", "img": "step-1-inspect.jpg", "title": "Lightweight 18K Daily Wear", "dur": "Modern", "price": 4999, "desc": "Minimalist chains, rings & studs for daily elegance."},
            {"id": 5, "icon": "⚖️", "short": "Gold Exchange", "cat": "Exchange", "img": "step-3-polish.jpg", "title": "Live Karatmeter Exchange", "dur": "Instant", "price": 0, "desc": "Transparent purity testing right in front of you."},
            {"id": 6, "icon": "📹", "short": "Video Tour", "cat": "Concierge", "img": "step-4-handover.jpg", "title": "Private Video Showroom Tour", "dur": "From Home", "price": 0, "desc": "Preview newest designs and weight tags live."},
        ],
    ),
}

PAGE_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{color:var(--m-ink,#f8fafc);font-family:var(--bf,Inter,sans-serif);padding-bottom:94px;overflow-x:hidden}
.hud-bar{position:fixed;top:0;left:0;height:3px;width:0;background:linear-gradient(90deg,var(--m-accent,#d4af6a),var(--m-accent-2,#38bdf8));z-index:1200}
.sw{position:sticky;top:0;z-index:1000;background:rgba(4,5,8,.9);backdrop-filter:blur(16px);padding:8px 10px;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:6px;border-bottom:1px solid rgba(255,255,255,.12);font-family:Inter,sans-serif}
.wrap{max-width:980px;margin:0 auto;padding:14px 16px}
.nav{display:flex;justify-content:space-between;align-items:center;padding:8px 0 12px;border-bottom:1px solid rgba(255,255,255,.12)}
.logo-box{display:inline-flex;align-items:center;padding:5px 10px;border-radius:12px;background:#07090f;border:1px solid rgba(212,175,106,.35)}
.logo-box img{height:42px;max-width:190px;object-fit:contain;display:block}
.hero-box{padding:18px;will-change:transform}
.hgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;align-items:center}
.motto-tag{display:inline-flex;align-items:center;gap:6px;font-size:10.5px;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:var(--m-accent,#d4af6a);margin-bottom:6px}
h1{font-family:var(--hf,Cinzel,serif);font-size:clamp(1.85rem,5.2vw,3.1rem);line-height:1.08;letter-spacing:-.02em;margin:4px 0 10px}
.sub{color:var(--m-muted,#94a3b8);font-size:13.5px;line-height:1.55}
.vstrip{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:14px}
@media(min-width:680px){.vstrip{grid-template-columns:repeat(6,1fr)}}
.vtile{padding:10px 8px;text-align:center;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:4px}
.vtile .ico{font-size:20px;line-height:1}
.vtile b{font-size:11px;font-weight:800;letter-spacing:.02em}
.vtile span{font-size:10px;color:var(--m-accent,#d4af6a);font-weight:700}
.sec-tag{font-size:10px;letter-spacing:.22em;color:var(--m-accent,#d4af6a);font-weight:800;text-transform:uppercase;display:block;margin-bottom:4px}
.chain-sec h2{font-family:var(--hf,Cinzel,serif);font-size:clamp(1.4rem,3.8vw,2rem);margin-bottom:12px}
.bar{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:12px}
.pill{background:rgba(255,255,255,.07);color:inherit;border:1px solid rgba(255,255,255,.16);padding:8px 12px;border-radius:11px;font-size:11.5px;font-weight:700;cursor:pointer}
.pill.on{background:var(--m-accent,#d4af6a);color:#040508;border-color:var(--m-accent,#d4af6a)}
.scard{overflow:hidden;cursor:pointer;display:flex;flex-direction:column}
.scard.picked{outline:2px solid var(--m-accent,#d4af6a)}
.simg{position:relative;height:132px;overflow:hidden}
.simg img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .4s ease}
.scard:hover .simg img{transform:scale(1.06)}
.sprice{position:absolute;right:10px;bottom:10px;background:rgba(4,5,8,.88);color:var(--m-accent,#d4af6a);border:1px solid rgba(212,175,106,.45);padding:4px 10px;border-radius:99px;font-size:12px;font-weight:800}
.sbadge{position:absolute;left:10px;top:10px;background:rgba(4,5,8,.82);color:#fff;padding:4px 9px;border-radius:99px;font-size:10px;font-weight:700}
.sbody{padding:13px}
.sbody h3{font-family:var(--hf,Cinzel,serif);font-size:17px;margin-bottom:4px}
.sbody p{font-size:12px;color:var(--m-muted,#94a3b8);line-height:1.45}
.sfoot{margin-top:9px;font-size:11px;font-weight:800;color:var(--m-accent,#d4af6a)}
.ba-box{position:relative;height:250px;border-radius:18px;overflow:hidden;border:1px solid rgba(212,175,106,.35);touch-action:none;user-select:none}
.ba-box img{width:100%;height:100%;object-fit:cover;display:block}
.ba-before{position:absolute;inset:0;clip-path:inset(0 50% 0 0)}
.ba-tag{position:absolute;top:12px;background:rgba(4,5,8,.84);color:#f8fafc;font-size:10px;font-weight:800;padding:5px 10px;border-radius:6px}
.ba-tag.l{left:12px}.ba-tag.r{right:12px;color:var(--m-accent,#d4af6a)}
.ba-knob{position:absolute;top:0;bottom:0;width:2px;background:var(--m-accent,#d4af6a);transform:translateX(-50%)}
.ba-knob span{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);background:var(--m-accent,#d4af6a);color:#040508;width:36px;height:36px;border-radius:50%;display:grid;place-items:center;font-weight:900;font-size:13px}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(195px,1fr));gap:10px}
.step{overflow:hidden}.step img{width:100%;height:112px;object-fit:cover;display:block}
.step .sb{padding:11px}.step span{font-size:10px;font-weight:800;letter-spacing:.14em;color:var(--m-accent,#d4af6a)}
.step h4{font-family:var(--hf,Cinzel,serif);font-size:16px;margin:3px 0}.step p{font-size:12px;color:var(--m-muted,#94a3b8)}
.xray{display:grid;gap:8px}
.xlayer{padding:13px 15px;cursor:pointer;display:flex;justify-content:space-between;align-items:center;gap:10px}
.xlayer.on{outline:1.5px solid var(--m-accent,#d4af6a)}
.xlayer b{font-size:13px;display:block}.xlayer small{font-size:11.5px;color:var(--m-muted,#94a3b8);display:block;margin-top:2px}
.xbadge{font-size:10px;font-weight:800;color:var(--m-accent,#d4af6a);white-space:nowrap;padding:4px 9px;border-radius:99px;border:1px solid rgba(255,255,255,.16)}
.kin-strip{overflow:hidden;margin:18px 0 4px;padding:8px 0;border-top:1px solid rgba(255,255,255,.1);border-bottom:1px solid rgba(255,255,255,.1)}
.kin-text{font-family:var(--hf,Cinzel,serif);font-size:clamp(1.25rem,4vw,2rem);font-weight:700;letter-spacing:.14em;white-space:nowrap;opacity:.28;will-change:transform}
.loc{padding:16px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px}
.dock{position:fixed;bottom:0;left:0;right:0;background:rgba(4,5,8,.94);backdrop-filter:blur(16px);border-top:1px solid rgba(212,175,106,.35);padding:11px 16px;display:flex;justify-content:space-between;align-items:center;z-index:95;color:#f8fafc}
.dock small{display:block;color:#94a3b8;font-size:10px;letter-spacing:.1em}
.dock b{color:var(--m-accent,#d4af6a);font-size:15px;display:inline-block}
"""

APP_JS = r"""
const CFG = JSON.parse(document.getElementById('site-config').textContent);
const isAuto = /detail|car|bike|auto/i.test(CFG.cat);
const VEHS = isAuto ? [['Bike / Scooter', 0.65], ['Hatchback', 1.0], ['Sedan', 1.15], ['SUV / Luxury', 1.35]] : [['Standard', 1.0]];
const STYLES = ['liquid-glass','glassmorphism','bento','claymorphism','neumorphism','brutalism','minimalism','skeuomorphism'];
let vIdx = isAuto ? 1 : 0, picked = new Set([1]), xIdx = 0, curY = 0, tgtY = 0;
const priceFor = b => (!b || b <= 0) ? 0 : Math.round((b * VEHS[vIdx][1]) / 50) * 50;

window.addEventListener('scroll', () => { tgtY = window.scrollY || 0; }, {passive: true});
function scrollFX() {
  curY += (tgtY - curY) * 0.12;
  const d = document.documentElement, vh = window.innerHeight;
  const pct = Math.min(1, curY / Math.max(1, d.scrollHeight - vh));
  const hb = document.getElementById('hud-bar');
  if (hb) hb.style.width = (pct * 100) + '%';
  const hero = document.querySelector('[data-scroll-hero]');
  if (hero) {
    const k = Math.min(1, curY / 540);
    hero.style.transform = `perspective(1100px) translateY(${(k*16).toFixed(1)}px) rotateX(${(k*5).toFixed(2)}deg) scale(${(1-k*0.045).toFixed(3)})`;
  }
  document.querySelectorAll('[data-scroll-x]').forEach(el => {
    el.style.transform = `translate3d(${(-curY * 0.22).toFixed(1)}px,0,0)`;
  });
  document.querySelectorAll('[data-scroll-fold]').forEach(el => {
    const r = el.getBoundingClientRect();
    const prog = Math.max(0, Math.min(1, (vh * 0.96 - r.top) / (vh * 0.38)));
    const inv = 1 - prog;
    el.style.transform = `perspective(950px) translateY(${(inv*20).toFixed(1)}px) rotateX(${(inv*9).toFixed(1)}deg) scale(${(0.96+prog*0.04).toFixed(3)})`;
    el.style.opacity = (0.4 + prog * 0.6).toFixed(2);
  });
  requestAnimationFrame(scrollFX);
}
if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) requestAnimationFrame(scrollFX);

(function initIST() {
  const h = new Date(new Date().toLocaleString('en-US', {timeZone: 'Asia/Kolkata'})).getHours();
  const open = h >= 9 && h < 20;
  document.querySelectorAll('[data-ist]').forEach(el => {
    el.textContent = open ? '● STUDIO OPEN • 9AM–8PM IST' : '● OPENS 9:00 AM IST';
    el.style.color = open ? '#22c55e' : '#f59e0b';
  });
})();

(function initBA() {
  const box = document.getElementById('ba-box'); if (!box) return;
  const top = box.querySelector('.ba-before'), knob = box.querySelector('.ba-knob');
  let drag = false;
  const mv = x => {
    const r = box.getBoundingClientRect();
    const p = Math.max(6, Math.min(94, ((x - r.left) / r.width) * 100));
    top.style.clipPath = `inset(0 ${100 - p}% 0 0)`; knob.style.left = p + '%';
  };
  box.addEventListener('pointerdown', e => { drag = true; box.setPointerCapture(e.pointerId); mv(e.clientX); });
  box.addEventListener('pointermove', e => { if (drag) mv(e.clientX); });
  box.addEventListener('pointerup', () => drag = false);
})();

function renderUI(pop) {
  const sb = document.getElementById('style-bar');
  if (sb) {
    const cur = document.body.dataset.uiStyle || 'liquid-glass';
    sb.innerHTML = STYLES.map(s => `<button type="button" class="pill m-squash ${s===cur?'on':''}" onclick="setStyle('${s}')">${s.replace('-',' ')}</button>`).join('');
  }
  const vb = document.getElementById('veh-bar');
  if (vb) {
    vb.style.display = isAuto ? 'flex' : 'none';
    vb.innerHTML = VEHS.map((v, i) => `<button type="button" class="pill m-squash ${i===vIdx?'on':''}" onclick="setVeh(${i})">${v[0]}</button>`).join('');
  }
  document.querySelectorAll('.xlayer').forEach((el, i) => el.classList.toggle('on', i === xIdx));
  const sg = document.getElementById('srv-grid');
  if (sg) {
    sg.innerHTML = CFG.services.map(s => {
      const p = priceFor(s.price), on = picked.has(s.id);
      return `<div class="scard m-card m-spot m-squash m-focus ${on?'picked':''}" onclick="togSrv(${s.id})">
        <div class="simg"><img src="${s.photo}" alt="${s.title}" loading="lazy"><span class="sbadge">${s.icon} ${s.cat} • ${s.dur}</span><span class="sprice">${p>0?'₹'+p.toLocaleString('en-IN'):'Custom'}</span></div>
        <div class="sbody"><h3>${s.title}</h3><p>${s.desc}</p><div class="sfoot">${on?'✓ Added to Package':'+ Tap to Select'}</div></div>
      </div>`;
    }).join('');
  }
  const sel = CFG.services.filter(s => picked.has(s.id)), tot = sel.reduce((a, s) => a + priceFor(s.price), 0);
  const el = document.getElementById('est-total');
  if (el) {
    el.textContent = tot > 0 ? `₹${tot.toLocaleString('en-IN')} (${sel.length} selected)` : `${sel.length} selected`;
    if (pop) { el.classList.remove('m-pop'); void el.offsetWidth; el.classList.add('m-pop'); }
  }
  const msg = encodeURIComponent(`Hi ${CFG.name}, I saw your 3D website.\n${isAuto?'Vehicle: '+VEHS[vIdx][0]+'\n':''}Services: ${sel.map(s=>s.title).join(', ')}\n${tot>0?'Estimated Total: ₹'+tot+'\n':''}Please confirm today's studio slot.`);
  document.querySelectorAll('[data-wa]').forEach(a => a.href = `https://wa.me/${CFG.phone}?text=${msg}`);
}
window.jumpSrv = id => { picked.add(id); renderUI(true); document.getElementById('sec-menu')?.scrollIntoView({behavior:'smooth'}); };
window.setStyle = s => { document.body.dataset.uiStyle = s; renderUI(false); };
window.setVeh = i => { vIdx = i; renderUI(true); };
window.setXray = i => { xIdx = i; renderUI(false); };
window.togSrv = id => { if (picked.has(id) && picked.size > 1) picked.delete(id); else picked.add(id); renderUI(true); };
renderUI(false);
"""

def sync_assets(slug):
    adir, sdir = Path("demos") / slug / "assets", Path(slug) / "assets"
    adir.mkdir(parents=True, exist_ok=True); sdir.mkdir(parents=True, exist_ok=True)
    logos = sorted([p for p in Path(".").rglob("logo.svg") if ".git" not in p.parts and p.stat().st_size > 80], key=lambda p: len(str(p)))
    if logos:
        for d in (adir, sdir):
            if logos[0].resolve() != (d / "logo.svg").resolve(): shutil.copy2(logos[0], d / "logo.svg")
    for f in sdir.glob("*.jpg"):
        if not (adir / f.name).exists() or f.stat().st_size > (adir / f.name).stat().st_size:
            shutil.copy2(f, adir / f.name)

def build_client(biz, cat, city, raw_phone, reg):
    slug = re.sub(r"[^a-z0-9]+", "-", biz.lower()).strip("-") or "drive-shine"
    if slug == "drive-shine": city = "Balitikuri (Sekhpara), Near HP Petrol Pump, Howrah 711113"
    digits = re.sub(r"\D+", "", raw_phone or "6292070697")
    phone = digits if digits.startswith("91") else "91" + digits[-10:]
    sync_assets(slug)

    label, motto, def_imgs, raw_srvs = CATALOG.get(cat, CATALOG["car_detailing"])
    adir = Path("demos") / slug / "assets"
    pick = lambda fn, fb: f"../assets/{fn}?v=14" if (adir / fn).exists() and (adir / fn).stat().st_size > 5000 else fb
    hero_img, cabin_img, bike_img = pick("hero-bay.jpg", def_imgs[0]), pick("car-bay.jpg", def_imgs[1]), pick("bike-bay.jpg", def_imgs[2])
    raw_img = pick("step-1-inspect.jpg", cabin_img)
    services = [{**s, "photo": pick(s["img"], def_imgs[i % 3])} for i, s in enumerate(raw_srvs)]
    eb, ec = html.escape(biz), html.escape(city)
    map_u = f"https://www.google.com/maps/search/?api=1&query={requests.utils.quote(biz + ' ' + city)}"
    cfg_j = json.dumps({"name": biz, "cat": cat, "city": city, "phone": phone, "services": services}, ensure_ascii=False).replace("</script>", "<\\/script>")

    vstrip_h = '<div class="vstrip">' + "".join(
        f'<div class="vtile m-card m-squash" onclick="jumpSrv({s["id"]})"><span class="ico">{s["icon"]}</span><b>{s["short"]}</b><span>{"₹"+str(s["price"]) if s["price"]>0 else "Quote"}</span></div>' for s in services
    ) + "</div>"

    slider_h = f'<div class="ba-box" data-scroll-fold id="ba-box"><img src="{hero_img}" alt="Mirror Gloss"><div class="ba-before"><img src="{raw_img}" alt="Before Haze" style="filter:contrast(.75) brightness(.78) saturate(.55)"></div><span class="ba-tag l">BEFORE: SWIRLS &amp; DULL</span><span class="ba-tag r">AFTER: MIRROR GLOSS</span><div class="ba-knob" style="left:50%"><span>↔</span></div></div>'

    steps = [
        ("01 • INSPECT", "LED Swirl Scan", "Map scratches & clear-coat depth.", pick("step-1-inspect.jpg", hero_img)),
        ("02 • MASK", "Edge Protection", "Tape rubber trims & badges cleanly.", pick("step-2-mask.jpg", cabin_img)),
        ("03 • POLISH", "3-Stage Correction", "Rotary & DA mirror paint leveling.", pick("step-3-polish.jpg", bike_img)),
        ("04 • SEAL", "9H Hydrophobic Lock", "Ceramic/Teflon cure & sun check.", pick("step-4-handover.jpg", hero_img)),
    ]
    steps_h = '<div class="steps">' + "".join(f'<div class="step m-card m-arc-in"><img src="{s[3]}" alt="{s[1]}" loading="lazy"><div class="sb"><span>{s[0]}</span><h4 class="m-follow">{s[1]}</h4><p class="m-follow">{s[2]}</p></div></div>' for s in steps) + "</div>"

    xray_h = '<div class="xray">' + "".join(
        f'<div class="xlayer m-card m-squash {"on" if i==0 else ""}" data-scroll-fold onclick="setXray({i})"><div><b>{t}</b><small>{d}</small></div><span class="xbadge">{b}</span></div>'
        for i, (t, d, b) in enumerate([
            ("Layer 01 • Hydrophobic Topcoat", "Water & mud slide off instantly.", "115° BEAD"),
            ("Layer 02 • 9H Ceramic / Graphene", "Blocks UV fade & oxidation.", "9H SHIELD"),
            ("Layer 03 • Corrected Clear Coat", "3-stage swirl-free mirror depth.", "OPTICAL"),
            ("Layer 04 • Preserved Factory Paint", "OEM clear coat stays safe.", "OEM SAFE"),
        ])
    ) + "</div>"

    logo_h = f'<a href="#top" class="logo-box m-squash"><img src="../assets/logo.svg?v=14" alt="{eb}" onerror="this.outerHTML=\'<b style=color:#d4af6a>{eb}</b>\'"></a>'
    kin_h = f'<div class="kin-strip"><div class="kin-text" data-scroll-x="1">{eb.upper()}  •  {motto}  •  CAR &amp; BIKE DETAILING STUDIO  •  {eb.upper()}</div></div>'

    worlds = [
        ("professional", "1. Liquid Glass 3D", "liquid-glass", "#d4af6a", "'Cormorant Garamond',serif", "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@400;600;700&display=swap", False),
        ("expert", "2. Minimalist Lab", "minimalism", "#b45309", "'Plus Jakarta Sans',sans-serif", "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;700;800&display=swap", False),
        ("world-class", "3. 3D Story + 8 Styles", "bento", "#f59e0b", "Cinzel,serif", "https://fonts.googleapis.com/css2?family=Cinzel:wght@700&family=Inter:wght@400;600;700&display=swap", True),
    ]

    out_dir = Path("demos") / slug
    for fld, wlbl, ui_style, ac, hf, gfont, show_styles in worlds:
        links = "".join(f'<span style="background:{ac};color:#040508;font-weight:800;padding:5px 11px;border-radius:99px;font-size:11px">{l}</span>' if f == fld else f'<a href="../{f}/" class="m-squash" style="color:#e2e8f0;text-decoration:none;padding:5px 11px;border-radius:99px;font-size:11px;border:1px solid rgba(255,255,255,.22)">{l}</a>' for f, l, *_ in worlds)
        sw = f'<div class="sw"><span style="color:{ac};font-size:11px;font-weight:800">{eb.upper()}</span>{links}</div>'
        style_box = '<div class="bar" id="style-bar" style="margin-top:12px"></div>' if show_styles else ""

        body = f'''<div id="hud-bar" class="hud-bar"></div>
        <div id="m-3d-canvas" class="m-canvas-wrap"></div>
        <div class="m-page-layer">{sw}
        <div id="top" class="wrap">
          <div class="nav">{logo_h}<a class="m-shimmer m-squash" href="tel:+{phone}">Call {html.escape(phone[-10:])}</a></div>
          {style_box}
          <div id="story-chain" class="story-chain">
            <div class="chain-rail"><div id="chain-fill" class="chain-fill"></div></div>

            <section class="chain-sec lit">
              <span class="chain-node"></span>
              <div class="m-beam" data-scroll-hero><div class="m-beam-inner hero-box m-card">
                <div class="hgrid">
                  <div>
                    <div class="motto-tag"><span>{motto}</span> • <span data-ist></span></div>
                    <h1>{eb}: {html.escape(label)}.</h1>
                    <p class="sub">Cars &amp; Bikes restored to showroom mirror gloss in {ec}. Tap any service tile below to jump straight to rates.</p>
                  </div>
                  <div id="m-hero-3d" data-accent="{ac}">
                    <div class="m-3d-hud"><span class="m-3d-pill">3D STUDIO BAY • DRAG / SCROLL</span><span class="m-3d-pill">9H GLOSS CORE</span></div>
                  </div>
                </div>
                {vstrip_h}
              </div></div>
            </section>

            {kin_h}

            <section class="chain-sec">
              <span class="chain-node"></span>
              <span class="sec-tag">STEP 01 • SEE THE DIFFERENCE</span>
              <h2>Drag Lens: Swirl Haze → Mirror Gloss</h2>
              {slider_h}
            </section>

            <section id="sec-menu" class="chain-sec">
              <span class="chain-node"></span>
              <span class="sec-tag">STEP 02 • VISUAL SERVICE MENU</span>
              <h2>Pick Your Vehicle &amp; Services</h2>
              <div id="veh-bar" class="bar"></div>
              <div id="srv-grid" class="m-bento m-stage-group"></div>
            </section>

            <section class="chain-sec">
              <span class="chain-node"></span>
              <span class="sec-tag">STEP 03 • INSIDE THE STUDIO</span>
              <h2>4-Stage Restoration Story</h2>
              {steps_h}
            </section>

            <section class="chain-sec">
              <span class="chain-node"></span>
              <span class="sec-tag">STEP 04 • PROTECTION SCIENCE &amp; VISIT</span>
              <h2>9H Shield X-Ray &amp; Balitikuri Studio</h2>
              {xray_h}
              <div class="loc m-card" style="margin-top:16px" data-scroll-fold>
                <div><b style="color:var(--m-accent)">{eb} — {html.escape(label)}</b><p style="font-size:12px;color:var(--m-muted);margin-top:4px">{ec} • 9:00 AM – 8:00 PM Daily</p></div>
                <a class="m-shimmer m-squash" href="{map_u}" target="_blank">Google Maps →</a>
              </div>
            </section>
          </div>
        </div></div>
        <div class="dock"><div><small>LIVE STUDIO ESTIMATE</small><b id="est-total"></b></div><a class="m-shimmer m-squash" data-wa href="#">Book on WhatsApp →</a></div>'''

        doc = f'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{eb} — {wlbl}</title><link rel="preconnect" href="https://fonts.googleapis.com"><link href="{gfont}" rel="stylesheet"><link rel="stylesheet" href="../../../ui-lib/magic-cinematic.css?v=14"><style>:root{{--m-accent:{ac};--hf:{hf};--bf:Inter,sans-serif}}{PAGE_CSS}</style></head><body data-ui-style="{ui_style}">{body}<script id="site-config" type="application/json">{cfg_j}</script><script>{APP_JS}</script><script type="module" src="../../../ui-lib/magic-3d-engine.js?v=14"></script></body></html>'''
        dest = out_dir / fld; dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(doc, encoding="utf-8")
        assert len(doc) > 10000 and "m-hero-3d" in doc and "story-chain" in doc and "logo.svg" in doc, f"QA FAIL: {fld}"
        print(f"QA PASS: demos/{slug}/{fld}/index.html ({len(doc)} bytes)", flush=True)

    (out_dir / "index.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{eb} — 3D Brand Worlds</title><link rel="stylesheet" href="../../ui-lib/magic-cinematic.css?v=14"><style>body{{background:#040508;color:#f8fafc;font-family:Inter,sans-serif;padding:24px 16px;max-width:900px;margin:0 auto}}.top{{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}}.top img{{height:48px}}.card{{padding:18px}}</style></head><body data-ui-style="liquid-glass"><div class="m-page-layer"><div class="top"><img src="assets/logo.svg?v=14" alt="{eb}"><span style="color:#d4af6a;font-size:11px;font-weight:800">{motto}</span></div><p style="color:#94a3b8;font-size:13px;margin-bottom:18px">{ec}</p><div class="m-bento"><div class="m-card card"><small style="color:#d4af6a;font-weight:800">01 • LIQUID GLASS 3D</small><h3 style="margin:8px 0">Obsidian 3D Atelier</h3><a class="m-shimmer m-squash" href="professional/" style="width:100%;margin-top:10px">Enter World 01 →</a></div><div class="m-card card"><small style="color:#4ade80;font-weight:800">02 • MINIMALIST LAB</small><h3 style="margin:8px 0">Daylight Spatial Lab</h3><a class="m-shimmer m-squash" href="expert/" style="width:100%;margin-top:10px">Enter World 02 →</a></div><div class="m-card card"><small style="color:#38bdf8;font-weight:800">03 • 3D STORY + 8 STYLES</small><h3 style="margin:8px 0">Full 3D Story Chain + Switcher</h3><a class="m-shimmer m-squash" href="world-class/" style="width:100%;margin-top:10px">Enter World 03 →</a></div></div></div><script type="module" src="../../ui-lib/magic-3d-engine.js?v=14"></script></body></html>', encoding="utf-8")
    reg[:] = [r for r in reg if r.get("slug") != slug]
    reg.append({"slug": slug, "business_name": biz, "category": cat, "city_area": city, "phone": phone, "updated": datetime.now(timezone.utc).strftime("%d %b %Y")})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="single_client"); ap.add_argument("--category", default="car_detailing")
    ap.add_argument("--city-area", default="Balitikuri, Howrah"); ap.add_argument("--batch-size", type=int, default=2)
    ap.add_argument("--business-name", default="Drive & Shine"); ap.add_argument("--phone", default="6292070697")
    ap.add_argument("--email", default=""); ap.add_argument("--offer-price", default="Custom Quote")
    args = ap.parse_args()
    Path("data").mkdir(exist_ok=True); reg_p = Path("data/demos_registry.json")
    reg = json.loads(reg_p.read_text(encoding="utf-8")) if reg_p.exists() else []
    build_client(args.business_name.strip() or "Drive & Shine", args.category, args.city_area, args.phone, reg)
    reg_p.write_text(json.dumps(reg, indent=2), encoding="utf-8")
    cards = "".join(f'<div class="c"><small style="color:#d4af6a;font-weight:800">{html.escape(r.get("category","").upper())}</small><h3 style="margin:4px 0">{html.escape(r["business_name"])}</h3><p style="color:#94a3b8;font-size:13px">{html.escape(r["city_area"])}</p><div class="r"><a href="demos/{r["slug"]}/professional/">1. Liquid 3D</a><a href="demos/{r["slug"]}/expert/">2. Minimal Lab</a><a class="h" href="demos/{r["slug"]}/world-class/">3. 3D Story</a></div></div>' for r in reversed(reg))
    Path("index.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>3D Story Brand Studios</title><style>body{{font-family:Inter,sans-serif;background:#040508;color:#f8fafc;padding:22px 16px;max-width:860px;margin:0 auto}}.c{{background:#0b0f19;border:1px solid rgba(255,255,255,.12);border-radius:16px;padding:16px;margin-bottom:12px}}.r{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}}.r a{{text-align:center;padding:10px 6px;border-radius:9px;background:rgba(255,255,255,.08);color:#fff;text-decoration:none;font-size:12px;font-weight:700}}.r a.h{{background:#d4af6a;color:#040508}}</style></head><body><h2 style="margin-bottom:16px">3D Story Brand Studios</h2>{cards}</body></html>', encoding="utf-8")
    print("SUCCESS | Visible 3D Bay + Visual-First Story Chain Built.", flush=True)

if __name__ == "__main__":
    main()
