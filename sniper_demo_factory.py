import argparse, html, json, os, re
from datetime import datetime, timezone
from pathlib import Path
import requests

N = {
    "car_detailing": ("Auto Detailing Studio", ['["shop"~"car|car_repair|tyres|motorcycle"]', '["amenity"="car_wash"]'], ("#10b981", "#9a6b3e", "#38bdf8"),
        ("https://images.unsplash.com/photo-1607860108855-64acf2078ed9?auto=format&fit=crop&w=1200&q=80", "https://images.unsplash.com/photo-1601362840469-51e4d8d58785?auto=format&fit=crop&w=1000&q=80", "https://images.unsplash.com/photo-1552519507-da3b142c6e3d?auto=format&fit=crop&w=1000&q=80"),
        [["1,200+", "Vehicles Polished"], ["Same Day", "Bay Turnaround"]],
        [("Exterior", "3-Step Machine Polishing", "3 hrs", 1499, "Erases swirl marks, dull oxidation & light scratches for mirror depth."),
         ("Exterior", "Heavy Rubbing & Wax Seal", "2 hrs", 999, "Calibrated compounding finished with protective carnauba gloss."),
         ("Interior", "Deep Cabin Vacuum & Spa", "90 mins", 799, "Seat extraction, roof-liner clean, AC sanitization & matte dressing."),
         ("Bikes", "Bike Full Detailing", "60 mins", 499, "Tank rubbing, chrome & alloy polish, and UV matte protection."),
         ("Exterior", "Headlight Restoration", "45 mins", 599, "Clears yellow fogging for sharp night beam clarity."),
         ("Protection", "9H Ceramic & Graphene Coat", "5 hrs", 4999, "Hydrophobic UV & hard-water shield built for Indian weather.")]),
    "dental_clinic": ("Dental & Smile Studio", ['["amenity"~"dentist|clinic|doctors"]', '["healthcare"~"dentist|clinic"]'], ("#0ea5e9", "#2c6e63", "#38bdf8"),
        ("https://images.unsplash.com/photo-1629909613654-28e377c37b09?auto=format&fit=crop&w=1200&q=80", "https://images.unsplash.com/photo-1588776814546-1ffcf47267a5?auto=format&fit=crop&w=1000&q=80", "https://images.unsplash.com/photo-1606811841689-23dfddce3e95?auto=format&fit=crop&w=1000&q=80"),
        [["5,000+", "Smiles Restored"], ["100%", "Class-B Sterile"]],
        [("Pain Relief", "Painless Single-Sitting RCT", "45 mins", 2999, "Rotary endodontics under buffered anaesthesia for rapid pain relief."),
         ("Hygiene", "Ultrasonic Scaling & Polish", "30 mins", 999, "Removes stubborn tartar, plaque and coffee/tea stains safely."),
         ("Cosmetic", "Laser Teeth Whitening", "45 mins", 3999, "Brightens your smile multiple shades in one visit."),
         ("Implants", "Zirconia Crowns & Implants", "Custom", 4500, "Natural metal-free crowns and permanent titanium implants."),
         ("Aligners", "Clear Aligners & Braces", "Custom", 15000, "Discreet invisible aligners and precision orthodontics."),
         ("Kids", "Pediatric Dental Care", "30 mins", 500, "Gentle cavity shield and stress-free checkups for children.")]),
    "salon_spa": ("Hair, Skin & Bridal Atelier", ['["shop"~"beauty|hairdresser|massage"]'], ("#f59e0b", "#9a6b3e", "#f43f5e"),
        ("https://images.unsplash.com/photo-1560066984-138dadb4c035?auto=format&fit=crop&w=1200&q=80", "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=1000&q=80", "https://images.unsplash.com/photo-1521590832167-7bcbfaa6381f?auto=format&fit=crop&w=1000&q=80"),
        [["3,500+", "Styled Clients"], ["Zero", "Wait Time"]],
        [("Hair", "Couture Haircut & Blowdry", "45 mins", 599, "Face-shape tailored cut, wash and editorial volume styling."),
         ("Hair", "Keratin & Botox Smoothing", "2.5 hrs", 2999, "Frizz-free silk restoration with formaldehyde-free formulas."),
         ("Color", "Global Color & Balayage", "2 hrs", 2499, "Luminous highlights and ammonia-free glossy shades."),
         ("Skin", "7-Step Hydra Glow Facial", "60 mins", 1499, "Deep pore cleansing, detan and clinical hydration glow."),
         ("Bridal", "HD & Airbrush Bridal Glam", "Custom", 9999, "Sweat-proof bridal & reception look with couture draping."),
         ("Men", "Executive Men's Grooming", "40 mins", 399, "Precision fade, beard sculpting, detan and scalp spa.")]),
    "gym_fitness": ("Performance Fitness Club", ['["leisure"~"fitness_centre|sports_centre"]'], ("#ef4444", "#b91c1c", "#f97316"),
        ("https://images.unsplash.com/photo-1534438327276-14e5300c3a48?auto=format&fit=crop&w=1200&q=80", "https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=1000&q=80", "https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?auto=format&fit=crop&w=1000&q=80"),
        [["850+", "Active Members"], ["6AM–10PM", "Open Daily"]],
        [("Plans", "90-Day Body Transformation", "Structured", 3999, "Custom training split paired with home-cooked Indian diets."),
         ("Floor", "Pro Strength & Free Weights", "Monthly", 999, "Olympic racks, heavy dumbbells and smooth machines."),
         ("Fat Loss", "HIIT Conditioning", "45 mins", 1299, "High-burn metabolic circuits built to torch stubborn fat."),
         ("Coaching", "1-on-1 Personal Training", "Dedicated", 4999, "Form mastery, weekly fat-loss tracking & accountability."),
         ("Floor", "Quarterly Membership", "3 Months", 2499, "Full gym + cardio access with starter diet blueprint."),
         ("Trial", "1-Day VIP Trial Pass", "Full Day", 0, "Experience our floor and coaches before joining.")]),
    "jewellery_store": ("Fine Jewellery Atelier", ['["shop"~"jewelry|watches"]', '["craft"="goldsmith"]'], ("#eab308", "#9a6b3e", "#f59e0b"),
        ("https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?auto=format&fit=crop&w=1200&q=80", "https://images.unsplash.com/photo-1601121141461-9d6647bca1ed?auto=format&fit=crop&w=1000&q=80", "https://images.unsplash.com/photo-1599643478518-a788e5dc4c36?auto=format&fit=crop&w=1000&q=80"),
        [["100%", "BIS HUID Gold"], ["10–14d", "Custom Craft"]],
        [("Gold", "Bridal & Heritage 22K Gold", "HUID", 0, "Handcrafted chokers, rani haars, bangles & jhumkas."),
         ("Silver", "925 Sterling Silver Gifting", "Hallmarked", 999, "Certified silver jewellery, coins & velvet gift boxes."),
         ("Custom", "Bespoke Photo-to-Gold", "10–14d", 0, "Share any photo on WhatsApp; karigars craft to exact weight."),
         ("Daily", "Lightweight 18K Daily Wear", "Modern", 4999, "Minimalist chains, rings & studs for daily elegance."),
         ("Exchange", "Karatmeter Gold Exchange", "Instant", 0, "Transparent purity testing right in front of you."),
         ("Concierge", "Live Video Showroom Tour", "From Home", 0, "Preview newest designs and weight tags on video call.")]),
    "restaurant_cafe": ("Artisan Kitchen & Cafe", ['["amenity"~"restaurant|cafe|bakery"]'], ("#f97316", "#9a5022", "#fb923c"),
        ("https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=1200&q=80", "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=1000&q=80", "https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=1000&q=80"),
        [["25%", "Direct Savings"], ["10 Sec", "Table Lock"]],
        [("Specials", "Chef's Signature Platters", "Fresh", 349, "Slow-cooked classics & wood-fired dishes made to order."),
         ("Direct", "Zero-Markup Direct Order", "Save 25%", 299, "Order on WhatsApp and skip delivery app commissions."),
         ("Dine-In", "Weekend Family Table Lock", "Instant", 0, "Reserve priority seating ahead of dinner rush."),
         ("Drinks", "Artisan Coffee & Coolers", "All Day", 179, "Fresh brews, thick shakes & botanical mocktails."),
         ("Events", "Birthday & Group Feasts", "Custom", 1999, "Curated sharing platters & dedicated group seating."),
         ("Bulk", "Office & Party Bulk Boxes", "Pre-Order", 1499, "Hygienically packed corporate & house-party trays.")]),
    "local_service": ("Trusted Local Specialists", ['["craft"]', '["shop"~"electronics|hardware|appliance"]'], ("#6366f1", "#4f46e5", "#38bdf8"),
        ("https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&w=1200&q=80", "https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=1000&q=80", "https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=1000&q=80"),
        [["Same Day", "Fast Visit"], ["100%", "Upfront Quote"]],
        [("Visit", "Same-Day Doorstep Visit", "Fast", 299, "Prompt technician visit with diagnostic tools."),
         ("Repair", "Complete Repair & Service", "Warranty", 699, "Genuine parts & long-lasting root-cause repairs."),
         ("Setup", "Precision Installation", "Clean", 999, "Aligned mounting, safety testing & post-work cleanup."),
         ("AMC", "Annual Care Plan", "Save 30%", 1499, "Scheduled preventive visits to avoid breakdowns."),
         ("Urgent", "Emergency Priority Support", "Same Day", 499, "Rapid dispatch for urgent issues today."),
         ("Quote", "Photo-to-Quote WhatsApp", "Free", 0, "Send a photo on WhatsApp for an instant estimate.")]),
}

