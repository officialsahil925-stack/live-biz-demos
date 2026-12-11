import argparse, html, json, os, re
from datetime import datetime, timezone
from pathlib import Path
import requests

N = {
    "car_detailing": ("Auto Detailing Studio", ['["shop"~"car|car_repair|tyres|motorcycle"]', '["amenity"="car_wash"]'], ("#d4af6a", "#06b6d4", "#f59e0b"),
        ("https://images.unsplash.com/photo-1607860108855-64acf2078ed9?auto=format&fit=crop&w=1200&q=80", "https://images.unsplash.com/photo-1601362840469-51e4d8d58785?auto=format&fit=crop&w=1000&q=80", "https://images.unsplash.com/photo-1552519507-da3b142c6e3d?auto=format&fit=crop&w=1000&q=80"),
        [["1,200+", "Vehicles Detailed"], ["Same Day", "Studio Delivery"]],
        [("Exterior", "3-Step Machine Polishing & Paint Correction", "3 hrs", 1499, "Erases swirl marks, dull oxidation & light scratches for mirror depth."),
         ("Exterior", "Heavy Rubbing & Carnauba Wax Seal", "2 hrs", 999, "Calibrated compounding finished with hydrophobic carnauba gloss."),
         ("Interior", "Interior Deep Cleaning & Vacuum Spa", "90 mins", 799, "Seat extraction, roof-liner care, AC sanitization & matte dressing."),
         ("Bikes", "Bike Full Detailing & Chrome Polish", "60 mins", 499, "Tank machine polish, chrome & alloy restoration, and UV matte shield."),
         ("Protection", "Teflon & Headlight Restoration Combo", "90 mins", 899, "Clears yellow fogging for sharp night beams with Teflon protection."),
         ("Flagship", "9H Ceramic, Graphene Coat & PPF", "5 hrs", 4999, "Multi-year hydrophobic shield built for Indian road & weather conditions.")]),
    "dental_clinic": ("Dental & Smile Studio", ['["amenity"~"dentist|clinic|doctors"]', '["healthcare"~"dentist|clinic"]'], ("#c8a96e", "#0ea5e9", "#38bdf8"),
        ("https://images.unsplash.com/photo-1629909613654-28e377c37b09?auto=format&fit=crop&w=1200&q=80", "https://images.unsplash.com/photo-1588776814546-1ffcf47267a5?auto=format&fit=crop&w=1000&q=80", "https://images.unsplash.com/photo-1606811841689-23dfddce3e95?auto=format&fit=crop&w=1000&q=80"),
        [["5,000+", "Smiles Restored"], ["Class-B", "Sterile Suite"]],
        [("Pain Relief", "Painless Single-Sitting RCT", "45 mins", 2999, "Rotary endodontics under buffered anaesthesia for rapid pain relief."),
         ("Hygiene", "Ultrasonic Scaling & Polish", "30 mins", 999, "Removes stubborn tartar, plaque and tea/coffee stains safely."),
         ("Cosmetic", "Laser Teeth Whitening", "45 mins", 3999, "Brightens your smile multiple shades in a single clinical visit."),
         ("Implants", "Zirconia Crowns & Titanium Implants", "Custom", 4500, "Natural metal-free crowns and permanent precision implants."),
         ("Aligners", "Invisible Clear Aligners", "Custom", 15000, "Discreet digital smile alignment without metal brackets."),
         ("Kids", "Gentle Pediatric Dental Care", "30 mins", 500, "Stress-free checkups and protective cavity shield for children.")]),
    "salon_spa": ("Hair, Skin & Bridal Atelier", ['["shop"~"beauty|hairdresser|massage"]'], ("#d4af6a", "#ec4899", "#f59e0b"),
        ("https://images.unsplash.com/photo-1560066984-138dadb4c035?auto=format&fit=crop&w=1200&q=80", "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=1000&q=80", "https://images.unsplash.com/photo-1521590832167-7bcbfaa6381f?auto=format&fit=crop&w=1000&q=80"),
        [["3,500+", "Styled Clients"], ["Zero", "Wait Time"]],
        [("Hair", "Couture Haircut & Volume Blowdry", "45 mins", 599, "Face-shape tailored precision cut, wash and editorial styling."),
         ("Hair", "Keratin & Hair Botox Smoothing", "2.5 hrs", 2999, "Frizz-free silk restoration using formaldehyde-free formulas."),
         ("Color", "Global Gloss & Balayage", "2 hrs", 2499, "Luminous hand-painted highlights and ammonia-free shades."),
         ("Skin", "7-Step Clinical Hydra Facial", "60 mins", 1499, "Deep pore extraction, detan and glass-skin hydration therapy."),
         ("Bridal", "HD & Airbrush Bridal Couture", "Custom", 9999, "Long-wear bridal & reception artistry with luxury draping."),
         ("Men", "Executive Men's Grooming Ritual", "40 mins", 399, "Precision fade, beard sculpting, detan and cooling scalp spa.")]),
    "gym_fitness": ("Performance Fitness Club", ['["leisure"~"fitness_centre|sports_centre"]'], ("#d4af6a", "#ef4444", "#f97316"),
        ("https://images.unsplash.com/photo-1534438327276-14e5300c3a48?auto=format&fit=crop&w=1200&q=80", "https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=1000&q=80", "https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?auto=format&fit=crop&w=1000&q=80"),
        [["850+", "Active Members"], ["6AM–10PM", "Open Daily"]],
        [("Transform", "90-Day Body Transformation", "Structured", 3999, "Custom training split paired with home-cooked Indian nutrition."),
         ("Strength", "Pro Strength & Olympic Floor", "Monthly", 999, "Competition racks, heavy dumbbells and biomechanic machines."),
         ("Fat Loss", "Metabolic HIIT Conditioning", "45 mins", 1299, "High-burn athletic circuits engineered to drop stubborn fat."),
         ("Coaching", "1-on-1 Personal Coaching", "Dedicated", 4999, "Form mastery, weekly body-comp tracking & accountability."),
         ("Value", "Quarterly All-Access Pass", "3 Months", 2499, "Full strength + cardio floor access with starter diet blueprint."),
         ("Trial", "1-Day VIP Experience Pass", "Full Day", 0, "Test our floor, equipment and coaches before you commit.")]),
    "jewellery_store": ("Fine Jewellery Atelier", ['["shop"~"jewelry|watches"]', '["craft"="goldsmith"]'], ("#d4af6a", "#eab308", "#f59e0b"),
        ("https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?auto=format&fit=crop&w=1200&q=80", "https://images.unsplash.com/photo-1601121141461-9d6647bca1ed?auto=format&fit=crop&w=1000&q=80", "https://images.unsplash.com/photo-1599643478518-a788e5dc4c36?auto=format&fit=crop&w=1000&q=80"),
        [["100%", "BIS HUID Gold"], ["10–14d", "Bespoke Craft"]],
        [("Gold", "Bridal & Heritage 22K Gold", "HUID", 0, "Handcrafted chokers, rani haars, bangles & temple jhumkas."),
         ("Silver", "925 Sterling Silver Gifting", "Hallmarked", 999, "Certified silver jewellery, coins & signature velvet presentation."),
         ("Custom", "Bespoke Photo-to-Gold Craft", "10–14d", 0, "Share any design on WhatsApp; master karigars craft to exact weight."),
         ("Daily", "Lightweight 18K Modern Wear", "Everyday", 4999, "Minimalist chains, rings & diamond-finish studs for daily wear."),
         ("Exchange", "Live Karatmeter Gold Exchange", "Instant", 0, "Transparent purity verification right in front of you."),
         ("Concierge", "Private Video Showroom Tour", "From Home", 0, "Inspect latest designs and weight tags live on video call.")]),
    "restaurant_cafe": ("Artisan Kitchen & Cafe", ['["amenity"~"restaurant|cafe|bakery"]'], ("#d4af6a", "#f97316", "#fb923c"),
        ("https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=1200&q=80", "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=1000&q=80", "https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=1000&q=80"),
        [["25%", "Direct Savings"], ["10 Sec", "Table Lock"]],
        [("Specials", "Chef's Signature Platters", "Fresh", 349, "Slow-cooked house classics & wood-fired specials made to order."),
         ("Direct", "Zero-Markup Direct WhatsApp Order", "Save 25%", 299, "Order directly from our kitchen without delivery app markups."),
         ("Dine-In", "Priority Family Table Reserve", "Instant", 0, "Lock your evening table ahead of weekend dinner rush."),
         ("Drinks", "Artisan Coffee & Botanical Coolers", "All Day", 179, "Single-origin brews, thick shakes & handcrafted coolers."),
         ("Events", "Celebration & Group Feasts", "Custom", 1999, "Curated sharing menus & dedicated private group seating."),
         ("Bulk", "Corporate & House-Party Boxes", "Pre-Order", 1499, "Hygienically sealed party trays delivered hot on schedule.")]),
    "local_service": ("Trusted Local Specialists", ['["craft"]', '["shop"~"electronics|hardware|appliance"]'], ("#d4af6a", "#6366f1", "#38bdf8"),
        ("https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&w=1200&q=80", "https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=1000&q=80", "https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=1000&q=80"),
        [["Same Day", "Doorstep Visit"], ["Upfront", "INR Quote"]],
        [("Visit", "Same-Day Diagnostic Visit", "Fast", 299, "Prompt technician inspection with calibrated testing tools."),
         ("Repair", "Root-Cause Repair & Servicing", "Warranty", 699, "Genuine spare parts and long-lasting precision repairs."),
         ("Setup", "Clean Precision Installation", "Neat", 999, "Aligned mounting, safety checks & spotless post-work cleanup."),
         ("AMC", "Annual Preventive Care Plan", "Save 30%", 1499, "Scheduled maintenance visits to prevent sudden breakdowns."),
         ("Urgent", "Priority Same-Day Dispatch", "Express", 499, "Fast-track support for urgent home or office requirements."),
         ("Quote", "Photo-to-Quote on WhatsApp", "Free", 0, "Send a quick photo on WhatsApp for an instant upfront rate.")]),
}

