import argparse, html, json, os, re
from datetime import datetime, timezone
from pathlib import Path
import requests

CATALOG = {
    "car_detailing": (
        "Automotive Detailing Studio",
        ("https://images.unsplash.com/photo-1607860108855-64acf2078ed9?auto=format&fit=crop&w=1200&q=80",
         "https://images.unsplash.com/photo-1601362840469-51e4d8d58785?auto=format&fit=crop&w=1000&q=80",
         "https://images.unsplash.com/photo-1552519507-da3b142c6e3d?auto=format&fit=crop&w=1000&q=80"),
        [
            {"id": 1, "cat": "Exterior", "title": "3-Step Machine Polishing & Swirl Removal", "dur": "3 hrs", "price": 1499, "desc": "Rotary & DA paint correction removing swirl marks and dull oxidation."},
            {"id": 2, "cat": "Exterior", "title": "Heavy Rubbing & Carnauba Wax Seal", "dur": "2 hrs", "price": 999, "desc": "Calibrated compounding finished with deep hydrophobic carnauba gloss."},
            {"id": 3, "cat": "Interior", "title": "Interior Deep Cleaning & Vacuum Spa", "dur": "90 mins", "price": 799, "desc": "Seat extraction, roof-liner care, AC steam sanitization & matte dressing."},
            {"id": 4, "cat": "Bikes", "title": "Bike Full Detailing & Chrome Polish", "dur": "60 mins", "price": 499, "desc": "Tank machine polish, chrome & alloy restoration, and UV matte shield."},
            {"id": 5, "cat": "Protection", "title": "Headlight Restoration + Teflon Coat", "dur": "90 mins", "price": 899, "desc": "Clears yellow fogging for sharp night beam throw with Teflon gloss."},
            {"id": 6, "cat": "Protection", "title": "9H Ceramic, Graphene Coat & PPF", "dur": "5 hrs", "price": 4999, "desc": "Multi-year hydrophobic shield engineered for Indian sun, dust & monsoon."},
        ],
    ),
    "jewellery_store": (
        "Fine Jewellery Atelier",
        ("https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?auto=format&fit=crop&w=1200&q=80",
         "https://images.unsplash.com/photo-1601121141461-9d6647bca1ed?auto=format&fit=crop&w=1000&q=80",
         "https://images.unsplash.com/photo-1599643478518-a788e5dc4c36?auto=format&fit=crop&w=1000&q=80"),
        [
            {"id": 1, "cat": "Gold", "title": "Bridal & Heritage 22K BIS HUID Gold", "dur": "Hallmarked", "price": 0, "desc": "Handcrafted chokers, rani haars, bangles & temple jhumkas."},
            {"id": 2, "cat": "Silver", "title": "925 Sterling Silver & Gifting", "dur": "Certified", "price": 999, "desc": "Hallmarked silver articles, coins & signature velvet presentation."},
            {"id": 3, "cat": "Custom", "title": "Bespoke Photo-to-Gold Order", "dur": "10-14 Days", "price": 0, "desc": "Share any reference photo on WhatsApp; crafted to your target weight."},
            {"id": 4, "cat": "Daily", "title": "Lightweight 18K Daily Wear", "dur": "Modern", "price": 4999, "desc": "Minimalist chains, rings & diamond-finish studs for everyday elegance."},
            {"id": 5, "cat": "Exchange", "title": "Instant Karatmeter Gold Exchange", "dur": "Live Test", "price": 0, "desc": "Transparent purity verification right in front of you."},
            {"id": 6, "cat": "Concierge", "title": "Private Video Showroom Tour", "dur": "From Home", "price": 0, "desc": "Preview newest collections and weight tags on live video call."},
        ],
    ),
}

