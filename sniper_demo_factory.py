import argparse
import html
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Tuple
from urllib.parse import quote

import requests

# ==============================================================================
# NICHE DESIGN DNA (7 HIGH-PAYING LOCAL INDIAN CATEGORIES)
# ==============================================================================
NICHE_PRESETS: Dict[str, Dict] = {
    "dental_clinic": {
        "label": "Dental & Smile Care",
        "accent": "#0EA5E9",
        "accent_soft": "rgba(14, 165, 233, 0.14)",
        "bg": "#0B1120",
        "surface": "#111827",
        "tagline": "Painless Modern Dentistry & Smile Design",
        "cta_text": "Book Appointment on WhatsApp",
        "services": [
            ("Root Canal & Pain Relief", "Single-sitting painless RCT with digital X-ray precision."),
            ("Teeth Whitening & Scaling", "Brighter, stain-free smile in under 45 minutes."),
            ("Dental Implants & Crowns", "Long-lasting Zirconia crowns & natural implants."),
            ("Braces & Clear Aligners", "Invisible aligners and precision orthodontic care."),
        ],
    },
    "salon_spa": {
        "label": "Luxury Salon & Studio",
        "accent": "#F59E0B",
        "accent_soft": "rgba(245, 158, 11, 0.14)",
        "bg": "#0F0C0A",
        "surface": "#1A1512",
        "tagline": "Signature Hair, Skin & Bridal Grooming",
        "cta_text": "Reserve Your Slot on WhatsApp",
        "services": [
            ("Precision Haircut & Styling", "Tailored cuts, keratin, smoothening & global color."),
            ("Bridal & Party Makeup", "HD & airbrush glam packages for weddings and events."),
            ("Hydra Facial & Skin Glow", "Deep cleansing, detan and clinical skin rejuvenation."),
            ("Men's Grooming & Beard Spa", "Sharp fades, beard sculpting and relaxing head massage."),
        ],
    },
    "car_detailing": {
        "label": "Auto Detailing & Polishing",
        "accent": "#10B981",
        "accent_soft": "rgba(16, 185, 129, 0.14)",
        "bg": "#0B0F17",
        "surface": "#121826",
        "tagline": "Showroom Mirror Gloss & Deep Interior Care",
        "cta_text": "Book Polishing Slot on WhatsApp",
        "services": [
            ("3-Step Machine Polishing", "Removes swirl marks, dullness and oxidation fast."),
            ("Paint Rubbing & Gloss Coat", "Deep mirror shine with hydrophobic paint protection."),
            ("Deep Interior Vacuum & Spa", "Sanitized seats, dashboard conditioning & odor removal."),
            ("Bike Full Detailing & Shine", "Tank rubbing, chrome polish and matte-safe care."),
        ],
    },
    "gym_fitness": {
        "label": "Fitness & Transformation Club",
        "accent": "#EF4444",
        "accent_soft": "rgba(239, 68, 68, 0.14)",
        "bg": "#0C0A09",
        "surface": "#181412",
        "tagline": "Strength, Fat Loss & Certified Personal Coaching",
        "cta_text": "Claim Free Trial Pass on WhatsApp",
        "services": [
            ("Personal Transformation", "Custom workout splits & Indian diet plans for fast results."),
            ("Strength & Cardio Zone", "Imported machines, free weights and dedicated turf area."),
            ("Fat Loss & Conditioning", "High-energy HIIT and metabolic conditioning sessions."),
            ("Flexible Monthly Plans", "Zero hidden fees with quarterly and couple discounts."),
        ],
    },
    "jewellery_store": {
        "label": "Fine Jewellery & Heritage Craft",
        "accent": "#D97706",
        "accent_soft": "rgba(217, 119, 6, 0.15)",
        "bg": "#0E0B08",
        "surface": "#19130D",
        "tagline": "BIS Hallmarked Gold, 925 Silver & Bridal Collections",
        "cta_text": "Request Live Catalogue on WhatsApp",
        "services": [
            ("Bridal & Festive Gold", "BIS Hallmarked 22K designs with transparent making charges."),
            ("925 Sterling Silver & Gifts", "Handcrafted daily-wear silver, coins and gift sets."),
            ("Custom Jewellery Design", "Turn your reference photo into a bespoke masterpiece."),
            ("Old Gold Exchange", "100% transparent purity testing and best exchange value."),
        ],
    },
    "restaurant_cafe": {
        "label": "Kitchen & Cafe",
        "accent": "#F97316",
        "accent_soft": "rgba(249, 115, 22, 0.14)",
        "bg": "#100C0A",
        "surface": "#1C1512",
        "tagline": "Freshly Crafted Flavours, Cozy Ambience & Fast Delivery",
        "cta_text": "Order Direct / Book Table on WhatsApp",
        "services": [
            ("Signature Chef Specials", "Freshly prepared daily with authentic local spices."),
            ("Zero-Commission Direct Order", "Order direct on WhatsApp — save extra app charges."),
            ("Family & Group Table Booking", "Instant table confirmation for birthdays and dinners."),
            ("Party & Bulk Catering", "Custom combo boxes for office events and celebrations."),
        ],
    },
    "local_service": {
        "label": "Trusted Local Specialists",
        "accent": "#6366F1",
        "accent_soft": "rgba(99, 102, 241, 0.15)",
        "bg": "#0B0F1A",
        "surface": "#131A2C",
        "tagline": "Fast Doorstep Service, Transparent Pricing & Local Trust",
        "cta_text": "Get Instant Quote on WhatsApp",
        "services": [
            ("Same-Day Fast Response", "Quick inspection and doorstep support across your area."),
            ("Upfront Fair Pricing", "Clear estimate before work starts — zero hidden charges."),
            ("Verified Experienced Team", "Quality tools, genuine parts and clean finishing."),
            ("Direct WhatsApp Support", "1-tap booking, live updates and post-service support."),
        ],
    },
}