BRAND_ARCHETYPES = [
    ("professional", "templates/layout_editorial.html", "Brand 1 • Heritage Atelier", "Cormorant Garamond", "Georgia, serif", "Editorial Luxury • Artisanal Craft"),
    ("expert", "templates/layout_bento.html", "Brand 2 • Precision Studio", "Plus Jakarta Sans", "system-ui, sans-serif", "Modern Tech Bento • Instant Rates"),
    ("world-class", "templates/layout_showcase.html", "Brand 3 • Flagship Concierge", "Cinzel", "Georgia, serif", "VIP Performance • Mirror Gloss"),
]

def slugify(s): return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")[:48] or "demo"

def clean_phone(raw):
    for p in re.split(r"[;,/|]+", raw or ""):
        d = re.sub(r"\D+", "", p)
        if d.startswith("91") and len(d) == 12 and d[2] in "6789": return d
        if len(d) == 10 and d[0] in "6789": return "91" + d
        if d.startswith("0") and len(d) == 11 and d[1] in "6789": return "91" + d[1:]
    return ""

def ai_brand_trio(bname, label, city):
    fallback = {
        "editorial": (f"Bespoke Craft & Timeless Finish at {bname}.", f"An intimate {label.lower()} in {city} dedicated to unhurried perfection and lasting care.", f"{city.split(',')[0]} • Heritage Atelier"),
        "bento": (f"Precision {label} — Transparent Rates, Same-Day Turnaround.", f"Compare clear INR packages in {city} and lock your studio slot on WhatsApp in 10 seconds.", f"{city.split(',')[0]} • Precision Studio"),
        "showcase": (f"Showroom Mirror Gloss & Flagship Care at {bname}.", f"Experience multi-stage protection and VIP studio attention in {city}.", f"{city.split(',')[0]} • Flagship Studio"),
    }
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key: return fallback
    try:
        mods = requests.get(f"https://generativelanguage.googleapis.com/v1beta/models?pageSize=100&key={key}", timeout=12).json().get("models", [])
        bad = ("embedding", "aqa", "imagen", "veo", "tts", "audio", "live", "robotics", "image-", "gemini-1.0", "learnlm", "thinking", "pro")
        cands = sorted([m["name"] for m in mods if "generateContent" in m.get("supportedGenerationMethods", []) and "flash" in m["name"].lower() and not any(b in m["name"].lower() for b in bad)], reverse=True)
        pr = (f'Create 3 distinct world-class brand positioning angles for "{bname}" ({label} in {city}). '
              f'Return strict JSON: {{"editorial":{{"h":"6-8 word luxury artisanal headline","s":"1 crisp sentence","t":"2-3 word badge"}},'
              f'"bento":{{"h":"6-8 word modern tech/precision headline","s":"1 crisp sentence","t":"2-3 word badge"}},'
              f'"showcase":{{"h":"6-8 word bold VIP flagship headline","s":"1 crisp sentence","t":"2-3 word badge"}}}}')
        for m in cands[:2]:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/{m}:generateContent?key={key}", json={"contents": [{"parts": [{"text": pr}]}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0.7}}, timeout=20)
            if r.ok:
                o = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
                for k in ("editorial", "bento", "showcase"):
                    h, s, t = str(o.get(k, {}).get("h", "")).strip(), str(o.get(k, {}).get("s", "")).strip(), str(o.get(k, {}).get("t", "")).strip()
                    if 6 < len(h) < 90 and 12 < len(s) < 200: fallback[k] = (h, s, t or fallback[k][2])
                break
    except Exception: pass
    return fallback