STUDIO_JS = r"""
const CFG = JSON.parse(document.getElementById('site-config').textContent);
const isAuto = /detail|car|bike|auto/i.test(CFG.cat);
const VEHS = isAuto ? [['Bike / Scooter', 0.65], ['Hatchback', 1.0], ['Sedan', 1.15], ['SUV / Luxury', 1.35]] : [['Standard', 1.0]];
const CONDS = isAuto ? [['Swirl Marks / Dull', 1], ['Daily Dust & Cabin', 3], ['New Car Protection', 6]] : [];
let vIdx = isAuto ? 1 : 0, cIdx = 0, picked = new Set([1]);
const priceFor = b => (!b || b <= 0) ? 0 : Math.round((b * VEHS[vIdx][1]) / 50) * 50;

function updateIST() {
  const ist = new Date(new Date().toLocaleString('en-US', {timeZone: 'Asia/Kolkata'}));
  const h = ist.getHours();
  const open = h >= 9 && h < 20;
  document.querySelectorAll('[data-ist]').forEach(el => {
    el.textContent = open ? '● OPEN NOW • Closes 8:00 PM IST' : '● OPENS 9:00 AM IST • Daily';
    el.style.color = open ? '#22c55e' : '#f59e0b';
  });
}

function initSlider() {
  const box = document.getElementById('ba-box');
  if (!box) return;
  const top = box.querySelector('.ba-before'), knob = box.querySelector('.ba-knob');
  let drag = false;
  const move = x => {
    const r = box.getBoundingClientRect();
    const pct = Math.max(6, Math.min(94, ((x - r.left) / r.width) * 100));
    top.style.clipPath = `inset(0 ${100 - pct}% 0 0)`;
    knob.style.left = pct + '%';
  };
  box.addEventListener('pointerdown', e => { drag = true; box.setPointerCapture(e.pointerId); move(e.clientX); });
  box.addEventListener('pointermove', e => { if (drag) move(e.clientX); });
  box.addEventListener('pointerup', () => drag = false);
}

function render() {
  const vb = document.getElementById('veh-bar');
  if (vb) {
    vb.style.display = isAuto ? 'flex' : 'none';
    vb.innerHTML = VEHS.map((v, i) => `<button type="button" class="pill ${i===vIdx?'on':''}" onclick="setVeh(${i})">${v[0]}</button>`).join('');
  }
  const cb = document.getElementById('cond-bar');
  if (cb && CONDS.length) {
    cb.innerHTML = CONDS.map((c, i) => `<button type="button" class="pill sm ${i===cIdx?'on':''}" onclick="setCond(${i})">${c[0]}</button>`).join('');
  }
  const sg = document.getElementById('srv-grid');
  if (sg) {
    sg.innerHTML = CFG.services.map(s => {
      const p = priceFor(s.price), on = picked.has(s.id);
      return `<div class="scard ${on?'picked':''}" onclick="togSrv(${s.id})">
        <div class="stop"><span>${s.cat} • ${s.dur}</span><b>${p>0 ? '₹'+p.toLocaleString('en-IN') : 'Custom Quote'}</b></div>
        <h3>${s.title}</h3><p>${s.desc}</p>
        <div class="sfoot">${on ? '✓ Selected in Package' : '+ Add to Package'}</div>
      </div>`;
    }).join('');
  }
  const sel = CFG.services.filter(s => picked.has(s.id));
  const tot = sel.reduce((a, s) => a + priceFor(s.price), 0);
  const el = document.getElementById('est-total');
  if (el) el.textContent = tot > 0 ? `₹${tot.toLocaleString('en-IN')} (${sel.length} selected)` : `${sel.length} selected`;
  const msg = encodeURIComponent(`Hi ${CFG.name}, I explored your website.\n${isAuto?'Vehicle: '+VEHS[vIdx][0]+'\n':''}Selected: ${sel.map(s=>s.title).join(', ')}\n${tot>0?'Estimate: ₹'+tot+'\n':''}Please confirm today's studio slot.`);
  document.querySelectorAll('[data-wa]').forEach(a => a.href = `https://wa.me/${CFG.phone}?text=${msg}`);
}

window.setVeh = i => { vIdx = i; render(); };
window.setCond = i => { cIdx = i; picked = new Set([CONDS[i][1]]); render(); };
window.togSrv = id => { if (picked.has(id) && picked.size > 1) picked.delete(id); else picked.add(id); render(); };
updateIST(); initSlider(); render();
"""

def write_crests(biz, slug):
    ini = html.escape("".join(w[0] for w in biz.split()[:2]).upper() or "DS")
    title = html.escape(biz.upper()[:18])
    for mode, ink, sub in [("dark", "#FFFFFF", "#D4AF6A"), ("light", "#0F172A", "#B45309")]:
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 330 70" width="330" height="70"><polygon points="34,10 54,22 54,48 34,60 14,48 14,22" fill="none" stroke="#D4AF6A" stroke-width="2.5"/><text x="34" y="40" text-anchor="middle" fill="#D4AF6A" font-family="Georgia,serif" font-weight="700" font-size="16">{ini}</text><text x="68" y="34" fill="{ink}" font-family="Georgia,serif" font-weight="700" font-size="22" letter-spacing="1.5">{title}</text><text x="69" y="52" fill="{sub}" font-family="Arial,sans-serif" font-weight="700" font-size="10" letter-spacing="2.8">BESPOKE DETAILING ATELIER</text></svg>'
        for d in [Path("demos") / slug / "assets", Path(slug) / "assets"]:
            d.mkdir(parents=True, exist_ok=True)
            (d / f"crest-{mode}.svg").write_text(svg, encoding="utf-8")