DEMOS_DIR = Path("demos")
REGISTRY_PATH = Path("data/demos_registry.json")


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return s[:48] or "live-demo"


def sanitize_phone(raw_phone: str) -> str:
    digits = re.sub(r"\D+", "", raw_phone or "")
    if len(digits) == 10:
        digits = "91" + digits
    return digits


def format_display_phone(digits: str) -> str:
    if len(digits) == 12 and digits.startswith("91"):
        return f"+91 {digits[2:7]} {digits[7:]}"
    return f"+{digits}" if digits else "Contact via WhatsApp"


# ==============================================================================
# LAYER 4: PRE-PUBLISH QA FIREWALL (ZERO BROKEN DEMOS EVER)
# ==============================================================================
def verify_generated_html(html_text: str, business_name: str, digits: str) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    if len(html_text) < 1500:
        errors.append("Generated HTML unexpectedly short.")
    if 'name="viewport"' not in html_text:
        errors.append("Missing mobile viewport meta tag.")
    if html.escape(business_name) not in html_text:
        errors.append("Business name missing from rendered HTML.")
    if digits and f"https://wa.me/{digits}" not in html_text:
        errors.append("WhatsApp booking CTA link missing.")
    for bad in ("None", "undefined", "NaN", "{{", "}}"):
        if bad in html_text:
            errors.append(f"Unresolved template token detected: '{bad}'")
    return len(errors) == 0, errors