def resolve_media(slug, default_imgs):
    adir = Path("demos") / slug / "assets"
    if not adir.exists() and (Path(slug) / "assets").exists(): adir = Path(slug) / "assets"
    rel_prefix = "../assets/" if adir == Path("demos") / slug / "assets" else f"../../{slug}/assets/"
    def pick(fname, fb): return f"{rel_prefix}{fname}" if (adir / fname).exists() and (adir / fname).stat().st_size > 5000 else fb
    hero = pick("hero-bay.jpg", default_imgs[0])
    mobile = pick("hero-mobile.jpg", default_imgs[1])
    story = pick("car-bay.jpg", default_imgs[1])
    before = pick("bike-bay.jpg", default_imgs[2])
    gallery = [f"{rel_prefix}{f}" for f in ("hero-bay.jpg", "car-bay.jpg", "bike-bay.jpg", "step-1-inspect.jpg", "step-2-mask.jpg", "step-3-polish.jpg", "step-4-handover.jpg") if (adir / f).exists()]
    logo = f"{rel_prefix}logo.svg" if (adir / "logo.svg").exists() else ""
    return {"hero": hero, "mobile": mobile, "story": story, "before": before, "gallery": gallery, "logo": logo}

def hunt_leads(cat, city, existing, limit):
    osm = N.get(cat, N["local_service"])[1]
    coords = {"howrah": (22.5958, 88.2636), "kolkata": (22.5726, 88.3639), "salt lake": (22.5867, 88.4171)}
    lat, lon = next((v for k, v in coords.items() if k in city.lower()), coords["kolkata"])
    ql = f"[out:json][timeout:25];({''.join(f'node{f}(around:20000,{lat},{lon});way{f}(around:20000,{lat},{lon});' for f in osm)});out center 250;"
    els = []
    for ep in ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"):
        try:
            r = requests.post(ep, data={"data": ql}, headers={"User-Agent": "ModularBuilder/2.0"}, timeout=28)
            if r.ok: els = r.json().get("elements", []); break
        except Exception: continue
    leads, seen = [], set()
    for el in els:
        t = el.get("tags", {})
        name = (t.get("name") or t.get("name:en") or "").strip()
        if not name or len(name) < 3 or t.get("website") or t.get("contact:website") or t.get("url"): continue
        ph = clean_phone(t.get("contact:whatsapp") or t.get("phone") or t.get("contact:phone") or t.get("mobile") or "")
        if not ph or ph in seen or slugify(name) in existing: continue
        seen.add(ph)
        st = t.get("addr:street") or t.get("addr:suburb") or ""
        leads.append({"business_name": name, "category": cat, "city_area": f"{st}, {city}".strip(", ") if st else city, "phone": ph})
        if len(leads) >= limit: break
    return leads

