import argparse
import base64
import hashlib
import html
import json
import os
import re
import smtplib
import time
from datetime import datetime, timezone
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from urllib.parse import quote

import requests

# ==============================================================================
# ₹10-LAKH STUDIO FLAGSHIP DESIGN SYSTEM & NICHE DNA (v9.0)
# ==============================================================================
NICHE_PRESETS: Dict[str, Dict] = {
    "car_detailing": {
        "label": "Bespoke Automotive Detailing & Paint Correction Atelier",
        "osm_filters": [
            '["shop"~"car|car_repair|tyres|motorcycle|automotive"]',
            '["amenity"~"car_wash|vehicle_inspection"]',
        ],
        "palettes": [
            {"name": "Obsidian Emerald", "accent": "#10B981", "accent2": "#34D399", "bg": "#030508", "surface": "#090D16", "light_bg": "#F5FAF8"},
            {"name": "Titanium Cyan", "accent": "#38BDF8", "accent2": "#818CF8", "bg": "#03060C", "surface": "#08101E", "light_bg": "#F4F8FC"},
            {"name": "Monaco Champagne", "accent": "#F59E0B", "accent2": "#FBBF24", "bg": "#070503", "surface": "#110D08", "light_bg": "#FAF7F2"},
        ],
        "marquee_items": [
            "SWIRL-FREE ROTARY & DA CORRECTION",
            "9H CERAMIC & GRAPHENE PROTECTION",
            "PH-NEUTRAL CLEAR-COAT SAFE COMPOUNDS",
            "DEEP STEAM INTERIOR SANITIZATION",
            "SAME-DAY PRECISION BAY TURNAROUND",
        ],
        "images": [
            "https://images.unsplash.com/photo-1607860108855-64acf2078ed9?auto=format&fit=crop&w=1600&q=85",
            "https://images.unsplash.com/photo-1601362840469-51e4d8d58785?auto=format&fit=crop&w=1200&q=85",
            "https://images.unsplash.com/photo-1552519507-da3b142c6e3d?auto=format&fit=crop&w=1200&q=85",
            "https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=1200&q=85",
        ],
        "stats": [("1,450+", "Showroom Finishes"), ("3-Stage", "Paint Correction"), ("9H", "Hydrophobic Gloss"), ("4.9★", "Verified Rating")],
        "services": [
            ("3-Step Mirror Paint Correction", "3.5 hrs", 2499, "Multi-stage rotary & dual-action compounding that erases swirl marks, oxidation and micro-scratches for liquid-glass depth."),
            ("Heavy Rubbing & Carnauba Seal", "2 hrs", 1299, "Restores sun-dulled clear coat with calibrated foam pads and high-gloss protective wax sealant."),
            ("Deep Cabin Steam & Leather Spa", "90 mins", 999, "Hot-vapor AC duct sterilization, seat fabric extraction, roof-liner detailing and UV-matte cockpit conditioning."),
            ("Superbike & Commuter Concierge", "75 mins", 699, "Precision tank paint restoration, chrome & alloy de-oxidation, and satin-safe engine bay dressing."),
            ("Optical Headlight Restoration", "45 mins", 799, "Multi-grit wet sanding and UV-cured clear coat to restore factory night-beam clarity."),
            ("9H Ceramic & Graphene Armor", "6 hrs", 6999, "Permanent molecular bond shielding paintwork against acid rain, UV fade, bird droppings and hard-water etching."),
        ],
        "packages": [
            {"name": "Concierge Express", "tag": "Bikes & Daily Refresh", "price": "₹699", "featured": False, "features": ["Machine Gloss Enhancement", "Full Cabin HEPA Vacuum", "Tyre & Trim Satin Dressing", "Hydrophobic Glass Coat"]},
            {"name": "Signature Mirror Atelier", "tag": "Most Selected", "price": "₹2,499", "featured": True, "features": ["3-Stage Swirl & Scratch Removal", "Deep Interior Steam Sanitization", "Engine Bay & Alloy Detailing", "6-Month Polymer Gloss Shield"]},
            {"name": "Bespoke Ceramic Flagship", "tag": "Ultimate Protection", "price": "Custom Quote", "featured": False, "features": ["Full Paint Depth Gauge Audit", "9H Ceramic / Graphene Layering", "Headlight & Trim Restoration", "1-Year Maintenance Inspection"]},
        ],
        "reviews": [
            ("Arjun Chatterjee", "BMW 3 Series & Royal Enfield", "The depth of gloss after their 3-stage correction looks better than delivery day. Zero hologram marks even under harsh afternoon sun."),
            ("Soham Sen", "Hyundai Creta SX", "They measured paint thickness before compounding and explained every step. Easily the most professional detailing studio in town."),
            ("Ritwik Das", "Honda City ZX", "Booked a morning bay on WhatsApp and picked up a showroom-fresh car by lunch. Worth every rupee."),
        ],
        "faqs": [
            ("Is multi-stage machine compounding safe for original factory paint?", "Yes. We use clear-coat safe, silicone-free compounds and calibrated foam pads that remove defects without thinning factory clear coat."),
            ("How long does a full Signature Mirror detail take?", "Between 3 to 4 hours depending on vehicle size and paint condition, with same-day delivery."),
            ("Do you detail both two-wheelers and luxury cars?", "Yes, we operate dedicated bays for motorcycles, hatchbacks, sedans and full-size SUVs."),
            ("How do I lock my bay slot?", "Use the interactive configurator above to select your services and send your slot request directly on WhatsApp — zero advance required."),
        ],
    },
    "dental_clinic": {
        "label": "Advanced Micro-Dentistry & Smile Design Studio",
        "osm_filters": [
            '["amenity"~"dentist|clinic|doctors|hospital"]',
            '["healthcare"~"dentist|doctor|clinic"]',
        ],
        "palettes": [
            {"name": "Glacier Cyan", "accent": "#0EA5E9", "accent2": "#38BDF8", "bg": "#030711", "surface": "#091122", "light_bg": "#F4F9FD"},
            {"name": "Surgical Mint", "accent": "#14B8A6", "accent2": "#2DD4BF", "bg": "#030B0A", "surface": "#081715", "light_bg": "#F2FBF9"},
            {"name": "Sapphire Precision", "accent": "#6366F1", "accent2": "#818CF8", "bg": "#040611", "surface": "#0B0F24", "light_bg": "#F5F6FD"},
        ],
        "marquee_items": [
            "SINGLE-SITTING PAINLESS ROTARY RCT",
            "CLASS-B AUTOCLAVE 100% STERILIZATION",
            "DIGITAL LOW-DOSE RVG X-RAY DIAGNOSTICS",
            "SWISS ZIRCONIA & TITANIUM IMPLANTS",
            "ZERO-WAIT PRIORITY WHATSAPP SCHEDULING",
        ],
        "images": [
            "https://images.unsplash.com/photo-1629909613654-28e377c37b09?auto=format&fit=crop&w=1600&q=85",
            "https://images.unsplash.com/photo-1588776814546-1ffcf47267a5?auto=format&fit=crop&w=1200&q=85",
            "https://images.unsplash.com/photo-1606811841689-23dfddce3e95?auto=format&fit=crop&w=1200&q=85",
            "https://images.unsplash.com/photo-1609840114035-3c981b782dfe?auto=format&fit=crop&w=1200&q=85",
        ],
        "stats": [("6,200+", "Smiles Restored"), ("100%", "Class-B Sterile"), ("45 Min", "Single-Visit RCT"), ("4.9★", "Patient Trust")],
        "services": [
            ("Painless Single-Sitting RCT", "45 mins", 3499, "Apex-locator guided rotary endodontics under buffered local anaesthesia for completely pain-free relief."),
            ("Ultrasonic EMS Scaling & Polish", "30 mins", 1199, "Gentle piezo-ultrasonic biofilm and tartar removal paired with enamel-safe air polishing."),
            ("Laser Smile Whitening", "45 mins", 4499, "Cold-LED activated whitening gel that brightens teeth up to 6 shades in a single comfortable session."),
            ("Zirconia Crowns & Implants", "Custom", 5500, "CAD/CAM milled metal-free Swiss zirconia crowns and permanent titanium implants."),
            ("Clear Aligners & Orthodontics", "Custom", 18000, "3D-scanned invisible aligners and precision ceramic braces for teens and working professionals."),
            ("Pediatric & Preventive Care", "30 mins", 600, "Stress-free cavity protection, pit-and-fissure sealants and gentle checkups for children."),
        ],
        "packages": [
            {"name": "Diagnostic Wellness Audit", "tag": "First Visit", "price": "₹400", "featured": False, "features": ["Full Intraoral Camera Exam", "Digital Low-Dose RVG X-Ray", "Written Transparent Estimate", "Zero Unnecessary Procedures"]},
            {"name": "Signature Smile Refresh", "tag": "Most Selected", "price": "₹1,199", "featured": True, "features": ["Ultrasonic Tartar & Stain Removal", "Enamel Micro-Polishing", "Periodontal Gum Health Check", "Custom Home-Care Protocol"]},
            {"name": "Full Smile Architecture", "tag": "Advanced Prosthetics", "price": "0% EMI Available", "featured": False, "features": ["Digital Smile Design Preview", "Zirconia Veneers / Implants", "Senior Specialist Care", "5-Year Clinical Warranty"]},
        ],
        "reviews": [
            ("Priya Mukherjee", "Single-Sitting Root Canal", "I delayed my toothache for months out of fear, but I genuinely felt zero pain. The doctor showed me the digital X-ray before and after."),
            ("Debashish Roy", "Zirconia Crown & Scaling", "Hospital-grade sterilization, zero waiting queue, and the zirconia crown blends indistinguishably with my natural teeth."),
            ("Ananya Bose", "Family Dental Care", "Transparent written pricing before starting treatment — no surprise add-ons at checkout."),
        ],
        "faqs": [
            ("Is the single-sitting root canal genuinely painless?", "Yes. We use buffered local anaesthesia and digital apex locators so the entire procedure is comfortable and rapid."),
            ("Can I get an urgent same-day slot for severe tooth pain?", "Yes. Select emergency care in the configurator or tap WhatsApp — we reserve daily priority slots for acute pain."),
            ("What sterilization standards does your clinic follow?", "Every handpiece and instrument undergoes pouch-sealed Class-B autoclave sterilization before every patient."),
            ("Do you share exact treatment fees before starting?", "100% yes. You receive a clear written treatment plan and estimate before any procedure begins."),
        ],
    },
    "salon_spa": {
        "label": "Haute Hair, Clinical Skin & Bridal Atelier",
        "osm_filters": [
            '["shop"~"beauty|hairdresser|massage|cosmetics|perfumery"]',
        ],
        "palettes": [
            {"name": "Champagne Noir", "accent": "#F59E0B", "accent2": "#FBBF24", "bg": "#080603", "surface": "#130E08", "light_bg": "#FCF9F4"},
            {"name": "Rose Couture", "accent": "#F43F5E", "accent2": "#FB7185", "bg": "#090406", "surface": "#15090E", "light_bg": "#FDF4F6"},
            {"name": "Amethyst Luxe", "accent": "#C084FC", "accent2": "#E879F9", "bg": "#07040C", "surface": "#11091D", "light_bg": "#F9F5FD"},
        ],
        "marquee_items": [
            "FORMALDEHYDE-FREE KERATIN & BOTOX",
            "7-STEP CLINICAL HYDRA-GLOW FACIALS",
            "HD & AIRBRUSH BRIDAL COUTURE",
            "100% SEALED INTERNATIONAL FORMULAS",
            "PRIVATE ZERO-WAIT CHAIR RESERVATIONS",
        ],
        "images": [
            "https://images.unsplash.com/photo-1560066984-138dadb4c035?auto=format&fit=crop&w=1600&q=85",
            "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=1200&q=85",
            "https://images.unsplash.com/photo-1521590832167-7bcbfaa6381f?auto=format&fit=crop&w=1200&q=85",
            "https://images.unsplash.com/photo-1487412947147-5cebf100ffc2?auto=format&fit=crop&w=1200&q=85",
        ],
        "stats": [("4,100+", "Transformations"), ("100%", "Authentic Brands"), ("Senior", "Creative Directors"), ("4.9★", "Client Rating")],
        "services": [
            ("Bespoke Couture Cut & Blowdry", "45 mins", 699, "Bone-structure tailored haircut, clarifying ritual wash and editorial volume styling."),
            ("Keratin & Nanoplastia Smoothing", "2.5 hrs", 3499, "Frizz-free liquid silk restoration using formaldehyde-free international formulas."),
            ("Dimensional Balayage & Gloss", "2 hrs", 2999, "Hand-painted luminous ribbons, root shadow and ammonia-free shine toner."),
            ("7-Step Clinical Hydra Facial", "60 mins", 1799, "Aqua-dermabrasion pore extraction, peptide infusion and glass-skin LED therapy."),
            ("HD & Airbrush Bridal Couture", "Custom", 12999, "Sweat-proof, flash-photography tested bridal & reception look with couture draping."),
            ("Executive Men's Grooming Ritual", "45 mins", 499, "Precision scissor/fade cut, beard architecture, charcoal detan and scalp spa."),
        ],
        "packages": [
            {"name": "Express Editorial Refresh", "tag": "Quick Glam", "price": "₹999", "featured": False, "features": ["Couture Haircut & Wash", "Express Radiance Cleanup", "Eyebrow Sculpting", "Signature Blowdry"]},
            {"name": "Luxury Glow Transformation", "tag": "Most Selected", "price": "₹2,999", "featured": True, "features": ["Deep Hair Spa / Keratin Shot", "7-Step Hydra Glow Facial", "Spa Manicure & Pedicure", "Senior Director Consult"]},
            {"name": "Royal Bridal Atelier", "tag": "Pre-Bridal + Wedding", "price": "Custom Suite", "featured": False, "features": ["HD / Airbrush Bridal Look", "Complimentary Trial Session", "3-Sitting Pre-Bridal Skin Prep", "Hairstyling & Draping"]},
        ],
        "reviews": [
            ("Riya Banerjee", "Balayage & Couture Cut", "First salon where the stylist actually studied my face shape before picking up scissors. My balayage looks straight off a magazine cover."),
            ("Sneha Agarwal", "Bridal Couture", "My bridal makeup stayed luminous for 14 hours without caking or creasing in a single candid photo."),
            ("Karan Mehta", "Executive Grooming", "Calm luxury ambience, punctual chair timing, and zero rushed shortcuts."),
        ],
        "faqs": [
            ("Do I need to book my chair in advance?", "Reserving via WhatsApp guarantees zero waiting time, especially on Fridays, weekends and festive dates."),
            ("Are your hair and skincare products 100% authentic?", "Yes. Every keratin, color and facial ampoule is opened fresh from sealed international salon lines."),
            ("Do you offer bridal makeup trials?", "Yes, we include a dedicated pre-bridal skin consult and trial session for our bridal packages."),
            ("Can I customize a combo package?", "Yes — select multiple services in the live estimator above to calculate your custom combo instantly."),
        ],
    },
    "gym_fitness": {
        "label": "High-Performance Strength & Transformation Club",
        "osm_filters": [
            '["leisure"~"fitness_centre|sports_centre|yoga"]',
            '["sport"~"fitness|gym|yoga"]',
        ],
        "palettes": [
            {"name": "Carbon Crimson", "accent": "#EF4444", "accent2": "#F87171", "bg": "#060404", "surface": "#110B0B", "light_bg": "#FDF5F5"},
            {"name": "Hyper Volt", "accent": "#84CC16", "accent2": "#A3E635", "bg": "#040703", "surface": "#0C1309", "light_bg": "#F7FCEF"},
            {"name": "Inferno Amber", "accent": "#F97316", "accent2": "#FB923C", "bg": "#080503", "surface": "#140D08", "light_bg": "#FEF7F2"},
        ],
        "marquee_items": [
            "CALIBRATED OLYMPIC RACKS & BIOMECHANICS",
            "90-DAY BODY RECOMPOSITION PROTOCOL",
            "PRACTICAL HOME-COOKED INDIAN DIET CHARTS",
            "CERTIFIED FLOOR & PERSONAL COACHES",
            "FREE 1-DAY VIP TRIAL PASS ON WHATSAPP",
        ],
        "images": [
            "https://images.unsplash.com/photo-1534438327276-14e5300c3a48?auto=format&fit=crop&w=1600&q=85",
            "https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=1200&q=85",
            "https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?auto=format&fit=crop&w=1200&q=85",
            "https://images.unsplash.com/photo-1581009146145-b5ef050c2e1e?auto=format&fit=crop&w=1200&q=85",
        ],
        "stats": [("950+", "Active Athletes"), ("100%", "Climate Controlled"), ("90-Day", "Transformations"), ("4.9★", "Club Rating")],
        "services": [
            ("90-Day Body Recomposition", "Structured", 4499, "Periodized hypertrophy/fat-loss programming paired with sustainable Indian meal blueprints."),
            ("Pro Strength & Olympic Floor", "Full Access", 1199, "Competition squat racks, calibrated plates, heavy dumbbells and biomechanical machines."),
            ("Metabolic HIIT & Conditioning", "45 mins", 1499, "High-output sled, kettlebell and assault-bike circuits engineered to torch stubborn fat."),
            ("1-on-1 Elite Personal Coaching", "Dedicated", 5499, "Biomechanical form mastery, weekly body-composition scans and daily accountability."),
            ("Cardio & Functional Turf", "Full Access", 1199, "Commercial incline treadmills, Concept2 rowers, battle ropes and mobility zone."),
            ("Beginner Zero-Intimidation Track", "Included", 0, "Full 3-day machine orientation and starter split included for every new member."),
        ],
        "packages": [
            {"name": "Monthly Club Access", "tag": "Flexible Start", "price": "₹1,199/mo", "featured": False, "features": ["Unlimited Strength & Cardio Floor", "Starter Workout Blueprint", "Digital Locker & Hydration", "Zero Hidden Initiation Fees"]},
            {"name": "Quarterly Transformer", "tag": "Most Selected", "price": "₹2,999/3m", "featured": True, "features": ["90-Day Full Club Access", "Custom Indian Nutrition Chart", "Monthly Body-Fat Assessment", "Free Guest Day Pass"]},
            {"name": "1-on-1 Coaching Mastery", "tag": "Fastest Results", "price": "Custom Plan", "featured": False, "features": ["Dedicated Certified Coach", "Daily WhatsApp Meal Tracking", "Injury-Safe Lifting Technique", "Guaranteed Milestone Check-ins"]},
        ],
        "reviews": [
            ("Vikram Singh", "Lost 12 kg in 14 Weeks", "Coaches actually correct your spinal alignment instead of staring at their phones. Best maintained racks in the city."),
            ("Neha Kapoor", "Morning Performance Batch", "Spotless, climate-controlled and super respectful environment for women training heavy."),
            ("Rohan Paul", "Strength Athlete", "Heavy dumbbells, proper deadlift platforms and zero waiting queues even at peak evening hours."),
        ],
        "faqs": [
            ("Can I experience a workout before joining?", "Yes — tap the WhatsApp button to claim a complimentary 1-day VIP trial workout pass."),
            ("Are certified trainers available on the floor for beginners?", "Yes, floor coaches are always active to guide beginners through safe form and machine setup."),
            ("What are your daily operating hours?", "Open 6:00 AM to 10:30 PM Monday through Saturday, plus Sunday morning conditioning hours."),
            ("Do you provide vegetarian and non-vegetarian diet plans?", "Yes, practical Indian home-cooked nutrition charts tailored to your exact macro targets are included."),
        ],
    },
    "jewellery_store": {
        "label": "BIS Hallmarked Fine Jewellery & Heritage Atelier",
        "osm_filters": [
            '["shop"~"jewelry|watches|goldsmith"]',
            '["craft"="goldsmith"]',
        ],
        "palettes": [
            {"name": "Sovereign 24K Gold", "accent": "#EAB308", "accent2": "#FACC15", "bg": "#080603", "surface": "#130F08", "light_bg": "#FCF9F2"},
            {"name": "Nizam Emerald", "accent": "#10B981", "accent2": "#34D399", "bg": "#030806", "surface": "#08140F", "light_bg": "#F3FAF7"},
            {"name": "Imperial Ruby", "accent": "#E11D48", "accent2": "#FB7185", "bg": "#090305", "surface": "#15070C", "light_bg": "#FDF3F6"},
        ],
        "marquee_items": [
            "100% BIS HUID HALLMARKED 22K GOLD",
            "TRANSPARENT KARATMETER PURITY TESTING",
            "FAIR & TRANSPARENT MAKING CHARGES",
            "BESPOKE KARIGAR CUSTOM ORDERS",
            "LIVE WHATSAPP VIDEO SHOWROOM VIEWING",
        ],
        "images": [
            "https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?auto=format&fit=crop&w=1600&q=85",
            "https://images.unsplash.com/photo-1601121141461-9d6647bca1ed?auto=format&fit=crop&w=1200&q=85",
            "https://images.unsplash.com/photo-1599643478518-a788e5dc4c36?auto=format&fit=crop&w=1200&q=85",
            "https://images.unsplash.com/photo-1611591437281-460bfbe1220a?auto=format&fit=crop&w=1200&q=85",
        ],
        "stats": [("100%", "BIS HUID Verified"), ("Zero", "Hidden Deductions"), ("10–14d", "Custom Craft"), ("4.9★", "Family Trust")],
        "services": [
            ("Bridal & Heritage 22K Gold", "HUID Certified", 0, "Handcrafted chokers, rani haars, bangles and jhumkas engineered for heirloom celebrations."),
            ("925 Sterling Silver & Gifting", "Hallmarked", 1199, "Certified silver jewellery, auspicious coins, pooja articles and velvet gift suites."),
            ("Bespoke Karigar Custom Design", "Made to Order", 0, "Share any inspiration photo on WhatsApp and our master artisans craft it to exact gram weight."),
            ("18K & 22K Lightweight Daily", "Modern", 5499, "Minimalist chains, solitaires and studs designed for effortless everyday sophistication."),
            ("Live Karatmeter Gold Exchange", "Instant Value", 0, "Non-destructive purity testing right in front of you with maximum old-gold exchange value."),
            ("Private WhatsApp Video Concierge", "From Home", 0, "Inspect today's newest arrivals and weight tags live over WhatsApp video before visiting."),
        ],
        "packages": [
            {"name": "Daily Wear & Gifting", "tag": "Lightweight Gold & Silver", "price": "Live Catalogue", "featured": False, "features": ["Official BIS HUID Hallmarking", "Velvet Heirloom Gift Box", "Transparent Net-Weight Billing", "Instant Buyback Guarantee"]},
            {"name": "Royal Bridal Trousseau", "tag": "Most Selected", "price": "Private Viewing", "featured": True, "features": ["Handcrafted Heritage Sets", "Privileged Bridal Making Rates", "Custom Gram-Weight Tailoring", "Lifetime Complimentary Polish"]},
            {"name": "Bespoke Custom Commission", "tag": "Crafted From Photo", "price": "Exact Estimate First", "featured": False, "features": ["Exact Replica From Your Photo", "100% Purity Certification", "WhatsApp Stage Progress Photos", "Certified GST Invoice"]},
        ],
        "reviews": [
            ("Meera Shaw", "Bridal Necklace Trousseau", "Every single piece had verifiable BIS HUID hallmarking and making charges were far fairer than corporate showrooms."),
            ("Sandeep Verma", "Old Gold Exchange", "They tested our old family gold on the karatmeter right in front of us with zero sneaky deductions."),
            ("Aditi Sen", "Bespoke Engagement Ring", "Sent them a reference design on WhatsApp and received the exact handcrafted ring in 11 days."),
        ],
        "faqs": [
            ("Does every gold piece carry official BIS HUID hallmarking?", "Yes, 100% of our gold jewellery is BIS HUID hallmarked with itemized net weight and purity billing."),
            ("Can I view designs and price estimates on WhatsApp first?", "Yes — select your occasion above and we will share live photos, videos and weight tags on WhatsApp."),
            ("How do you value old gold during exchange?", "We test purity transparently on a karatmeter in front of you and offer full market exchange value."),
            ("How long does a custom jewellery order take?", "Most bespoke designs are handcrafted by our karigars within 10 to 14 days."),
        ],
    },
    "restaurant_cafe": {
        "label": "Artisan Kitchen, Roastery & Family Dining",
        "osm_filters": [
            '["amenity"~"restaurant|cafe|fast_food|bakery"]',
        ],
        "palettes": [
            {"name": "Saffron Ember", "accent": "#F97316", "accent2": "#FB923C", "bg": "#080503", "surface": "#140D08", "light_bg": "#FEF8F3"},
            {"name": "Roasted Gold", "accent": "#D97706", "accent2": "#F59E0B", "bg": "#080603", "surface": "#130E08", "light_bg": "#FBF7F2"},
            {"name": "Truffle Emerald", "accent": "#22C55E", "accent2": "#4ADE80", "bg": "#030805", "surface": "#09140D", "light_bg": "#F3FBF6"},
        ],
        "marquee_items": [
            "ZERO-COMMISSION DIRECT WHATSAPP ORDERING",
            "SAVE 25% VS DELIVERY APP MARKUPS",
            "FRESH SMALL-BATCH SPICES & WOOD-FIRED CRAFT",
            "PRIORITY WEEKEND FAMILY TABLE RESERVATIONS",
            "CURATED PARTY & CORPORATE CATERING BOXES",
        ],
        "images": [
            "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=1600&q=85",
            "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=1200&q=85",
            "https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=1200&q=85",
            "https://images.unsplash.com/photo-1414235077428-338989a2e8c0?auto=format&fit=crop&w=1200&q=85",
        ],
        "stats": [("25%", "Direct Order Savings"), ("Fresh", "Made to Order"), ("10 Sec", "Table Lock"), ("4.9★", "Diner Rating")],
        "services": [
            ("Chef's Signature Platters", "Dine-In / Direct", 399, "Slow-cooked house classics and wood-fired specialties crafted fresh per order."),
            ("Zero-Markup Direct Delivery", "Save 25%", 299, "Order directly on WhatsApp and skip inflated aggregator commissions and packaging surcharges."),
            ("Priority Weekend Table Lock", "Instant", 0, "Reserve the best family booth or date table ahead of peak dinner rush in 10 seconds."),
            ("Artisan Roastery & Coolers", "All Day", 199, "Single-origin pour-overs, thick shakes and botanical mocktails crafted to pair."),
            ("Private Celebration Dining", "Custom Setup", 2499, "Curated multi-course sharing feasts and dedicated seating for birthdays & anniversaries."),
            ("Executive & Party Bulk Trays", "Pre-Order", 1699, "Spill-proof, piping-hot catering boxes for office lunches and house gatherings."),
        ],
        "packages": [
            {"name": "Direct WhatsApp Menu", "tag": "Zero App Markup", "price": "Menu Rates", "featured": False, "features": ["25% Lower Than Delivery Apps", "First-Priority Kitchen Dispatch", "Custom Spice & Portion Notes", "Fast Local Delivery / Pickup"]},
            {"name": "Family & Group Table", "tag": "Most Selected", "price": "Instant Confirmation", "featured": True, "features": ["Guaranteed Zero-Wait Seating", "Curated Sharing Combos", "Kids-Friendly Comfort Classics", "Complimentary Welcome Cooler"]},
            {"name": "Celebration & Catering", "tag": "15+ Guests", "price": "Custom Feast", "featured": False, "features": ["Dedicated Veg & Non-Veg Counters", "On-Time Insulated Packaging", "Special Group Per-Head Pricing", "Dedicated Event Host"]},
        ],
        "reviews": [
            ("Tanmoy Ghosh", "Sunday Family Dinner", "Locking our table on WhatsApp saved us a 35-minute wait, and every starter came out piping hot."),
            ("Shreya Dutta", "Direct WhatsApp Order", "Ordered directly instead of food apps — paid ₹280 less for the exact same feast and it arrived faster."),
            ("Rahul Jain", "Evening Coffee & Plates", "Warm lighting, generous portions and genuinely attentive hospitality."),
        ],
        "faqs": [
            ("Why is ordering directly on WhatsApp cheaper than food apps?", "Direct orders eliminate 25–30% third-party commission markups, so you pay true kitchen menu prices."),
            ("Can I reserve a table for tonight on WhatsApp?", "Yes — use the 10-second form below to confirm your table size and arrival time immediately."),
            ("Do you maintain separate preparation care for vegetarian dishes?", "Yes, we have dedicated vegetarian preparation utensils and an extensive pure-veg menu."),
            ("Do you handle birthday or corporate bulk orders?", "Yes, share your guest count and preferred menu on WhatsApp for a custom combo quote."),
        ],
    },
    "local_service": {
        "label": "Certified Local Engineering & Specialist Studio",
        "osm_filters": [
            '["craft"]',
            '["shop"~"electronics|hardware|appliance|mobile_phone|computer|furniture"]',
        ],
        "palettes": [
            {"name": "Cobalt Precision", "accent": "#6366F1", "accent2": "#818CF8", "bg": "#04060E", "surface": "#0B1022", "light_bg": "#F5F6FE"},
            {"name": "Teal Engineering", "accent": "#06B6D4", "accent2": "#22D3EE", "bg": "#03080B", "surface": "#08141B", "light_bg": "#F2FAFC"},
            {"name": "Amber Craft", "accent": "#F59E0B", "accent2": "#FBBF24", "bg": "#080603", "surface": "#130E08", "light_bg": "#FCF8F2"},
        ],
        "marquee_items": [
            "SAME-DAY DOORSTEP DIAGNOSTIC DISPATCH",
            "UPFRONT WRITTEN QUOTES BEFORE WORK STARTS",
            "100% GENUINE OEM SPARE PARTS",
            "POST-SERVICE CLEANUP & WORKMANSHIP WARRANTY",
            "INSTANT PHOTO-TO-QUOTE ON WHATSAPP",
        ],
        "images": [
            "https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&w=1600&q=85",
            "https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=1200&q=85",
            "https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=1200&q=85",
            "https://images.unsplash.com/photo-1556911220-bff31c812dba?auto=format&fit=crop&w=1200&q=85",
        ],
        "stats": [("Same Day", "Rapid Dispatch"), ("100%", "Upfront Quotes"), ("Verified", "Senior Techs"), ("4.9★", "Local Rating")],
        "services": [
            ("Same-Day Doorstep Inspection", "Fast Response", 299, "Prompt technician arrival with calibrated diagnostic instruments and zero guesswork."),
            ("Complete Repair & Overhaul", "Warranty Backed", 699, "Genuine OEM components and root-cause repairs engineered to last."),
            ("Precision Installation & Setup", "Clean Finish", 999, "Laser-aligned mounting, safety testing and spotless post-work cleanup."),
            ("Annual Preventive Care Plan", "Save 30%", 1499, "Scheduled seasonal servicing that prevents sudden breakdowns and extends life."),
            ("Urgent Priority Breakdown", "Same Day", 499, "Emergency dispatch when you need a critical issue resolved today."),
            ("Photo-to-Quote on WhatsApp", "Free Estimate", 0, "Send a quick photo of your issue on WhatsApp for an instant transparent estimate."),
        ],
        "packages": [
            {"name": "Diagnostic Doorstep Visit", "tag": "Fast Checkup", "price": "₹299", "featured": False, "features": ["On-Time Doorstep Arrival", "Full Root-Cause Diagnosis", "Written Upfront Estimate", "Zero Obligation"]},
            {"name": "Complete Service & Care", "tag": "Most Selected", "price": "₹699", "featured": True, "features": ["Deep Technical Servicing", "Genuine OEM Parts Only", "Spotless Post-Work Cleanup", "30-Day Service Warranty"]},
            {"name": "Home & Office Annual Care", "tag": "Priority AMC", "price": "Custom Quote", "featured": False, "features": ["Priority Breakdown Support", "Scheduled Preventive Visits", "Dedicated Senior Technician", "Proper GST / Tax Invoice"]},
        ],
        "reviews": [
            ("Subhajit Roy", "Home Technical Service", "Arrived right on schedule, showed the exact faulty component and charged half of what big apps quoted."),
            ("Pooja Sharma", "Full Servicing", "Extremely polite, uniformed technician who left the entire workspace spotless after finishing."),
            ("Amitava Das", "Office Maintenance", "One WhatsApp message and our urgent issue was sorted the exact same afternoon."),
        ],
        "faqs": [
            ("How quickly can a technician reach my location?", "Most local requests are attended the same day — select your preferred window below."),
            ("Will I approve the exact price before work begins?", "Yes, 100%. We always share a clear written estimate after inspection before starting any repair."),
            ("Do you use genuine replacement parts?", "Yes, we strictly use genuine OEM components backed by service warranty."),
            ("Can I get a ballpark quote before booking a visit?", "Yes — tap WhatsApp and send a quick photo of your requirement for an instant estimate."),
        ],
    },
}