def build_demo_html(
    business_name: str,
    category: str,
    city_area: str,
    phone_digits: str,
    rating_text: str,
    offer_price: str,
) -> str:
    preset = NICHE_PRESETS.get(category, NICHE_PRESETS["local_service"])
    esc_name = html.escape(business_name.strip())
    esc_city = html.escape(city_area.strip())
    esc_rating = html.escape(rating_text.strip() or "4.8★ Rated Local Business")
    esc_label = html.escape(preset["label"])
    esc_tagline = html.escape(preset["tagline"])
    esc_cta = html.escape(preset["cta_text"])
    display_phone = html.escape(format_display_phone(phone_digits))
    wa_base = f"https://wa.me/{phone_digits}" if phone_digits else "https://wa.me/"
    default_wa_msg = quote(f"Hi {business_name}, I saw your website and want to book an appointment / get details.")
    wa_direct_link = f"{wa_base}?text={default_wa_msg}"
    maps_link = f"https://www.google.com/maps/search/?api=1&query={quote(f'{business_name} {city_area}')}"

    services_html = []
    for title, desc in preset["services"]:
        services_html.append(
            f"""<div class="service-card">
                <div class="service-dot"></div>
                <h3>{html.escape(title)}</h3>
                <p>{html.escape(desc)}</p>
            </div>"""
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc_name} | {esc_city}</title>
  <meta name="description" content="{esc_name} in {esc_city} — {esc_tagline}. Book directly on WhatsApp." />
  <style>
    :root {{
      --bg: {preset['bg']};
      --surface: {preset['surface']};
      --accent: {preset['accent']};
      --accent-soft: {preset['accent_soft']};
      --text: #F8FAFC;
      --muted: #94A3B8;
      --border: rgba(255, 255, 255, 0.09);
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Inter, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.55;
      padding-bottom: 84px;
    }}
    .preview-bar {{
      background: linear-gradient(90deg, #1E293B, #0F172A);
      border-bottom: 1px solid var(--border);
      text-align: center;
      padding: 8px 14px;
      font-size: 12px;
      color: #CBD5E1;
      letter-spacing: 0.4px;
    }}
    .preview-bar strong {{ color: var(--accent); }}
    .container {{ max-width: 820px; margin: 0 auto; padding: 24px 18px; }}
    .nav {{
      display: flex; justify-content: space-between; align-items: center;
      padding-bottom: 18px; border-bottom: 1px solid var(--border);
    }}
    .brand {{ font-weight: 800; font-size: 18px; letter-spacing: -0.3px; }}
    .rating-pill {{
      background: var(--accent-soft); color: var(--accent);
      border: 1px solid var(--accent); border-radius: 999px;
      padding: 5px 12px; font-size: 12px; font-weight: 700;
    }}
    .hero {{
      margin-top: 26px; padding: 28px 22px; border-radius: 20px;
      background: radial-gradient(circle at top right, var(--accent-soft), var(--surface) 65%);
      border: 1px solid var(--border);
    }}
    .cat-tag {{
      display: inline-block; font-size: 11px; font-weight: 700;
      letter-spacing: 1.6px; text-transform: uppercase;
      color: var(--accent); margin-bottom: 10px;
    }}
    h1 {{ font-size: 32px; line-height: 1.15; font-weight: 800; letter-spacing: -0.6px; }}
    .hero p {{ margin-top: 12px; color: var(--muted); font-size: 16px; }}
    .loc-line {{ margin-top: 10px; font-size: 14px; color: #E2E8F0; font-weight: 600; }}
    .btn-row {{ display: flex; flex-wrap: wrap; gap: 12px; margin-top: 22px; }}
    .btn-primary {{
      flex: 1; min-width: 210px; text-align: center; text-decoration: none;
      background: var(--accent); color: #050811; font-weight: 800; font-size: 15px;
      padding: 14px 20px; border-radius: 12px; border: none; cursor: pointer;
    }}
    .btn-secondary {{
      flex: 1; min-width: 150px; text-align: center; text-decoration: none;
      background: rgba(255,255,255,0.05); color: var(--text); font-weight: 700; font-size: 15px;
      padding: 14px 18px; border-radius: 12px; border: 1px solid var(--border);
    }}
    .section-title {{ margin-top: 34px; margin-bottom: 14px; font-size: 20px; font-weight: 800; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; }}
    .service-card {{
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 16px; padding: 18px;
    }}
    .service-dot {{ width: 10px; height: 10px; border-radius: 50%; background: var(--accent); margin-bottom: 10px; }}
    .service-card h3 {{ font-size: 16px; font-weight: 700; margin-bottom: 6px; }}
    .service-card p {{ font-size: 14px; color: var(--muted); }}
    .booking-box {{
      margin-top: 32px; background: var(--surface); border: 1px solid var(--border);
      border-radius: 18px; padding: 22px;
    }}
    .booking-box label {{ display: block; font-size: 13px; color: var(--muted); margin: 12px 0 6px; font-weight: 600; }}
    .booking-box input, .booking-box select {{
      width: 100%; padding: 12px 14px; border-radius: 10px;
      border: 1px solid var(--border); background: var(--bg); color: var(--text); font-size: 15px;
    }}
    .trust-strip {{
      margin-top: 26px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; text-align: center;
    }}
    .trust-item {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 14px 8px;
    }}
    .trust-item strong {{ display: block; font-size: 18px; color: var(--accent); }}
    .trust-item span {{ font-size: 12px; color: var(--muted); }}
    .sticky-bar {{
      position: fixed; bottom: 0; left: 0; right: 0;
      background: rgba(11, 15, 23, 0.94); backdrop-filter: blur(10px);
      border-top: 1px solid var(--border); padding: 12px 16px;
      display: flex; gap: 10px; justify-content: center;
    }}
    .sticky-bar a {{ max-width: 360px; }}
    footer {{ text-align: center; margin-top: 34px; font-size: 13px; color: var(--muted); }}
  </style>
</head>
<body>
  <div class="preview-bar">LIVE MOBILE PREVIEW for <strong>{esc_name}</strong> • Ready to go live on your business number</div>
  <div class="container">
    <div class="nav">
      <div class="brand">{esc_name}</div>
      <div class="rating-pill">{esc_rating}</div>
    </div>

    <section class="hero">
      <div class="cat-tag">{esc_label}</div>
      <h1>{esc_name}</h1>
      <p>{esc_tagline}</p>
      <div class="loc-line">📍 {esc_city} &nbsp;•&nbsp; 📞 {display_phone}</div>
      <div class="btn-row">
        <a class="btn-primary" href="{wa_direct_link}" target="_blank" rel="noopener">{esc_cta}</a>
        <a class="btn-secondary" href="{maps_link}" target="_blank" rel="noopener">View on Google Maps</a>
      </div>
    </section>

    <div class="trust-strip">
      <div class="trust-item"><strong>100%</strong><span>Verified Service</span></div>
      <div class="trust-item"><strong>Instant</strong><span>WhatsApp Booking</span></div>
      <div class="trust-item"><strong>Local</strong><span>{esc_city.split(',')[0]} Trusted</span></div>
    </div>

    <h2 class="section-title">Our Services</h2>
    <div class="grid">
      {"".join(services_html)}
    </div>

    <section class="booking-box" id="book">
      <h2 style="font-size:20px;font-weight:800;">Quick 10-Second Booking</h2>
      <p style="font-size:14px;color:var(--muted);margin-top:4px;">Fill your name & preferred time — opens directly on WhatsApp.</p>
      <label for="cname">Your Name</label>
      <input id="cname" type="text" placeholder="Enter your name" />
      <label for="cservice">Select Service</label>
      <select id="cservice">
        {"".join(f'<option value="{html.escape(t)}">{html.escape(t)}</option>' for t, _ in preset["services"])}
      </select>
      <label for="ctime">Preferred Day / Time</label>
      <input id="ctime" type="text" placeholder="e.g., Today 5 PM or Tomorrow Morning" />
      <button class="btn-primary" style="width:100%;margin-top:16px;" onclick="sendBooking()">Confirm on WhatsApp →</button>
    </section>

    <footer>
      © {datetime.now(timezone.utc).year} {esc_name} • {esc_city}
    </footer>
  </div>

  <div class="sticky-bar">
    <a class="btn-primary" href="{wa_direct_link}" target="_blank" rel="noopener">💬 WhatsApp Now</a>
    <a class="btn-secondary" href="tel:+{phone_digits}">📞 Call</a>
  </div>

  <script>
    function sendBooking() {{
      var n = document.getElementById('cname').value.trim() || 'Customer';
      var s = document.getElementById('cservice').value;
      var t = document.getElementById('ctime').value.trim() || 'Earliest available slot';
      var msg = 'Hi {esc_name}, my name is ' + n + '. I want to book: ' + s + ' (' + t + ').';
      window.open('{wa_base}?text=' + encodeURIComponent(msg), '_blank');
    }}
  </script>
</body>
</html>
"""


def build_portfolio_index(registry: List[Dict], base_url: str) -> str:
    cards = []
    for item in reversed(registry[-30:]):
        cards.append(
            f"""<a class="card" href="demos/{html.escape(item['slug'])}/">
                <div class="tag">{html.escape(item['category_label'])}</div>
                <h3>{html.escape(item['business_name'])}</h3>
                <p>{html.escape(item['city_area'])} • {html.escape(item['rating_text'])}</p>
                <span>Open Live Demo →</span>
            </a>"""
        )
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Live Business Website Demos</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background:#0B0F17; color:#F8FAFC; margin:0; padding:28px 18px; }}
  .wrap {{ max-width:900px; margin:0 auto; }}
  h1 {{ font-size:28px; margin-bottom:6px; }}
  .sub {{ color:#94A3B8; margin-bottom:24px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(250px, 1fr)); gap:14px; }}
  .card {{ display:block; text-decoration:none; color:inherit; background:#121826; border:1px solid #1F2937; border-radius:14px; padding:18px; }}
  .tag {{ font-size:11px; color:#10B981; font-weight:700; text-transform:uppercase; letter-spacing:1.2px; }}
  h3 {{ margin:8px 0 4px; font-size:18px; }}
  p {{ color:#94A3B8; font-size:13px; margin:0 0 12px; }}
  span {{ color:#F59E0B; font-size:13px; font-weight:700; }}
</style></head>
<body><div class="wrap">
  <h1>Live Local Business Demos</h1>
  <div class="sub">Mobile-first WhatsApp booking websites generated in 10 seconds.</div>
  <div class="grid">{"".join(cards)}</div>
</div></body></html>"""


def send_telegram_pitch(business_name: str, live_url: str, pitch_wa_link: str, pitch_text: str) -> bool:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    admin_id = os.getenv("TELEGRAM_ADMIN_CHAT_ID", "").strip()
    if not token or not admin_id:
        return False
    msg = (
        f"🎯 <b>NEW LIVE DEMO READY: {html.escape(business_name)}</b>\n\n"
        f"🌐 Live Site: {live_url}\n\n"
        f"<b>Ready Pitch:</b>\n<code>{html.escape(pitch_text)}</code>"
    )
    markup = {
        "inline_keyboard": [
            [{"text": "⚡ 1-Tap Send Pitch on WhatsApp", "url": pitch_wa_link}],
            [{"text": "🌐 Preview Live Demo Site", "url": live_url}],
        ]
    }
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": admin_id, "text": msg, "parse_mode": "HTML", "reply_markup": markup, "disable_web_page_preview": True},
            timeout=15,
        )
        return r.ok
    except Exception:
        return False


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--business-name", required=True)
    parser.add_argument("--category", default="local_service")
    parser.add_argument("--city-area", default="Kolkata")
    parser.add_argument("--phone", required=True)
    parser.add_argument("--rating", default="4.8★ Google Rated")
    parser.add_argument("--offer-price", default="₹1,999")
    args = parser.parse_args()

    slug = slugify(args.business_name)
    digits = sanitize_phone(args.phone)
    if len(digits) < 10:
        raise SystemExit(f"Invalid phone number: '{args.phone}' (must have at least 10 digits)")

    html_content = build_demo_html(
        business_name=args.business_name,
        category=args.category,
        city_area=args.city_area,
        phone_digits=digits,
        rating_text=args.rating,
        offer_price=args.offer_price,
    )

    # Layer 4 QA Firewall
    ok, errs = verify_generated_html(html_content, args.business_name, digits)
    if not ok:
        raise SystemExit("QA Firewall blocked demo: " + "; ".join(errs))

    out_dir = DEMOS_DIR / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(html_content, encoding="utf-8")

    # Update Registry & Master Portfolio Index
    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    registry: List[Dict] = []
    if REGISTRY_PATH.exists():
        try:
            registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        except Exception:
            registry = []
    registry = [r for r in registry if r.get("slug") != slug]
    preset = NICHE_PRESETS.get(args.category, NICHE_PRESETS["local_service"])
    registry.append({
        "slug": slug,
        "business_name": args.business_name.strip(),
        "category": args.category,
        "category_label": preset["label"],
        "city_area": args.city_area.strip(),
        "phone": digits,
        "rating_text": args.rating.strip(),
        "created_utc": datetime.now(timezone.utc).isoformat(),
    })
    REGISTRY_PATH.write_text(json.dumps(registry, indent=2), encoding="utf-8")

    # Compute exact GitHub Pages live URL automatically from GITHUB_REPOSITORY
    repo_full = os.getenv("GITHUB_REPOSITORY", "owner/repo")
    owner, repo = repo_full.split("/", 1) if "/" in repo_full else ("owner", repo_full)
    base_url = f"https://{owner}.github.io/{repo}"
    live_url = f"{base_url}/demos/{slug}/"

    Path("index.html").write_text(build_portfolio_index(registry, base_url), encoding="utf-8")

    # High-Converting Hinglish/English WhatsApp Pitch
    pitch_text = (
        f"Namaste {args.business_name} team! Maine Google par aapka profile dekha ({args.city_area}), "
        f"aapke reviews kaafi ache hain par website booking page missing tha. "
        f"Maine aapke liye ek sample mobile booking website ready kar di hai — ek baar dekhiye: {live_url}\n\n"
        f"Agar aapko pasand aaye toh main isse aaj hi sirf {args.offer_price} (one-time) mein "
        f"aapke final details & WhatsApp ke saath live kar sakta hoon. Koi monthly fee nahi."
    )
    pitch_wa_link = f"https://wa.me/{digits}?text={quote(pitch_text)}"

    tg_sent = send_telegram_pitch(args.business_name, live_url, pitch_wa_link, pitch_text)

    # Always write 1-Tap Summary directly to GitHub Actions UI (works even with ZERO secrets!)
    summary_file = os.getenv("GITHUB_STEP_SUMMARY", "")
    summary_md = (
        f"## 🎯 Live Demo Built: {args.business_name}\n\n"
        f"- **Live Website URL (active in ~20s):** {live_url}\n"
        f"- **1-Tap WhatsApp Pitch:** [Click Here to Open WhatsApp & Send Pitch]({pitch_wa_link})\n"
        f"- **Telegram Admin Alert:** {'Sent ✅' if tg_sent else 'Optional (no Telegram secrets set)'}\n\n"
        f"### Copy-Paste Pitch\n```text\n{pitch_text}\n```\n"
    )
    if summary_file:
        with open(summary_file, "a", encoding="utf-8") as sf:
            sf.write(summary_md)

    print(f"SUCCESS | Live URL: {live_url}")
    print(f"1-TAP WHATSAPP: {pitch_wa_link}")


if __name__ == "__main__":
    main()