def inject_tpl(tpl_path, cfg, active, bname, font_name, font_stack):
    stem = tpl_path.stem.lower()
    found = next((p for p in Path(".").rglob("*") if p.is_file() and "demos" not in p.parts and ".git" not in p.parts and stem in p.name.lower()), None)
    if not found: raise FileNotFoundError(f"Missing {tpl_path}")
    raw = found.read_text(encoding="utf-8")
    j = json.dumps(cfg, indent=2, ensure_ascii=False).replace("</script>", "<\\/script>")
    out = re.sub(r'(<script id="site-config" type="application/json">)[\s\S]*?(</script>)', lambda m: m.group(1) + "\n" + j + "\n" + m.group(2), raw, count=1)
    ac = cfg["accent"]
    gfont = f'<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family={font_name.replace(" ", "+")}:wght@600;700&display=swap" rel="stylesheet"><style id="brand-archetype-css">:root{{--accent:{ac};}}h1,h2,.hero-title{{font-family:"{font_name}",{font_stack}!important;letter-spacing:-0.01em;}}</style>'
    out = re.sub(r"</head>", lambda m: gfont + "\n" + m.group(0), out, count=1, flags=re.IGNORECASE)
    pills = "".join(f'<span style="background:{ac};color:#05080d;font-weight:800;padding:5px 11px;border-radius:99px;font-size:11px;">{l}</span>' if f == active else f'<a href="../{f}/" style="color:#e2e8f0;text-decoration:none;padding:5px 11px;border-radius:99px;font-size:11px;border:1px solid rgba(255,255,255,.22);">{l}</a>' for f, _, l, *_ in BRAND_ARCHETYPES)
    bar = f'<div style="position:sticky;top:0;z-index:999;background:rgba(5,8,13,.94);backdrop-filter:blur(10px);padding:8px 10px;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:6px;border-bottom:1px solid rgba(255,255,255,.12);font-family:Inter,system-ui,sans-serif;"><span style="color:{ac};font-size:11px;font-weight:800;letter-spacing:.04em;">{html.escape(bname.upper())}</span>{pills}</div>'
    return re.sub(r"(<body\b[^>]*>)", lambda m: m.group(1) + "\n" + bar, out, count=1, flags=re.IGNORECASE)