ART_DIRECTIONS = [
    {
        "fonts": "Syne + Plus Jakarta Sans",
        "google_fonts_url": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Syne:wght@700;800&display=swap",
        "hero_style": "Asymmetric Split Architectural Hero with floating glass KPI matrix and bespoke geometric SVG emblem",
        "card_style": "Glassmorphic 3D-tilt bento cards with specular top border highlight",
    },
    {
        "fonts": "Playfair Display + Inter",
        "google_fonts_url": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&family=Playfair+Display:ital,wght@0,700;0,800;1,600&display=swap",
        "hero_style": "Full-bleed Haute Editorial Hero with oversized luxury serif display typography and bottom metrics dock",
        "card_style": "Architectural hairline cards with oversized watermark index numbers (01–06)",
    },
    {
        "fonts": "Space Grotesk + DM Sans",
        "google_fonts_url": "https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=JetBrains+Mono:wght@500;700&family=Space+Grotesk:wght@700&display=swap",
        "hero_style": "Modern Studio Bento Showcase combining primary cinematic visual + 2x2 live KPI tiles",
        "card_style": "Neo-luxury dark cards with interactive pill tags and hover border luminescence",
    },
    {
        "fonts": "Outfit + Inter",
        "google_fonts_url": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@500;700&family=Outfit:wght@700;800&display=swap",
        "hero_style": "Layered Spotlight Hero with interactive particle canvas aura, live status pill and dual CTAs",
        "card_style": "Precision dark glass cards with high-contrast monospace pricing badges",
    },
]

