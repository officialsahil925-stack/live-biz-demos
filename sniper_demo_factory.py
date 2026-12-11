import argparse, html, json, os, re, shutil
from datetime import datetime, timezone
from pathlib import Path
import requests

CATALOG = {
    "car_detailing": ("Automotive Detailing Studio",
        ("https://images.unsplash.com/photo-1607860108855-64acf2078ed9?auto=format&fit=crop&w=1200&q=80",
         "https://images.unsplash.com/photo-1601362840469-51e4d8d58785?auto=format&fit=crop&w=1000&q=80",
         "https://images.unsplash.com/photo-1552519507-da3b142c6e3d?auto=format&fit=crop&w=1000&q=80"),
        [{"id": 1, "cat": "Exterior", "title": "3-Step Machine Polishing & Swirl Removal", "dur": "3 hrs", "price": 1499, "desc": "Rotary & DA paint correction removing swirl marks and dull oxidation."},
         {"id": 2, "cat": "Exterior", "title": "Heavy Rubbing & Carnauba Wax Seal", "dur": "2 hrs", "price": 999, "desc": "Calibrated compounding finished with deep hydrophobic carnauba gloss."},
         {"id": 3, "cat": "Interior", "title": "Interior Deep Extraction & Vacuum Spa", "dur": "90 mins", "price": 799, "desc": "Seat extraction, roof-liner care, AC steam sanitization & matte dressing."},
         {"id": 4, "cat": "Bikes", "title": "Bike Full Detailing & Chrome Restoration", "dur": "60 mins", "price": 499, "desc": "Tank machine polish, chrome & alloy restoration, and UV matte shield."},
         {"id": 5, "cat": "Protection", "title": "Headlight Restoration + Teflon Shield", "dur": "90 mins", "price": 899, "desc": "Clears yellow fogging for sharp night beam throw with Teflon gloss."},
         {"id": 6, "cat": "Flagship", "title": "9H Ceramic, Graphene Coat & PPF", "dur": "5 hrs", "price": 4999, "desc": "Multi-year hydrophobic shield engineered for Indian sun, dust & monsoon."}]),
    "jewellery_store": ("Fine Jewellery Atelier",
        ("https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?auto=format&fit=crop&w=1200&q=80",
         "https://images.unsplash.com/photo-1601121141461-9d6647bca1ed?auto=format&fit=crop&w=1000&q=80",
         "https://images.unsplash.com/photo-1599643478518-a788e5dc4c36?auto=format&fit=crop&w=1000&q=80"),
        [{"id": 1, "cat": "Gold", "title": "Bridal & Heritage 22K BIS HUID Gold", "dur": "Hallmarked", "price": 0, "desc": "Handcrafted chokers, rani haars, bangles & temple jhumkas."},
         {"id": 2, "cat": "Silver", "title": "925 Sterling Silver & Gifting", "dur": "Certified", "price": 999, "desc": "Hallmarked silver articles, coins & signature velvet presentation."},
         {"id": 3, "cat": "Custom", "title": "Bespoke Photo-to-Gold Order", "dur": "10-14 Days", "price": 0, "desc": "Share any reference photo on WhatsApp; crafted to your target weight."},
         {"id": 4, "cat": "Daily", "title": "Lightweight 18K Daily Wear", "dur": "Modern", "price": 4999, "desc": "Minimalist chains, rings & diamond-finish studs for everyday elegance."},
         {"id": 5, "cat": "Exchange", "title": "Instant Karatmeter Gold Exchange", "dur": "Live Test", "price": 0, "desc": "Transparent purity verification right in front of you."},
         {"id": 6, "cat": "Concierge", "title": "Private Video Showroom Tour", "dur": "From Home", "price": 0, "desc": "Preview newest collections and weight tags on live video call."}]),
}

