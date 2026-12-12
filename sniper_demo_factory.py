import argparse, html, json, os, re, shutil
from datetime import datetime, timezone
from pathlib import Path
import requests

CATALOG = {
    "car_detailing": ("Automotive Detailing Studio",
        ("https://images.unsplash.com/photo-1607860108855-64acf2078ed9?auto=format&fit=crop&w=1200&q=80",
         "https://images.unsplash.com/photo-1601362840469-51e4d8d58785?auto=format&fit=crop&w=1000&q=80",
         "https://images.unsplash.com/photo-1552519507-da3b142c6e3d?auto=format&fit=crop&w=1000&q=80"),
        [{"id": 1, "cat": "Exterior", "title": "3-Step Machine Polishing & Swirl Removal", "dur": "3 hrs", "price": 1499, "desc": "Rotary & DA paint correction removing swirls and dull oxidation."},
         {"id": 2, "cat": "Exterior", "title": "Heavy Rubbing & Carnauba Wax Seal", "dur": "2 hrs", "price": 999, "desc": "Calibrated compounding finished with hydrophobic carnauba gloss."},
         {"id": 3, "cat": "Interior", "title": "Interior Deep Extraction & Vacuum Spa", "dur": "90 mins", "price": 799, "desc": "Seat extraction, roof-liner care, AC steam & matte dressing."},
         {"id": 4, "cat": "Bikes", "title": "Bike Full Detailing & Chrome Polish", "dur": "60 mins", "price": 499, "desc": "Tank machine polish, chrome restoration & UV matte shield."},
         {"id": 5, "cat": "Protection", "title": "Headlight Restoration + Teflon Coat", "dur": "90 mins", "price": 899, "desc": "Clears yellow fogging for sharp night beams + Teflon gloss."},
         {"id": 6, "cat": "Flagship", "title": "9H Ceramic, Graphene Coat & PPF", "dur": "5 hrs", "price": 4999, "desc": "Multi-year hydrophobic shield engineered for Indian weather."}]),
    "jewellery_store": ("Fine Jewellery Atelier",
        ("https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?auto=format&fit=crop&w=1200&q=80",
         "https://images.unsplash.com/photo-1601121141461-9d6647bca1ed?auto=format&fit=crop&w=1000&q=80",
         "https://images.unsplash.com/photo-1599643478518-a788e5dc4c36?auto=format&fit=crop&w=1000&q=80"),
        [{"id": 1, "cat": "Gold", "title": "Bridal & Heritage 22K BIS HUID Gold", "dur": "Hallmarked", "price": 0, "desc": "Handcrafted chokers, rani haars, bangles & temple jhumkas."},
         {"id": 2, "cat": "Silver", "title": "925 Sterling Silver & Gifting", "dur": "Certified", "price": 999, "desc": "Hallmarked silver articles, coins & luxury velvet presentation."},
         {"id": 3, "cat": "Custom", "title": "Bespoke Photo-to-Gold Order", "dur": "10-14d", "price": 0, "desc": "Share any reference photo on WhatsApp; crafted to target weight."},
         {"id": 4, "cat": "Daily", "title": "Lightweight 18K Daily Wear", "dur": "Modern", "price": 4999, "desc": "Minimalist chains, rings & diamond-finish studs for daily wear."},
         {"id": 5, "cat": "Exchange", "title": "Instant Karatmeter Gold Exchange", "dur": "Live Test", "price": 0, "desc": "Transparent purity verification right in front of you."},
         {"id": 6, "cat": "Concierge", "title": "Private Video Showroom Tour", "dur": "From Home", "price": 0, "desc": "Preview newest collections and weight tags on live video call."}]),
}