LAYOUTS = [("professional", "templates/layout_editorial.html", "1. Editorial"), ("expert", "templates/layout_bento.html", "2. Bento"), ("world-class", "templates/layout_showcase.html", "3. Showcase")]

def slugify(s): return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")[:48] or "demo"

def clean_phone(raw):
    for p in re.split(r"[;,/|]+", raw or ""):
        d = re.sub(r"\D+", "", p)
        if d.startswith("91") and len(d) == 12 and d[2] in "6789": return d
        if len(d) == 10 and d[0] in "6789": return "91" + d
        if d.startswith("0") and len(d) == 11 and d[1] in "6789": return "91" + d[1:]
    return ""

def ai_copy(bname, label, city):
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if key:
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent?key={key}",
                json={"contents": [{"parts": [{"text": f'Return JSON {{"headline":"5-7 word crisp headline for {bname}","sub":"1-sentence value prop for {bname} ({label} in {city})"}}'}]}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0.6}}, timeout=25)
            if r.ok:
                o = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
                h, s = str(o.get("headline", "")).strip(), str(o.get("sub", "")).strip()
                if 6 < len(h) < 85 and 15 < len(s) < 200: return h, s
        except Exception: pass
    return f"Precision Craft & Trusted Care at {bname}.", f"{label} in {city} — transparent pricing and instant WhatsApp slot confirmation."

