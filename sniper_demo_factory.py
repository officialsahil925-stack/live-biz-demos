import argparse, hashlib, html, json, os, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
import requests

NICHES = {
    "car_detailing": ("Bespoke Auto Detailing & Paint Correction Atelier", "#10B981", "#34D399", "#030508", "#090D16",
        ["https://images.unsplash.com/photo-1607860108855-64acf2078ed9?auto=format&fit=crop&w=1400&q=80",
         "https://images.unsplash.com/photo-1601362840469-51e4d8d58785?auto=format&fit=crop&w=1000&q=80",
         "https://images.unsplash.com/photo-1552519507-da3b142c6e3d?auto=format&fit=crop&w=1000&q=80"],
        [("3-Step Mirror Paint Correction", "3.5 hrs", 2499, "Multi-stage compounding erasing swirl marks & oxidation for liquid-glass depth."),
         ("Heavy Rubbing & Carnauba Seal", "2 hrs", 1299, "Restores sun-dulled clear coat with calibrated foam pads & wax seal."),
         ("Deep Cabin Steam & Leather Spa", "90 mins", 999, "Hot-vapor AC sterilization, seat extraction & UV-matte cockpit conditioning."),
         ("Superbike & Commuter Concierge", "75 mins", 699, "Precision tank restoration, chrome polish & satin engine dressing."),
         ("Optical Headlight Restoration", "45 mins", 799, "Multi-grit wet sanding & UV clear coat for crystal night visibility."),
         ("9H Ceramic & Graphene Armor", "6 hrs", 6999, "Permanent molecular shield against acid rain, UV fade & water spots.")],
        [("Concierge Express", "Quick Refresh", "₹699", False, ["Machine Gloss Polish", "Full Cabin HEPA Vacuum", "Tyre & Trim Dressing", "Hydrophobic Glass Coat"]),
         ("Signature Mirror Atelier", "Most Selected", "₹2,499", True, ["3-Stage Swirl Removal", "Deep Steam Sanitization", "Engine Bay Detailing", "6-Month Polymer Shield"]),
         ("Ceramic Flagship", "Max Protection", "Custom Quote", False, ["Paint Depth Audit", "9H Ceramic Layering", "Headlight Restoration", "1-Year Checkup"])]),
    "dental_clinic": ("Advanced Micro-Dentistry & Smile Design Studio", "#0EA5E9", "#38BDF8", "#030711", "#091122",
        ["https://images.unsplash.com/photo-1629909613654-28e377c37b09?auto=format&fit=crop&w=1400&q=80",
         "https://images.unsplash.com/photo-1588776814546-1ffcf47267a5?auto=format&fit=crop&w=1000&q=80",
         "https://images.unsplash.com/photo-1606811841689-23dfddce3e95?auto=format&fit=crop&w=1000&q=80"],
        [("Painless Single-Sitting RCT", "45 mins", 3499, "Apex-locator rotary endodontics under buffered anaesthesia for pain-free relief."),
         ("Ultrasonic EMS Scaling & Polish", "30 mins", 1199, "Gentle piezo-ultrasonic tartar removal paired with enamel-safe polishing."),
         ("Laser Smile Whitening", "45 mins", 4499, "Cold-LED whitening gel brightening teeth up to 6 shades in 1 visit."),
         ("Zirconia Crowns & Implants", "Custom", 5500, "CAD/CAM milled metal-free Swiss zirconia crowns & titanium implants."),
         ("Clear Aligners & Orthodontics", "Custom", 18000, "3D-scanned invisible aligners & precision ceramic braces."),
         ("Pediatric & Preventive Care", "30 mins", 600, "Stress-free cavity protection, sealants & gentle checkups.")],
        [("Diagnostic Wellness Audit", "First Visit", "₹400", False, ["Intraoral Camera Exam", "Digital Low-Dose X-Ray", "Written Cost Estimate", "Zero Unnecessary Care"]),
         ("Signature Smile Refresh", "Most Selected", "₹1,199", True, ["Ultrasonic Tartar Removal", "Enamel Micro-Polishing", "Gum Health Check", "Home-Care Protocol"]),
         ("Full Smile Architecture", "Advanced", "0% EMI", False, ["Digital Smile Preview", "Zirconia Veneers/Implants", "Senior Specialist Care", "5-Year Warranty"])]),
    "salon_spa": ("Haute Hair, Clinical Skin & Bridal Atelier", "#F59E0B", "#FBBF24", "#080603", "#130E08",
        ["https://images.unsplash.com/photo-1560066984-138dadb4c035?auto=format&fit=crop&w=1400&q=80",
         "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=1000&q=80",
         "https://images.unsplash.com/photo-1521590832167-7bcbfaa6381f?auto=format&fit=crop&w=1000&q=80"],
        [("Bespoke Couture Cut & Blowdry", "45 mins", 699, "Face-shape tailored haircut, clarifying ritual wash & volume styling."),
         ("Keratin & Nanoplastia Smoothing", "2.5 hrs", 3499, "Frizz-free liquid silk restoration with formaldehyde-free formulas."),
         ("Dimensional Balayage & Gloss", "2 hrs", 2999, "Hand-painted luminous ribbons, root shadow & ammonia-free gloss."),
         ("7-Step Clinical Hydra Facial", "60 mins", 1799, "Aqua-dermabrasion extraction, peptide infusion & LED therapy."),
         ("HD & Airbrush Bridal Couture", "Custom", 12999, "Sweat-proof, flash-tested bridal look with couture draping."),
         ("Executive Men's Grooming", "45 mins", 499, "Precision fade, beard architecture, charcoal detan & scalp spa.")],
        [("Editorial Refresh", "Quick Glam", "₹999", False, ["Couture Haircut & Wash", "Express Glow Cleanup", "Eyebrow Sculpting", "Signature Blowdry"]),
         ("Luxury Glow Suite", "Most Selected", "₹2,999", True, ["Keratin / Deep Hair Spa", "7-Step Hydra Facial", "Spa Mani-Pedi", "Senior Director Consult"]),
         ("Royal Bridal Atelier", "Wedding", "Custom Suite", False, ["HD/Airbrush Bridal Look", "Trial Session Included", "3-Sitting Skin Prep", "Hair & Draping"])]),
    "gym_fitness": ("High-Performance Strength & Transformation Club", "#EF4444", "#F87171", "#060404", "#110B0B",
        ["https://images.unsplash.com/photo-1534438327276-14e5300c3a48?auto=format&fit=crop&w=1400&q=80",
         "https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=1000&q=80",
         "https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?auto=format&fit=crop&w=1000&q=80"],
        [("90-Day Body Recomposition", "Structured", 4499, "Periodized training split paired with home-cooked Indian diet charts."),
         ("Pro Strength & Olympic Floor", "Full Access", 1199, "Competition squat racks, calibrated plates & heavy dumbbells."),
         ("Metabolic HIIT & Conditioning", "45 mins", 1499, "High-output sled, kettlebell & assault-bike fat-loss circuits."),
         ("1-on-1 Elite Personal Coaching", "Dedicated", 5499, "Form mastery, weekly body-fat scans & daily accountability."),
         ("Cardio & Functional Turf", "Full Access", 1199, "Commercial treadmills, Concept2 rowers, battle ropes & mobility turf."),
         ("Beginner Zero-Intimidation Track", "Included", 0, "3-day machine orientation & starter plan for every new member.")],
        [("Monthly Club Access", "Flexible", "₹1,199/mo", False, ["Unlimited Gym & Cardio", "Starter Workout Plan", "Locker & Hydration", "Zero Hidden Fees"]),
         ("Quarterly Transformer", "Most Selected", "₹2,999/3m", True, ["90-Day Full Access", "Indian Diet Blueprint", "Monthly Body-Fat Check", "Free Guest Pass"]),
         ("1-on-1 Coaching Mastery", "Fastest", "Custom Plan", False, ["Dedicated Coach", "Daily Meal Tracking", "Injury-Safe Form", "Milestone Audits"])]),
    "jewellery_store": ("BIS Hallmarked Fine Jewellery & Heritage Atelier", "#EAB308", "#FACC15", "#080603", "#130F08",
        ["https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?auto=format&fit=crop&w=1400&q=80",
         "https://images.unsplash.com/photo-1601121141461-9d6647bca1ed?auto=format&fit=crop&w=1000&q=80",
         "https://images.unsplash.com/photo-1599643478518-a788e5dc4c36?auto=format&fit=crop&w=1000&q=80"],
        [("Bridal & Heritage 22K Gold", "HUID Certified", 0, "Handcrafted chokers, rani haars, bangles & jhumkas."),
         ("925 Sterling Silver & Gifting", "Hallmarked", 1199, "Certified silver jewellery, coins, pooja articles & gift suites."),
         ("Bespoke Karigar Custom Design", "Made to Order", 0, "Share any photo on WhatsApp; master artisans craft to exact weight."),
         ("18K & 22K Lightweight Daily", "Modern", 5499, "Minimalist chains, solitaires & studs for everyday elegance."),
         ("Live Karatmeter Gold Exchange", "Instant", 0, "Non-destructive purity testing in front of you with full market value."),
         ("WhatsApp Video Concierge", "From Home", 0, "Inspect newest arrivals & weight tags live over video call.")],
        [("Daily Wear & Gifting", "Lightweight", "Live Catalogue", False, ["BIS HUID Hallmarked", "Velvet Gift Box", "Net-Weight Billing", "Buyback Guarantee"]),
         ("Royal Bridal Trousseau", "Most Selected", "Private Viewing", True, ["Handcrafted Heritage Sets", "Fair Bridal Making", "Custom Weight Tailoring", "Lifetime Free Polish"]),
         ("Bespoke Commission", "Custom", "Exact Quote", False, ["Crafted From Photo", "100% Purity Certificate", "Stage Progress Photos", "Certified GST Bill"])]),
    "restaurant_cafe": ("Artisan Kitchen, Roastery & Family Dining", "#F97316", "#FB923C", "#080503", "#140D08",
        ["https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=1400&q=80",
         "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=1000&q=80",
         "https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=1000&q=80"],
        [("Chef's Signature Platters", "Dine-In/Direct", 399, "Slow-cooked house classics & wood-fired specialties made fresh."),
         ("Zero-Markup Direct Delivery", "Save 25%", 299, "Order directly on WhatsApp and skip inflated food app commissions."),
         ("Priority Weekend Table Lock", "Instant", 0, "Reserve the best family booth ahead of dinner rush in 10 seconds."),
         ("Artisan Roastery & Coolers", "All Day", 199, "Single-origin pour-overs, thick shakes & botanical mocktails."),
         ("Private Celebration Dining", "Custom", 2499, "Curated multi-course sharing feasts for birthdays & anniversaries."),
         ("Executive & Party Bulk Trays", "Pre-Order", 1699, "Spill-proof, piping-hot catering boxes for offices & gatherings.")],
        [("Direct WhatsApp Menu", "Zero Markup", "Menu Rates", False, ["25% Below App Prices", "First Kitchen Priority", "Custom Spice Notes", "Fast Local Delivery"]),
         ("Family & Group Table", "Most Selected", "Instant Lock", True, ["Zero-Wait Seating", "Curated Combos", "Kids-Friendly Menu", "Free Welcome Cooler"]),
         ("Celebration Catering", "15+ Guests", "Custom Feast", False, ["Separate Veg/Non-Veg", "Insulated Packaging", "Group Per-Head Rate", "Dedicated Host"])]),
    "local_service": ("Certified Local Engineering & Specialist Studio", "#6366F1", "#818CF8", "#04060E", "#0B1022",
        ["https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&w=1400&q=80",
         "https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=1000&q=80",
         "https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=1000&q=80"],
        [("Same-Day Doorstep Inspection", "Fast Visit", 299, "Prompt technician arrival with calibrated diagnostic tools."),
         ("Complete Repair & Overhaul", "Warranty", 699, "Genuine OEM components & root-cause repairs built to last."),
         ("Precision Installation & Setup", "Clean Finish", 999, "Laser-aligned mounting, safety testing & post-work cleanup."),
         ("Annual Preventive Care Plan", "Save 30%", 1499, "Scheduled seasonal servicing preventing sudden breakdowns."),
         ("Urgent Priority Breakdown", "Same Day", 499, "Emergency dispatch when you need a critical issue solved today."),
         ("Photo-to-Quote on WhatsApp", "Free Quote", 0, "Send a quick photo of your issue on WhatsApp for an instant estimate.")],
        [("Diagnostic Doorstep Visit", "Fast Check", "₹299", False, ["On-Time Arrival", "Root-Cause Diagnosis", "Written Estimate", "Zero Obligation"]),
         ("Complete Service & Care", "Most Selected", "₹699", True, ["Deep Servicing", "Genuine OEM Parts", "Spotless Cleanup", "30-Day Warranty"]),
         ("Annual Care / Commercial", "Priority AMC", "Custom Quote", False, ["Priority Dispatch", "Scheduled Visits", "Senior Technician", "GST Tax Invoice"])]),
}