PAGE_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{background:var(--m-bg,#040508);color:var(--m-ink,#f8fafc);font-family:var(--bf,Inter,sans-serif);padding-bottom:94px;overflow-x:hidden;transition:background .35s,color .35s}
.hud-bar{position:fixed;top:0;left:0;height:3px;width:0;background:linear-gradient(90deg,var(--m-accent,#d4af6a),var(--m-accent-2,#38bdf8));z-index:1200}
.sw{position:sticky;top:0;z-index:1000;background:rgba(4,5,8,.88);backdrop-filter:blur(16px);padding:8px 10px;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:6px;border-bottom:1px solid rgba(255,255,255,.12);font-family:Inter,sans-serif}
.wrap{max-width:980px;margin:0 auto;padding:16px}
.nav{display:flex;justify-content:space-between;align-items:center;padding:10px 0 14px;border-bottom:1px solid var(--m-border)}
.logo-box{display:inline-flex;align-items:center;padding:5px 10px;border-radius:12px;background:rgba(4,5,8,.78);border:1px solid rgba(212,175,106,.28)}
.logo-box img{height:44px;max-width:195px;object-fit:contain;display:block}
.hero-card{padding:20px;margin-top:14px;will-change:transform,opacity;transform-origin:center top}
.hgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(265px,1fr));gap:18px;align-items:center}
.hero-img{width:100%;height:245px;object-fit:cover;border-radius:16px;border:1px solid var(--m-border);will-change:transform}
.dual{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.dual img{width:100%;height:215px;object-fit:cover;border-radius:14px;border:1px solid var(--m-border)}
.tele{display:flex;flex-wrap:wrap;gap:8px;font-size:10.5px;letter-spacing:.14em;font-weight:800;text-transform:uppercase;color:var(--m-muted);margin-bottom:8px}
h1{font-family:var(--hf,Cinzel,serif);font-size:clamp(1.9rem,5.4vw,3.3rem);line-height:1.08;letter-spacing:-.02em;margin:6px 0 10px}
.sub{color:var(--m-muted);font-size:14px;line-height:1.6}
.kin-strip{overflow:hidden;margin:26px -16px 8px;padding:10px 0;border-top:1px solid var(--m-border);border-bottom:1px solid var(--m-border)}
.kin-text{font-family:var(--hf,Cinzel,serif);font-size:clamp(1.4rem,4.5vw,2.4rem);font-weight:700;letter-spacing:.14em;white-space:nowrap;opacity:.26;will-change:transform}
.sec{margin-top:30px}
.sec-tag{font-size:10.5px;letter-spacing:.22em;color:var(--m-accent,#d4af6a);font-weight:800;text-transform:uppercase;display:block;margin-bottom:4px}
.sec h2{font-family:var(--hf,Cinzel,serif);font-size:clamp(1.45rem,4vw,2.1rem);margin-bottom:14px}
.bar{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:12px}
.pill{background:rgba(255,255,255,.06);color:inherit;border:1px solid var(--m-border);padding:8px 13px;border-radius:12px;font-size:11.5px;font-weight:700;cursor:pointer}
.pill.on{background:var(--m-accent,#d4af6a);color:#040508;border-color:var(--m-accent,#d4af6a)}
.scard{padding:16px;cursor:pointer;will-change:transform}
.scard.picked{outline:2px solid var(--m-accent,#d4af6a)}
.stop{display:flex;justify-content:space-between;font-size:11px;color:var(--m-muted);margin-bottom:6px}
.stop b,.sfoot,.j-ch,.rev b{color:var(--m-accent,#d4af6a)}
.scard h3,.j-node h3{font-family:var(--hf,Cinzel,serif);font-size:18px;margin:4px 0}
.scard p,.j-node p,.rev p{font-size:12.5px;color:var(--m-muted);line-height:1.48}
.sfoot{margin-top:10px;font-size:11px;font-weight:800}
.j-wrap{position:relative;padding-left:24px;display:grid;gap:14px}
.j-rail{position:absolute;left:7px;top:6px;bottom:6px;width:2px;background:var(--m-border)}
.j-fill{width:100%;height:0;background:linear-gradient(180deg,var(--m-accent,#d4af6a),var(--m-accent-2,#38bdf8))}
.j-node{padding:15px;position:relative;will-change:transform}
.j-dot{position:absolute;left:-21px;top:20px;width:10px;height:10px;border-radius:50%;background:var(--m-accent,#d4af6a);box-shadow:0 0 12px var(--m-accent,#d4af6a)}
.j-grid{display:grid;grid-template-columns:1fr 90px;gap:12px;align-items:center}
.j-grid img{width:90px;height:76px;object-fit:cover;border-radius:10px}
.ba-box{position:relative;height:255px;border-radius:18px;overflow:hidden;border:1px solid var(--m-border);touch-action:none;user-select:none}
.ba-box img{width:100%;height:100%;object-fit:cover;display:block}
.ba-before{position:absolute;inset:0;clip-path:inset(0 50% 0 0)}
.ba-tag{position:absolute;top:12px;background:rgba(4,5,8,.84);color:#f8fafc;font-size:10px;font-weight:800;padding:5px 10px;border-radius:6px}
.ba-tag.l{left:12px}.ba-tag.r{right:12px;color:var(--m-accent,#d4af6a)}
.ba-knob{position:absolute;top:0;bottom:0;width:2px;background:var(--m-accent,#d4af6a);transform:translateX(-50%)}
.ba-knob span{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);background:var(--m-accent,#d4af6a);color:#040508;width:36px;height:36px;border-radius:50%;display:grid;place-items:center;font-weight:900;font-size:13px}
.xray{display:grid;gap:8px}
.xlayer{padding:13px 15px;cursor:pointer;display:flex;justify-content:space-between;align-items:center;gap:10px}
.xlayer.on{outline:1.5px solid var(--m-accent,#d4af6a)}
.xlayer b{font-size:13.5px;display:block}.xlayer small{font-size:12px;color:var(--m-muted);display:block;margin-top:2px}
.xbadge{font-size:10px;font-weight:800;color:var(--m-accent,#d4af6a);white-space:nowrap;padding:4px 9px;border-radius:99px;border:1px solid var(--m-border)}
.rev{padding:15px}.rev span{display:block;margin-top:8px;font-size:11px;font-weight:700}
.loc{margin-top:26px;padding:16px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px}
.dock{position:fixed;bottom:0;left:0;right:0;background:rgba(4,5,8,.92);backdrop-filter:blur(16px);border-top:1px solid rgba(255,255,255,.14);padding:11px 16px;display:flex;justify-content:space-between;align-items:center;z-index:95;color:#f8fafc}
.dock small{display:block;color:#94a3b8;font-size:10px;letter-spacing:.1em}
.dock b{color:var(--m-accent,#d4af6a);font-size:15px;display:inline-block}
"""

SCROLL_APP_JS = r"""
const CFG = JSON.parse(document.getElementById('site-config').textContent);
const isAuto = /detail|car|bike|auto/i.test(CFG.cat);
const VEHS = isAuto ? [['Bike / Scooter', 0.65], ['Hatchback', 1.0], ['Sedan', 1.15], ['SUV / Luxury', 1.35]] : [['Standard', 1.0]];
const STYLES = ['liquid-glass','glassmorphism','bento','claymorphism','neumorphism','brutalism','minimalism','skeuomorphism'];
let vIdx = isAuto ? 1 : 0, picked = new Set([1]), xIdx = 0, curY = 0, tgtY = 0;
const priceFor = b => (!b || b <= 0) ? 0 : Math.round((b * VEHS[vIdx][1]) / 50) * 50;

window.addEventListener('scroll', () => { tgtY = window.scrollY || 0; }, {passive: true});
function scrollLoop() {
  curY += (tgtY - curY) * 0.12;
  const doc = document.documentElement, vh = window.innerHeight;
  const maxS = Math.max(1, doc.scrollHeight - vh), pct = Math.min(1, curY / maxS);
  const hb = document.getElementById('hud-bar');
  if (hb) hb.style.width = (pct * 100) + '%';

  const hero = document.querySelector('[data-scroll-hero]');
  if (hero) {
    const k = Math.min(1, curY / 520);
    hero.style.transform = `perspective(1100px) translateY(${(k * 22).toFixed(1)}px) rotateX(${(k * 7).toFixed(2)}deg) scale(${(1 - k * 0.065).toFixed(3)})`;
    hero.style.opacity = (1 - k * 0.38).toFixed(2);
  }
  document.querySelectorAll('[data-scroll-x]').forEach(el => {
    const dir = parseFloat(el.dataset.scrollX || '1');
    el.style.transform = `translate3d(${(dir * -curY * 0.24).toFixed(1)}px,0,0)`;
  });
  document.querySelectorAll('[data-parallax]').forEach(el => {
    const r = el.getBoundingClientRect(), spd = parseFloat(el.dataset.parallax || '0.08');
    const off = ((r.top + r.height / 2) - vh / 2) * spd;
    el.style.transform = `translate3d(0,${off.toFixed(1)}px,0) scale(1.04)`;
  });
  document.querySelectorAll('[data-scroll-fold]').forEach(el => {
    const r = el.getBoundingClientRect();
    const prog = Math.max(0, Math.min(1, (vh * 0.96 - r.top) / (vh * 0.42)));
    const inv = 1 - prog;
    el.style.transform = `perspective(950px) translateY(${(inv * 24).toFixed(1)}px) rotateX(${(inv * 11).toFixed(1)}deg) scale(${(0.95 + prog * 0.05).toFixed(3)})`;
    el.style.opacity = (0.35 + prog * 0.65).toFixed(2);
  });
  const jt = document.getElementById('j-track'), jf = document.getElementById('j-fill');
  if (jt && jf) {
    const r = jt.getBoundingClientRect();
    const p = Math.max(0, Math.min(1, (vh * 0.65 - r.top) / Math.max(1, r.height)));
    jf.style.height = (p * 100) + '%';
  }
  requestAnimationFrame(scrollLoop);
}
if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) requestAnimationFrame(scrollLoop);

(function initIST() {
  const h = new Date(new Date().toLocaleString('en-US', {timeZone: 'Asia/Kolkata'})).getHours();
  const open = h >= 9 && h < 20;
  document.querySelectorAll('[data-ist]').forEach(el => {
    el.textContent = open ? '● BAY OPEN NOW • 9AM–8PM IST' : '● OPENS 9:00 AM IST • DAILY';
    el.style.color = open ? '#22c55e' : '#f59e0b';
  });
})();

(function initBA() {
  const box = document.getElementById('ba-box');
  if (!box) return;
  const top = box.querySelector('.ba-before'), knob = box.querySelector('.ba-knob');
  let drag = false;
  const move = x => {
    const r = box.getBoundingClientRect();
    const p = Math.max(6, Math.min(94, ((x - r.left) / r.width) * 100));
    top.style.clipPath = `inset(0 ${100 - p}% 0 0)`; knob.style.left = p + '%';
  };
  box.addEventListener('pointerdown', e => { drag = true; box.setPointerCapture(e.pointerId); move(e.clientX); });
  box.addEventListener('pointermove', e => { if (drag) move(e.clientX); });
  box.addEventListener('pointerup', () => drag = false);
})();

function renderUI(popPrice) {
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
        <div class="stop"><span>${s.cat} • ${s.dur}</span><b>${p>0?'₹'+p.toLocaleString('en-IN'):'Custom Quote'}</b></div>
        <h3>${s.title}</h3><p>${s.desc}</p>
        <div class="sfoot">${on?'✓ Added to Package':'+ Tap to Select'}</div>
      </div>`;
    }).join('');
  }
  const sel = CFG.services.filter(s => picked.has(s.id)), tot = sel.reduce((a, s) => a + priceFor(s.price), 0);
  const el = document.getElementById('est-total');
  if (el) {
    el.textContent = tot > 0 ? `₹${tot.toLocaleString('en-IN')} (${sel.length} selected)` : `${sel.length} selected`;
    if (popPrice) { el.classList.remove('m-pop'); void el.offsetWidth; el.classList.add('m-pop'); }
  }
  const msg = encodeURIComponent(`Hi ${CFG.name}, I explored your 3D website.\n${isAuto?'Vehicle: '+VEHS[vIdx][0]+'\n':''}Services: ${sel.map(s=>s.title).join(', ')}\n${tot>0?'Estimated Total: ₹'+tot+'\n':''}Please confirm today's slot.`);
  document.querySelectorAll('[data-wa]').forEach(a => a.href = `https://wa.me/${CFG.phone}?text=${msg}`);
}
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

    label, def_imgs, services = CATALOG.get(cat, CATALOG["car_detailing"])
    adir = Path("demos") / slug / "assets"
    pick = lambda fn, fb: f"../assets/{fn}?v=12" if (adir / fn).exists() and (adir / fn).stat().st_size > 5000 else fb
    hero_img, cabin_img, bike_img = pick("hero-bay.jpg", def_imgs[0]), pick("car-bay.jpg", def_imgs[1]), pick("bike-bay.jpg", def_imgs[2])
    raw_img = pick("step-1-inspect.jpg", cabin_img)
    eb, ec = html.escape(biz), html.escape(city)
    map_u = f"https://www.google.com/maps/search/?api=1&query={requests.utils.quote(biz + ' ' + city)}"
    cfg_j = json.dumps({"name": biz, "cat": cat, "city": city, "phone": phone, "services": services}, ensure_ascii=False).replace("</script>", "<\\/script>")

    marquee_items = "".join(f'<span class="m-chip">{x}</span>' for x in ["3-STEP PAINT CORRECTION","9H CERAMIC & GRAPHENE","BIKE CHROME RESTORATION","INTERIOR DEEP SPA","HEADLIGHT CLARITY","BALITIKURI HOWRAH"] * 2)
    marquee_h = f'<div class="m-marquee" style="margin:18px 0"><div class="m-marquee-track">{marquee_items}</div></div>'

    chapters = [
        ("CHAPTER 01 • GENESIS", "Built for Howrah Roads", "Restoring swirl-free showroom depth against dust, monsoon & hard water.", hero_img),
        ("CHAPTER 02 • LED AUDIT", "Swirl & Clear-Coat Scan", "High-CRI inspection lights map every scratch before machine compounding.", pick("step-1-inspect.jpg", hero_img)),
        ("CHAPTER 03 • CORRECTION", "3-Stage Mirror Polish", "Calibrated rotary & DA pads with 3M/Waxpol compounds protect OEM clear coat.", pick("step-3-polish.jpg", bike_img)),
        ("CHAPTER 04 • CABIN SPA", "Deep Vacuum & Sanitize", "Seat extraction, AC vent steam and non-greasy matte interior restoration.", cabin_img),
        ("CHAPTER 05 • HANDOVER", "9H Hydrophobic Seal", "Cured ceramic/Teflon shield verified in open Howrah daylight.", pick("step-4-handover.jpg", hero_img)),
    ]
    journey_h = '<div id="j-track" class="j-wrap"><div class="j-rail"><div id="j-fill" class="j-fill"></div></div>' + "".join(
        f'<div class="j-node m-card m-spot" data-scroll-fold><span class="j-dot"></span><div class="j-grid"><div><span class="j-ch">{c[0]}</span><h3>{c[1]}</h3><p>{c[2]}</p></div><img src="{c[3]}" alt="{c[1]}" loading="lazy"></div></div>' for c in chapters
    ) + "</div>"

    slider_h = f'<div class="ba-box" data-scroll-fold id="ba-box"><img src="{hero_img}" alt="After Mirror Gloss"><div class="ba-before"><img src="{raw_img}" alt="Before Haze" style="filter:contrast(.75) brightness(.8) saturate(.6)"></div><span class="ba-tag l">BEFORE</span><span class="ba-tag r">AFTER MIRROR</span><div class="ba-knob" style="left:50%"><span>↔</span></div></div>'

    xray_h = '<div class="xray">' + "".join(
        f'<div class="xlayer m-card m-squash {"on" if i==0 else ""}" data-scroll-fold onclick="setXray({i})"><div><b>{t}</b><small>{d}</small></div><span class="xbadge">{b}</span></div>'
        for i, (t, d, b) in enumerate([
            ("Layer 01 • Hydrophobic Topcoat", "115° water-beading barrier repels monsoon mud & spots.", "SELF-CLEAN"),
            ("Layer 02 • 9H Ceramic / Graphene", "UV & thermal cross-linked shield preventing oxidation.", "9H SHIELD"),
            ("Layer 03 • Corrected Clear Coat", "3-stage machine leveled optical mirror reflection.", "MIRROR DEPTH"),
            ("Layer 04 • Preserved Factory Paint", "Zero harsh wet-sanding; OEM thickness stays intact.", "OEM SAFE"),
        ])
    ) + "</div>"

    revs_h = '<div class="m-bento m-stage-group">' + "".join(
        f'<div class="rev m-card m-focus m-arc-in"><b>★★★★★</b><p class="m-follow">"{q}"</p><span class="m-follow">— {w}</span></div>'
        for q, w in [
            ("Swirl marks completely gone on my black Creta. Deeper than showroom delivery.", "Arindam S., Santragachi"),
            ("Honest inspection & spotless cabin spa. Felt like a brand-new car.", "Tanmoy M., Liluah"),
            ("Royal Enfield tank mirror polish & coat looks insane in Howrah sun.", "Imran K., Bankra"),
        ]
    ) + "</div>"

    logo_h = f'<a href="#top" class="logo-box m-squash"><img src="../assets/logo.svg?v=12" alt="{eb}" onerror="this.outerHTML=\'<b style=color:#d4af6a>{eb}</b>\'"></a>'
    kin_h = f'<div class="kin-strip"><div class="kin-text" data-scroll-x="1">{eb.upper()}  •  3D CINEMATIC DETAILING  •  HOWRAH  •  {eb.upper()}</div></div>'

    worlds = [
        ("professional", "1. Liquid Glass 3D", "liquid-glass", "#d4af6a", "'Cormorant Garamond',serif", "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@400;600;700&display=swap", False),
        ("expert", "2. Minimalist Lab", "minimalism", "#b45309", "'Plus Jakarta Sans',sans-serif", "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;700;800&display=swap", False),
        ("world-class", "3. 3D Bento + 8 Styles", "bento", "#f59e0b", "Cinzel,serif", "https://fonts.googleapis.com/css2?family=Cinzel:wght@700&family=Inter:wght@400;600;700&display=swap", True),
    ]

    out_dir = Path("demos") / slug
    for fld, wlbl, ui_style, ac, hf, gfont, show_styles in worlds:
        links = "".join(f'<span style="background:{ac};color:#040508;font-weight:800;padding:5px 11px;border-radius:99px;font-size:11px">{l}</span>' if f == fld else f'<a href="../{f}/" class="m-squash" style="color:#e2e8f0;text-decoration:none;padding:5px 11px;border-radius:99px;font-size:11px;border:1px solid rgba(255,255,255,.22)">{l}</a>' for f, l, *_ in worlds)
        sw = f'<div class="sw"><span style="color:{ac};font-size:11px;font-weight:800">{eb.upper()}</span>{links}</div>'
        style_sec = '<div class="sec"><span class="sec-tag">LIVE UI LIBRARY SWITCHER</span><h2>Test All 8 UI Design Styles</h2><div id="style-bar" class="bar"></div></div>' if show_styles else ""
        hero_media = f'<div class="dual"><img src="{hero_img}" data-parallax="0.06" alt="Car"><img src="{bike_img}" data-parallax="-0.06" alt="Bike"></div>' if show_styles else f'<img class="hero-img" src="{cabin_img if fld=="expert" else hero_img}" data-parallax="0.07" alt="{eb}">'

        body = f'''<div id="hud-bar" class="hud-bar"></div>
        <div id="m-3d-canvas" class="m-canvas-wrap" data-accent="{ac}"></div>
        {sw}
        <div id="top" class="wrap">
          <div class="nav">{logo_h}<a class="m-shimmer m-squash" href="tel:+{phone}">Call {html.escape(phone[-10:])}</a></div>
          <div class="m-beam" data-scroll-hero style="margin-top:16px"><div class="m-beam-inner hero-card m-card">
            <div class="hgrid">
              <div><div class="tele"><span data-ist></span><span>• 3D STUDIO</span></div><h1>{eb} — Cinematic Mirror Gloss &amp; Protection.</h1><p class="sub">{ec}. Scroll to explore our 3D craft journey, optical lens &amp; live INR estimator.</p></div>
              {hero_media}
            </div>
          </div></div>
          {marquee_h}{style_sec}{kin_h}
          <div class="sec"><span class="sec-tag">01 • INTERACTIVE CONFIGURATOR</span><h2>Select Vehicle &amp; Packages</h2><div id="veh-bar" class="bar"></div><div id="srv-grid" class="m-bento m-stage-group"></div></div>
          <div class="sec"><span class="sec-tag">02 • OPTICAL LENS</span><h2>Before &amp; After Paint Correction</h2>{slider_h}</div>
          <div class="sec"><span class="sec-tag">03 • SCROLL JOURNEY</span><h2>5-Chapter Studio Craft</h2>{journey_h}</div>
          <div class="sec"><span class="sec-tag">04 • MOLECULAR X-RAY</span><h2>4-Layer Protection Stack</h2>{xray_h}</div>
          <div class="sec"><span class="sec-tag">05 • VERIFIED PROOF</span><h2>Howrah Client Impressions</h2>{revs_h}</div>
          <div class="loc m-card" data-scroll-fold><div><b style="color:var(--m-accent)">{eb}</b><p style="font-size:12px;color:var(--m-muted);margin-top:4px">{ec}</p></div><a class="m-shimmer m-squash" href="{map_u}" target="_blank">Google Maps →</a></div>
        </div>
        <div class="dock"><div><small>LIVE STUDIO ESTIMATE</small><b id="est-total"></b></div><a class="m-shimmer m-squash" data-wa href="#">Book on WhatsApp →</a></div>'''

        doc = f'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{eb} — {wlbl}</title><link rel="preconnect" href="https://fonts.googleapis.com"><link href="{gfont}" rel="stylesheet"><link rel="stylesheet" href="../../../ui-lib/magic-cinematic.css?v=12"><style>:root{{--m-accent:{ac};--hf:{hf};--bf:Inter,sans-serif}}{PAGE_CSS}</style></head><body data-ui-style="{ui_style}">{body}<script id="site-config" type="application/json">{cfg_j}</script><script>{SCROLL_APP_JS}</script><script type="module" src="../../../ui-lib/magic-3d-engine.js?v=12"></script></body></html>'''
        dest = out_dir / fld; dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(doc, encoding="utf-8")
        assert len(doc) > 10000 and "magic-3d-engine.js" in doc and "logo.svg" in doc, f"QA FAIL: {fld}"
        print(f"QA PASS: demos/{slug}/{fld}/index.html ({len(doc)} bytes)", flush=True)

    (out_dir / "index.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{eb} — 3D Magic UI Worlds</title><link rel="stylesheet" href="../../ui-lib/magic-cinematic.css?v=12"><style>body{{background:#040508;color:#f8fafc;font-family:Inter,sans-serif;padding:24px 16px;max-width:900px;margin:0 auto}}.top{{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}}.top img{{height:48px}}.card{{padding:18px}}</style></head><body data-ui-style="liquid-glass"><div id="m-3d-canvas" class="m-canvas-wrap" data-accent="#d4af6a"></div><div class="top"><img src="assets/logo.svg?v=12" alt="{eb}"><span style="color:#d4af6a;font-size:11px;font-weight:800">3D MAGIC UI STUDIO</span></div><p style="color:#94a3b8;font-size:13px;margin-bottom:18px">{ec}</p><div class="m-bento"><div class="m-card card"><small style="color:#d4af6a;font-weight:800">01 • LIQUID GLASS 3D</small><h3 style="margin:8px 0">Obsidian 3D Atelier</h3><a class="m-shimmer m-squash" href="professional/" style="width:100%;margin-top:10px">Enter World 01 →</a></div><div class="m-card card"><small style="color:#4ade80;font-weight:800">02 • MINIMALIST LAB</small><h3 style="margin:8px 0">Daylight Spatial Lab</h3><a class="m-shimmer m-squash" href="expert/" style="width:100%;margin-top:10px">Enter World 02 →</a></div><div class="m-card card"><small style="color:#38bdf8;font-weight:800">03 • BENTO + 8 STYLES</small><h3 style="margin:8px 0">Full 3D Flagship + Live Switcher</h3><a class="m-shimmer m-squash" href="world-class/" style="width:100%;margin-top:10px">Enter World 03 →</a></div></div><script type="module" src="../../ui-lib/magic-3d-engine.js?v=12"></script></body></html>', encoding="utf-8")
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
    cards = "".join(f'<div class="c"><small style="color:#d4af6a;font-weight:800">{html.escape(r.get("category","").upper())}</small><h3 style="margin:4px 0">{html.escape(r["business_name"])}</h3><p style="color:#94a3b8;font-size:13px">{html.escape(r["city_area"])}</p><div class="r"><a href="demos/{r["slug"]}/professional/">1. Liquid 3D</a><a href="demos/{r["slug"]}/expert/">2. Minimal Lab</a><a class="h" href="demos/{r["slug"]}/world-class/">3. 3D + 8 Styles</a></div></div>' for r in reversed(reg))
    Path("index.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>3D Magic UI Studios</title><style>body{{font-family:Inter,sans-serif;background:#040508;color:#f8fafc;padding:22px 16px;max-width:860px;margin:0 auto}}.c{{background:#0b0f19;border:1px solid rgba(255,255,255,.12);border-radius:16px;padding:16px;margin-bottom:12px}}.r{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}}.r a{{text-align:center;padding:10px 6px;border-radius:9px;background:rgba(255,255,255,.08);color:#fff;text-decoration:none;font-size:12px;font-weight:700}}.r a.h{{background:#d4af6a;color:#040508}}</style></head><body><h2 style="margin-bottom:16px">3D Magic UI Brand Studios</h2>{cards}</body></html>', encoding="utf-8")
    print("SUCCESS | 3D Magic UI + Scroll Choreography + 8 Styles Built.", flush=True)

if __name__ == "__main__":
    main()