def build_client(lead, registry):
    bname, cat = lead["business_name"].strip(), lead.get("category", "car_detailing")
    slug = slugify(bname)
    city = "Balitikuri (Sekhpara), Near HP Petrol Pump, Howrah" if slug == "drive-shine" else lead.get("city_area", "Howrah, Kolkata").strip()
    digits = clean_phone(lead["phone"]) or "916292070697"
    label, _, accs, default_imgs, kpis, srvs = N.get(cat, N["local_service"])
    media = resolve_media(slug, default_imgs)
    trio = ai_brand_trio(bname, label, city)
    srv_objs = [{"id": i, "cat": c, "title": t, "dur": d, "price": p, "desc": ds} for i, (c, t, d, p, ds) in enumerate(srvs, 1)]
    out_dir = Path("demos") / slug
    keys = ["editorial", "bento", "showcase"]
    hero_picks = [media["hero"], media["story"], media["mobile"]]
    for i, (folder, tpl, _, fname, fstack, _) in enumerate(BRAND_ARCHETYPES):
        head, sub, tag = trio[keys[i]]
        cfg = {"name": bname, "tag": tag, "headline": head, "sub": sub, "city": city, "phone": digits, "accent": accs[i], "heroImg": hero_picks[i], "storyImg": media["story"], "beforeImg": media["before"], "gallery": media["gallery"], "logo": media["logo"], "kpis": kpis, "services": srv_objs}
        dest = out_dir / folder; dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(inject_tpl(Path(tpl), cfg, folder, bname, fname, fstack), encoding="utf-8")
    eb, ec = html.escape(bname), html.escape(city)
    preview_img = media["hero"].replace("../assets/", "assets/") if media["hero"].startswith("../assets/") else media["hero"]
    cards_html = "".join(f'<div class="c" style="border-top:3px solid {accs[i]}"><small style="color:{accs[i]};font-weight:800">{html.escape(sub_lbl)}</small><h3>{html.escape(lbl)}</h3><p style="color:#94a3b8;font-size:13px">{html.escape(trio[keys[i]][0])}</p><a href="{fld}/" style="background:{accs[i]}">Experience {html.escape(lbl.split("•")[-1].strip())} →</a></div>' for i, (fld, _, lbl, _, _, sub_lbl) in enumerate(BRAND_ARCHETYPES))
    (out_dir / "index.html").write_text(f'<!DOCTYPE html><html><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{eb} — 3 Brand Experiences</title><style>body{{font-family:Inter,system-ui,sans-serif;background:#06080d;color:#f8fafc;padding:24px 16px;max-width:860px;margin:0 auto}}.hero{{width:100%;max-height:240px;object-fit:cover;border-radius:16px;margin-bottom:18px;border:1px solid rgba(255,255,255,.12)}}.g{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin-top:18px}}.c{{background:#0e131f;border:1px solid rgba(255,255,255,.1);border-radius:16px;padding:18px}}a{{display:block;text-align:center;margin-top:14px;padding:11px;border-radius:10px;color:#05080d;font-weight:800;text-decoration:none;font-size:13px}}</style></head><body><img class="hero" src="{html.escape(preview_img)}" alt="{eb}"><h1>{eb}</h1><p style="color:#94a3b8;font-size:14px">{ec} • 3 Distinct World-Class Brand Identities</p><div class="g">{cards_html}</div></body></html>', encoding="utf-8")
    registry[:] = [r for r in registry if r.get("slug") != slug]
    registry.append({"slug": slug, "business_name": bname, "category": cat, "city_area": city, "phone": digits, "updated": datetime.now(timezone.utc).strftime("%d %b %Y")})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="single_client"); ap.add_argument("--category", default="car_detailing")
    ap.add_argument("--city-area", default="Balitikuri, Howrah"); ap.add_argument("--batch-size", type=int, default=2)
    ap.add_argument("--business-name", default="Drive & Shine"); ap.add_argument("--phone", default="6292070697")
    ap.add_argument("--email", default=""); ap.add_argument("--offer-price", default="Custom Quote")
    args = ap.parse_args()
    Path("data").mkdir(exist_ok=True); reg_p = Path("data/demos_registry.json")
    reg = json.loads(reg_p.read_text(encoding="utf-8")) if reg_p.exists() else []
    repo = os.getenv("GITHUB_REPOSITORY", "officialsahil925-stack/live-biz-demos")
    built = 0
    if args.mode == "auto_hunt":
        for ld in hunt_leads(args.category, args.city_area, {r.get("slug") for r in reg}, max(1, min(5, args.batch_size))):
            build_client(ld, reg); built += 1
    elif args.mode == "single_client":
        build_client({"business_name": args.business_name.strip() or "Drive & Shine", "category": args.category, "city_area": args.city_area, "phone": args.phone.strip() or "6292070697"}, reg); built = 1
    reg_p.write_text(json.dumps(reg, indent=2), encoding="utf-8")
    cards = "".join(f'<div class="c"><small style="color:#d4af6a;font-weight:700">{html.escape(r.get("category","").upper())}</small><h3 style="margin:4px 0">{html.escape(r["business_name"])}</h3><p style="color:#94a3b8;font-size:13px">{html.escape(r["city_area"])}</p><div class="r"><a href="demos/{r["slug"]}/professional/">1. Atelier</a><a href="demos/{r["slug"]}/expert/">2. Precision</a><a class="h" href="demos/{r["slug"]}/world-class/">3. Flagship</a></div></div>' for r in reversed(reg))
    Path("index.html").write_text(f'<!DOCTYPE html><html><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Multi-Brand Studio Demos</title><style>body{{font-family:Inter,system-ui,sans-serif;background:#06080d;color:#f8fafc;padding:22px 16px;max-width:840px;margin:0 auto}}.t{{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}}.run{{background:#d4af6a;color:#05080d;padding:8px 13px;border-radius:9px;text-decoration:none;font-weight:800;font-size:12px}}.c{{background:#0e131f;border:1px solid rgba(255,255,255,.1);border-radius:15px;padding:15px;margin-bottom:12px}}.r{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:11px}}.r a{{text-align:center;padding:9px 5px;border-radius:8px;background:rgba(255,255,255,.07);color:#fff;text-decoration:none;font-size:12px;font-weight:700}}.r a.h{{background:#d4af6a;color:#05080d}}</style></head><body><div class="t"><h2>Multi-Brand Studio Demos</h2><a class="run" href="https://github.com/{repo}/actions" target="_blank">⚡ Run Builder</a></div>{cards}</body></html>', encoding="utf-8")
    print(f"SUCCESS | Built {built} client(s) with 3 distinct world-class brand identities.")

if __name__ == "__main__":
    main()