def hunt_leads(cat, city, existing, limit):
    osm = N.get(cat, N["local_service"])[1]
    coords = {"howrah": (22.5958, 88.2636), "kolkata": (22.5726, 88.3639), "salt lake": (22.5867, 88.4171)}
    lat, lon = next((v for k, v in coords.items() if k in city.lower()), coords["kolkata"])
    ql = f"[out:json][timeout:25];({''.join(f'node{f}(around:20000,{lat},{lon});way{f}(around:20000,{lat},{lon});' for f in osm)});out center 250;"
    els = []
    for ep in ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"):
        try:
            r = requests.post(ep, data={"data": ql}, headers={"User-Agent": "ModularBuilder/1.0"}, timeout=28)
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

def inject_tpl(tpl_path, cfg, active, bname):
    stem = tpl_path.stem.lower()
    found = next((p for p in Path(".").rglob("*") if p.is_file() and "demos" not in p.parts and ".git" not in p.parts and stem in p.name.lower()), None)
    if not found:
        raise FileNotFoundError(f"Missing {tpl_path}. Repo files: {[str(p) for p in Path('.').rglob('*') if p.is_file() and '.git' not in p.parts and 'demos' not in p.parts]}")
    raw = found.read_text(encoding="utf-8")
    j = json.dumps(cfg, indent=2, ensure_ascii=False).replace("</script>", "<\\/script>")
    out = re.sub(r'(<script id="site-config" type="application/json">)[\s\S]*?(</script>)', lambda m: m.group(1) + "\n" + j + "\n" + m.group(2), raw, count=1)
    pills = "".join(f'<span style="background:#10b981;color:#05080d;font-weight:800;padding:4px 10px;border-radius:99px;font-size:11px;">{l}</span>' if f == active else f'<a href="../{f}/" style="color:#e2e8f0;text-decoration:none;padding:4px 10px;border-radius:99px;font-size:11px;border:1px solid rgba(255,255,255,.2);">{l}</a>' for f, _, l in LAYOUTS)
    bar = f'<div style="background:#05080d;padding:8px 10px;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:7px;border-bottom:1px solid rgba(255,255,255,.12);font-family:Inter,sans-serif;"><span style="color:#94a3b8;font-size:11px;font-weight:700;">{html.escape(bname)}:</span>{pills}</div>'
    return re.sub(r"(<body\b[^>]*>)", lambda m: m.group(1) + "\n" + bar, out, count=1, flags=re.IGNORECASE)