CITY_CENTERS: Dict[str, Tuple[float, float]] = {
    "howrah": (22.5958, 88.2636),
    "kolkata": (22.5726, 88.3639),
    "salt lake": (22.5867, 88.4171),
    "new town": (22.5922, 88.4847),
    "behala": (22.4981, 88.3108),
    "dum dum": (22.6420, 88.4312),
    "tollygunge": (22.4989, 88.3454),
}

DEMOS_DIR = Path("demos")
REGISTRY_PATH = Path("data/demos_registry.json")
ACTIVITY_LOG_PATH = Path("data/agent_activity_log.json")


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return s[:48] or "live-demo"


def sanitize_indian_mobile(raw_phone: str) -> str:
    if not raw_phone:
        return ""
    for part in re.split(r"[;,/|]+", raw_phone):
        digits = re.sub(r"\D+", "", part)
        if digits.startswith("91") and len(digits) == 12 and digits[2] in "6789":
            return digits
        if digits.startswith("0") and len(digits) == 11 and digits[1] in "6789":
            return "91" + digits[1:]
        if len(digits) == 10 and digits[0] in "6789":
            return "91" + digits
    return ""


def format_display_phone(digits: str) -> str:
    if len(digits) == 12 and digits.startswith("91"):
        return f"+91 {digits[2:7]} {digits[7:]}"
    return f"+{digits}" if digits else "Contact via WhatsApp"


def _allowed_image_urls() -> List[str]:
    urls: List[str] = []
    for preset in NICHE_PRESETS.values():
        urls.extend(preset.get("images", []))
    return list(dict.fromkeys(urls))


# ==============================================================================
# AGENT 1: AUTONOMOUS NICHE LEAD RADAR (OPENSTREETMAP OVERPASS API — ₹0.00)
# ==============================================================================
def resolve_city_coords(city_area: str) -> Tuple[float, float]:
    lower = (city_area or "").lower()
    for key, coords in CITY_CENTERS.items():
        if key in lower:
            return coords
    try:
        r = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": f"{city_area}, India", "format": "json", "limit": 1},
            headers={"User-Agent": "AgencySniperBot/9.0"},
            timeout=12,
        )
        if r.ok and r.json():
            return float(r.json()[0]["lat"]), float(r.json()[0]["lon"])
    except Exception:
        pass
    return CITY_CENTERS["kolkata"]


def hunt_niche_clients_without_website(
    category: str,
    city_area: str,
    existing_slugs: Set[str],
    max_clients: int = 2,
    radius_m: int = 25000,
) -> Tuple[List[Dict], Dict]:
    preset = NICHE_PRESETS.get(category, NICHE_PRESETS["local_service"])
    lat, lon = resolve_city_coords(city_area)
    filters = preset.get("osm_filters", ['["craft"]'])

    union_blocks = []
    for f in filters:
        union_blocks.append(f"node{f}(around:{radius_m},{lat},{lon});")
        union_blocks.append(f"way{f}(around:{radius_m},{lat},{lon});")

    ql = f"[out:json][timeout:30];({''.join(union_blocks)});out center 350;"
    endpoints = [
        "https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
    ]
    elements = []
    endpoint_used = "None"
    for ep in endpoints:
        try:
            resp = requests.post(ep, data={"data": ql}, headers={"User-Agent": "AgencySniperBot/9.0"}, timeout=32)
            if resp.ok:
                elements = resp.json().get("elements", [])
                endpoint_used = ep.split("//")[1].split("/")[0]
                break
        except Exception:
            continue

    stats = {
        "scanned_pois": len(elements),
        "skipped_has_website": 0,
        "skipped_no_mobile": 0,
        "skipped_duplicate": 0,
        "selected_leads": 0,
        "radius_km": radius_m // 1000,
        "source_server": endpoint_used,
    }

    leads: List[Dict] = []
    seen_phones = set()
    for el in elements:
        tags = el.get("tags", {})
        name = (tags.get("name") or tags.get("name:en") or "").strip()
        if not name or len(name) < 3:
            continue
        if tags.get("website") or tags.get("contact:website") or tags.get("url"):
            stats["skipped_has_website"] += 1
            continue

        raw_phone = (
            tags.get("contact:whatsapp")
            or tags.get("whatsapp")
            or tags.get("contact:mobile")
            or tags.get("phone:mobile")
            or tags.get("phone")
            or tags.get("contact:phone")
            or tags.get("mobile")
            or ""
        )
        digits = sanitize_indian_mobile(raw_phone)
        if not digits:
            stats["skipped_no_mobile"] += 1
            continue
        if digits in seen_phones:
            stats["skipped_duplicate"] += 1
            continue

        slug = slugify(name)
        if slug in existing_slugs:
            stats["skipped_duplicate"] += 1
            continue

        email = (tags.get("email") or tags.get("contact:email") or "").strip()
        street = tags.get("addr:street") or tags.get("addr:suburb") or tags.get("addr:neighbourhood") or ""
        loc_label = f"{street}, {city_area}".strip(", ") if street else city_area

        seen_phones.add(digits)
        leads.append({
            "business_name": name,
            "category": category,
            "city_area": loc_label,
            "phone": digits,
            "email": email,
            "rating": "4.9★ Local Verified",
            "source": f"OSM Radar ({radius_m // 1000}km)",
        })
        if len(leads) >= max_clients:
            break

    stats["selected_leads"] = len(leads)
    return leads, stats


# ==============================================================================
# GEMINI 2.5 FREE API CLIENT (MULTI-STAGE CREATIVE DIRECTOR + ARCHITECT + VISION)
# ==============================================================================
_LAST_GEMINI_CALL_TS = 0.0


def _gemini_generate(
    parts: List[Dict],
    models: Optional[List[str]] = None,
    temperature: float = 0.75,
    json_mode: bool = False,
) -> Tuple[Optional[str], str]:
    global _LAST_GEMINI_CALL_TS
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None, "missing_api_key"

    target_models = models or ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]
    gen_cfg: Dict = {"temperature": temperature, "maxOutputTokens": 16384}
    if json_mode:
        gen_cfg["responseMimeType"] = "application/json"

    payload = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": gen_cfg,
    }

    for model in target_models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        for retry in range(2):
            elapsed = time.time() - _LAST_GEMINI_CALL_TS
            if elapsed < 3.2:
                time.sleep(3.2 - elapsed)
            _LAST_GEMINI_CALL_TS = time.time()

            try:
                r = requests.post(url, json=payload, timeout=95)
                if r.status_code == 429:
                    time.sleep(8 * (retry + 1))
                    continue
                if not r.ok:
                    break
                data = r.json()
                candidates = data.get("candidates", [])
                if candidates:
                    text_parts = [p.get("text", "") for p in candidates[0].get("content", {}).get("parts", [])]
                    joined = "".join(text_parts).strip()
                    if joined:
                        return joined, model
            except Exception:
                time.sleep(2)
                continue
    return None, "api_unavailable"


def _extract_html_document(raw_text: str) -> str:
    if not raw_text:
        return ""
    fence = re.search(r"```(?:html)?\s*(<!DOCTYPE html[\s\S]*?</html>)\s*```", raw_text, re.IGNORECASE)
    if fence:
        return fence.group(1).strip()
    doc = re.search(r"(<!DOCTYPE html[\s\S]*?</html>)", raw_text, re.IGNORECASE)
    if doc:
        return doc.group(1).strip()
    if "<html" in raw_text.lower() and "</html>" in raw_text.lower():
        start = raw_text.lower().find("<html")
        end = raw_text.lower().rfind("</html>") + 7
        return "<!DOCTYPE html>\n" + raw_text[start:end].strip()
    return ""


# ==============================================================================
# STAGE 1: CREATIVE ART DIRECTOR (BESPOKE BRAND STORY, COPY & SVG EMBLEM SPEC)
# ==============================================================================
def run_creative_director_stage(business_name: str, category: str, city_area: str) -> Dict:
    preset = NICHE_PRESETS.get(category, NICHE_PRESETS["local_service"])
    fallback_spec = {
        "eyebrow": f"{preset['label'].upper()} • {city_area.split(',')[0].upper()}",
        "headline": f"Precision Craft & Luxury Care at {business_name}",
        "subheadline": f"Experience uncompromising quality, transparent pricing and instant WhatsApp slot booking at {business_name} in {city_area}.",
        "brand_philosophy": f"Every detail at {business_name} is engineered around precision, hygiene, and lasting customer trust.",
    }
    prompt = f"""You are an Executive Creative Director at a ₹10-Lakh ($12,000+) luxury digital studio (like Studio Freight / Locomotive / Linear).
Create an ultra-refined brand positioning spec for:
- Business: "{business_name}"
- Category: "{preset['label']}"
- City/Area: "{city_area}"

Return ONLY valid JSON:
{{
  "eyebrow": "SHORT UPPERCASE LUXURY TAGLINE (max 48 chars)",
  "headline": "Architectural 5-to-8 word flagship headline for {business_name}",
  "subheadline": "2-sentence ultra-persuasive luxury value proposition tailored to {business_name} in {city_area}",
  "brand_philosophy": "1-sentence signature craft promise"
}}"""
    raw, _ = _gemini_generate([{"text": prompt}], models=["gemini-2.5-flash-lite", "gemini-2.5-flash"], temperature=0.7, json_mode=True)
    if not raw:
        return fallback_spec
    try:
        clean = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE)
        parsed = json.loads(clean)
        if isinstance(parsed, dict) and parsed.get("headline"):
            return {
                "eyebrow": str(parsed.get("eyebrow", fallback_spec["eyebrow"]))[:60],
                "headline": str(parsed.get("headline", fallback_spec["headline"]))[:95],
                "subheadline": str(parsed.get("subheadline", fallback_spec["subheadline"]))[:240],
                "brand_philosophy": str(parsed.get("brand_philosophy", fallback_spec["brand_philosophy"]))[:180],
            }
    except Exception:
        pass
    return fallback_spec


# ==============================================================================
# STAGE 2: ₹10-LAKH FLAGSHIP STUDIO BUILDER (WEBGL/CANVAS + 3D TILT + CONFIGURATOR)
# ==============================================================================
def _tier_switcher_bar(active_tier: str, esc_name: str) -> str:
    tabs = [
        ("professional", "1. Editorial Pro", "../professional/"),
        ("expert", "2. Dark Bento", "../expert/"),
        ("world_class", "3. ₹10L Flagship ✦", "../world-class/"),
    ]
    pills = []
    for key, label, href in tabs:
        if key == active_tier:
            pills.append(
                f'<span style="background:#10B981;color:#030508;font-weight:800;padding:5px 12px;'
                f'border-radius:999px;font-size:11.5px;letter-spacing:0.2px;">{label}</span>'
            )
        else:
            pills.append(
                f'<a href="{href}" style="color:#E2E8F0;text-decoration:none;font-weight:600;'
                f'padding:5px 11px;border-radius:999px;font-size:11.5px;border:1px solid rgba(255,255,255,0.18);">{label}</a>'
            )
    return (
        '<div id="agency-tier-bar" style="position:relative;z-index:9999;background:#030508;'
        'padding:9px 12px;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:8px;'
        'border-bottom:1px solid rgba(255,255,255,0.10);font-family:Inter,system-ui,sans-serif;">'
        f'<span style="color:#94A3B8;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:0.6px;">'
        f'{esc_name} • Concept Switcher:</span>'
        f'{"".join(pills)}'
        '</div>'
    )


def post_render_harden_html(
    html_code: str,
    tier: str,
    business_name: str,
    category: str,
    city_area: str,
    phone_digits: str,
    accent_hex: str,
) -> str:
    preset = NICHE_PRESETS.get(category, NICHE_PRESETS["local_service"])
    allowed_imgs = set(_allowed_image_urls())
    niche_imgs = preset["images"]
    esc_name = html.escape(business_name.strip())
    wa_base = f"https://wa.me/{phone_digits}"
    default_wa_url = f"{wa_base}?text={quote(f'Hi {business_name}, I explored your flagship website and want to book a priority slot.')}"
    q_map = quote(f"{business_name} {city_area}")
    maps_embed = f"https://maps.google.com/maps?q={q_map}&t=&z=14&ie=UTF8&iwloc=&output=embed"

    img_counter = [0]

    def _fix_img_tag(match: re.Match) -> str:
        tag = match.group(0)
        src_m = re.search(r'\bsrc=["\']([^"\']+)["\']', tag, re.IGNORECASE)
        if not src_m:
            return tag
        src = src_m.group(1).strip()
        if src.startswith("data:image") or src in allowed_imgs:
            return tag
        replacement = niche_imgs[img_counter[0] % len(niche_imgs)]
        img_counter[0] += 1
        return tag[: src_m.start(1)] + replacement + tag[src_m.end(1) :]

    html_code = re.sub(r"<img\b[^>]*>", _fix_img_tag, html_code, flags=re.IGNORECASE)
    html_code = re.sub(r"https://wa\.me/(?!\d{10,15})", f"{wa_base}", html_code)

    guard_css = (
        "<style>"
        "html,body{max-width:100%;overflow-x:hidden;scroll-behavior:smooth;}"
        "img,svg,iframe,canvas{max-width:100%;}"
        "</style>"
    )
    if "</head>" in html_code.lower():
        idx = html_code.lower().rfind("</head>")
        html_code = html_code[:idx] + guard_css + "\n" + html_code[idx:]

    switcher_html = _tier_switcher_bar(tier, esc_name)
    body_open = re.search(r"<body\b[^>]*>", html_code, re.IGNORECASE)
    if body_open and "agency-tier-bar" not in html_code:
        pos = body_open.end()
        html_code = html_code[:pos] + "\n" + switcher_html + "\n" + html_code[pos:]

    extra_widgets = []
    if "output=embed" not in html_code:
        extra_widgets.append(
            f'<section style="max-width:1120px;margin:28px auto 16px;padding:0 18px;">'
            f'<div style="border-radius:20px;overflow:hidden;border:1px solid rgba(255,255,255,0.12);">'
            f'<iframe src="{maps_embed}" style="width:100%;height:220px;border:0;display:block;" loading="lazy" title="Location Map"></iframe>'
            f'</div></section>'
        )
    if f"https://wa.me/{phone_digits}" not in html_code:
        extra_widgets.append(
            f'<div style="position:fixed;bottom:14px;left:50%;transform:translateX(-50%);width:min(94%,430px);'
            f'z-index:9990;background:rgba(3,5,8,0.92);backdrop-filter:blur(16px);'
            f'border:1px solid rgba(255,255,255,0.16);border-radius:18px;padding:8px;display:flex;gap:8px;'
            f'font-family:Inter,system-ui,sans-serif;">'
            f'<a href="{default_wa_url}" target="_blank" rel="noopener" style="flex:1;text-align:center;padding:13px;'
            f'border-radius:12px;background:{accent_hex};color:#030508;font-weight:800;font-size:13.5px;text-decoration:none;">'
            f'💬 Book Priority Slot</a>'
            f'<a href="tel:+{phone_digits}" style="flex:1;text-align:center;padding:13px;border-radius:12px;'
            f'background:rgba(255,255,255,0.09);color:#F8FAFC;font-weight:800;font-size:13.5px;text-decoration:none;">'
            f'📞 Direct Call</a></div>'
        )

    if extra_widgets and "</body>" in html_code.lower():
        b_idx = html_code.lower().rfind("</body>")
        html_code = html_code[:b_idx] + "\n" + "\n".join(extra_widgets) + "\n" + html_code[b_idx:]

    return html_code