LUX_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{background:var(--bg);color:var(--ink);font-family:var(--bf);padding-bottom:92px;overflow-x:hidden}
.hud-bar{position:fixed;top:0;left:0;height:3px;width:0;background:linear-gradient(90deg,var(--ac),var(--ac2));z-index:1100;transition:width .08s linear}
.sw{position:sticky;top:0;z-index:1000;background:rgba(5,6,10,.92);backdrop-filter:blur(14px);padding:8px 10px;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:6px;border-bottom:1px solid rgba(255,255,255,.1);font-family:Inter,sans-serif}
.wrap{max-width:980px;margin:0 auto;padding:18px 16px}
.nav{display:flex;justify-content:space-between;align-items:center;padding:10px 0 16px;border-bottom:1px solid var(--line)}
.brand-logo{position:relative;display:inline-flex;align-items:center;overflow:hidden;border-radius:10px}
.brand-logo img{height:50px;max-width:215px;object-fit:contain;display:block;animation:logoFloat 4.5s ease-in-out infinite}
@keyframes logoFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-2px)}}
.cta-top{border:1px solid var(--ac);color:var(--ac);padding:8px 14px;border-radius:99px;text-decoration:none;font-size:11.5px;font-weight:700;transition:transform .18s}
.cta-top:active,.pill:active,.scard:active,.wabtn:active{transform:scale(.96)}
.tele{display:flex;flex-wrap:wrap;gap:10px;align-items:center;font-size:10.5px;letter-spacing:.12em;font-weight:700;text-transform:uppercase;color:var(--muted);margin-bottom:10px}
h1{font-family:var(--hf);font-size:clamp(2.1rem,5.8vw,3.7rem);line-height:1.08;letter-spacing:-.02em;margin:8px 0 12px}
.sub{color:var(--muted);font-size:14.5px;line-height:1.62;max-width:660px}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:18px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px}
.stat b{font-family:var(--hf);font-size:23px;color:var(--ac);display:block}
.stat span{font-size:10.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.08em}
.sec{margin-top:34px}
.sec-tag{font-size:10.5px;letter-spacing:.22em;color:var(--ac);font-weight:800;text-transform:uppercase;display:block;margin-bottom:4px}
.sec h2{font-family:var(--hf);font-size:clamp(1.55rem,4vw,2.2rem);margin-bottom:14px}
.tilt-card{position:relative;background:var(--card);border:1px solid var(--line);border-radius:18px;overflow:hidden;transform-style:preserve-3d;transition:transform .22s cubic-bezier(.16,1,.3,1),border-color .25s}
.tilt-card::before{content:"";position:absolute;inset:0;background:radial-gradient(280px circle at var(--mx,50%) var(--my,50%),var(--glow),transparent 70%);opacity:0;transition:opacity .3s;pointer-events:none}
.tilt-card:hover::before{opacity:1}
.j-wrap{position:relative;padding-left:26px;display:grid;gap:14px}
.j-rail{position:absolute;left:7px;top:6px;bottom:6px;width:2px;background:var(--line)}
.j-fill{width:100%;height:0;background:linear-gradient(180deg,var(--ac),var(--ac2));transition:height .2s ease-out}
.j-node{padding:15px 16px}
.j-dot{position:absolute;left:-23px;top:20px;width:10px;height:10px;border-radius:50%;background:var(--bg);border:2px solid var(--ac);box-shadow:0 0 12px var(--ac)}
.j-grid{display:grid;grid-template-columns:1fr 96px;gap:12px;align-items:center}
.j-grid img{width:96px;height:78px;object-fit:cover;border-radius:10px;border:1px solid var(--line)}
.j-ch{font-size:10px;font-weight:800;letter-spacing:.18em;color:var(--ac);text-transform:uppercase}
.j-node h3{font-family:var(--hf);font-size:19px;margin:3px 0}
.j-node p{font-size:12.5px;color:var(--muted);line-height:1.45}
.ba-box{position:relative;height:260px;border-radius:18px;overflow:hidden;border:1px solid var(--line);touch-action:none;user-select:none}
.ba-box img{width:100%;height:100%;object-fit:cover;display:block}
.ba-before{position:absolute;inset:0;clip-path:inset(0 50% 0 0)}
.ba-tag{position:absolute;top:12px;background:rgba(5,6,10,.84);color:#F5F3EF;font-size:10px;font-weight:800;letter-spacing:.1em;padding:5px 10px;border-radius:6px}
.ba-tag.l{left:12px}.ba-tag.r{right:12px;color:var(--ac)}
.ba-knob{position:absolute;top:0;bottom:0;width:2px;background:var(--ac);transform:translateX(-50%)}
.ba-knob span{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);background:var(--ac);color:#05060A;width:36px;height:36px;border-radius:50%;display:grid;place-items:center;font-weight:900;font-size:13px}
.xray{display:grid;gap:8px}
.xlayer{padding:13px 15px;cursor:pointer;display:flex;justify-content:space-between;align-items:center;gap:10px}
.xlayer.on{border-color:var(--ac)}
.xlayer b{font-size:13.5px;display:block}.xlayer small{font-size:12px;color:var(--muted);display:block;margin-top:2px}
.xbadge{font-size:10.5px;font-weight:800;color:var(--ac);white-space:nowrap;padding:4px 9px;border-radius:99px;border:1px solid var(--line)}
.bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}
.pill{background:var(--card);color:var(--ink);border:1px solid var(--line);padding:8px 13px;border-radius:10px;font-size:12px;font-weight:700;cursor:pointer;transition:.18s}
.pill.sm{padding:6px 11px;font-size:11px}
.pill.on{background:var(--ac);color:#05060A;border-color:var(--ac)}
.sgrid,.revs{display:grid;grid-template-columns:repeat(auto-fit,minmax(255px,1fr));gap:12px}
.scard{padding:16px;cursor:pointer}
.scard.picked{border-color:var(--ac);box-shadow:0 0 0 1px var(--ac)}
.stop{display:flex;justify-content:space-between;font-size:11.5px;color:var(--muted);margin-bottom:6px}
.stop b,.sfoot,.rev b{color:var(--ac)}
.scard h3{font-family:var(--hf);font-size:19px;margin:4px 0}
.scard p,.rev p{font-size:13px;color:var(--muted);line-height:1.48}
.sfoot{margin-top:10px;font-size:11px;font-weight:800}
.gal{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:10px}
.gal img{width:100%;height:130px;object-fit:cover;border-radius:14px;border:1px solid var(--line);transition:transform .35s ease}
.gal img:hover{transform:scale(1.03)}
.rev{padding:16px}.rev span{display:block;margin-top:8px;font-size:11px;font-weight:700}
.faqs details{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:13px 15px;margin-bottom:8px}
.faqs summary{font-weight:700;font-size:13.5px;cursor:pointer}
.faqs p{margin-top:8px;font-size:13px;color:var(--muted);line-height:1.5}
.loc{margin-top:26px;padding:16px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px}
.loc a{border:1px solid var(--ac);color:var(--ac);padding:9px 14px;border-radius:10px;text-decoration:none;font-size:12px;font-weight:700}
.dock{position:fixed;bottom:0;left:0;right:0;background:var(--dock);backdrop-filter:blur(14px);border-top:1px solid var(--line);padding:11px 16px;display:flex;justify-content:space-between;align-items:center;z-index:95}
.dock small{display:block;color:var(--muted);font-size:10px;letter-spacing:.1em}
.dock b{color:var(--ac);font-size:14.5px}
.wabtn{background:var(--ac);color:#05060A;text-decoration:none;padding:11px 17px;border-radius:10px;font-weight:800;font-size:13px}
[data-rev]{opacity:0;transform:translateY(18px) scale(.985);transition:opacity .65s cubic-bezier(.16,1,.3,1),transform .65s cubic-bezier(.16,1,.3,1)}
[data-rev].vis{opacity:1;transform:none}
"""

LUX_JS = r"""
const CFG = JSON.parse(document.getElementById('site-config').textContent);
const isAuto = /detail|car|bike|auto/i.test(CFG.cat);
const VEHS = isAuto ? [['Bike / Scooter', 0.65], ['Hatchback', 1.0], ['Sedan', 1.15], ['SUV / Luxury', 1.35]] : [['Standard', 1.0]];
const CONDS = isAuto ? [['Swirl Marks & Haze', 1], ['Interior & Cabin Deep Clean', 3], ['New Vehicle 9H Ceramic', 6], ['Bike Full Restoration', 4]] : [];
let vIdx = isAuto ? 1 : 0, cIdx = 0, picked = new Set([1]), xIdx = 0;
const priceFor = b => (!b || b <= 0) ? 0 : Math.round((b * VEHS[vIdx][1]) / 50) * 50;

function onScroll() {
  const h = document.documentElement;
  const pct = (h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight)) * 100;
  const hb = document.getElementById('hud-bar');
  if (hb) hb.style.width = Math.min(100, pct) + '%';
  const jt = document.getElementById('j-track'), jf = document.getElementById('j-fill');
  if (jt && jf) {
    const r = jt.getBoundingClientRect();
    const p = Math.max(0, Math.min(1, (window.innerHeight * 0.65 - r.top) / Math.max(1, r.height)));
    jf.style.height = (p * 100) + '%';
  }
}
window.addEventListener('scroll', onScroll, {passive: true});

const io = new IntersectionObserver(es => es.forEach(e => {
  if (!e.isIntersecting) return;
  e.target.classList.add('vis');
  e.target.querySelectorAll('[data-count]').forEach(el => {
    if (el.dataset.done) return;
    el.dataset.done = '1';
    const end = parseInt(el.dataset.count, 10), suf = el.dataset.suf || '', t0 = performance.now();
    const tick = now => {
      const k = Math.min(1, (now - t0) / 1100);
      el.textContent = Math.round(end * (1 - Math.pow(1 - k, 3))).toLocaleString('en-IN') + suf;
      if (k < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  });
}), {threshold: 0.08});
document.querySelectorAll('[data-rev]').forEach(el => io.observe(el));

document.querySelectorAll('.tilt-card').forEach(c => {
  c.addEventListener('pointermove', e => {
    const r = c.getBoundingClientRect();
    const x = e.clientX - r.left, y = e.clientY - r.top;
    c.style.setProperty('--mx', x + 'px');
    c.style.setProperty('--my', y + 'px');
    const rx = ((y / r.height) - 0.5) * -4, ry = ((x / r.width) - 0.5) * 4;
    c.style.transform = `perspective(900px) rotateX(${rx.toFixed(1)}deg) rotateY(${ry.toFixed(1)}deg)`;
  });
  c.addEventListener('pointerleave', () => { c.style.transform = ''; });
});

(function initIST() {
  const h = new Date(new Date().toLocaleString('en-US', {timeZone: 'Asia/Kolkata'})).getHours();
  const open = h >= 9 && h < 20;
  document.querySelectorAll('[data-ist]').forEach(el => {
    el.textContent = open ? '● BAY OPEN NOW • CLOSES 8:00 PM IST' : '● OPENS 9:00 AM IST • DAILY';
    el.style.color = open ? '#22c55e' : '#f59e0b';
  });
})();

(function initBA() {
  const box = document.getElementById('ba-box');
  if (!box) return;
  const top = box.querySelector('.ba-before'), knob = box.querySelector('.ba-knob'), lbl = document.getElementById('ba-pct');
  let drag = false;
  const setPos = x => {
    const r = box.getBoundingClientRect();
    const pct = Math.max(6, Math.min(94, ((x - r.left) / r.width) * 100));
    top.style.clipPath = `inset(0 ${100 - pct}% 0 0)`;
    knob.style.left = pct + '%';
    if (lbl) lbl.textContent = `${Math.round(pct)}% RAW HAZE  |  ${Math.round(100 - pct)}% MIRROR GLOSS`;
  };
  box.addEventListener('pointerdown', e => { drag = true; box.setPointerCapture(e.pointerId); setPos(e.clientX); });
  box.addEventListener('pointermove', e => { if (drag) setPos(e.clientX); });
  box.addEventListener('pointerup', () => drag = false);
})();

function renderAll() {
  const vb = document.getElementById('veh-bar');
  if (vb) { vb.style.display = isAuto ? 'flex' : 'none'; vb.innerHTML = VEHS.map((v, i) => `<button type="button" class="pill ${i===vIdx?'on':''}" onclick="setVeh(${i})">${v[0]}</button>`).join(''); }
  const cb = document.getElementById('cond-bar');
  if (cb && CONDS.length) cb.innerHTML = CONDS.map((c, i) => `<button type="button" class="pill sm ${i===cIdx?'on':''}" onclick="setCond(${i})">${c[0]}</button>`).join('');
  document.querySelectorAll('.xlayer').forEach((el, i) => el.classList.toggle('on', i === xIdx));
  const sg = document.getElementById('srv-grid');
  if (sg) {
    sg.innerHTML = CFG.services.map(s => {
      const p = priceFor(s.price), on = picked.has(s.id);
      return `<div class="scard tilt-card ${on?'picked':''}" onclick="togSrv(${s.id})">
        <div class="stop"><span>${s.cat} • ${s.dur}</span><b>${p>0 ? '₹'+p.toLocaleString('en-IN') : 'Custom Quote'}</b></div>
        <h3>${s.title}</h3><p>${s.desc}</p>
        <div class="sfoot">${on ? '✓ Selected in Package' : '+ Tap to Add'}</div>
      </div>`;
    }).join('');
  }
  const sel = CFG.services.filter(s => picked.has(s.id));
  const tot = sel.reduce((a, s) => a + priceFor(s.price), 0);
  const el = document.getElementById('est-total');
  if (el) el.textContent = tot > 0 ? `₹${tot.toLocaleString('en-IN')} (${sel.length} selected)` : `${sel.length} selected`;
  const msg = encodeURIComponent(`Hi ${CFG.name}, I explored your website.\n${isAuto?'Vehicle: '+VEHS[vIdx][0]+'\n':''}Services: ${sel.map(s=>s.title).join(', ')}\n${tot>0?'Estimated Total: ₹'+tot+'\n':''}Please confirm today's studio slot.`);
  document.querySelectorAll('[data-wa]').forEach(a => a.href = `https://wa.me/${CFG.phone}?text=${msg}`);
}
window.setVeh = i => { vIdx = i; renderAll(); };
window.setCond = i => { cIdx = i; picked = new Set([CONDS[i][1]]); renderAll(); };
window.setXray = i => { xIdx = i; renderAll(); };
window.togSrv = id => { if (picked.has(id) && picked.size > 1) picked.delete(id); else picked.add(id); renderAll(); };
renderAll(); onScroll();
"""

def sync_real_logo(slug):
    # Find user's actual logo.svg anywhere in repo (prioritizing shortest path / root / drive-shine)
    found = sorted([p for p in Path(".").rglob("logo.svg") if ".git" not in p.parts and p.stat().st_size > 80], key=lambda p: len(str(p)))
    for d in [Path("demos") / slug / "assets", Path(slug) / "assets"]:
        d.mkdir(parents=True, exist_ok=True)
        dest = d / "logo.svg"
        if found and found[0].resolve() != dest.resolve():
            shutil.copy2(found[0], dest)

def logo_tag(biz, dark_bg=True):
    eb = html.escape(biz)
    bg_pill = "" if dark_bg else "background:#090B10;padding:6px 11px;border-radius:10px;"
    return f'<a href="#top" class="brand-logo" style="{bg_pill}"><img src="../assets/logo.svg?v=10" alt="{eb}" onerror="this.outerHTML=\'<b style=color:#D4AF6A;font-size:18px>{eb}</b>\'"></a>'

def build_client(biz, cat, city, raw_phone, reg):
    slug = re.sub(r"[^a-z0-9]+", "-", biz.lower()).strip("-") or "drive-shine"
    if slug == "drive-shine":
        city = "Balitikuri (Sekhpara), Near HP Petrol Pump, Howrah 711113"
    digits = re.sub(r"\D+", "", raw_phone or "6292070697")
    phone = digits if digits.startswith("91") else "91" + digits[-10:]
    sync_real_logo(slug)

    label, def_imgs, services = CATALOG.get(cat, CATALOG["car_detailing"])
    adir = Path("demos") / slug / "assets"
    sdir = Path(slug) / "assets"
    def pick(fn, fb):
        if (adir / fn).exists() and (adir / fn).stat().st_size > 5000: return f"../assets/{fn}?v=10"
        if (sdir / fn).exists() and (sdir / fn).stat().st_size > 5000:
            shutil.copy2(sdir / fn, adir / fn)
            return f"../assets/{fn}?v=10"
        return fb

    hero_img = pick("hero-bay.jpg", def_imgs[0])
    cabin_img = pick("car-bay.jpg", def_imgs[1])
    bike_img = pick("bike-bay.jpg", def_imgs[2])
    raw_img = pick("step-1-inspect.jpg", cabin_img)
    eb, ec = html.escape(biz), html.escape(city)
    map_u = f"https://www.google.com/maps/search/?api=1&query={requests.utils.quote(biz + ' ' + city)}"
    cfg_j = json.dumps({"name": biz, "cat": cat, "city": city, "phone": phone, "services": services}, ensure_ascii=False).replace("</script>", "<\\/script>")

    stats_h = '<div class="stats" data-rev><div class="stat"><b data-count="1200" data-suf="+">1,200+</b><span>Vehicles Restored</span></div><div class="stat"><b data-count="9" data-suf="H">9H</b><span>Ceramic Hardness</span></div><div class="stat"><b data-count="100" data-suf="%">100%</b><span>Swirl-Free Check</span></div></div>'

    chapters = [
        ("CHAPTER 01 • GENESIS", "Built for Howrah's Roads & Climate", "Dust, hard water, and harsh sun dull factory clear coats fast. We built a dedicated dry-bay studio in Balitikuri to restore showroom depth.", hero_img),
        ("CHAPTER 02 • DIAGNOSTICS", "LED Swirl & Clear-Coat Mapping", "Every car and bike enters under high-CRI linear inspection lights to map oxidation and micro-scratches before a pad touches paint.", pick("step-1-inspect.jpg", hero_img)),
        ("CHAPTER 03 • CALIBRATION", "Zero-Haze Multi-Stage Correction", "Edges and rubber trims are masked cleanly while calibrated rotary and dual-action machines level defects using 3M and Waxpol-grade compounds.", pick("step-3-polish.jpg", bike_img)),
        ("CHAPTER 04 • CABIN SANCTUARY", "Deep Extraction & Matte Restoration", "Seats, roof-liners, and AC vents undergo deep vacuum extraction and anti-bacterial steam care without greasy dashboard shine.", cabin_img),
        ("CHAPTER 05 • HANDOVER RITUAL", "9H Hydrophobic Lock & Daylight Check", "Sealed with carnauba, Teflon, or 9H ceramic protection and inspected in open Howrah sunlight before keys return to you.", pick("step-4-handover.jpg", hero_img)),
    ]
    journey_h = '<div id="j-track" class="j-wrap"><div class="j-rail"><div id="j-fill" class="j-fill"></div></div>' + "".join(
        f'<div class="j-node tilt-card" data-rev><span class="j-dot"></span><div class="j-grid"><div><span class="j-ch">{c[0]}</span><h3>{c[1]}</h3><p>{c[2]}</p></div><img src="{c[3]}" alt="{c[1]}" loading="lazy"></div></div>' for c in chapters
    ) + "</div>"

    slider_h = f'<div class="ba-box" data-rev id="ba-box"><img src="{hero_img}" alt="Mirror Gloss"><div class="ba-before"><img src="{raw_img}" alt="Raw Paint" style="filter:contrast(.76) brightness(.8) saturate(.6)"></div><span class="ba-tag l">BEFORE</span><span class="ba-tag r">AFTER MIRROR</span><div class="ba-knob" style="left:50%"><span>↔</span></div></div><p id="ba-pct" style="font-size:11px;letter-spacing:.12em;color:var(--muted);margin-top:8px;font-weight:700">50% RAW HAZE  |  50% MIRROR GLOSS</p>'

    xray_h = '<div class="xray" data-rev>' + "".join(
        f'<div class="xlayer tilt-card {"on" if i==0 else ""}" onclick="setXray({i})"><div><b>{t}</b><small>{d}</small></div><span class="xbadge">{b}</span></div>'
        for i, (t, d, b) in enumerate([
            ("Layer 01 • Hydrophobic Topcoat", "115° water-beading contact angle repels monsoon mud & hard-water spots.", "SELF-CLEANING"),
            ("Layer 02 • 9H Ceramic / Graphene Matrix", "Cross-linked thermal & UV barrier preventing oxidation and fading.", "9H HARDNESS"),
            ("Layer 03 • Swirl-Free Corrected Clear Coat", "3-stage machine leveled optical clarity for deep mirror reflection.", "OPTICAL DEPTH"),
            ("Layer 04 • Preserved Factory Paint", "Zero aggressive wet-sanding; factory paint thickness stays protected.", "OEM SAFE"),
        ])
    ) + "</div>"

    gal_imgs = [pick(f, "") for f in ("hero-bay.jpg", "car-bay.jpg", "bike-bay.jpg", "step-1-inspect.jpg", "step-2-mask.jpg", "step-3-polish.jpg", "step-4-handover.jpg")]
    gal_imgs = [g for g in gal_imgs if g] or list(def_imgs)
    gal_h = '<div class="gal" data-rev>' + "".join(f'<img src="{u}" alt="{eb}" loading="lazy">' for u in gal_imgs[:6]) + "</div>"

    revs_h = '<div class="revs" data-rev><div class="rev tilt-card"><b>★★★★★</b><p>"Swirl marks completely gone on my black Creta. Looks deeper than showroom delivery."</p><span>— Arindam S., Santragachi</span></div><div class="rev tilt-card"><b>★★★★★</b><p>"Honest inspection and zero water mess. Interior deep clean made the cabin smell brand new."</p><span>— Tanmoy M., Liluah</span></div><div class="rev tilt-card"><b>★★★★★</b><p>"Got my Royal Enfield tank polished &amp; coated — mirror reflection in Howrah sunlight."</p><span>— Imran K., Bankra</span></div></div>'

    faqs_h = '<div class="faqs" data-rev><details open><summary>How long does 3-step machine polishing take?</summary><p>Typically 2.5 to 3.5 hours depending on paint oxidation and vehicle size, with same-day handover.</p></details><details><summary>Is machine rubbing safe for factory clear coat?</summary><p>Yes. We inspect paint condition first and use calibrated dual-action pads so clear-coat thickness stays protected.</p></details><details><summary>Do you service both cars and bikes in Balitikuri?</summary><p>Yes, we service bikes, scooters, hatchbacks, sedans, and SUVs daily from 9:00 AM to 8:00 PM IST.</p></details></div>'

    tabs = [("professional", "1. 2060 Atelier"), ("expert", "2. Daylight Lab"), ("world-class", "3. Apex Flagship")]
    specs = {
        "professional": ("#D4AF6A", ":root{--bg:#06070A;--card:#0C0F17;--ink:#F5F3EF;--muted:#9CA3AF;--line:rgba(212,175,106,.24);--ac:#D4AF6A;--ac2:#F59E0B;--glow:rgba(212,175,106,.16);--dock:rgba(6,7,10,.95);--hf:'Cormorant Garamond',serif;--bf:Inter,sans-serif}",
            "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@400;600;700&display=swap",
            f'<div id="top" style="min-height:440px;padding:18px;display:flex;flex-direction:column;justify-content:space-between;background:linear-gradient(180deg,rgba(6,7,9,.74),rgba(6,7,9,.98)),url(\'{hero_img}\') center/cover"><div class="nav">{logo_tag(biz, True)}<a class="cta-top" href="tel:+{phone}">Call {html.escape(phone[-10:])}</a></div><div style="max-width:760px;margin:22px auto 6px"><div class="tele"><span data-ist></span><span>• 22.6167° N, 88.3036° E</span></div><h1>Architectural Mirror Depth &amp; Bespoke Paint Craft.</h1><p class="sub">{eb} — {ec}. Precision swirl removal, cabin extraction, and 9H ceramic protection.</p>{stats_h}</div></div><div class="wrap"><div class="sec"><span class="sec-tag">01 • THE ORIGIN &amp; CRAFT</span><h2>Our 5-Stage Brand Journey</h2>{journey_h}</div><div class="sec"><span class="sec-tag">02 • OPTICAL VERIFICATION</span><h2>Before &amp; After Gloss Lens</h2>{slider_h}</div><div class="sec"><span class="sec-tag">03 • BESPOKE MENU</span><h2>Select Vehicle &amp; Treatment</h2><div id="veh-bar" class="bar"></div><div id="srv-grid" class="sgrid"></div></div><div class="sec"><span class="sec-tag">04 • HOWRAH PROOF</span><h2>Client Impressions</h2>{revs_h}</div><div class="loc tilt-card"><div><b style="color:var(--ac)">{eb}</b><p style="font-size:12px;color:var(--muted);margin-top:4px">{ec}</p></div><a href="{map_u}" target="_blank">Google Maps →</a></div></div><div class="dock"><div><small>ATELIER ESTIMATE</small><b id="est-total"></b></div><a class="wabtn" data-wa href="#">Book Concierge →</a></div>'),
        "expert": ("#B45309", ":root{--bg:#F8F8F6;--card:#FFFFFF;--ink:#0F172A;--muted:#475569;--line:#E2E8F0;--ac:#B45309;--ac2:#0F172A;--glow:rgba(180,83,9,.12);--dock:rgba(255,255,255,.96);--hf:'Plus Jakarta Sans',sans-serif;--bf:'Plus Jakarta Sans',sans-serif}",
            "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;700;800&display=swap",
            f'<div id="top" class="wrap"><div class="nav">{logo_tag(biz, False)}<a class="cta-top" href="tel:+{phone}">Call {html.escape(phone[-10:])}</a></div><div style="padding:24px 0;border-bottom:1px solid var(--line);display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:20px;align-items:center"><div><div class="tele"><span data-ist></span><span>• SAME-DAY BAY</span></div><h1>Transparent INR Pricing &amp; Molecular Paint Care.</h1><p class="sub">{eb} in {ec}. Inspect our protection layers, compare rates, and lock your bay on WhatsApp.</p>{stats_h}</div><img src="{cabin_img}" alt="{eb}" style="width:100%;height:255px;object-fit:cover;border-radius:16px"></div><div class="sec"><span class="sec-tag">01 • MOLECULAR X-RAY</span><h2>4-Layer Protection Architecture</h2>{xray_h}</div><div class="sec"><span class="sec-tag">02 • RATE BUILDER</span><h2>Interactive Vehicle Estimator</h2><div id="veh-bar" class="bar"></div><div id="srv-grid" class="sgrid"></div></div><div class="sec"><span class="sec-tag">03 • STUDIO GALLERY</span><h2>Inside {eb}</h2>{gal_h}</div><div class="loc tilt-card"><div><b>{eb}</b><p style="font-size:12px;color:var(--muted);margin-top:4px">{ec}</p></div><a href="{map_u}" target="_blank">Directions →</a></div></div><div class="dock"><div><small>INSTANT QUOTE</small><b id="est-total"></b></div><a class="wabtn" style="background:#16A34A;color:#fff" data-wa href="#">Book on WhatsApp →</a></div>'),
        "world-class": ("#F59E0B", ":root{--bg:#05060A;--card:#0B0F19;--ink:#F8FAFC;--muted:#94A3B8;--line:rgba(212,175,106,.24);--ac:#F59E0B;--ac2:#38BDF8;--glow:rgba(56,189,248,.16);--dock:rgba(5,6,10,.95);--hf:Cinzel,serif;--bf:Inter,sans-serif}",
            "https://fonts.googleapis.com/css2?family=Cinzel:wght@700&family=Inter:wght@400;600;700&display=swap",
            f'<div id="top" class="wrap"><div class="nav">{logo_tag(biz, True)}<a class="cta-top" href="tel:+{phone}">CALL {html.escape(phone[-10:])}</a></div><div class="tilt-card" style="padding:18px;margin-top:16px;background:radial-gradient(circle at 85% 15%,rgba(56,189,248,.15),transparent 45%),radial-gradient(circle at 15% 85%,rgba(245,158,11,.15),transparent 45%),#0B0F19"><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(265px,1fr));gap:16px;align-items:center"><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px"><img src="{hero_img}" alt="Car" style="width:100%;height:220px;object-fit:cover;border-radius:12px;border:1px solid var(--line)"><img src="{bike_img}" alt="Bike" style="width:100%;height:220px;object-fit:cover;border-radius:12px;border:1px solid var(--line)"></div><div><div class="tele"><span data-ist></span><span>• HOWRAH FLAGSHIP</span></div><h1>Next-Gen Car &amp; Bike Restoration Studio.</h1><p class="sub">{eb} — {ec}. Configure your vehicle &amp; surface condition below for an instant INR package.</p>{stats_h}</div></div></div><div class="sec"><span class="sec-tag">01 • SMART CONFIGURATOR</span><h2>Build Your Studio Package</h2><p style="font-size:11px;color:var(--muted);font-weight:700;margin-bottom:6px">STEP A: VEHICLE SILHOUETTE</p><div id="veh-bar" class="bar"></div><p style="font-size:11px;color:var(--muted);font-weight:700;margin-bottom:6px">STEP B: CURRENT CONDITION (AUTO-RECOMMENDS)</p><div id="cond-bar" class="bar"></div><div id="srv-grid" class="sgrid"></div></div><div class="sec"><span class="sec-tag">02 • OPTICAL LENS</span><h2>Before &amp; After Swirl Comparison</h2>{slider_h}</div><div class="sec"><span class="sec-tag">03 • BRAND JOURNEY</span><h2>The 5-Chapter Studio Craft</h2>{journey_h}</div><div class="sec"><span class="sec-tag">04 • CERAMIC X-RAY</span><h2>Molecular Protection Stack</h2>{xray_h}</div><div class="sec"><span class="sec-tag">05 • STUDIO BAYS &amp; PROOF</span><h2>Bay Gallery, Reviews &amp; FAQ</h2>{gal_h}<div style="margin-top:14px">{revs_h}</div><div style="margin-top:14px">{faqs_h}</div></div><div class="loc tilt-card"><div><b style="color:var(--ac)">{eb}</b><p style="font-size:12px;color:var(--muted);margin-top:4px">{ec}</p></div><a href="{map_u}" target="_blank">Google Maps →</a></div></div><div class="dock"><div><small>PACKAGE TOTAL</small><b id="est-total"></b></div><a class="wabtn" data-wa href="#">Lock Slot on WhatsApp →</a></div>'),
    }

    out_dir = Path("demos") / slug
    for fld, (ac, vars_css, fonts, body) in specs.items():
        links = "".join(f'<span style="background:{ac};color:#05060A;font-weight:800;padding:5px 11px;border-radius:99px;font-size:11px">{l}</span>' if f == fld else f'<a href="../{f}/" style="color:#e2e8f0;text-decoration:none;padding:5px 11px;border-radius:99px;font-size:11px;border:1px solid rgba(255,255,255,.22)">{l}</a>' for f, l in tabs)
        sw = f'<div class="sw"><span style="color:{ac};font-size:11px;font-weight:800">{eb.upper()}</span>{links}</div>'
        doc = f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{eb} — {html.escape(label)}</title><link rel="preconnect" href="https://fonts.googleapis.com"><link href="{fonts}" rel="stylesheet"><style>{vars_css}{LUX_CSS}</style></head><body><div id="hud-bar" class="hud-bar"></div>{sw}{body}<script id="site-config" type="application/json">{cfg_j}</script><script>{LUX_JS}</script></body></html>'
        dest = out_dir / fld; dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(doc, encoding="utf-8")
        assert len(doc) > 13000 and "logo.svg" in doc, f"QA FAIL: {fld}"
        print(f"QA PASS: demos/{slug}/{fld}/index.html ({len(doc)} bytes)", flush=True)

    (out_dir / "index.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{eb} — 2060 Brand Worlds</title><style>*{{box-sizing:border-box;margin:0;padding:0}}body{{background:#05060A;color:#F8FAFC;font-family:Inter,sans-serif;padding:22px 16px;max-width:900px;margin:0 auto}}.top{{display:flex;justify-content:space-between;align-items:center;margin-bottom:16px}}.top img{{height:48px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px;margin-top:18px}}.card{{background:#0B0F19;border:1px solid rgba(255,255,255,.12);border-radius:18px;padding:18px}}.card a{{display:block;text-align:center;margin-top:14px;padding:11px;border-radius:10px;font-weight:800;text-decoration:none;font-size:13px;color:#05060A}}</style></head><body><div class="top"><img src="assets/logo.svg?v=10" alt="{eb}"><span style="color:#D4AF6A;font-size:11px;font-weight:800">2060 BRAND WORLDS</span></div><p style="color:#94A3B8;font-size:13px">{ec}</p><div class="grid"><div class="card" style="border-top:3px solid #D4AF6A"><small style="color:#D4AF6A;font-weight:800">01 • LUXURY ATELIER</small><h3 style="margin:6px 0">Obsidian Couture + Brand Journey</h3><p style="color:#94A3B8;font-size:13px">Your logo, 5-chapter scrollytelling &amp; Before/After lens.</p><a href="professional/" style="background:#D4AF6A">Enter World 01 →</a></div><div class="card" style="border-top:3px solid #4ADE80"><small style="color:#4ADE80;font-weight:800">02 • SWISS SPATIAL LAB</small><h3 style="margin:6px 0">Daylight Lab + Ceramic X-Ray</h3><p style="color:#94A3B8;font-size:13px">4-layer molecular protection inspector &amp; live INR rate matrix.</p><a href="expert/" style="background:#4ADE80">Enter World 02 →</a></div><div class="card" style="border-top:3px solid #F59E0B"><small style="color:#F59E0B;font-weight:800">03 • APEX FLAGSHIP</small><h3 style="margin:6px 0">Full 2060 Interactive Studio</h3><p style="color:#94A3B8;font-size:13px">Condition configurator, optical lens, 5-chapter journey, X-Ray &amp; FAQ.</p><a href="world-class/" style="background:#F59E0B">Enter World 03 →</a></div></div></body></html>', encoding="utf-8")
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
    cards = "".join(f'<div class="c"><small style="color:#D4AF6A;font-weight:800">{html.escape(r.get("category","").upper())}</small><h3 style="margin:4px 0">{html.escape(r["business_name"])}</h3><p style="color:#94A3B8;font-size:13px">{html.escape(r["city_area"])}</p><div class="r"><a href="demos/{r["slug"]}/professional/">1. Atelier</a><a href="demos/{r["slug"]}/expert/">2. Spatial Lab</a><a class="h" href="demos/{r["slug"]}/world-class/">3. Apex Flagship</a></div></div>' for r in reversed(reg))
    Path("index.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>2060 Brand Studios</title><style>body{{font-family:Inter,sans-serif;background:#05060A;color:#F8FAFC;padding:22px 16px;max-width:860px;margin:0 auto}}.c{{background:#0B0F19;border:1px solid rgba(255,255,255,.12);border-radius:16px;padding:16px;margin-bottom:12px}}.r{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}}.r a{{text-align:center;padding:10px 6px;border-radius:9px;background:rgba(255,255,255,.08);color:#FFF;text-decoration:none;font-size:12px;font-weight:700}}.r a.h{{background:#D4AF6A;color:#05060A}}</style></head><body><h2 style="margin-bottom:16px">2060 Spatial Brand Studios</h2>{cards}</body></html>', encoding="utf-8")
    print("SUCCESS | Real Logo + 2060 Motion Brand Worlds Built.", flush=True)

if __name__ == "__main__":
    main()