def slugify(s): return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")[:48] or "demo"
def clean_phone(p):
    d = re.sub(r"\D+", "", p or "")
    return "91" + d[-10:] if len(d) >= 10 else ""

def ai_headline(bname, label, city):
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if key:
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent?key={key}",
                json={"contents": [{"parts": [{"text": f"Write a 6-word luxury flagship website headline for '{bname}' ({label} in {city}). Return ONLY the headline text."}]}]}, timeout=25)
            if r.ok:
                t = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip().strip('"')
                if 6 < len(t) < 90: return t
        except Exception: pass
    return f"Precision Craft & Luxury Care at {bname}"

def render_site(tier, bname, cat, city, digits, rating):
    label, acc, acc2, dark_bg, dark_surf, imgs, srvs, pkgs = NICHES.get(cat, NICHES["local_service"])
    light = tier == "professional"
    bg, surf, fg, muted, line = ("#F8FAFC", "#FFFFFF", "#0F172A", "#475569", "#E2E8F0") if light else (dark_bg, dark_surf, "#F8FAFC", "#94A3B8", "rgba(255,255,255,0.1)")
    eb, ec, ecity, er = html.escape(bname), html.escape(label), html.escape(city), html.escape(rating)
    head = html.escape(ai_headline(bname, label, city))
    wa = f"https://wa.me/{digits}"
    qm = quote(f"{bname} {city}")
    m_emb = f"https://maps.google.com/maps?q={qm}&t=&z=14&ie=UTF8&iwloc=&output=embed"
    m_lnk = f"https://www.google.com/maps/search/?api=1&query={qm}"

    tabs = "".join(
        f'<span style="background:{acc};color:#030508;font-weight:800;padding:4px 10px;border-radius:99px;font-size:11px;">{l}</span>' if k == tier else
        f'<a href="{h}" style="color:#E2E8F0;text-decoration:none;padding:4px 9px;border-radius:99px;font-size:11px;border:1px solid rgba(255,255,255,0.2);">{l}</a>'
        for k, l, h in [("professional", "1. Pro", "../professional/"), ("expert", "2. Bento", "../expert/"), ("world_class", "3. ₹10L Flagship ✦", "../world-class/")]
    )
    chips, scards, opts = [], [], []
    for i, (t, dur, pr, desc) in enumerate(srvs, 1):
        et, pstr = html.escape(t), (f"₹{pr:,}" if pr else "Custom")
        opts.append(f'<option value="{et}">{et} ({pstr})</option>')
        chips.append(f'<label style="cursor:pointer;"><input type="checkbox" class="cc" value="{et}" data-p="{pr}" onchange="rc()" style="display:none;"/><div class="cb" style="display:flex;justify-content:space-between;align-items:center;padding:12px;border-radius:12px;border:1px solid {line};background:rgba(255,255,255,0.03);"><div><small style="color:{acc};font-family:monospace;">0{i} • {html.escape(dur)}</small><strong style="display:block;font-size:13.5px;">{et}</strong></div><b style="color:{acc};font-family:monospace;">{pstr}</b></div></label>')
        scards.append(f'<div onmousemove="tl(event,this)" onmouseleave="this.style.transform=\'none\'" style="background:{surf};border:1px solid {line};border-radius:18px;padding:20px;display:flex;flex-direction:column;justify-content:space-between;transition:transform .15s;"><div><div style="display:flex;justify-content:space-between;font-size:11.5px;color:{acc};font-family:monospace;margin-bottom:8px;"><span>0{i}</span><span>{html.escape(dur)} • {pstr}</span></div><h3 style="font-size:17.5px;margin-bottom:6px;">{et}</h3><p style="font-size:13.5px;color:{muted};margin-bottom:14px;">{html.escape(desc)}</p></div><button type="button" onclick="pk(\'{et}\')" style="align-self:flex-start;background:none;border:none;color:{acc};font-weight:800;cursor:pointer;">Reserve Slot ↗</button></div>')

    pcards = []
    for pn, tag, pr, feat, flist in pkgs:
        ep = html.escape(pn)
        opts.append(f'<option value="Package: {ep}">Package: {ep}</option>')
        lis = "".join(f'<li style="margin-bottom:7px;font-size:13.5px;"><b style="color:{acc};">✓</b> {html.escape(x)}</li>' for x in flist)
        pcards.append(f'<div style="background:{surf};border:{"2px solid "+acc if feat else "1px solid "+line};border-radius:20px;padding:22px;display:flex;flex-direction:column;"><span style="align-self:flex-start;font-size:10.5px;font-weight:800;padding:4px 9px;border-radius:99px;background:rgba(16,185,129,0.14);color:{acc};margin-bottom:10px;">{html.escape(tag)}</span><h3 style="font-size:20px;">{ep}</h3><div style="font-size:25px;font-weight:800;color:{acc};font-family:monospace;margin:6px 0 14px;">{html.escape(pr)}</div><ul style="list-style:none;flex:1;margin-bottom:18px;">{lis}</ul><button type="button" onclick="pk(\'Package: {ep}\')" style="width:100%;padding:12px;border-radius:11px;border:1px solid {acc};background:{acc if feat else "transparent"};color:{"#030508" if feat else acc};font-weight:800;cursor:pointer;">Select Tier →</button></div>')

    wc_extra = "" if tier != "world_class" else f"""
    <div style="overflow:hidden;border-top:1px solid {line};border-bottom:1px solid {line};padding:10px 0;white-space:nowrap;font-family:monospace;font-size:11.5px;color:{muted};">
      <div style="display:inline-block;animation:mq 24s linear infinite;">✦ PRECISION CRAFT &nbsp;•&nbsp; ✦ VERIFIED QUALITY &nbsp;•&nbsp; ✦ INSTANT WHATSAPP BOOKING &nbsp;•&nbsp; ✦ ZERO HIDDEN FEES &nbsp;•&nbsp; ✦ PRECISION CRAFT &nbsp;•&nbsp; ✦ VERIFIED QUALITY &nbsp;•&nbsp; ✦ INSTANT WHATSAPP BOOKING &nbsp;•&nbsp; ✦ ZERO HIDDEN FEES</div>
    </div>
    <section style="max-width:1080px;margin:0 auto;padding:48px 18px 8px;">
      <div style="font-family:monospace;font-size:11px;color:{acc};letter-spacing:2px;">BEFORE &amp; AFTER</div>
      <h2 style="font-size:clamp(24px,4vw,36px);margin:4px 0 16px;">Slide to Inspect Finish</h2>
      <div style="position:relative;border-radius:20px;overflow:hidden;height:310px;border:1px solid {line};">
        <img src="{imgs[1]}" alt="After" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;" />
        <div id="cl" style="position:absolute;inset:0;width:50%;overflow:hidden;border-right:2.5px solid {acc};"><img src="{imgs[2]}" alt="Before" style="width:100vw;max-width:1080px;height:100%;object-fit:cover;filter:grayscale(75%) brightness(0.75);" /></div>
        <input type="range" min="5" max="95" value="50" oninput="document.getElementById('cl').style.width=this.value+'%'" style="position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:ew-resize;z-index:5;" />
      </div>
    </section>
    <section id="cfg" style="max-width:1080px;margin:0 auto;padding:48px 18px 8px;">
      <div style="font-family:monospace;font-size:11px;color:{acc};letter-spacing:2px;">LIVE STUDIO CONFIGURATOR</div>
      <h2 style="font-size:clamp(24px,4vw,36px);margin:4px 0 16px;">Custom Package &amp; Quote Builder</h2>
      <div style="background:{surf};border:1px solid {line};border-radius:20px;padding:20px;">
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:9px;">{"".join(chips)}</div>
        <div style="margin-top:16px;padding-top:14px;border-top:1px solid {line};display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;">
          <div><small style="color:{muted};display:block;">ESTIMATED TOTAL</small><strong id="to" style="font-size:22px;color:{acc};font-family:monospace;">Select services above</strong></div>
          <button type="button" onclick="sc()" style="background:linear-gradient(135deg,{acc},{acc2});color:#030508;border:none;padding:13px 20px;border-radius:11px;font-weight:800;cursor:pointer;">Lock Quote on WhatsApp →</button>
        </div>
      </div>
    </section>"""

    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=device-width,initial-scale=1.0"/>
<title>{eb} | {ec}</title>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:w