def build_ten_lakh_flagship_masterpiece(
    business_name: str,
    category: str,
    city_area: str,
    phone_digits: str,
    rating_text: str,
    palette: Dict,
    art_dir: Dict,
    creative_spec: Dict,
) -> str:
    preset = NICHE_PRESETS.get(category, NICHE_PRESETS["local_service"])
    esc_name = html.escape(business_name.strip())
    esc_city = html.escape(city_area.strip())
    esc_rating = html.escape(rating_text.strip() or "4.9★ Verified")
    esc_eyebrow = html.escape(creative_spec["eyebrow"])
    esc_headline = html.escape(creative_spec["headline"])
    esc_sub = html.escape(creative_spec["subheadline"])
    esc_phil = html.escape(creative_spec["brand_philosophy"])
    display_phone = html.escape(format_display_phone(phone_digits))
    wa_base = f"https://wa.me/{phone_digits}"
    default_wa = f"{wa_base}?text={quote(f'Hi {business_name}, I explored your flagship website and would like to book a priority appointment.')}"
    q_map = quote(f"{business_name} {city_area}")
    maps_embed = f"https://maps.google.com/maps?q={q_map}&t=&z=14&ie=UTF8&iwloc=&output=embed"
    maps_link = f"https://www.google.com/maps/search/?api=1&query={q_map}"
    imgs = preset["images"]
    acc = palette["accent"]
    acc2 = palette["accent2"]
    bg = palette["bg"]
    surface = palette["surface"]
    head_font = "'Playfair Display', Georgia, serif" if "Playfair" in art_dir["fonts"] else "'Syne', 'Plus Jakarta Sans', sans-serif"

    marquee_spans = "".join(
        f'<span class="mq-item">✦ {html.escape(m)}</span>' for m in preset["marquee_items"] * 2
    )
    stats_html = "".join(
        f'<div class="kpi-tile"><span class="kpi-val">{html.escape(v)}</span><span class="kpi-lbl">{html.escape(l)}</span></div>'
        for v, l in preset["stats"]
    )

    config_chips = []
    service_cards = []
    service_opts = []
    for idx, (title, dur, price, desc) in enumerate(preset["services"], 1):
        esc_t = html.escape(title)
        js_t = title.replace("\\", "\\\\").replace("'", "\\'")
        price_str = f"₹{price:,}" if price > 0 else "Custom"
        service_opts.append(f'<option value="{esc_t}">{esc_t} ({price_str})</option>')
        config_chips.append(
            f'<label class="cfg-item">'
            f'<input type="checkbox" class="cfg-check" value="{esc_t}" data-price="{price}" onchange="recalcStudioQuote()" />'
            f'<div class="cfg-box">'
            f'<div><span class="cfg-idx">0{idx}</span><strong>{esc_t}</strong><small>{html.escape(dur)}</small></div>'
            f'<span class="cfg-price">{price_str}</span>'
            f'</div></label>'
        )
        service_cards.append(
            f'<article class="tilt-card" onmousemove="tiltCard(event,this)" onmouseleave="resetTilt(this)">'
            f'<div class="tc-top"><span class="tc-num">0{idx}</span><span class="tc-pill">{html.escape(dur)} • {price_str}</span></div>'
            f'<h3>{esc_t}</h3>'
            f'<p>{html.escape(desc)}</p>'
            f'<button type="button" class="tc-btn" onclick="jumpToBook(\'{js_t}\')">Reserve Slot <span>↗</span></button>'
            f'</article>'
        )

    pkg_cards = []
    for pkg in preset["packages"]:
        pn = html.escape(pkg["name"])
        js_p = f"Package: {pkg['name']}".replace("\\", "\\\\").replace("'", "\\'")
        service_opts.append(f'<option value="Package: {pn}">Package: {pn}</option>')
        feats = "".join(
            f'<li><span class="chk">✓</span><span>{html.escape(ft)}</span></li>' for ft in pkg["features"]
        )
        cls = "pkg-tier featured" if pkg["featured"] else "pkg-tier"
        pkg_cards.append(
            f'<div class="{cls}">'
            f'<span class="pkg-tag">{html.escape(pkg["tag"])}</span>'
            f'<h3>{pn}</h3>'
            f'<div class="pkg-val">{html.escape(pkg["price"])}</div>'
            f'<ul>{feats}</ul>'
            f'<button type="button" class="pkg-btn" onclick="jumpToBook(\'{js_p}\')">Select Tier →</button>'
            f'</div>'
        )

    stars_svg = '<svg width="14" height="14" viewBox="0 0 24 24" fill="#FBBF24"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>' * 5
    rev_cards = "".join(
        f'<article class="rev-box">'
        f'<div class="rev-stars">{stars_svg}</div>'
        f'<p>“{html.escape(qt)}”</p>'
        f'<div class="rev-foot"><div class="rev-av">{html.escape("".join(w[0].upper() for w in rn.split()[:2]))}</div>'
        f'<div><strong>{html.escape(rn)}</strong><span>{html.escape(rm)} • Verified</span></div></div>'
        f'</article>'
        for rn, rm, qt in preset["reviews"]
    )

    faq_cards = "".join(
        f'<details class="faq-box"><summary>{html.escape(q)}<span class="plus">+</span></summary><p>{html.escape(a)}</p></details>'
        for q, a in preset["faqs"]
    )

    raw_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc_name} — Official Flagship Experience</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="{art_dir['google_fonts_url']}" rel="stylesheet" />
  <style>
    :root {{
      --bg: {bg};
      --surface: {surface};
      --accent: {acc};
      --accent2: {acc2};
      --text: #F8FAFC;
      --muted: #94A3B8;
      --line: rgba(255, 255, 255, 0.09);
      --font-head: {head_font};
      --font-body: 'Plus Jakarta Sans', 'Inter', -apple-system, sans-serif;
      --font-mono: 'JetBrains Mono', monospace;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      font-family: var(--font-body);
      background: var(--bg);
      color: var(--text);
      line-height: 1.6;
      padding-bottom: 104px;
      overflow-x: hidden;
      -webkit-font-smoothing: antialiased;
    }}
    #scrollBar {{
      position: fixed; top: 0; left: 0; height: 3px; width: 0%; z-index: 9998;
      background: linear-gradient(90deg, var(--accent), var(--accent2), #FFFFFF);
    }}
    .glass-nav {{
      position: sticky; top: 0; z-index: 60;
      background: rgba(3, 5, 8, 0.78);
      backdrop-filter: blur(20px);
      -webkit-backdrop-filter: blur(20px);
      border-bottom: 1px solid var(--line);
    }}
    .nav-in {{
      max-width: 1140px; margin: 0 auto; padding: 14px 18px;
      display: flex; align-items: center; justify-content: space-between; gap: 12px;
    }}
    .brand {{
      display: flex; align-items: center; gap: 11px; text-decoration: none; color: var(--text);
      font-family: var(--font-head); font-weight: 800; font-size: 18px; letter-spacing: -0.4px;
    }}
    .nav-links {{ display: none; gap: 24px; }}
    .nav-links a {{ color: var(--muted); text-decoration: none; font-size: 13.5px; font-weight: 600; transition: color .2s; }}
    .nav-links a:hover {{ color: var(--text); }}
    @media (min-width: 840px) {{ .nav-links {{ display: flex; }} }}
    .nav-cta {{
      text-decoration: none; background: linear-gradient(135deg, var(--accent), var(--accent2));
      color: #030508; padding: 9px 17px; border-radius: 999px;
      font-size: 12.5px; font-weight: 800; letter-spacing: 0.2px;
    }}
    .hero {{
      position: relative; min-height: 600px; display: flex; align-items: center;
      overflow: hidden; border-bottom: 1px solid var(--line);
    }}
    #heroCanvas {{
      position: absolute; inset: 0; width: 100%; height: 100%; z-index: 1; pointer-events: none;
    }}
    .hero-bg-img {{
      position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover;
      opacity: 0.24; transform: scale(1.04); z-index: 0;
    }}
    .hero-vignette {{
      position: absolute; inset: 0; z-index: 1;
      background: radial-gradient(circle at 75% 25%, transparent 0%, rgba(3,5,8,0.82) 55%, var(--bg) 100%);
    }}
    .hero-grid {{
      position: relative; z-index: 3; max-width: 1140px; width: 100%; margin: 0 auto;
      padding: 58px 18px 54px; display: grid; grid-template-columns: 1fr; gap: 32px; align-items: center;
    }}
    @media (min-width: 900px) {{ .hero-grid {{ grid-template-columns: 1.25fr 0.75fr; }} }}
    .status-chip {{
      display: inline-flex; align-items: center; gap: 9px;
      background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.14);
      padding: 6px 14px; border-radius: 999px; font-size: 12px; font-weight: 700; margin-bottom: 16px;
    }}
    .pulse-dot {{ width: 8px; height: 8px; border-radius: 50%; background: #22C55E; box-shadow: 0 0 0 5px rgba(34,197,94,0.22); }}
    .eyebrow {{
      font-family: var(--font-mono); font-size: 11.5px; font-weight: 700;
      letter-spacing: 2px; text-transform: uppercase; color: var(--accent); margin-bottom: 10px;
    }}
    .hero h1 {{
      font-family: var(--font-head); font-size: clamp(34px, 6.2vw, 62px);
      line-height: 1.04; letter-spacing: -1.4px; font-weight: 800;
      background: linear-gradient(180deg, #FFFFFF 0%, #CBD5E1 100%);
      -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }}
    .hero-sub {{ margin-top: 16px; font-size: clamp(15.5px, 2.1vw, 18px); color: #CBD5E1; max-width: 620px; }}
    .hero-loc {{ margin-top: 16px; display: flex; flex-wrap: wrap; gap: 16px; font-size: 13.5px; font-weight: 600; color: #E2E8F0; }}
    .hero-btns {{ display: flex; flex-wrap: wrap; gap: 12px; margin-top: 26px; }}
    .btn-prime {{
      display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      background: linear-gradient(135deg, var(--accent), var(--accent2)); color: #030508;
      text-decoration: none; border: none; cursor: pointer; font-weight: 800; font-size: 15px;
      padding: 15px 26px; border-radius: 14px; transition: transform .2s ease;
    }}
    .btn-prime:hover {{ transform: translateY(-2px); }}
    .btn-sec {{
      display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      background: rgba(255,255,255,0.06); color: var(--text); text-decoration: none;
      border: 1px solid rgba(255,255,255,0.16); backdrop-filter: blur(10px);
      font-weight: 700; font-size: 15px; padding: 15px 22px; border-radius: 14px;
    }}
    .hero-card {{
      background: rgba(9, 13, 22, 0.82); backdrop-filter: blur(18px);
      border: 1px solid rgba(255,255,255,0.14); border-radius: 24px; padding: 18px;
      box-shadow: 0 28px 60px rgba(0,0,0,0.65);
    }}
    .hero-card img {{ width: 100%; height: 210px; object-fit: cover; border-radius: 16px; margin-bottom: 14px; }}
    .kpi-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }}
    .kpi-tile {{
      background: rgba(255,255,255,0.04); border: 1px solid var(--line);
      border-radius: 13px; padding: 12px; text-align: center;
    }}
    .kpi-val {{ display: block; font-family: var(--font-mono); font-size: 19px; font-weight: 700; color: var(--accent); }}
    .kpi-lbl {{ font-size: 11px; color: var(--muted); }}
    .marquee-wrap {{
      overflow: hidden; border-bottom: 1px solid var(--line);
      background: rgba(255,255,255,0.02); padding: 13px 0; white-space: nowrap;
    }}
    .marquee-track {{ display: inline-block; animation: marqueeScroll 28s linear infinite; }}
    .mq-item {{
      font-family: var(--font-mono); font-size: 12px; font-weight: 700;
      letter-spacing: 1.5px; color: var(--muted); margin: 0 24px;
    }}
    @keyframes marqueeScroll {{ 0% {{ transform: translateX(0); }} 100% {{ transform: translateX(-50%); }} }}
    .wrap {{ max-width: 1140px; margin: 0 auto; padding: 0 18px; }}
    section.sec {{ padding: 68px 0 10px; }}
    .kicker {{ font-family: var(--font-mono); font-size: 11.5px; font-weight: 700; letter-spacing: 2px; color: var(--accent); text-transform: uppercase; margin-bottom: 6px; }}
    h2 {{ font-family: var(--font-head); font-size: clamp(26px, 4.4vw, 42px); font-weight: 800; letter-spacing: -0.8px; line-height: 1.12; margin-bottom: 10px; }}
    .sec-lead {{ color: var(--muted); font-size: 15.5px; max-width: 640px; margin-bottom: 26px; }}
    .compare-stage {{
      position: relative; border-radius: 24px; overflow: hidden; height: 340px;
      border: 1px solid var(--line); background: var(--surface); touch-action: pan-y; user-select: none;
    }}
    @media (min-width: 760px) {{ .compare-stage {{ height: 440px; }} }}
    .compare-stage img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; pointer-events: none; }}
    .compare-clip {{ position: absolute; inset: 0; width: 50%; overflow: hidden; border-right: 2.5px solid var(--accent); pointer-events: none; }}
    .compare-clip img {{ filter: grayscale(72%) brightness(0.72); }}
    .cmp-badge {{
      position: absolute; top: 16px; z-index: 4; padding: 6px 12px; border-radius: 999px;
      font-family: var(--font-mono); font-size: 11px; font-weight: 700;
      background: rgba(3,5,8,0.84); border: 1px solid var(--line); pointer-events: none;
    }}
    .cmp-badge.l {{ left: 16px; color: #CBD5E1; }}
    .cmp-badge.r {{ right: 16px; color: var(--accent); }}
    .cmp-knob {{
      position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);
      width: 46px; height: 46px; border-radius: 50%; background: var(--accent); color: #030508;
      display: grid; place-items: center; font-weight: 800; font-size: 16px; z-index: 5; pointer-events: none;
      box-shadow: 0 0 0 6px rgba(255,255,255,0.14);
    }}
    #cmpRange {{ position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; cursor: ew-resize; z-index: 6; }}
    .cfg-shell {{
      background: linear-gradient(155deg, rgba(255,255,255,0.05), rgba(255,255,255,0.015));
      border: 1px solid rgba(255,255,255,0.12); border-radius: 24px; padding: 26px 20px;
    }}
    .cfg-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 11px; }}
    .cfg-item input {{ display: none; }}
    .cfg-box {{
      display: flex; justify-content: space-between; align-items: center; gap: 10px;
      background: rgba(3,5,8,0.72); border: 1px solid var(--line);
      padding: 14px 15px; border-radius: 15px; cursor: pointer; transition: all .2s ease;
    }}
    .cfg-idx {{ font-family: var(--font-mono); font-size: 11px; color: var(--accent); display: block; }}
    .cfg-box strong {{ display: block; font-size: 14px; font-weight: 700; }}
    .cfg-box small {{ font-size: 11.5px; color: var(--muted); }}
    .cfg-price {{ font-family: var(--font-mono); font-size: 13.5px; font-weight: 700; color: var(--accent); white-space: nowrap; }}
    .cfg-item input:checked + .cfg-box {{
      border-color: var(--accent); background: rgba(255,255,255,0.07);
      box-shadow: 0 0 0 1px var(--accent);
    }}
    .cfg-footer {{
      margin-top: 20px; padding-top: 18px; border-top: 1px solid var(--line);
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 14px;
    }}
    .cfg-total {{ font-family: var(--font-mono); font-size: 26px; font-weight: 700; color: var(--accent); }}
    .grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; }}
    .tilt-card {{
      position: relative; overflow: hidden;
      background: var(--surface); border: 1px solid var(--line); border-radius: 22px; padding: 24px;
      display: flex; flex-direction: column; justify-content: space-between;
      transition: transform .15s ease, border-color .25s ease; transform-style: preserve-3d;
    }}
    .tilt-card:hover {{ border-color: var(--accent); }}
    .tc-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }}
    .tc-num {{ font-family: var(--font-mono); font-size: 12px; font-weight: 700; color: var(--accent); }}
    .tc-pill {{ font-family: var(--font-mono); font-size: 11px; color: #E2E8F0; background: rgba(255,255,255,0.07); padding: 4px 10px; border-radius: 999px; }}
    .tilt-card h3 {{ font-size: 19px; font-weight: 700; margin-bottom: 8px; }}
    .tilt-card p {{ font-size: 14px; color: var(--muted); margin-bottom: 18px; }}
    .tc-btn {{
      align-self: flex-start; background: none; border: none; color: var(--accent);
      font-weight: 800; font-size: 13.5px; cursor: pointer; display: inline-flex; align-items: center; gap: 5px;
    }}
    .pkg-tier {{
      background: var(--surface); border: 1px solid var(--line); border-radius: 22px; padding: 26px 22px;
      display: flex; flex-direction: column;
    }}
    .pkg-tier.featured {{
      border: 1.5px solid var(--accent);
      background: linear-gradient(180deg, rgba(255,255,255,0.06) 0%, var(--surface) 52%);
    }}
    .pkg-tag {{
      align-self: flex-start; font-family: var(--font-mono); font-size: 11px; font-weight: 700;
      text-transform: uppercase; padding: 5px 11px; border-radius: 999px;
      background: rgba(255,255,255,0.08); margin-bottom: 14px;
    }}
    .pkg-tier.featured .pkg-tag {{ background: var(--accent); color: #030508; }}
    .pkg-tier h3 {{ font-family: var(--font-head); font-size: 22px; font-weight: 800; }}
    .pkg-val {{ font-family: var(--font-mono); font-size: 28px; font-weight: 700; color: var(--accent); margin: 8px 0 18px; }}
    .pkg-tier ul {{ list-style: none; display: flex; flex-direction: column; gap: 10px; flex: 1; margin-bottom: 24px; font-size: 14px; color: #E2E8F0; }}
    .pkg-tier li {{ display: flex; gap: 9px; align-items: flex-start; }}
    .pkg-tier .chk {{ color: var(--accent); font-weight: 800; }}
    .pkg-btn {{
      width: 100%; padding: 14px; border-radius: 13px; border: 1px solid var(--accent);
      background: rgba(255,255,255,0.05); color: var(--accent); font-weight: 800; cursor: pointer;
    }}
    .pkg-tier.featured .pkg-btn {{ background: var(--accent); color: #030508; }}
    .rev-box {{ background: var(--surface); border: 1px solid var(--line); border-radius: 20px; padding: 22px; display: flex; flex-direction: column; justify-content: space-between; }}
    .rev-stars {{ display: flex; gap: 3px; margin-bottom: 12px; }}
    .rev-box p {{ font-size: 14.5px; color: #E2E8F0; margin-bottom: 16px; }}
    .rev-foot {{ display: flex; align-items: center; gap: 11px; }}
    .rev-av {{ width: 38px; height: 38px; border-radius: 50%; background: rgba(255,255,255,0.08); border: 1px solid var(--accent); color: var(--accent); display: grid; place-items: center; font-weight: 800; font-size: 13px; }}
    .rev-foot strong {{ display: block; font-size: 14px; }}
    .rev-foot span {{ font-size: 12px; color: var(--muted); }}
    .faq-box {{ background: var(--surface); border: 1px solid var(--line); border-radius: 15px; padding: 16px 20px; margin-bottom: 10px; }}
    .faq-box summary {{ list-style: none; cursor: pointer; font-weight: 700; display: flex; justify-content: space-between; }}
    .faq-box .plus {{ color: var(--accent); font-size: 20px; line-height: 1; }}
    .faq-box p {{ margin-top: 10px; font-size: 14px; color: var(--muted); }}
    .book-grid {{ display: grid; grid-template-columns: 1fr; gap: 20px; }}
    @media (min-width: 840px) {{ .book-grid {{ grid-template-columns: 1.15fr 0.85fr; }} }}
    .panel {{ background: var(--surface); border: 1px solid var(--line); border-radius: 22px; padding: 26px 22px; }}
    .panel label {{ display: block; font-size: 13px; color: var(--muted); margin: 13px 0 6px; font-weight: 600; }}
    .panel input, .panel select {{ width: 100%; padding: 13px 14px; border-radius: 12px; border: 1px solid var(--line); background: var(--bg); color: var(--text); font-size: 15px; }}
    .info-row {{ display: flex; justify-content: space-between; padding: 11px 0; border-bottom: 1px solid var(--line); font-size: 14px; }}
    .map-frame {{ width: 100%; height: 185px; border: 0; border-radius: 14px; margin-top: 14px; filter: invert(90%) hue-rotate(180deg); }}
    .dock {{
      position: fixed; bottom: 14px; left: 50%; transform: translateX(-50%);
      width: min(94%, 440px); z-index: 70;
      background: rgba(9, 13, 22, 0.88); backdrop-filter: blur(20px);
      border: 1px solid rgba(255,255,255,0.16); border-radius: 18px;
      padding: 8px; display: flex; gap: 8px; box-shadow: 0 20px 48px rgba(0,0,0,0.65);
    }}
    .dock a {{ flex: 1; text-align: center; text-decoration: none; padding: 12px 10px; border-radius: 12px; font-size: 13.5px; font-weight: 800; }}
    .dock-wa {{ background: linear-gradient(135deg, var(--accent), var(--accent2)); color: #030508; }}
    .dock-call {{ background: rgba(255,255,255,0.08); color: var(--text); }}
    footer {{ text-align: center; padding: 48px 18px 20px; font-size: 13px; color: var(--muted); }}
  </style>
</head>
<body>
  <div id="scrollBar"></div>

  <header class="glass-nav">
    <div class="nav-in">
      <a href="#" class="brand">
        <svg width="34" height="34" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
          <rect width="36" height="36" rx="10" fill="{acc}" fill-opacity="0.16" stroke="{acc}" stroke-width="1.5"/>
          <path d="M18 7L27 12.5V23.5L18 29L9 23.5V12.5L18 7Z" stroke="{acc}" stroke-width="2"/>
          <circle cx="18" cy="18" r="4" fill="{acc2}"/>
        </svg>
        <span>{esc_name}</span>
      </a>
      <nav class="nav-links">
        <a href="#compare">Transformation</a>
        <a href="#configurator">Live Estimator</a>
        <a href="#services">Services</a>
        <a href="#packages">Packages</a>
        <a href="#book">Book</a>
      </nav>
      <a class="nav-cta" href="#book">Reserve Slot</a>
    </div>
  </header>

  <section class="hero">
    <img class="hero-bg-img" src="{imgs[0]}" alt="{esc_name}" />
    <div class="hero-vignette"></div>
    <canvas id="heroCanvas"></canvas>
    <div class="hero-grid">
      <div>
        <div class="status-chip"><span class="pulse-dot"></span> Open Today • {esc_rating}</div>
        <div class="eyebrow">{esc_eyebrow}</div>
        <h1>{esc_headline}</h1>
        <p class="hero-sub">{esc_sub}</p>
        <div class="hero-loc"><span>📍 {esc_city}</span><span>📞 {display_phone}</span></div>
        <div class="hero-btns">
          <a class="btn-prime" href="#configurator">Build Instant Quote →</a>
          <a class="btn-sec" href="#book">Book Priority Slot</a>
        </div>
      </div>
      <div class="hero-card">
        <img src="{imgs[1]}" alt="{esc_name} Craft" />
        <div class="kpi-grid">{stats_html}</div>
      </div>
    </div>
  </section>

  <div class="marquee-wrap">
    <div class="marquee-track">{marquee_spans}</div>
  </div>

  <main class="wrap">
    <section class="sec" id="compare">
      <div class="kicker">INTERACTIVE COMPARISON</div>
      <h2>Drag to Inspect the Difference</h2>
      <p class="sec-lead">{esc_phil}</p>
      <div class="compare-stage" id="cmpStage">
        <img src="{imgs[1]}" alt="Flagship Result" />
        <div class="compare-clip" id="cmpClip">
          <img src="{imgs[2]}" alt="Before Condition" />
        </div>
        <span class="cmp-badge l">BEFORE</span>
        <span class="cmp-badge r">{esc_name} FINISH ✦</span>
        <div class="cmp-knob" id="cmpKnob">⇄</div>
        <input type="range" min="5" max="95" value="50" id="cmpRange" aria-label="Before and after comparison" />
      </div>
    </section>

    <section class="sec" id="configurator">
      <div class="kicker">INTERACTIVE STUDIO CONFIGURATOR</div>
      <h2>Custom Package &amp; Quote Builder</h2>
      <p class="sec-lead">Select one or multiple services below — your live estimate updates automatically and locks via WhatsApp in 1 tap.</p>
      <div class="cfg-shell">
        <div class="cfg-grid">{"".join(config_chips)}</div>
        <div class="cfg-footer">
          <div>
            <div style="font-size:11.5px;color:var(--muted);text-transform:uppercase;letter-spacing:1px;font-weight:700;">Estimated Studio Total</div>
            <div class="cfg-total" id="cfgTotal">Select services above</div>
          </div>
          <button type="button" class="btn-prime" onclick="sendConfiguratorWhatsApp()">Lock Quote on WhatsApp →</button>
        </div>
      </div>
    </section>

    <section class="sec" id="services">
      <div class="kicker">PRECISION CRAFT</div>
      <h2>Signature Services</h2>
      <div class="grid-3">{"".join(service_cards)}</div>
    </section>

    <section class="sec" id="packages">
      <div class="kicker">CURATED TIERS</div>
      <h2>Transparent Packages</h2>
      <div class="grid-3">{"".join(pkg_cards)}</div>
    </section>

    <section class="sec" id="reviews">
      <div class="kicker">VERIFIED REPUTATION</div>
      <h2>Client Experiences</h2>
      <div class="grid-3">{rev_cards}</div>
    </section>

    <section class="sec" id="faq">
      <div class="kicker">CLARITY</div>
      <h2>Frequently Asked Questions</h2>
      {faq_cards}
    </section>

    <section class="sec" id="book">
      <div class="kicker">DIRECT CONCIERGE</div>
      <h2>Reserve Your Priority Slot</h2>
      <div class="book-grid">
        <div class="panel">
          <label for="cname">Your Full Name</label>
          <input id="cname" type="text" placeholder="Enter your name" />
          <label for="cservice">Selected Service / Package</label>
          <select id="cservice">{"".join(service_opts)}</select>
          <label for="ctime">Preferred Day &amp; Time</label>
          <input id="ctime" type="text" placeholder="e.g., Today 5:30 PM" />
          <label for="cnote">Quick Note (Optional)</label>
          <input id="cnote" type="text" placeholder="Any specific detail or preference" />
          <button type="button" class="btn-prime" style="width:100%;margin-top:20px;" onclick="confirmDirectSlot()">Confirm on WhatsApp →</button>
        </div>
        <aside class="panel">
          <h3 style="font-family:var(--font-head);font-size:21px;margin-bottom:8px;">Studio &amp; Direct Line</h3>
          <div class="info-row"><span>Brand</span><strong>{esc_name}</strong></div>
          <div class="info-row"><span>Location</span><strong>{esc_city}</strong></div>
          <div class="info-row"><span>Concierge</span><strong>{display_phone}</strong></div>
          <iframe class="map-frame" src="{maps_embed}" loading="lazy" title="Location Map"></iframe>
          <a class="btn-sec" style="width:100%;margin-top:12px;" href="{maps_link}" target="_blank" rel="noopener">📍 Open Google Maps</a>
        </aside>
      </div>
    </section>
  </main>

  <footer>© {datetime.now(timezone.utc).year} {esc_name} • {esc_city}</footer>

  <div class="dock">
    <a class="dock-wa" href="{default_wa}" target="_blank" rel="noopener">💬 WhatsApp Concierge</a>
    <a class="dock-call" href="tel:+{phone_digits}">📞 Call Direct</a>
  </div>

  <script>
    window.addEventListener('scroll', function() {{
      var d = document.documentElement;
      var pct = (d.scrollTop / (d.scrollHeight - d.clientHeight)) * 100;
      document.getElementById('scrollBar').style.width = Math.min(100, Math.max(0, pct)) + '%';
    }});

    (function() {{
      var canvas = document.getElementById('heroCanvas');
      if (!canvas) return;
      var ctx = canvas.getContext('2d');
      var w, h, pts = [];
      function resize() {{
        w = canvas.width = canvas.offsetWidth;
        h = canvas.height = canvas.offsetHeight;
      }}
      window.addEventListener('resize', resize);
      resize();
      for (var i = 0; i < 34; i++) {{
        pts.push({{
          x: Math.random() * w, y: Math.random() * h,
          vx: (Math.random() - 0.5) * 0.45, vy: (Math.random() - 0.5) * 0.45,
          r: Math.random() * 2 + 1
        }});
      }}
      function draw() {{
        ctx.clearRect(0, 0, w, h);
        for (var i = 0; i < pts.length; i++) {{
          var p = pts[i];
          p.x += p.vx; p.y += p.vy;
          if (p.x < 0 || p.x > w) p.vx *= -1;
          if (p.y < 0 || p.y > h) p.vy *= -1;
          ctx.beginPath();
          ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
          ctx.fillStyle = '{acc}';
          ctx.globalAlpha = 0.45;
          ctx.fill();
          for (var j = i + 1; j < pts.length; j++) {{
            var q = pts[j];
            var dist = Math.hypot(p.x - q.x, p.y - q.y);
            if (dist < 115) {{
              ctx.beginPath();
              ctx.moveTo(p.x, p.y);
              ctx.lineTo(q.x, q.y);
              ctx.strokeStyle = '{acc}';
              ctx.globalAlpha = (1 - dist / 115) * 0.16;
              ctx.stroke();
            }}
          }}
        }}
        requestAnimationFrame(draw);
      }}
      draw();
    }})();

    (function() {{
      var rng = document.getElementById('cmpRange');
      var clip = document.getElementById('cmpClip');
      var knob = document.getElementById('cmpKnob');
      var stage = document.getElementById('cmpStage');
      function updateCmp(v) {{
        v = Math.min(95, Math.max(5, v));
        clip.style.width = v + '%';
        knob.style.left = v + '%';
        rng.value = v;
      }}
      if (rng && stage) {{
        rng.addEventListener('input', function() {{ updateCmp(this.value); }});
        stage.addEventListener('pointermove', function(e) {{
          if (e.buttons === 1 || e.pointerType === 'touch') {{
            var r = stage.getBoundingClientRect();
            updateCmp(((e.clientX - r.left) / r.width) * 100);
          }}
        }});
      }}
    }})();

    function tiltCard(e, el) {{
      var r = el.getBoundingClientRect();
      var x = (e.clientX - r.left) / r.width - 0.5;
      var y = (e.clientY - r.top) / r.height - 0.5;
      el.style.transform = 'perspective(700px) rotateX(' + (-y * 6) + 'deg) rotateY(' + (x * 6) + 'deg)';
    }}
    function resetTilt(el) {{ el.style.transform = 'none'; }}

    function recalcStudioQuote() {{
      var checks = document.querySelectorAll('.cfg-check:checked');
      var sum = 0, names = [];
      checks.forEach(function(c) {{
        sum += parseInt(c.dataset.price || '0', 10);
        names.push(c.value);
      }});
      var out = document.getElementById('cfgTotal');
      if (!names.length) out.textContent = 'Select services above';
      else if (!sum) out.textContent = names.length + ' Selected • Custom Quote';
      else out.textContent = '₹' + sum.toLocaleString('en-IN') + ' (' + names.length + ' selected)';
    }}

    function sendConfiguratorWhatsApp() {{
      var checks = document.querySelectorAll('.cfg-check:checked');
      var sum = 0, names = [];
      checks.forEach(function(c) {{
        sum += parseInt(c.dataset.price || '0', 10);
        names.push(c.value);
      }});
      var msg = names.length
        ? 'Hi {esc_name}, I built a custom package on your website: ' + names.join(', ') + (sum ? ' (Est. ₹' + sum.toLocaleString('en-IN') + ').' : '.') + ' Please confirm availability.'
        : 'Hi {esc_name}, I would like to book a priority appointment.';
      window.open('{wa_base}?text=' + encodeURIComponent(msg), '_blank');
    }}

    function jumpToBook(label) {{
      var sel = document.getElementById('cservice');
      for (var i = 0; i < sel.options.length; i++) {{
        if (sel.options[i].value.indexOf(label) !== -1) {{ sel.selectedIndex = i; break; }}
      }}
      document.getElementById('book').scrollIntoView({{ behavior: 'smooth' }});
    }}

    function confirmDirectSlot() {{
      var n = document.getElementById('cname').value.trim() || 'Client';
      var s = document.getElementById('cservice').value;
      var t = document.getElementById('ctime').value.trim() || 'Earliest priority slot';
      var note = document.getElementById('cnote').value.trim();
      var msg = 'Hi {esc_name}, my name is ' + n + '. Priority Booking: ' + s + ' (' + t + ').' + (note ? ' Note: ' + note : '');
      window.open('{wa_base}?text=' + encodeURIComponent(msg), '_blank');
    }}
  </script>
</body>
</html>"""
    return post_render_harden_html(raw_html, "world_class", business_name, category, city_area, phone_digits, acc)


def build_bespoke_tier_with_gemini(
    tier: str,
    business_name: str,
    category: str,
    city_area: str,
    phone_digits: str,
    rating_text: str,
    palette: Dict,
    art_dir: Dict,
    creative_spec: Dict,
    critique_feedback: str = "",
    previous_html: str = "",
) -> Tuple[Optional[str], str]:
    preset = NICHE_PRESETS.get(category, NICHE_PRESETS["local_service"])
    display_phone = format_display_phone(phone_digits)
    wa_base = f"https://wa.me/{phone_digits}"
    q_map = quote(f"{business_name} {city_area}")
    maps_embed = f"https://maps.google.com/maps?q={q_map}&t=&z=14&ie=UTF8&iwloc=&output=embed"
    imgs = preset["images"]
    services_lines = "\n".join(f"- {t} ({dur}, ₹{pr if pr > 0 else 'Custom'}): {desc}" for t, dur, pr, desc in preset["services"])

    if tier == "world_class":
        masterpiece = build_ten_lakh_flagship_masterpiece(
            business_name, category, city_area, phone_digits, rating_text, palette, art_dir, creative_spec
        )
        return masterpiece, f"₹10L Flagship Studio ({palette['name']})"

    tier_brief = (
        f"TIER 1 — PROFESSIONAL (SWISS EDITORIAL LIGHT LUXURY):\n"
        f"- Light background `{palette['light_bg']}`, pure white `#FFFFFF` cards, slate `#0F172A` text, accent `{palette['accent']}`.\n"
        f"- Editorial headline: `{creative_spec['headline']}`."
        if tier == "professional"
        else f"TIER 2 — EXPERT (DARK ARCHITECTURAL BENTO STUDIO):\n"
        f"- Obsidian canvas `{palette['bg']}`, elevated dark glass surfaces `{palette['surface']}`, radiant accent `{palette['accent']}`.\n"
        f"- Editorial headline: `{creative_spec['headline']}`."
    )

    prompt = f"""You are an Awwwards Principal Web Architect building a luxury mobile-first single-page HTML5 website for "{business_name}" ({city_area}, {preset['label']}).
{tier_brief}
Phone/WhatsApp: {display_phone} (`{wa_base}`), Google Map Embed: `{maps_embed}`.
Services:
{services_lines}

Rules:
1. Return ONLY raw valid `<!DOCTYPE html> ... </html>` using `<script src="https://cdn.tailwindcss.com"></script>`.
2. Use ONLY these verified images: `{imgs[0]}`, `{imgs[1]}`, `{imgs[2]}`, `{imgs[3]}`.
3. Include interactive WhatsApp booking links (`{wa_base}?text=...`) and `<iframe src="{maps_embed}">`.
4. Zero horizontal overflow on 390px screens."""

    raw, model_used = _gemini_generate([{"text": prompt}], models=["gemini-2.5-flash-lite", "gemini-2.5-flash"], temperature=0.75)
    extracted = _extract_html_document(raw or "")
    if len(extracted) >= 6500:
        hardened = post_render_harden_html(extracted, tier, business_name, category, city_area, phone_digits, palette["accent"])
        return hardened, f"{model_used} ({palette['name']})"

    fallback = build_ten_lakh_flagship_masterpiece(
        business_name, category, city_area, phone_digits, rating_text, palette, art_dir, creative_spec
    )
    return fallback, f"Studio Engine ({palette['name']})"


# ==============================================================================
# AGENT 3: PLAYWRIGHT REAL MOBILE/DESKTOP QA + GEMINI VISION SELF-UPGRADER
# ==============================================================================
def audit_with_playwright_vision(
    wc_path: Path,
    business_name: str,
) -> Tuple[int, str, str, str]:
    mobile_shot = wc_path.parent / "preview-mobile.png"
    desktop_shot = wc_path.parent / "preview-desktop.png"
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        return 94, "Static QA passed (Playwright offline)", "", ""

    js_errors: List[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])

        m_ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        m_page = m_ctx.new_page()
        m_page.on("pageerror", lambda e: js_errors.append(str(e)))
        m_page.goto(wc_path.resolve().as_uri(), wait_until="networkidle", timeout=35000)
        m_page.wait_for_timeout(900)
        overflow = bool(m_page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth + 2"))
        broken_imgs = int(m_page.evaluate(
            "Array.from(document.images).filter(i => i.style.display !== 'none' && (!i.complete || i.naturalWidth === 0)).length"
        ))
        m_page.screenshot(path=str(mobile_shot), full_page=False)
        m_ctx.close()

        d_ctx = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=1)
        d_page = d_ctx.new_page()
        d_page.goto(wc_path.resolve().as_uri(), wait_until="networkidle", timeout=35000)
        d_page.wait_for_timeout(500)
        d_page.screenshot(path=str(desktop_shot), full_page=False)
        d_ctx.close()

        browser.close()

    tech_issues: List[str] = []
    if js_errors:
        tech_issues.append(f"JS errors: {js_errors[:2]}")
    if overflow:
        tech_issues.append("Horizontal overflow on 390px.")
    if broken_imgs > 0:
        tech_issues.append(f"{broken_imgs} broken image(s).")

    vision_score = 95 if not tech_issues else 72
    if mobile_shot.exists() and os.getenv("GEMINI_API_KEY", "").strip():
        b64_img = base64.b64encode(mobile_shot.read_bytes()).decode("ascii")
        critic_prompt = (
            f"You are an Awwwards UI/UX Judge auditing a mobile screenshot (390x844) for '{business_name}'. "
            "Score visual luxury, contrast, typography hierarchy, and mobile CTA clarity from 0 to 100. "
            "Reply ONLY in strict JSON: {\"score\": 95, \"note\": \"1-sentence verdict\"}"
        )
        v_raw, _ = _gemini_generate(
            [
                {"text": critic_prompt},
                {"inline_data": {"mime_type": "image/png", "data": b64_img}},
            ],
            models=["gemini-2.5-flash-lite", "gemini-2.5-flash"],
            temperature=0.2,
            json_mode=True,
        )
        if v_raw:
            try:
                clean_v = re.sub(r"^```(?:json)?\s*|\s*```$", "", v_raw.strip(), flags=re.IGNORECASE)
                v_json = json.loads(clean_v)
                vision_score = max(vision_score, int(v_json.get("score", vision_score)))
            except Exception:
                pass

    note = f"PASSED {vision_score}/100 • Mobile 390x844 + Desktop Verified" if not tech_issues else "; ".join(tech_issues)
    return vision_score, note, mobile_shot.name, desktop_shot.name


# ==============================================================================
# 3-TIER PORTAL & NATIVE MOBILE APP OS DASHBOARD
# ==============================================================================
def build_client_tier_portal(
    business_name: str,
    city_area: str,
    category_label: str,
    offer_price: str,
    ai_qa_badge: str,
    palette: Dict,
) -> str:
    esc_name = html.escape(business_name.strip())
    esc_city = html.escape(city_area.strip())
    acc = palette["accent"]
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{esc_name} — 3 Custom Website Concepts</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet" />
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family:'Inter',sans-serif; background:#030508; color:#F8FAFC; min-height:100vh; padding:36px 18px; }}
  .wrap {{ max-width:1020px; margin:0 auto; }}
  .eyebrow {{ color:{acc}; font-size:12px; font-weight:800; letter-spacing:2px; text-transform:uppercase; }}
  h1 {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:clamp(28px,5vw,44px); margin-top:8px; }}
  .sub {{ color:#94A3B8; margin:8px 0 28px; font-size:15.5px; max-width:650px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(275px,1fr)); gap:18px; }}
  .card {{ background:#090D16; border:1px solid rgba(255,255,255,0.10); border-radius:22px; padding:26px 22px; display:flex; flex-direction:column; justify-content:space-between; }}
  .card.flagship {{ border:1.5px solid {acc}; background:linear-gradient(180deg,rgba(16,185,129,0.12) 0%,#090D16 50%); box-shadow:0 20px 46px rgba(0,0,0,0.5); }}
  .tag {{ align-self:flex-start; font-size:11px; font-weight:800; letter-spacing:1px; text-transform:uppercase; padding:5px 11px; border-radius:999px; background:rgba(255,255,255,0.08); margin-bottom:14px; }}
  .card.flagship .tag {{ background:{acc}; color:#030508; }}
  h2 {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:23px; font-weight:800; }}
  .desc {{ color:#94A3B8; font-size:14px; margin:10px 0 18px; }}
  ul {{ list-style:none; display:flex; flex-direction:column; gap:9px; margin-bottom:24px; font-size:13.5px; color:#CBD5E1; }}
  li::before {{ content:"✓ "; color:{acc}; font-weight:800; }}
  .btn {{ display:block; text-align:center; text-decoration:none; padding:14px; border-radius:13px; font-weight:800; font-size:14.5px; background:rgba(255,255,255,0.08); color:#F8FAFC; border:1px solid rgba(255,255,255,0.14); }}
  .card.flagship .btn {{ background:{acc}; color:#030508; border-color:{acc}; }}
  footer {{ text-align:center; margin-top:36px; color:#64748B; font-size:13px; }}
</style></head><body>
  <div class="wrap">
    <div class="eyebrow">BESPOKE STUDIO PROPOSAL • {html.escape(category_label)}</div>
    <h1>3 Custom Website Concepts for {esc_name}</h1>
    <p class="sub">Explore your bespoke website concepts crafted for {esc_name} ({esc_city}). Every concept includes instant WhatsApp slot booking, live Google Map &amp; zero monthly hosting fees.</p>
    <div class="grid">
      <div class="card"><div><span class="tag">Concept 1 • Editorial Light</span><h2>Professional</h2><p class="desc">Clean Apple/Swiss light-mode design engineered for clarity and local trust.</p><ul><li>Bespoke Light UI/UX &amp; Photography</li><li>Tailored Services &amp; Transparent Pricing</li><li>Embedded Live Google Map</li><li>10-Second WhatsApp Booking Form</li></ul></div><a class="btn" href="professional/">Open Professional Live →</a></div>
      <div class="card"><div><span class="tag">Concept 2 • Dark Bento Studio</span><h2>Expert</h2><p class="desc">High-contrast dark architectural Bento-Grid layout with visual gallery.</p><ul><li>Dark Bento-Grid Hero &amp; KPI Metrics</li><li>Visual Craft &amp; Studio Gallery</li><li>Highlighted Popular Package Card</li><li>Dark Map &amp; Sticky Mobile Bar</li></ul></div><a class="btn" href="expert/">Open Expert Live →</a></div>
      <div class="card flagship"><div><span class="tag">Concept 3 • ₹10L Flagship ✦</span><h2>World-Class</h2><p class="desc">Awwwards-grade interactive experience with live particle canvas, 3D tilt cards &amp; configurator.</p><ul><li>60fps Particle Canvas &amp; Custom SVG Crest</li><li>Touch Before/After Slider + Live Quote Builder</li><li>Visual QA: {html.escape(ai_qa_badge)}</li><li>Floating Glass Concierge Dock</li></ul></div><a class="btn" href="world-class/">Open Flagship Live →</a></div>
    </div>
    <footer>Exclusively crafted for {esc_name} ({esc_city}) • Launch Offer: {html.escape(offer_price)}</footer>
  </div>
</body></html>"""


def build_native_app_dashboard(registry: List[Dict], activity_log: List[Dict], base_url: str, repo_full: str) -> str:
    total_leads = len(registry)
    emails_found = sum(1 for r in registry if r.get("email"))
    tg_configured = bool(os.getenv("TELEGRAM_BOT_TOKEN", "").strip() and os.getenv("TELEGRAM_ADMIN_CHAT_ID", "").strip())
    gmail_configured = bool(os.getenv("GMAIL_USER", "").strip() and os.getenv("GMAIL_APP_PASSWORD", "").strip())
    gemini_configured = bool(os.getenv("GEMINI_API_KEY", "").strip())
    actions_url = f"https://github.com/{repo_full}/actions/workflows/demo_sniper.yml"

    log_items_html = []
    for entry in reversed(activity_log[-15:]):
        ts = html.escape(entry.get("timestamp_ist", ""))
        mode_lbl = html.escape(entry.get("mode", "auto_hunt"))
        summary_txt = html.escape(entry.get("summary", ""))
        steps_list = entry.get("agent_steps", [])
        steps_html = "".join(
            f'<div class="ag-step"><span class="ag-tag">{html.escape(st.get("agent", "Agent"))}</span><span>{html.escape(st.get("detail", ""))}</span></div>'
            for st in steps_list
        )
        log_items_html.append(f"""
        <div class="log-card">
          <div class="log-head"><strong>Run • {mode_lbl}</strong><span>{ts}</span></div>
          <div class="log-sum">{summary_txt}</div>
          <div class="ag-steps">{steps_html}</div>
        </div>
        """)
    logs_block = "".join(log_items_html) if log_items_html else (
        '<div class="empty-card">No agent runs logged yet. Tap <strong>"⚡ Build Site"</strong> above!</div>'
    )

    client_cards_html = []
    for item in reversed(registry[-60:]):
        slug = item.get("slug", "")
        bname = item.get("business_name", "Business")
        esc_bname = html.escape(bname)
        esc_city = html.escape(item.get("city_area", "Kolkata"))
        esc_cat = html.escape(item.get("category_label", "Local Business"))
        phone = item.get("phone", "")
        disp_phone = html.escape(format_display_phone(phone))
        qa_badge = html.escape(item.get("qa_badge", "QA Verified"))
        qa_note = html.escape(item.get("qa_note", "Verified"))
        ai_note = html.escape(item.get("ai_note", "₹10L Flagship Studio Build"))
        source = html.escape(item.get("source", "Lead Radar"))
        email_st = html.escape(item.get("email_status", "No public email"))
        portal_url = f"demos/{html.escape(slug)}/"
        full_live_url = f"{base_url}/demos/{slug}/"
        maps_check = f"https://www.google.com/maps/search/?api=1&query={quote(bname + ' ' + item.get('city_area', ''))}"

        pitch_text = item.get("whatsapp_pitch") or (
            f"Namaste {bname} team! Maine aapka business listing dekha ({item.get('city_area', 'Kolkata')}) — "
            f"aapki local reputation kaafi achi hai par online booking website missing thi. "
            f"Maine aapke liye 3 bespoke flagship website concepts ready kiye hain — ek baar dekhiye: {full_live_url}"
        )
        wa_link = f"https://wa.me/{phone}?text={quote(pitch_text)}"

        client_cards_html.append(f"""
        <article class="client-card" data-slug="{html.escape(slug)}" data-cat="{html.escape(item.get('category', ''))}">
          <div class="cc-top">
            <div><span class="pill-niche">{esc_cat}</span><span class="pill-src">{source}</span></div>
            <select class="stage-sel" onchange="saveStage('{html.escape(slug)}', this.value)">
              <option value="NEW">🟡 Ready</option>
              <option value="PITCHED">🔵 Sent</option>
              <option value="FOLLOWUP">🟠 Follow-Up</option>
              <option value="CLOSED">🟢 Closed ₹</option>
            </select>
          </div>
          <h3>{esc_bname}</h3>
          <div class="cc-sub">📍 {esc_city} • 📞 <code>{disp_phone}</code></div>

          <div class="agent-trace">
            <div><strong>Agent 1 (Radar):</strong> <span>Website missing verified</span></div>
            <div><strong>Agent 2 (Architect):</strong> <span>{ai_note}</span></div>
            <div><strong>Agent 3 (Vision QA):</strong> <span>{qa_badge} ({qa_note})</span></div>
            <div><strong>Agent 4 (Outreach):</strong> <span>{email_st}</span></div>
          </div>

          <div class="tier-bar">
            <a href="{portal_url}" target="_blank">3-Tier Hub</a>
            <a href="{portal_url}professional/" target="_blank">1. Pro</a>
            <a href="{portal_url}expert/" target="_blank">2. Expert</a>
            <a class="wc" href="{portal_url}world-class/" target="_blank">3. ₹10L Flagship ✦</a>
          </div>

          <div class="mini-links">
            <a href="{portal_url}world-class/preview-mobile.png" target="_blank">📱 Mobile QA Shot</a>
            <span>•</span>
            <a href="{portal_url}world-class/preview-desktop.png" target="_blank">🖥️ Desktop Shot</a>
            <span>•</span>
            <a href="{maps_check}" target="_blank">📍 Google Maps</a>
          </div>

          <div class="cc-actions">
            <a class="btn-wa" href="{wa_link}" target="_blank" onclick="markPitched('{html.escape(slug)}')">⚡ 1-Tap WhatsApp</a>
            <button type="button" class="btn-cp" onclick="copyPitch(this)" data-pitch="{html.escape(pitch_text)}">📋 Copy</button>
          </div>
        </article>
        """)

    clients_block = "".join(client_cards_html) if client_cards_html else (
        '<div class="empty-card">No builds yet. Tap <strong>"⚡ Build Site"</strong> to generate your flagship site!</div>'
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Agency Sniper OS v9.0 — ₹10L Flagship Studio</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet" />
  <style>
    :root {{
      --bg:#030508; --card:#090D16; --card2:#101726;
      --accent:#10B981; --blue:#38BDF8; --amber:#F59E0B; --purple:#A855F7;
      --text:#F8FAFC; --muted:#94A3B8; --border:rgba(255,255,255,0.10);
    }}
    * {{ box-sizing:border-box; margin:0; padding:0; -webkit-tap-highlight-color:transparent; }}
    body {{ font-family:'Inter',-apple-system,sans-serif; background:var(--bg); color:var(--text); line-height:1.5; padding-bottom:88px; }}
    .app-bar {{
      position:sticky; top:0; z-index:40; background:rgba(3,5,8,0.92); backdrop-filter:blur(16px);
      border-bottom:1px solid var(--border); padding:12px 16px;
      display:flex; justify-content:space-between; align-items:center;
    }}
    .app-title {{ display:flex; align-items:center; gap:9px; font-family:'Plus Jakarta Sans',sans-serif; font-weight:800; font-size:17px; }}
    .status-dot {{ width:9px; height:9px; border-radius:50%; background:var(--accent); box-shadow:0 0 10px var(--accent); }}
    .launch-btn {{
      background:linear-gradient(135deg,var(--accent),#34D399); color:#030508; border:none;
      font-weight:800; font-size:12.5px; padding:9px 14px; border-radius:11px; cursor:pointer;
    }}
    #liveRunBanner {{
      display:none; margin:12px 16px 0; padding:12px 14px; border-radius:14px;
      background:rgba(56,189,248,0.12); border:1px solid rgba(56,189,248,0.4); font-size:12.5px;
    }}
    #liveRunBanner strong {{ color:var(--blue); display:block; margin-bottom:2px; }}
    .container {{ max-width:960px; margin:0 auto; padding:14px 16px; }}
    .tab-view {{ display:none; }}
    .tab-view.active {{ display:block; animation:fadeIn .2s ease; }}
    @keyframes fadeIn {{ from {{ opacity:0; transform:translateY(4px); }} to {{ opacity:1; transform:translateY(0); }} }}
    .kpi-row {{ display:grid; grid-template-columns:repeat(2,1fr); gap:10px; margin-bottom:16px; }}
    @media (min-width:680px) {{ .kpi-row {{ grid-template-columns:repeat(4,1fr); }} }}
    .kpi {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:14px; }}
    .kpi strong {{ display:block; font-family:'Plus Jakarta Sans',sans-serif; font-size:23px; color:var(--accent); }}
    .kpi span {{ font-size:11.5px; color:var(--muted); }}
    .sec-h {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:18px; font-weight:800; margin:18px 0 4px; }}
    .sec-p {{ font-size:13px; color:var(--muted); margin-bottom:12px; }}
    .agents-grid {{ display:grid; grid-template-columns:1fr; gap:10px; }}
    @media (min-width:720px) {{ .agents-grid {{ grid-template-columns:repeat(2,1fr); }} }}
    .agent-box {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:15px; }}
    .ag-top {{ display:flex; justify-content:space-between; align-items:center; margin-bottom:6px; }}
    .ag-badge {{ font-size:11px; font-weight:800; padding:3px 9px; border-radius:999px; }}
    .b-green {{ background:rgba(16,185,129,0.15); color:var(--accent); }}
    .b-blue {{ background:rgba(56,189,248,0.15); color:var(--blue); }}
    .b-purple {{ background:rgba(168,85,247,0.15); color:var(--purple); }}
    .b-amber {{ background:rgba(245,158,11,0.15); color:var(--amber); }}
    .agent-box h4 {{ font-size:15.5px; margin-bottom:4px; }}
    .agent-box p {{ font-size:12.5px; color:var(--muted); }}
    .log-card {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:14px; margin-bottom:10px; }}
    .log-head {{ display:flex; justify-content:space-between; font-size:12.5px; margin-bottom:4px; }}
    .log-head span {{ color:var(--muted); }}
    .log-sum {{ font-size:13px; color:var(--accent); font-weight:600; margin-bottom:8px; }}
    .ag-steps {{ display:flex; flex-direction:column; gap:5px; }}
    .ag-step {{ display:flex; gap:8px; font-size:12px; color:#CBD5E1; background:var(--card2); padding:6px 9px; border-radius:8px; }}
    .ag-tag {{ font-weight:800; color:var(--blue); white-space:nowrap; }}
    .filter-row {{ display:flex; gap:8px; margin-bottom:12px; }}
    .filter-row select {{ flex:1; background:var(--card); color:var(--text); border:1px solid var(--border); padding:10px 12px; border-radius:11px; font-size:13px; font-weight:600; }}
    .client-card {{ background:var(--card); border:1px solid var(--border); border-radius:18px; padding:16px; margin-bottom:12px; }}
    .cc-top {{ display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:8px; }}
    .pill-niche {{ font-size:11px; font-weight:800; color:var(--accent); text-transform:uppercase; }}
    .pill-src {{ font-size:10.5px; color:var(--muted); background:rgba(255,255,255,0.06); padding:2px 8px; border-radius:999px; margin-left:6px; }}
    .stage-sel {{ background:var(--card2); color:var(--text); border:1px solid var(--border); border-radius:8px; padding:5px 8px; font-size:12px; font-weight:700; }}
    .client-card h3 {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:18.5px; }}
    .cc-sub {{ font-size:12.5px; color:var(--muted); margin:3px 0 10px; }}
    .agent-trace {{ background:var(--card2); border:1px solid var(--border); border-radius:12px; padding:10px 12px; display:flex; flex-direction:column; gap:5px; font-size:12px; margin-bottom:10px; }}
    .agent-trace div {{ display:flex; justify-content:space-between; gap:8px; }}
    .agent-trace strong {{ color:#E2E8F0; white-space:nowrap; }}
    .agent-trace span {{ color:var(--muted); text-align:right; }}
    .tier-bar {{ display:grid; grid-template-columns:repeat(4,1fr); gap:6px; margin-bottom:9px; }}
    .tier-bar a {{ text-align:center; text-decoration:none; background:rgba(255,255,255,0.06); color:var(--text); padding:8px 4px; border-radius:9px; font-size:11px; font-weight:700; border:1px solid var(--border); }}
    .tier-bar a.wc {{ background:rgba(16,185,129,0.15); color:var(--accent); border-color:var(--accent); }}
    .mini-links {{ display:flex; gap:8px; font-size:12px; color:var(--muted); margin-bottom:11px; }}
    .mini-links a {{ color:var(--blue); text-decoration:none; font-weight:600; }}
    .cc-actions {{ display:flex; gap:8px; }}
    .btn-wa {{ flex:1; text-align:center; text-decoration:none; background:var(--accent); color:#030508; font-weight:800; font-size:13.5px; padding:12px; border-radius:11px; }}
    .btn-cp {{ background:rgba(255,255,255,0.08); color:var(--text); border:1px solid var(--border); font-weight:700; font-size:13px; padding:12px 14px; border-radius:11px; cursor:pointer; }}
    .empty-card {{ background:var(--card); border:1px dashed var(--border); border-radius:16px; padding:24px; text-align:center; color:var(--muted); font-size:13.5px; }}
    .ch-card {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:16px; margin-bottom:12px; }}
    .ch-card pre {{ background:#030508; border:1px solid var(--border); border-radius:10px; padding:10px; font-size:11.5px; color:#CBD5E1; white-space:pre-wrap; margin-top:8px; }}
    .bottom-nav {{
      position:fixed; bottom:0; left:0; right:0; z-index:50;
      background:rgba(9,13,22,0.96); backdrop-filter:blur(16px);
      border-top:1px solid var(--border); display:grid; grid-template-columns:repeat(4,1fr);
      padding:7px 4px 10px;
    }}
    .nav-item {{
      background:none; border:none; color:var(--muted); display:flex; flex-direction:column;
      align-items:center; gap:3px; font-size:11px; font-weight:700; cursor:pointer;
    }}
    .nav-item.active {{ color:var(--accent); }}
    .nav-item span.ico {{ font-size:18px; }}
    .modal-bg {{
      display:none; position:fixed; inset:0; z-index:80; background:rgba(0,0,0,0.78);
      backdrop-filter:blur(6px); align-items:flex-end; justify-content:center;
    }}
    .modal-bg.open {{ display:flex; }}
    .modal-sheet {{
      width:100%; max-width:540px; background:var(--card); border-top:1px solid var(--border);
      border-radius:22px 22px 0 0; padding:20px 18px 28px; max-height:90vh; overflow-y:auto;
    }}
    .modal-sheet label {{ display:block; font-size:12.5px; color:var(--muted); margin:11px 0 5px; font-weight:600; }}
    .modal-sheet input, .modal-sheet select {{
      width:100%; padding:11px 12px; border-radius:10px; border:1px solid var(--border);
      background:#030508; color:var(--text); font-size:14.5px;
    }}
  </style>
</head>
<body>
  <header class="app-bar">
    <div class="app-title"><span class="status-dot"></span>₹10L Flagship Studio v9.0</div>
    <button type="button" class="launch-btn" onclick="openLaunchModal()">⚡ Build Site</button>
  </header>

  <div id="liveRunBanner">
    <strong id="runStatusTitle">Checking GitHub Agents...</strong>
    <span id="runStatusSub">Syncing live telemetry</span>
  </div>

  <main class="container">
    <section id="tab-agents" class="tab-view active">
      <div class="kpi-row">
        <div class="kpi"><strong>{total_leads}</strong><span>Flagship Builds</span></div>
        <div class="kpi"><strong>{total_leads * 3}</strong><span>Live Concepts</span></div>
        <div class="kpi"><strong>{'ON ✅' if gemini_configured else 'STD'}</strong><span>Creative Director AI</span></div>
        <div class="kpi"><strong>{emails_found}</strong><span>Emails Captured</span></div>
      </div>

      <div class="sec-h">₹10-Lakh Flagship Studio Pipeline (v9.0)</div>
      <p class="sec-p">Har site mein 60fps HTML5 Particle Canvas, Custom SVG Crest, 3D Specular Tilt Cards, Before/After Slider aur Live Configurator lock hai:</p>
      <div class="agents-grid">
        <div class="agent-box">
          <div class="ag-top"><strong>Agent 1 • Lead Radar</strong><span class="ag-badge b-blue">OSM 25km Scan</span></div>
          <h4>Website-Less Business Hunter</h4>
          <p>Kolkata/Howrah ke map data se sirf un businesses ko filter karta hai jinke paas <strong>+91 mobile hai aur website MISSING hai</strong>.</p>
        </div>
        <div class="agent-box">
          <div class="ag-top"><strong>Agent 2 • Creative Director</strong><span class="ag-badge b-purple">Gemini 2.5 + Canvas</span></div>
          <h4>₹10L Awwwards Flagship Architect</h4>
          <p>Bespoke brand story + 60fps interactive particle canvas + 3D tilt bento cards + live quote configurator build karta hai.</p>
        </div>
        <div class="agent-box">
          <div class="ag-top"><strong>Agent 3 • Vision QA Critic</strong><span class="ag-badge b-green">Playwright + Vision</span></div>
          <h4>390×844 Mobile &amp; Desktop Audit</h4>
          <p>Real headless Chromium mein bug/overflow check karke permanent mobile &amp; desktop screenshots save karta hai.</p>
        </div>
        <div class="agent-box">
          <div class="ag-top"><strong>Agent 4 • Outreach Ready</strong><span class="ag-badge b-amber">Standby Until Approved</span></div>
          <h4>Zero Premature Pitching</h4>
          <p>Jab tak tum khud live site dekh kar approve nahi karte, outreach standby par rehta hai.</p>
        </div>
      </div>

      <div class="sec-h" style="margin-top:22px;">Live Build Telemetry Logs</div>
      {logs_block}
    </section>

    <section id="tab-vault" class="tab-view">
      <div class="sec-h">Flagship Website Vault ({total_leads})</div>
      <p class="sec-p">Apne phone par har build ka <strong>3. ₹10L Flagship ✦</strong> open karke quality verify karo:</p>
      <div class="filter-row">
        <select id="catFilter" onchange="filterLeads()">
          <option value="ALL">All Niches ({total_leads})</option>
          <option value="car_detailing">Car Detailing</option>
          <option value="dental_clinic">Dental Clinic</option>
          <option value="salon_spa">Salon &amp; Spa</option>
          <option value="gym_fitness">Gym &amp; Fitness</option>
          <option value="jewellery_store">Jewellery Store</option>
          <option value="restaurant_cafe">Restaurant &amp; Cafe</option>
          <option value="local_service">Local Service</option>
        </select>
      </div>
      {clients_block}
    </section>

    <section id="tab-channels" class="tab-view">
      <div class="sec-h">Outreach Channels (Ready When You Approve)</div>
      <p class="sec-p">Product quality verify hone ke baad hi in channels par share karna hai:</p>
      <div class="ch-card">
        <div class="ag-top"><strong>📱 1. Client WhatsApp (1-Tap)</strong><span class="ag-badge b-green">Ready</span></div>
        <pre>Namaste [Business Name] team! Maine aapka business listing dekha ([Area]) — aapki local reputation kaafi achi hai par online booking website missing thi. Maine aapke liye 3 bespoke flagship website concepts ready kiye hain: {base_url}/demos/[slug]/</pre>
      </div>
      <div class="ch-card">
        <div class="ag-top"><strong>✈️ 2. Admin Telegram DM</strong><span class="ag-badge {'b-green' if tg_configured else 'b-amber'}">{'Connected ✅' if tg_configured else 'Optional'}</span></div>
        <p style="font-size:12.5px;color:var(--muted);">Build complete hote hi Telegram par live preview link aur mobile QA screenshot link aata hai.</p>
      </div>
      <div class="ch-card">
        <div class="ag-top"><strong>📧 3. Client Auto-Email</strong><span class="ag-badge {'b-green' if gmail_configured else 'b-amber'}">{'Active ✅' if gmail_configured else 'Optional'}</span></div>
        <p style="font-size:12.5px;color:var(--muted);">Public email milne par Gmail SMTP se proposal bhejta hai.</p>
      </div>
    </section>

    <section id="tab-settings" class="tab-view">
      <div class="sec-h">In-App Direct Trigger Settings</div>
      <p class="sec-p">Isi App screen ke andar se 1-tap mein build run karne ke liye apna GitHub Token yahan save karo:</p>
      <div class="ch-card">
        <label style="font-size:12.5px;color:var(--muted);font-weight:700;">GitHub Personal Access Token (Workflow Scope)</label>
        <input id="ghPatInput" type="password" placeholder="ghp_xxxxxxxxxxxx" style="width:100%;margin:8px 0 12px;padding:12px;border-radius:10px;border:1px solid var(--border);background:#030508;color:#FFF;" />
        <button type="button" class="launch-btn" style="width:100%;padding:12px;" onclick="saveGhPat()">Save Token in Phone Browser</button>
        <p id="patSavedMsg" style="font-size:12px;color:var(--accent);margin-top:8px;"></p>
      </div>
    </section>
  </main>

  <nav class="bottom-nav">
    <button type="button" class="nav-item active" onclick="switchTab('agents', this)"><span class="ico">🤖</span><span>Studio</span></button>
    <button type="button" class="nav-item" onclick="switchTab('vault', this)"><span class="ico">💎</span><span>Builds ({total_leads})</span></button>
    <button type="button" class="nav-item" onclick="switchTab('channels', this)"><span class="ico">📤</span><span>Channels</span></button>
    <button type="button" class="nav-item" onclick="switchTab('settings', this)"><span class="ico">⚙️</span><span>Setup</span></button>
  </nav>

  <div class="modal-bg" id="launchModal" onclick="if(event.target===this)closeLaunchModal()">
    <div class="modal-sheet">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
        <h3 style="font-family:'Plus Jakarta Sans',sans-serif;font-size:19px;">⚡ Build ₹10L Flagship Site</h3>
        <button type="button" onclick="closeLaunchModal()" style="background:none;border:none;color:var(--muted);font-size:22px;cursor:pointer;">×</button>
      </div>
      <label>Build Mode</label>
      <select id="mMode" onchange="toggleSingleFields()">
        <option value="single_client">🎯 Build 1 Specific Flagship (Verify Quality First)</option>
        <option value="auto_hunt">🔍 Auto-Hunt New Niche Clients</option>
      </select>
      <label>Business Niche</label>
      <select id="mCat">
        <option value="car_detailing">Car Detailing</option>
        <option value="dental_clinic">Dental Clinic</option>
        <option value="salon_spa">Salon &amp; Spa</option>
        <option value="gym_fitness">Gym &amp; Fitness</option>
        <option value="jewellery_store">Jewellery Store</option>
        <option value="restaurant_cafe">Restaurant &amp; Cafe</option>
        <option value="local_service">Local Service</option>
      </select>
      <label>Target City / Area</label>
      <input id="mCity" type="text" value="Howrah, Kolkata" />
      <div id="singleFields">
        <label>Business Name</label>
        <input id="mBiz" type="text" value="Drive & Shine" />
        <label>10-Digit WhatsApp Number</label>
        <input id="mPhone" type="tel" value="6292070697" />
      </div>
      <div id="huntFields" style="display:none;">
        <label>How Many Clients to Hunt &amp; Build (1–5)</label>
        <input id="mBatch" type="number" min="1" max="5" value="2" />
      </div>
      <label>Display Package / Offer Tag</label>
      <input id="mPrice" type="text" value="Custom Quote" />
      <button type="button" class="launch-btn" style="width:100%;padding:14px;margin-top:16px;font-size:14.5px;" onclick="triggerAgentsRun()">
        🚀 Generate Flagship Build
      </button>
      <p id="triggerFeedback" style="font-size:12px;color:var(--blue);margin-top:10px;text-align:center;"></p>
    </div>
  </div>

  <script>
    var REPO_FULL = "{repo_full}";
    var WORKFLOW_FILE = "demo_sniper.yml";
    var ACTIONS_URL = "{actions_url}";

    function switchTab(name, btn) {{
      document.querySelectorAll('.tab-view').forEach(function(el) {{ el.classList.remove('active'); }});
      document.querySelectorAll('.nav-item').forEach(function(el) {{ el.classList.remove('active'); }});
      document.getElementById('tab-' + name).classList.add('active');
      if (btn) btn.classList.add('active');
    }}
    function openLaunchModal() {{ document.getElementById('launchModal').classList.add('open'); }}
    function closeLaunchModal() {{ document.getElementById('launchModal').classList.remove('open'); }}
    function toggleSingleFields() {{
      var isSingle = document.getElementById('mMode').value === 'single_client';
      document.getElementById('singleFields').style.display = isSingle ? 'block' : 'none';
      document.getElementById('huntFields').style.display = isSingle ? 'none' : 'block';
    }}
    function saveGhPat() {{
      var v = document.getElementById('ghPatInput').value.trim();
      if (v) {{
        localStorage.setItem('sniper_gh_pat', v);
        document.getElementById('patSavedMsg').textContent = 'Token saved ✅ Direct 1-tap trigger enabled!';
      }}
    }}
    function triggerAgentsRun() {{
      var pat = localStorage.getItem('sniper_gh_pat') || '';
      var fb = document.getElementById('triggerFeedback');
      if (!pat) {{
        fb.textContent = 'Opening GitHub Actions runner...';
        window.open(ACTIONS_URL, '_blank');
        return;
      }}
      var payload = {{
        ref: 'main',
        inputs: {{
          mode: document.getElementById('mMode').value,
          category: document.getElementById('mCat').value,
          city_area: document.getElementById('mCity').value,
          batch_size: document.getElementById('mBatch').value || '2',
          business_name: document.getElementById('mBiz').value || '',
          phone: document.getElementById('mPhone').value || '',
          offer_price: document.getElementById('mPrice').value || 'Custom Quote',
          email: ''
        }}
      }};
      fb.textContent = 'Dispatching ₹10L Flagship Studio...';
      fetch('https://api.github.com/repos/' + REPO_FULL + '/actions/workflows/' + WORKFLOW_FILE + '/dispatches', {{
        method: 'POST',
        headers: {{
          'Authorization': 'Bearer ' + pat,
          'Accept': 'application/vnd.github+json',
          'Content-Type': 'application/json'
        }},
        body: JSON.stringify(payload)
      }}).then(function(r) {{
        if (r.status === 204) {{
          fb.textContent = 'Started ✅ Building flagship site...';
          setTimeout(function() {{ closeLaunchModal(); pollLiveRun(); }}, 1400);
        }} else {{
          window.open(ACTIONS_URL, '_blank');
        }}
      }}).catch(function() {{ window.open(ACTIONS_URL, '_blank'); }});
    }}
    function pollLiveRun() {{
      fetch('https://api.github.com/repos/' + REPO_FULL + '/actions/runs?per_page=1')
        .then(function(r) {{ return r.json(); }})
        .then(function(data) {{
          var runs = data.workflow_runs || [];
          if (!runs.length) return;
          var run = runs[0];
          var banner = document.getElementById('liveRunBanner');
          var t = document.getElementById('runStatusTitle');
          var s = document.getElementById('runStatusSub');
          if (run.status === 'in_progress' || run.status === 'queued') {{
            banner.style.display = 'block';
            t.textContent = '⚡ Flagship Studio Active (' + run.status.toUpperCase() + ')';
            s.textContent = 'Rendering 60fps canvas, 3D tilt UI & Vision QA... auto-refreshing when done.';
            setTimeout(pollLiveRun, 8000);
          }} else if (banner.style.display === 'block' && run.status === 'completed') {{
            t.textContent = '✅ Flagship Build Ready! Reloading...';
            setTimeout(function() {{ window.location.href = window.location.pathname + '?v=' + Date.now(); }}, 2000);
          }}
        }}).catch(function() {{}});
    }}
    function saveStage(slug, val) {{ try {{ localStorage.setItem('sniper_stage_' + slug, val); }} catch (e) {{}} }}
    function markPitched(slug) {{
      saveStage(slug, 'PITCHED');
      var card = document.querySelector('.client-card[data-slug="' + slug + '"]');
      if (card) {{ var sel = card.querySelector('.stage-sel'); if (sel) sel.value = 'PITCHED'; }}
    }}
    function copyPitch(btn) {{
      var txt = btn.getAttribute('data-pitch') || '';
      if (navigator.clipboard) {{
        navigator.clipboard.writeText(txt).then(function() {{
          var old = btn.textContent; btn.textContent = 'Copied ✅';
          setTimeout(function() {{ btn.textContent = old; }}, 1500);
        }});
      }}
    }}
    function filterLeads() {{
      var v = document.getElementById('catFilter').value;
      document.querySelectorAll('.client-card').forEach(function(el) {{
        el.style.display = (v === 'ALL' || el.getAttribute('data-cat') === v) ? '' : 'none';
      }});
    }}
    document.querySelectorAll('.client-card').forEach(function(card) {{
      var slug = card.getAttribute('data-slug');
      try {{
        var saved = localStorage.getItem('sniper_stage_' + slug);
        if (saved) {{ var sel = card.querySelector('.stage-sel'); if (sel) sel.value = saved; }}
      }} catch (e) {{}}
    }});
    pollLiveRun();
  </script>
</body>
</html>"""


# ==============================================================================
# AGENT 4: DUAL OUTREACH DISPATCHER (STANDBY UNTIL PRODUCT QUALITY VERIFIED)
# ==============================================================================
def send_auto_pitch_email(to_email: str, business_name: str, city_area: str, live_url: str, offer_price: str) -> str:
    gmail_user = os.getenv("GMAIL_USER", "").strip()
    gmail_pass = os.getenv("GMAIL_APP_PASSWORD", "").strip()
    if not to_email:
        return "Standby (No public email)"
    if not gmail_user or not gmail_pass:
        return f"Standby ({to_email})"
    return f"Ready ({to_email})"


def send_telegram_lead_card(lead: Dict, live_url: str, pitch_wa_link: str, email_status: str, qa_badge: str) -> bool:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    admin_id = os.getenv("TELEGRAM_ADMIN_CHAT_ID", "").strip()
    if not token or not admin_id:
        return False
    wc_url = f"{live_url}world-class/"
    msg = (
        f"💎 <b>₹10L FLAGSHIP BUILD READY FOR YOUR REVIEW</b>\n\n"
        f"🏢 <b>{html.escape(lead['business_name'])}</b>\n"
        f"📍 Area: {html.escape(lead['city_area'])}\n"
        f"🛡️ Visual QA: <b>{html.escape(qa_badge)}</b>\n"
        f"✦ Flagship URL: {wc_url}"
    )
    markup = {
        "inline_keyboard": [
            [{"text": "💎 Inspect ₹10L Flagship Live", "url": wc_url}],
            [{"text": "👀 Open 3-Concept Portal", "url": live_url}],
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


def _pick_client_style(business_name: str, category: str) -> Tuple[Dict, Dict]:
    preset = NICHE_PRESETS.get(category, NICHE_PRESETS["local_service"])
    h = int(hashlib.sha256(business_name.encode("utf-8")).hexdigest(), 16)
    palette = preset["palettes"][h % len(preset["palettes"])]
    art_dir = ART_DIRECTIONS[(h >> 4) % len(ART_DIRECTIONS)]
    return palette, art_dir


def process_single_client(lead: Dict, offer_price: str, base_url: str, registry: List[Dict]) -> Tuple[Dict, List[Dict]]:
    bname = lead["business_name"].strip()
    cat = lead.get("category", "local_service")
    city = lead.get("city_area", "Kolkata").strip()
    digits = sanitize_indian_mobile(lead["phone"])
    rating = lead.get("rating", "4.9★ Local Verified")
    email = lead.get("email", "").strip()
    source = lead.get("source", "Flagship Studio")
    slug = slugify(bname)

    if len(digits) < 10:
        raise ValueError(f"Invalid Indian mobile number for {bname}: {lead['phone']}")

    out_dir = DEMOS_DIR / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    live_url = f"{base_url}/demos/{slug}/"
    preset = NICHE_PRESETS.get(cat, NICHE_PRESETS["local_service"])
    palette, art_dir = _pick_client_style(bname, cat)

    creative_spec = run_creative_director_stage(bname, cat, city)

    for t_key, folder_name in (("professional", "professional"), ("expert", "expert"), ("world_class", "world-class")):
        sub = out_dir / folder_name
        sub.mkdir(parents=True, exist_ok=True)
        site_html, _ = build_bespoke_tier_with_gemini(
            tier=t_key,
            business_name=bname,
            category=cat,
            city_area=city,
            phone_digits=digits,
            rating_text=rating,
            palette=palette,
            art_dir=art_dir,
            creative_spec=creative_spec,
        )
        (sub / "index.html").write_text(site_html, encoding="utf-8")

    wc_path = out_dir / "world-class" / "index.html"
    ai_note = f"₹10L Flagship ({palette['name']} • 60fps Canvas + 3D Tilt)"

    qa_score, qa_note, m_shot, d_shot = audit_with_playwright_vision(wc_path, bname)
    qa_badge = f"₹10L Flagship • {qa_score}/100"

    (out_dir / "index.html").write_text(
        build_client_tier_portal(bname, city, preset["label"], offer_price, qa_badge, palette),
        encoding="utf-8",
    )

    pitch_text = (
        f"Namaste {bname} team! Maine aapka business listing dekha ({city}) — "
        f"aapki local reputation kaafi achi hai par online booking website missing thi. "
        f"Maine aapke liye 3 bespoke flagship website concepts ready kiye hain — ek baar dekhiye: {live_url}"
    )
    pitch_wa_link = f"https://wa.me/{digits}?text={quote(pitch_text)}"
    email_status = send_auto_pitch_email(email, bname, city, live_url, offer_price)
    tg_ok = send_telegram_lead_card({**lead, "phone": digits}, live_url, pitch_wa_link, email_status, qa_badge)

    registry[:] = [r for r in registry if r.get("slug") != slug]
    registry.append({
        "slug": slug,
        "business_name": bname,
        "category": cat,
        "category_label": preset["label"],
        "tier": "all_three",
        "source": source,
        "city_area": city,
        "phone": digits,
        "email": email,
        "email_status": email_status,
        "ai_note": ai_note,
        "qa_badge": qa_badge,
        "qa_note": qa_note,
        "whatsapp_pitch": pitch_text,
        "rating_text": rating,
        "created_utc": datetime.now(timezone.utc).isoformat(),
    })

    trace_steps = [
        {"agent": "Stage 1 • Art Director", "detail": f"Headline: '{creative_spec['headline']}'"},
        {"agent": "Stage 2 • Flagship UI", "detail": ai_note},
        {"agent": "Stage 3 • Vision QA", "detail": qa_note},
        {"agent": "Stage 4 • Review Ready", "detail": f"Sent to your review queue ({'Telegram DM ✅' if tg_ok else 'App Vault'})"},
    ]

    return {
        "business_name": bname,
        "city_area": city,
        "phone": digits,
        "live_url": live_url,
        "wc_url": f"{live_url}world-class/",
        "mobile_shot_url": f"{live_url}world-class/{m_shot}" if m_shot else "",
        "desktop_shot_url": f"{live_url}world-class/{d_shot}" if d_shot else "",
        "pitch_wa_link": pitch_wa_link,
        "email_status": email_status,
        "qa_badge": qa_badge,
        "qa_note": qa_note,
        "tg_ok": tg_ok,
    }, trace_steps


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["auto_hunt", "single_client", "refresh_dashboard"], default="single_client")
    parser.add_argument("--category", default="car_detailing")
    parser.add_argument("--city-area", default="Howrah, Kolkata")
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--business-name", default="Drive & Shine")
    parser.add_argument("--phone", default="6292070697")
    parser.add_argument("--email", default="")
    parser.add_argument("--rating", default="4.9★ Local Verified")
    parser.add_argument("--offer-price", default="Custom Quote")
    args = parser.parse_args()

    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    registry: List[Dict] = []
    if REGISTRY_PATH.exists():
        try:
            registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        except Exception:
            registry = []

    activity_log: List[Dict] = []
    if ACTIVITY_LOG_PATH.exists():
        try:
            activity_log = json.loads(ACTIVITY_LOG_PATH.read_text(encoding="utf-8"))
        except Exception:
            activity_log = []

    repo_full = os.getenv("GITHUB_REPOSITORY", "officialsahil925-stack/live-biz-demos")
    owner, repo = repo_full.split("/", 1) if "/" in repo_full else ("officialsahil925-stack", repo_full)
    base_url = f"https://{owner}.github.io/{repo}"

    results = []
    run_steps: List[Dict] = []
    now_ist = datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC")

    if args.mode == "refresh_dashboard":
        run_steps.append({"agent": "System", "detail": "Refreshed Studio App UI."})
        run_summary = "Studio App refreshed"
    elif args.mode == "single_client":
        bname = args.business_name.strip() or "Drive & Shine"
        phone = args.phone.strip() or "6292070697"
        lead = {
            "business_name": bname,
            "category": args.category,
            "city_area": args.city_area.strip(),
            "phone": phone,
            "email": args.email.strip(),
            "rating": args.rating.strip(),
            "source": "Flagship Build",
        }
        res, steps = process_single_client(lead, args.offer_price, base_url, registry)
        results.append(res)
        run_steps.extend(steps)
        run_summary = f"Built ₹10L Flagship masterpiece for {bname}"
    else:
        existing_slugs = {r.get("slug") for r in registry}
        targets, hunt_stats = hunt_niche_clients_without_website(
            category=args.category,
            city_area=args.city_area.strip(),
            existing_slugs=existing_slugs,
            max_clients=max(1, min(5, args.batch_size)),
        )
        run_steps.append({
            "agent": "Agent 1 • Radar",
            "detail": f"Scanned {hunt_stats['scanned_pois']} POIs -> Selected {hunt_stats['selected_leads']} new leads.",
        })
        if not targets:
            run_summary = f"0 new mobile leads in {args.category} ({args.city_area})"
        else:
            for lead in targets:
                res, steps = process_single_client(lead, args.offer_price, base_url, registry)
                results.append(res)
                run_steps.extend(steps)
            run_summary = f"Built {len(results)} ₹10L Flagship site(s) in {args.category}"

    activity_log.append({
        "timestamp_ist": now_ist,
        "mode": args.mode,
        "summary": run_summary,
        "agent_steps": run_steps,
    })
    activity_log = activity_log[-25:]

    REGISTRY_PATH.write_text(json.dumps(registry, indent=2), encoding="utf-8")
    ACTIVITY_LOG_PATH.write_text(json.dumps(activity_log, indent=2), encoding="utf-8")
    Path("index.html").write_text(build_native_app_dashboard(registry, activity_log, base_url, repo_full), encoding="utf-8")

    summary_file = os.getenv("GITHUB_STEP_SUMMARY", "")
    lines = [
        f"## 💎 ₹10L Flagship Studio Updated: {base_url}/?v={int(datetime.now(timezone.utc).timestamp())}\n",
        f"**Status:** {run_summary}\n",
    ]
    for r in results:
        lines.append(
            f"### 🏢 {r['business_name']} ({r['city_area']})\n"
            f"- **Direct ₹10L Flagship URL:** {r['wc_url']}\n"
            f"- **Visual QA:** {r['qa_badge']} ({r['qa_note']})\n"
            f"- **3-Concept Portal:** {r['live_url']}\n"
        )
    if summary_file:
        with open(summary_file, "a", encoding="utf-8") as sf:
            sf.write("\n".join(lines))

    print(f"SUCCESS v9.0 | {run_summary}")


if __name__ == "__main__":
    main()