def build_client(lead, registry):
    bname, cat, city = lead["business_name"].strip(), lead.get("category", "car_detailing"), lead.get("city_area", "Howrah, Kolkata").strip()
    digits, slug = clean_phone(lead["phone"]) or "916292070697", slugify(bname)
    label, _, accs, imgs, kpis, srvs = N.get(cat, N["local_service"])
    head, sub = ai_copy(bname, label, city)
    srv_objs = [{"id": i, "cat": c, "title": t, "dur": d, "price": p, "desc": ds} for i, (c, t, d, p, ds) in enumerate(srvs, 1)]
    out_dir = Path("demos") / slug
    for i, (folder, tpl, _) in enumerate(LAYOUTS):
        cfg = {"name": bname, "tag": f"{city.split(',')[0]} • {label}", "headline": head, "sub": sub, "city": city, "phone": digits, "accent": accs[i], "heroImg": imgs[1] if folder == "world-class" else imgs[0], "storyImg": imgs[1], "beforeImg": imgs[2], "kpis": kpis, "services": srv_objs}
        dest = out_dir / folder; dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(inject_tpl(Path(tpl), cfg, folder, bname), encoding="utf-8")
    eb, ec = html.escape(bname), html.escape(city)
    (out_dir / "index.html").write_text(f'<!DOCTYPE html><html><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{eb}</title><style>body{{font-family:Inter,sans-serif;background:#06080d;color:#f8fafc;padding:30px 16px;max-width:820px;margin:0 auto}}.g{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-top:20px}}.c{{background:#0e131f;border:1px solid rgba(255,255,255,.1);border-radius:16px;padding:18px}}a{{display:block;text-align:center;margin-top:14px;padding:10px;border-radius:9px;background:#10b981;color:#04100b;font-weight:800;text-decoration:none;font-size:13px}}</style></head><body><h1>{eb}</h1><p style="color:#94a3b8;font-size:14px">{ec} • 3 Distinct Layouts</p><div class="g"><div class="c"><h3>1. Editorial Magazine</h3><a href="professional/">Open →</a></div><div class="c"><h3>2. Bento Studio</h3><a href="expert/">Open →</a></div><div class="c"><h3>3. Visual Showcase</h3><a href="world-class/">Open →</a></div></div></body></html>', encoding="utf-8")
    registry[:] = [r for r in registry if r.get("slug") != slug]
    registry.append({"slug": slug, "business_name": bname, "category": cat, "city_area": city, "phone": digits, "updated": datetime.now(timezone.utc).strftime("%d %b %Y")})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="single_client"); ap.add_argument("--category", default="car_detailing")
    ap.add_argument("--city-area", default="Howrah, Kolkata"); ap.add_argument("--batch-size", type=int, default=2)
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
    cards = "".join(f'<div class="c"><small style="color:#10b981;font-weight:700">{html.escape(r.get("category","").upper())}</small><h3 style="margin:4px 0">{html.escape(r["business_name"])}</h3><p style="color:#94a3b8;font-size:13px">{html.escape(r["city_area"])}</p><div class="r"><a href="demos/{r["slug"]}/professional/">1. Editorial</a><a href="demos/{r["slug"]}/expert/">2. Bento</a><a class="h" href="demos/{r["slug"]}/world-class/">3. Showcase</a></div></div>' for r in reversed(reg))
    Path("index.html").write_text(f'<!DOCTYPE html><html><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Multi-Layout Studio</title><style>body{{font-family:Inter,sans-serif;background:#06080d;color:#f8fafc;padding:22px 16px;max-width:840px;margin:0 auto}}.t{{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}}.run{{background:#10b981;color:#04100b;padding:8px 13px;border-radius:9px;text-decoration:none;font-weight:800;font-size:12px}}.c{{background:#0e131f;border:1px solid rgba(255,255,255,.1);border-radius:15px;padding:15px;margin-bottom:12px}}.r{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:11px}}.r a{{text-align:center;padding:9px 5px;border-radius:8px;background:rgba(255,255,255,.07);color:#fff;text-decoration:none;font-size:12px;font-weight:700}}.r a.h{{background:#10b981;color:#04100b}}</style></head><body><div class="t"><h2>Multi-Layout Studio</h2><a class="run" href="https://github.com/{repo}/actions" target="_blank">⚡ Run Builder</a></div>{cards}</body></html>', encoding="utf-8")
    print(f"SUCCESS | Built {built} client(s) across 3 distinct layouts.")

if __name__ == "__main__":
    main()