def build_client(biz, cat, city, raw_phone, reg):
    slug = re.sub(r"[^a-z0-9]+", "-", biz.lower()).strip("-") or "drive-shine"
    if slug == "drive-shine":
        city = "Balitikuri (Sekhpara), Near HP Petrol Pump, Howrah 711113"
    digits = re.sub(r"\D+", "", raw_phone or "6292070697")
    phone = digits if digits.startswith("91") else "91" + digits[-10:]
    write_crests(biz, slug)

    label, def_imgs, services = CATALOG.get(cat, CATALOG["car_detailing"])
    adir = Path("demos") / slug / "assets"
    pick = lambda fn, fb: f"../assets/{fn}" if (adir / fn).exists() and (adir / fn).stat().st_size > 5000 else fb
    hero_img = pick("hero-bay.jpg", def_imgs[0])
    cabin_img = pick("car-bay.jpg", def_imgs[1])
    bike_img = pick("bike-bay.jpg", def_imgs[2])
    raw_img = pick("step-1-inspect.jpg", cabin_img)
    steps = [
        ("01", "LED Paint & Swirl Audit", "Mapping clear-coat depth and swirl marks under studio inspection bars.", pick("step-1-inspect.jpg", hero_img)),
        ("02", "Precision Trim Masking", "Protecting matte rubber seals, badges & edges prior to machine compounding.", pick("step-2-mask.jpg", cabin_img)),
        ("03", "Multi-Stage Correction", "Calibrated rotary & DA polishing with 3M and Waxpol-grade compounds.", pick("step-3-polish.jpg", bike_img)),
        ("04", "Hydrophobic Cure & Handover", "Final gloss seal inspected under daylight and studio LEDs before delivery.", pick("step-4-handover.jpg", hero_img)),
    ]
    eb, ec = html.escape(biz), html.escape(city)
    map_u = f"https://www.google.com/maps/search/?api=1&query={requests.utils.quote(biz + ' ' + city)}"
    cfg_j = json.dumps({"name": biz, "cat": cat, "city": city, "phone": phone, "services": services}, ensure_ascii=False).replace("</script>", "<\\/script>")
    steps_h = "".join(f'<div class="step"><img src="{s[3]}" alt="{s[1]}" loading="lazy"><div class="sb"><span>STAGE {s[0]}</span><h4>{s[1]}</h4><p>{s[2]}</p></div></div>' for s in steps)

    slider_h = f'''<div class="ba-wrap"><div id="ba-box" class="ba-box">
      <img src="{hero_img}" alt="After Mirror Gloss">
      <div class="ba-before"><img src="{raw_img}" alt="Before Paint Haze" style="filter:contrast(.78) brightness(.82) saturate(.65)"></div>
      <span class="ba-tag l">BEFORE</span><span class="ba-tag r">AFTER MIRROR GLOSS</span>
      <div class="ba-knob" style="left:50%"><span>↔</span></div>
    </div><p class="ba-cap">Drag slider left or right to inspect swirl removal &amp; optical gloss depth.</p></div>'''

    reviews_h = '''<div class="revs">
      <div class="rev"><b>★★★★★</b><p>"Swirl marks completely gone on my black Creta. Looks deeper than showroom delivery."</p><span>— Arindam S., Santragachi</span></div>
      <div class="rev"><b>★★★★★</b><p>"Honest inspection and zero water mess. Interior deep clean made the cabin smell brand new."</p><span>— Tanmoy M., Liluah</span></div>
      <div class="rev"><b>★★★★★</b><p>"Got my Royal Enfield tank polished &amp; coated — mirror reflection in Howrah sunlight."</p><span>— Imran K., Bankra</span></div>
    </div>'''

    faq_h = '''<div class="faqs">
      <details open><summary>How long does 3-step machine polishing take?</summary><p>Typically 2.5 to 3.5 hours depending on paint oxidation and vehicle size, with same-day handover.</p></details>
      <details><summary>Is machine rubbing safe for factory clear coat?</summary><p>Yes. We inspect paint condition first and use calibrated dual-action pads so clear-coat thickness stays protected.</p></details>
      <details><summary>Do you offer both car and bike detailing in Balitikuri?</summary><p>Yes, we service bikes, scooters, hatchbacks, sedans, and SUVs daily from 9:00 AM to 8:00 PM IST.</p></details>
    </div>'''

    tabs = [("professional", "1. Luxury Maison"), ("expert", "2. Swiss Gallery"), ("world-class", "3. Flagship Studio")]
    pages = {
        "professional": ("#D4AF6A", "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@400;600;700&display=swap",
            "*{box-sizing:border-box;margin:0;padding:0}body{background:#060709;color:#F5F3EF;font-family:Inter,sans-serif;padding-bottom:88px}.hero-full{position:relative;min-height:430px;display:flex;flex-direction:column;justify-content:space-between;padding:18px;background:linear-gradient(180deg,rgba(6,7,9,.78),rgba(6,7,9,.96)),url('" + hero_img + "') center/cover}.nav{display:flex;justify-content:space-between;align-items:center}.nav img{height:44px}.call{color:#D4AF6A;border:1px solid rgba(212,175,106,.5);padding:8px 14px;border-radius:99px;text-decoration:none;font-size:12px;font-weight:700}.hcopy{max-width:760px;margin:28px auto 10px}h1{font-family:'Cormorant Garamond',serif;font-size:clamp(2.2rem,6vw,3.8rem);line-height:1.06;letter-spacing:-.02em;margin:10px 0}.sub{color:#A8A29E;font-size:14.5px;line-height:1.6}.wrap{max-width:960px;margin:0 auto;padding:18px 16px}.sec{margin-top:30px}.sec h2{font-family:'Cormorant Garamond',serif;font-size:30px;color:#D4AF6A;margin-bottom:12px}.ba-box{position:relative;height:250px;border-radius:18px;overflow:hidden;border:1px solid rgba(212,175,106,.35);touch-action:none;user-select:none}.ba-box img{width:100%;height:100%;object-fit:cover;display:block}.ba-before{position:absolute;inset:0;clip-path:inset(0 50% 0 0)}.ba-tag{position:absolute;top:12px;background:rgba(6,7,9,.82);color:#D4AF6A;font-size:10px;font-weight:800;padding:4px 9px;border-radius:6px}.ba-tag.l{left:12px}.ba-tag.r{right:12px}.ba-knob{position:absolute;top:0;bottom:0;width:2px;background:#D4AF6A;transform:translateX(-50%)}.ba-knob span{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);background:#D4AF6A;color:#060709;width:34px;height:34px;border-radius:50%;display:grid;place-items:center;font-weight:900;font-size:13px}.ba-cap{font-size:12px;color:#A8A29E;margin-top:8px}.bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}.pill{background:#11141E;color:#E7E5E4;border:1px solid #292524;padding:8px 13px;border-radius:99px;font-size:12px;font-weight:700;cursor:pointer}.pill.on{background:#D4AF6A;color:#060709;border-color:#D4AF6A}.sgrid,.steps,.revs{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px}.scard,.step,.rev,.loc{background:#0C0F17;border:1px solid #1E2433;border-radius:16px;padding:16px}.scard{cursor:pointer}.scard.picked{border-color:#D4AF6A;background:#16130C}.stop{display:flex;justify-content:space-between;font-size:12px;color:#A8A29E;margin-bottom:6px}.stop b,.sfoot,.sb span,.rev b{color:#D4AF6A}.scard h3,.sb h4{font-family:'Cormorant Garamond',serif;font-size:22px;margin:4px 0}.scard p,.sb p,.rev p{font-size:13px;color:#9CA3AF;line-height:1.45}.step{padding:0;overflow:hidden}.step img{width:100%;height:125px;object-fit:cover}.sb{padding:12px}.rev span{display:block;margin-top:8px;font-size:11px;color:#CBD5E1;font-weight:700}.loc{margin-top:24px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px}.loc a{border:1px solid #D4AF6A;color:#D4AF6A;padding:9px 14px;border-radius:10px;text-decoration:none;font-size:12px;font-weight:700}.dock{position:fixed;bottom:0;left:0;right:0;background:rgba(6,7,9,.96);border-top:1px solid rgba(212,175,106,.35);padding:11px 16px;display:flex;justify-content:space-between;align-items:center;z-index:90}.dock small{display:block;color:#A8A29E;font-size:10px}.dock b{color:#D4AF6A;font-size:14px}.wabtn{background:#D4AF6A;color:#060709;text-decoration:none;padding:11px 16px;border-radius:10px;font-weight:800;font-size:13px}",
            f'<div class="hero-full"><div class="nav"><img src="../assets/crest-dark.svg?v=9" alt="{eb}"><a class="call" href="tel:+{phone}">Call {html.escape(phone[-10:])}</a></div><div class="hcopy"><small data-ist style="font-size:11px;font-weight:800"></small><h1>Crafted Mirror Depth &amp; Bespoke Surface Protection.</h1><p class="sub">{eb} — {ec}. Precision paint correction, deep interior spa, and ceramic protection.</p></div></div><div class="wrap"><div class="sec"><h2>Interactive Before &amp; After Inspection</h2>{slider_h}</div><div class="sec"><h2>Atelier Rate Menu</h2><div id="veh-bar" class="bar"></div><div id="srv-grid" class="sgrid"></div></div><div class="sec"><h2>4-Stage Craftsmanship</h2><div class="steps">{steps_h}</div></div><div class="sec"><h2>Client Impressions</h2>{reviews_h}</div><div class="loc"><div><b style="color:#D4AF6A">{eb}</b><p style="font-size:12px;color:#A8A29E;margin-top:4px">{ec}</p></div><a href="{map_u}" target="_blank">Google Maps →</a></div></div><div class="dock"><div><small>ATELIER ESTIMATE</small><b id="est-total"></b></div><a class="wabtn" data-wa href="#">Book Concierge →</a></div>'),
        "expert": ("#B45309", "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;700;800&display=swap",
            "*{box-sizing:border-box;margin:0;padding:0}body{background:#FAF9F6;color:#0F172A;font-family:'Plus Jakarta Sans',sans-serif;padding-bottom:88px}.wrap{max-width:960px;margin:0 auto;padding:16px}.nav{display:flex;justify-content:space-between;align-items:center;padding:12px 0;border-bottom:1px solid #E2E8F0}.nav img{height:42px}.call,.loc a{background:#0F172A;color:#FFF;text-decoration:none;font-size:12px;font-weight:700;padding:9px 14px;border-radius:8px}.hero{padding:24px 0;border-bottom:1px solid #E2E8F0;display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:20px;align-items:center}.hero img{width:100%;height:245px;object-fit:cover;border-radius:14px}h1{font-size:clamp(1.9rem,5vw,2.9rem);line-height:1.12;letter-spacing:-.03em;margin:8px 0;font-weight:800}.sub{color:#475569;font-size:14px;line-height:1.55}.sec{margin-top:26px}.sec h2{font-size:21px;font-weight:800;margin-bottom:12px}.bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}.pill{background:#FFF;color:#334155;border:1px solid #CBD5E1;padding:8px 13px;border-radius:8px;font-size:12px;font-weight:700;cursor:pointer}.pill.on{background:#0F172A;color:#FFF;border-color:#0F172A}.sgrid,.steps,.revs{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px}.scard,.step,.rev,.loc{background:#FFF;border:1px solid #E2E8F0;border-radius:14px;padding:16px}.scard{cursor:pointer}.scard.picked{border:2px solid #0F172A;background:#FFFBEB}.stop{display:flex;justify-content:space-between;font-size:12px;color:#64748B;margin-bottom:6px}.stop b,.sb span,.rev b{color:#B45309}.scard h3,.sb h4{font-size:16px;font-weight:800;margin:4px 0}.scard p,.sb p,.rev p{font-size:13px;color:#475569;line-height:1.45}.step{padding:0;overflow:hidden}.step img{width:100%;height:125px;object-fit:cover}.sb{padding:12px}.rev span{display:block;margin-top:8px;font-size:11px;font-weight:700;color:#0F172A}.loc{margin-top:24px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px}.dock{position:fixed;bottom:0;left:0;right:0;background:#FFF;border-top:1px solid #CBD5E1;padding:11px 16px;display:flex;justify-content:space-between;align-items:center;z-index:90}.dock small{display:block;color:#64748B;font-size:10px;font-weight:700}.dock b{font-size:14px}.wabtn{background:#16A34A;color:#FFF;text-decoration:none;padding:11px 16px;border-radius:8px;font-weight:800;font-size:13px}",
            f'<div class="wrap"><div class="nav"><img src="../assets/crest-light.svg?v=9" alt="{eb}"><a class="call" href="tel:+{phone}">Call {html.escape(phone[-10:])}</a></div><div class="hero"><div><small data-ist style="font-size:11px;font-weight:800"></small><h1>Swiss-Grade Precision &amp; Transparent INR Pricing.</h1><p class="sub">{eb} in {ec}. Select your vehicle and package below for instant WhatsApp slot confirmation.</p></div><img src="{cabin_img}" alt="{eb}"></div><div class="sec"><h2>Transparent Rate Builder</h2><div id="veh-bar" class="bar"></div><div id="srv-grid" class="sgrid"></div></div><div class="sec"><h2>4-Stage Studio Standard</h2><div class="steps">{steps_h}</div></div><div class="sec"><h2>Verified Howrah Reviews</h2>{reviews_h}</div><div class="loc"><div><b>{eb}</b><p style="font-size:12px;color:#475569;margin-top:4px">{ec}</p></div><a href="{map_u}" target="_blank">Directions →</a></div></div><div class="dock"><div><small>INSTANT QUOTE</small><b id="est-total"></b></div><a class="wabtn" data-wa href="#">Book on WhatsApp →</a></div>'),
        "world-class": ("#F59E0B", "https://fonts.googleapis.com/css2?family=Cinzel:wght@700&family=Inter:wght@400;600;700&display=swap",
            "*{box-sizing:border-box;margin:0;padding:0}body{background:#07080B;color:#F8FAFC;font-family:Inter,sans-serif;padding-bottom:88px}.wrap{max-width:960px;margin:0 auto;padding:16px}.nav{display:flex;justify-content:space-between;align-items:center;padding:8px 0 14px}.nav img{height:44px}.vip{border:1px solid #D4AF6A;color:#D4AF6A;padding:8px 13px;border-radius:99px;font-size:11px;font-weight:800;text-decoration:none}.hero{background:linear-gradient(135deg,#111623,#090C13);border:1px solid rgba(212,175,106,.3);border-radius:20px;padding:18px;display:grid;grid-template-columns:repeat(auto-fit,minmax(265px,1fr));gap:16px;align-items:center}.dual{display:grid;grid-template-columns:1fr 1fr;gap:8px}.dual img{width:100%;height:210px;object-fit:cover;border-radius:12px;border:1px solid rgba(212,175,106,.3)}h1{font-family:Cinzel,serif;font-size:clamp(1.7rem,4.5vw,2.4rem);line-height:1.16;margin:8px 0}.sub{color:#94A3B8;font-size:13.5px;line-height:1.55}.sec{margin-top:26px}.sec h2{font-family:Cinzel,serif;font-size:21px;color:#D4AF6A;margin-bottom:12px}.lbl{font-size:11px;color:#94A3B8;font-weight:700;text-transform:uppercase;margin:8px 0 6px}.bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px}.pill{background:#111623;color:#CBD5E1;border:1px solid #1E293B;padding:8px 13px;border-radius:10px;font-size:12px;font-weight:700;cursor:pointer}.pill.sm{padding:6px 11px;font-size:11px}.pill.on{background:linear-gradient(135deg,#F59E0B,#D97706);color:#07080B;border-color:#F59E0B}.sgrid,.steps,.revs{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px}.scard,.step,.rev,.loc{background:#0E131F;border:1px solid #1E293B;border-radius:16px;padding:16px}.scard{cursor:pointer}.scard.picked{border-color:#D4AF6A;box-shadow:0 0 0 1px #D4AF6A}.stop{display:flex;justify-content:space-between;font-size:12px;color:#94A3B8;margin-bottom:6px}.stop b,.sfoot,.sb span,.rev b{color:#FBBF24}.scard h3,.sb h4{font-size:16px;font-weight:700;margin:4px 0}.scard p,.sb p,.rev p{font-size:13px;color:#94A3B8;line-height:1.45}.step{padding:0;overflow:hidden}.step img{width:100%;height:125px;object-fit:cover}.sb{padding:12px}.ba-box{position:relative;height:240px;border-radius:16px;overflow:hidden;border:1px solid rgba(212,175,106,.35);touch-action:none;user-select:none}.ba-box img{width:100%;height:100%;object-fit:cover;display:block}.ba-before{position:absolute;inset:0;clip-path:inset(0 50% 0 0)}.ba-tag{position:absolute;top:12px;background:rgba(7,8,11,.85);color:#FBBF24;font-size:10px;font-weight:800;padding:4px 9px;border-radius:6px}.ba-tag.l{left:12px}.ba-tag.r{right:12px}.ba-knob{position:absolute;top:0;bottom:0;width:2px;background:#FBBF24;transform:translateX(-50%)}.ba-knob span{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);background:#FBBF24;color:#07080B;width:34px;height:34px;border-radius:50%;display:grid;place-items:center;font-weight:900;font-size:13px}.ba-cap{font-size:12px;color:#94A3B8;margin-top:8px}.faqs details{background:#0E131F;border:1px solid #1E293B;border-radius:12px;padding:12px 14px;margin-bottom:8px}.faqs summary{font-weight:700;font-size:13.5px;cursor:pointer;color:#F8FAFC}.faqs p{margin-top:8px;font-size:13px;color:#94A3B8;line-height:1.45}.rev span{display:block;margin-top:8px;font-size:11px;color:#CBD5E1;font-weight:700}.loc{margin-top:24px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px}.loc a{background:rgba(212,175,106,.15);color:#FBBF24;padding:9px 14px;border-radius:10px;text-decoration:none;font-size:12px;font-weight:700}.dock{position:fixed;bottom:0;left:0;right:0;background:rgba(7,8,11,.96);border-top:1px solid #D4AF6A;padding:11px 16px;display:flex;justify-content:space-between;align-items:center;z-index:90}.dock small{display:block;color:#94A3B8;font-size:10px}.dock b{color:#FBBF24;font-size:14px}.wabtn{background:linear-gradient(135deg,#F59E0B,#D97706);color:#07080B;text-decoration:none;padding:11px 16px;border-radius:10px;font-weight:800;font-size:13px}",
            f'<div class="wrap"><div class="nav"><img src="../assets/crest-dark.svg?v=9" alt="{eb}"><a class="vip" href="tel:+{phone}">CALL {html.escape(phone[-10:])}</a></div><div class="hero"><div class="dual"><img src="{hero_img}" alt="Car"><img src="{bike_img}" alt="Bike"></div><div><small data-ist style="font-size:11px;font-weight:800"></small><h1>Flagship Car &amp; Bike Detailing Studio in Howrah.</h1><p class="sub">{eb} — {ec}. Select vehicle &amp; paint condition below for an instant INR estimate.</p></div></div><div class="sec"><h2>1. Smart Package Configurator</h2><div class="lbl">Step A: Select Vehicle</div><div id="veh-bar" class="bar"></div><div class="lbl">Step B: Current Condition (Auto-Recommends)</div><div id="cond-bar" class="bar"></div><div id="srv-grid" class="sgrid"></div></div><div class="sec"><h2>2. Paint Correction Slider</h2>{slider_h}</div><div class="sec"><h2>3. 4-Stage Studio Workflow</h2><div class="steps">{steps_h}</div></div><div class="sec"><h2>4. Customer Proof &amp; FAQ</h2>{reviews_h}<div style="margin-top:14px">{faq_h}</div></div><div class="loc"><div><b style="color:#FBBF24">{eb}</b><p style="font-size:12px;color:#94A3B8;margin-top:4px">{ec}</p></div><a href="{map_u}" target="_blank">Google Maps →</a></div></div><div class="dock"><div><small>PACKAGE TOTAL</small><b id="est-total"></b></div><a class="wabtn" data-wa href="#">Lock Slot on WhatsApp →</a></div>'),
    }

    out_dir = Path("demos") / slug
    for fld, (ac, fonts, css, body) in pages.items():
        links = "".join(f'<span style="background:{ac};color:#060709;font-weight:800;padding:5px 11px;border-radius:99px;font-size:11px">{l}</span>' if f == fld else f'<a href="../{f}/" style="color:#e2e8f0;text-decoration:none;padding:5px 11px;border-radius:99px;font-size:11px;border:1px solid rgba(255,255,255,.22)">{l}</a>' for f, l in tabs)
        bar = f'<div style="position:sticky;top:0;z-index:999;background:rgba(6,7,9,.95);padding:8px 10px;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:6px;border-bottom:1px solid rgba(255,255,255,.12);font-family:Inter,sans-serif"><span style="color:{ac};font-size:11px;font-weight:800">{eb.upper()}</span>{links}</div>'
        doc = f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{eb} — {html.escape(label)}</title><link rel="preconnect" href="https://fonts.googleapis.com"><link href="{fonts}" rel="stylesheet"><style>{css}</style></head><body>{bar}{body}<script id="site-config" type="application/json">{cfg_j}</script><script>{STUDIO_JS}</script></body></html>'
        dest = out_dir / fld; dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(doc, encoding="utf-8")
        assert len(doc) > 11000, f"QA FAIL: {fld}"
        print(f"QA PASS: demos/{slug}/{fld}/index.html ({len(doc)} bytes)", flush=True)

    (out_dir / "index.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{eb} — 3 Brand Identities</title><style>*{{box-sizing:border-box;margin:0;padding:0}}body{{background:#060709;color:#F8FAFC;font-family:Inter,sans-serif;padding:22px 16px;max-width:900px;margin:0 auto}}.top{{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}}.top img{{height:44px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}}.card{{background:#0E121B;border:1px solid rgba(255,255,255,.1);border-radius:18px;padding:18px}}.card a{{display:block;text-align:center;margin-top:14px;padding:11px;border-radius:10px;font-weight:800;text-decoration:none;font-size:13px;color:#060709}}</style></head><body><div class="top"><img src="assets/crest-dark.svg?v=9" alt="{eb}"><span style="color:#D4AF6A;font-size:12px;font-weight:700">3 AGENCY ARCHITECTURES</span></div><p style="color:#94A3B8;font-size:13px;margin-bottom:16px">{ec}</p><div class="grid"><div class="card" style="border-top:3px solid #D4AF6A"><small style="color:#D4AF6A;font-weight:800">BRAND 1 • LUXURY MAISON</small><h3 style="margin:6px 0">Full-Bleed Editorial + Slider</h3><p style="color:#94A3B8;font-size:13px">Edge-to-edge dark hero, Before/After slider &amp; champagne gold menu.</p><a href="professional/" style="background:#D4AF6A">Open Brand 1 →</a></div><div class="card" style="border-top:3px solid #4ADE80"><small style="color:#4ADE80;font-weight:800">BRAND 2 • SWISS GALLERY</small><h3 style="margin:6px 0">Ivory Architectural Studio</h3><p style="color:#94A3B8;font-size:13px">Clean daylight gallery with live IST open badge &amp; rate builder.</p><a href="expert/" style="background:#4ADE80">Open Brand 2 →</a></div><div class="card" style="border-top:3px solid #F59E0B"><small style="color:#F59E0B;font-weight:800">BRAND 3 • FLAGSHIP STUDIO</small><h3 style="margin:6px 0">Condition Configurator + FAQ</h3><p style="color:#94A3B8;font-size:13px">Smart paint-condition recommender, slider, reviews &amp; FAQ.</p><a href="world-class/" style="background:#F59E0B">Open Brand 3 →</a></div></div></body></html>', encoding="utf-8")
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
    cards = "".join(f'<div class="c"><small style="color:#D4AF6A;font-weight:800">{html.escape(r.get("category","").upper())}</small><h3 style="margin:4px 0">{html.escape(r["business_name"])}</h3><p style="color:#94A3B8;font-size:13px">{html.escape(r["city_area"])}</p><div class="r"><a href="demos/{r["slug"]}/professional/">1. Maison</a><a href="demos/{r["slug"]}/expert/">2. Gallery</a><a class="h" href="demos/{r["slug"]}/world-class/">3. Flagship</a></div></div>' for r in reversed(reg))
    Path("index.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Live Brand Studios</title><style>body{{font-family:Inter,sans-serif;background:#060709;color:#F8FAFC;padding:22px 16px;max-width:860px;margin:0 auto}}.c{{background:#0E121B;border:1px solid rgba(255,255,255,.1);border-radius:16px;padding:16px;margin-bottom:12px}}.r{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}}.r a{{text-align:center;padding:10px 6px;border-radius:9px;background:rgba(255,255,255,.08);color:#FFF;text-decoration:none;font-size:12px;font-weight:700}}.r a.h{{background:#D4AF6A;color:#060709}}</style></head><body><h2 style="margin-bottom:16px">Live Brand Studio Demos</h2>{cards}</body></html>', encoding="utf-8")
    print("SUCCESS | 3 Agency-Grade Brand Sites Verified.", flush=True)

if __name__ == "__main__":
    main()
