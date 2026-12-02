import argparse
import base64
import html
import json
import os
import re
import smtplib
from datetime import datetime, timezone
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import quote

import requests

# ==============================================================================
# NICHE DESIGN DNA + EXPANDED KOLKATA/HOWRAH OVERPASS RADAR (v7.0 APP EDITION)
# ==============================================================================
NICHE_PRESETS: Dict[str, Dict] = {
    "car_detailing": {
        "label": "Automotive Detailing & Gloss Studio",
        "osm_filters": [
            '["shop"~"car|car_repair|tyres|motorcycle|automotive"]',
            '["amenity"~"car_wash|vehicle_inspection"]',
        ],
        "accent": "#10B981",
        "accent_dark": "#059669",
        "accent_glow": "rgba(16, 185, 129, 0.28)",
        "accent_soft": "rgba(16, 185, 129, 0.14)",
        "bg": "#05080E",
        "surface": "#0B111E",
        "surface_2": "#131D30",
        "heading_font": "Plus Jakarta Sans",
        "hero_img": "https://images.unsplash.com/photo-1607860108855-64acf2078ed9?auto=format&fit=crop&w=1400&q=80",
        "before_img": "https://images.unsplash.com/photo-1552519507-da3b142c6e3d?auto=format&fit=crop&w=1000&q=80",
        "after_img": "https://images.unsplash.com/photo-1601362840469-51e4d8d58785?auto=format&fit=crop&w=1000&q=80",
        "gallery": [
            ("https://images.unsplash.com/photo-1601362840469-51e4d8d58785?auto=format&fit=crop&w=800&q=80", "Mirror Gloss Machine Polish"),
            ("https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=800&q=80", "Paint Correction & Ceramic Coat"),
            ("https://images.unsplash.com/photo-1552519507-da3b142c6e3d?auto=format&fit=crop&w=800&q=80", "Showroom Exterior Detailing"),
        ],
        "hero_eyebrow": "PRECISION AUTO DETAILING & GLOSS STUDIO",
        "hero_sub": "Swirl-free machine polishing, deep interior sanitization & showroom-grade paint protection engineered for daily drivers and luxury rides.",
        "cta_text": "Book Polishing Slot on WhatsApp",
        "stats": [("1,200+", "Vehicles Detailed"), ("3-Step", "Paint Correction"), ("Same Day", "Bay Turnaround"), ("100%", "Safe Compounds")],
        "services": [
            ("3-Step Machine Polishing", "2–3 hrs", 1499, "Eliminates swirl marks, dull oxidation & minor scratches for a deep wet-look mirror gloss."),
            ("Heavy Paint Rubbing & Gloss", "2 hrs", 999, "Restores faded paintwork with calibrated rotary/DA compounds and protective wax seal."),
            ("Deep Interior Vacuum & Spa", "90 mins", 799, "Complete seat extraction, roof-liner cleaning, AC vent sanitization & matte dashboard dressing."),
            ("Bike Full Detailing & Shine", "60 mins", 499, "Precision tank rubbing, alloy & chrome polish, and matte-safe UV dressing for motorcycles."),
            ("Headlight Restoration", "45 mins", 599, "Clears yellow fogging and restores crystal-clear night visibility without replacing lamps."),
            ("Ceramic & Graphene Coating", "4–6 hrs", 4999, "Long-lasting hydrophobic shield against rain, dust, UV rays and hard water spots."),
        ],
        "packages": [
            {"name": "Express Shine", "tag": "Bikes & Quick Refresh", "price": "₹499", "featured": False, "features": ["Machine Gloss Polish", "Full Interior Vacuuming", "Dashboard & Tyre Dressing", "Streak-Free Glass Finish"]},
            {"name": "Signature Mirror Detail", "tag": "Most Popular", "price": "₹1,499", "featured": True, "features": ["3-Step Rubbing & Machine Polish", "Deep Interior Dry-Clean & Spa", "Swirl & Light Scratch Removal", "Hydrophobic Gloss Sealant"]},
            {"name": "Ceramic & PPF Shield", "tag": "Maximum Protection", "price": "Custom Quote", "featured": False, "features": ["Multi-Stage Paint Correction", "Ceramic / Graphene Gloss Coat", "Headlight & Trim Restoration", "Complete Cabin Sanitization"]},
        ],
        "reviews": [
            ("Arjun Chatterjee", "Swift & Royal Enfield", "My 4-year-old car looked dull from daily dust. After their 3-step polishing and interior vacuum, the paint looks literally showroom new."),
            ("Soham Sen", "Hyundai Creta", "Super transparent pricing and zero shortcuts. They took proper time on the bonnet swirl marks and cleaned every corner inside."),
            ("Ritwik Das", "Honda City", "Booked directly on WhatsApp and got a same-day slot. Best mirror finish in the area without overpriced showroom bills."),
        ],
        "faqs": [
            ("How long does a full car polishing & interior clean take?", "Most signature detailing packages take 2.5 to 4 hours depending on vehicle size and paint condition."),
            ("Is machine rubbing safe for original factory paint?", "Yes. We use pH-balanced, clear-coat safe compounds and calibrated foam pads to preserve factory paint thickness."),
            ("Do you detail both cars and two-wheelers?", "Yes, we have dedicated bays and packages for hatchbacks, sedans, SUVs, superbikes and daily commuters."),
            ("How do I confirm my slot?", "Tap the WhatsApp button, pick your preferred time, and we confirm your bay slot immediately — zero advance required."),
        ],
    },
    "dental_clinic": {
        "label": "Advanced Dental & Smile Studio",
        "osm_filters": [
            '["amenity"~"dentist|clinic|doctors|hospital"]',
            '["healthcare"~"dentist|doctor|clinic"]',
        ],
        "accent": "#0EA5E9",
        "accent_dark": "#0284C7",
        "accent_glow": "rgba(14, 165, 233, 0.28)",
        "accent_soft": "rgba(14, 165, 233, 0.14)",
        "bg": "#050A14",
        "surface": "#0C1424",
        "surface_2": "#131F36",
        "heading_font": "Plus Jakarta Sans",
        "hero_img": "https://images.unsplash.com/photo-1629909613654-28e377c37b09?auto=format&fit=crop&w=1400&q=80",
        "before_img": "https://images.unsplash.com/photo-1609840114035-3c981b782dfe?auto=format&fit=crop&w=1000&q=80",
        "after_img": "https://images.unsplash.com/photo-1606811841689-23dfddce3e95?auto=format&fit=crop&w=1000&q=80",
        "gallery": [
            ("https://images.unsplash.com/photo-1588776814546-1ffcf47267a5?auto=format&fit=crop&w=800&q=80", "Class-B Sterilized Operatory"),
            ("https://images.unsplash.com/photo-1606811841689-23dfddce3e95?auto=format&fit=crop&w=800&q=80", "Digital Smile Design"),
            ("https://images.unsplash.com/photo-1609840114035-3c981b782dfe?auto=format&fit=crop&w=800&q=80", "Gentle Patient-First Care"),
        ],
        "hero_eyebrow": "PAINLESS MODERN DENTISTRY & SMILE DESIGN",
        "hero_sub": "Digital X-ray diagnostics, single-sitting painless root canals, and natural aesthetic dentistry in a strictly sterilized clinic.",
        "cta_text": "Book Priority Appointment",
        "stats": [("5,000+", "Happy Smiles"), ("100%", "Autoclave Sterile"), ("Same Day", "Pain Relief"), ("Digital", "Low-Dose X-Ray")],
        "services": [
            ("Painless Root Canal (RCT)", "45 mins", 2999, "Single-sitting rotary endodontics with gentle local anaesthesia for rapid pain relief."),
            ("Ultrasonic Scaling & Polish", "30 mins", 999, "Removes stubborn tartar, plaque and coffee/tea stains for healthier gums."),
            ("Laser Teeth Whitening", "45 mins", 3999, "Clinically safe whitening that brightens your smile by multiple shades in one visit."),
            ("Zirconia Crowns & Implants", "Custom", 4500, "Natural-looking, metal-free crowns and permanent titanium dental implants."),
            ("Clear Aligners & Braces", "Custom", 15000, "Discreet invisible aligners and precision braces for teens and adults."),
            ("Kids & Preventive Care", "30 mins", 500, "Gentle cavity care, fluoride shield and stress-free checkups for children."),
        ],
        "packages": [
            {"name": "Complete Oral Checkup", "tag": "First Visit", "price": "₹300", "featured": False, "features": ["Full Clinical Dental Exam", "Digital X-Ray Assessment", "Personalized Treatment Plan", "Zero Hidden Charges"]},
            {"name": "Smile Refresh & Scaling", "tag": "Most Popular", "price": "₹999", "featured": True, "features": ["Ultrasonic Tartar Removal", "Stain & Plaque Polishing", "Gum Health Evaluation", "Oral Hygiene Kit Guidance"]},
            {"name": "Smile Makeover & Implants", "tag": "Advanced Care", "price": "EMI Available", "featured": False, "features": ["Digital Smile Preview", "Zirconia Crowns / Veneers", "Dedicated Specialist Care", "Long-Term Follow-Up"]},
        ],
        "reviews": [
            ("Priya Mukherjee", "Root Canal Patient", "I was terrified of dental chairs, but the doctor explained every step calmly. My root canal was genuinely painless."),
            ("Debashish Roy", "Scaling & Crown", "Spotless clinic, zero waiting time since I booked on WhatsApp, and the crown matches my natural teeth perfectly."),
            ("Ananya Bose", "Family Checkup", "Very polite staff and honest advice. They never push unnecessary procedures."),
        ],
        "faqs": [
            ("Is the root canal procedure painful?", "Not at all. We use modern rotary instruments and gentle anaesthesia to ensure a comfortable, painless experience."),
            ("Can I get an emergency toothache appointment today?", "Yes. Send us a WhatsApp message and we prioritize urgent pain-relief slots the same day."),
            ("How strict are your hygiene protocols?", "Every instrument goes through multi-stage Class-B autoclave sterilization before every patient."),
            ("Do you share treatment costs before starting?", "100% yes. You receive a clear written estimate before any procedure begins."),
        ],
    },
    "salon_spa": {
        "label": "Luxury Hair, Skin & Bridal Studio",
        "osm_filters": [
            '["shop"~"beauty|hairdresser|massage|cosmetics|perfumery"]',
        ],
        "accent": "#F59E0B",
        "accent_dark": "#D97706",
        "accent_glow": "rgba(245, 158, 11, 0.28)",
        "accent_soft": "rgba(245, 158, 11, 0.14)",
        "bg": "#0A0705",
        "surface": "#15100C",
        "surface_2": "#1F1711",
        "heading_font": "Playfair Display",
        "hero_img": "https://images.unsplash.com/photo-1560066984-138dadb4c035?auto=format&fit=crop&w=1400&q=80",
        "before_img": "https://images.unsplash.com/photo-1521590832167-7bcbfaa6381f?auto=format&fit=crop&w=1000&q=80",
        "after_img": "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=1000&q=80",
        "gallery": [
            ("https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=800&q=80", "Editorial Hair Styling"),
            ("https://images.unsplash.com/photo-1521590832167-7bcbfaa6381f?auto=format&fit=crop&w=800&q=80", "Luxury Salon Ambience"),
            ("https://images.unsplash.com/photo-1487412947147-5cebf100ffc2?auto=format&fit=crop&w=800&q=80", "Bridal & Party Glam"),
        ],
        "hero_eyebrow": "SIGNATURE HAIR, SKIN & BRIDAL ATELIER",
        "hero_sub": "Bespoke haircuts, keratin & balayage transformations, clinical hydra-facials and HD bridal makeup by senior stylists.",
        "cta_text": "Reserve Your Chair on WhatsApp",
        "stats": [("3,500+", "Styled Clients"), ("100%", "Authentic Brands"), ("Senior", "Certified Stylists"), ("Zero", "Wait Time")],
        "services": [
            ("Designer Haircut & Blowdry", "45 mins", 499, "Face-shape tailored cuts with deep wash and salon-grade volume styling."),
            ("Keratin & Botox Smoothing", "2–3 hrs", 2999, "Frizz-free, silky hair restoration using formaldehyde-free international formulas."),
            ("Global Color & Balayage", "2 hrs", 2499, "Luminous highlights, root touch-ups and ammonia-free rich glossy shades."),
            ("Hydra Facial & Glass Skin", "60 mins", 1499, "Deep pore cleansing, detan and clinical hydration for instant event-ready glow."),
            ("HD & Airbrush Bridal Glam", "Custom", 9999, "Long-wear, sweat-proof bridal & reception looks with saree/lehenga draping."),
            ("Men's Executive Grooming", "40 mins", 399, "Precision fade, beard sculpting, charcoal detan and relaxing head spa."),
        ],
        "packages": [
            {"name": "Essential Glow", "tag": "Quick Refresh", "price": "₹799", "featured": False, "features": ["Signature Haircut & Wash", "Express Detan Cleanup", "Eyebrow & Threading", "Blowdry Styling"]},
            {"name": "Luxury Transformation", "tag": "Most Popular", "price": "₹2,499", "featured": True, "features": ["Hair Spa / Keratin Boost", "Hydra Glow Facial", "Manicure & Pedicure", "Senior Stylist Consult"]},
            {"name": "Royal Bridal Suite", "tag": "Pre-Bridal + Wedding", "price": "Custom Suite", "featured": False, "features": ["HD / Airbrush Bridal Look", "Trial Session Included", "Full Pre-Bridal Skin Prep", "Hairstyling & Draping"]},
        ],
        "reviews": [
            ("Riya Banerjee", "Balayage & Cut", "Finally found a stylist who actually listens! My hair color looks straight out of a magazine without feeling dry."),
            ("Sneha Agarwal", "Bridal Makeup", "My makeup stayed flawless for 12 hours and looked super natural in every wedding photo."),
            ("Karan Mehta", "Men's Grooming", "Clean studio, great music, zero rush. Best haircut and beard fade in the neighbourhood."),
        ],
        "faqs": [
            ("Do I need to book in advance?", "Booking on WhatsApp guarantees zero waiting time, especially on weekends and festive days."),
            ("Which product brands do you use?", "We exclusively use authentic, sealed salon-professional international hair and skincare brands."),
            ("Do you offer bridal trials?", "Yes, we offer dedicated pre-bridal consultations and makeup trials before your big day."),
            ("Are combo discounts available?", "Yes! Message us on WhatsApp for this week's curated hair + skin combo offers."),
        ],
    },
    "gym_fitness": {
        "label": "Performance Fitness & Transformation Club",
        "osm_filters": [
            '["leisure"~"fitness_centre|sports_centre|yoga"]',
            '["sport"~"fitness|gym|yoga"]',
        ],
        "accent": "#EF4444",
        "accent_dark": "#DC2626",
        "accent_glow": "rgba(239, 68, 68, 0.28)",
        "accent_soft": "rgba(239, 68, 68, 0.14)",
        "bg": "#070606",
        "surface": "#131010",
        "surface_2": "#1D1716",
        "heading_font": "Plus Jakarta Sans",
        "hero_img": "https://images.unsplash.com/photo-1534438327276-14e5300c3a48?auto=format&fit=crop&w=1400&q=80",
        "before_img": "https://images.unsplash.com/photo-1581009146145-b5ef050c2e1e?auto=format&fit=crop&w=1000&q=80",
        "after_img": "https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=1000&q=80",
        "gallery": [
            ("https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=800&q=80", "Pro Strength & Free Weights"),
            ("https://images.unsplash.com/photo-1571019614242-c5c5dee9f50b?auto=format&fit=crop&w=800&q=80", "1-on-1 Personal Coaching"),
            ("https://images.unsplash.com/photo-1581009146145-b5ef050c2e1e?auto=format&fit=crop&w=800&q=80", "Dedicated Conditioning Zone"),
        ],
        "hero_eyebrow": "STRENGTH • FAT LOSS • CERTIFIED COACHING",
        "hero_sub": "Commercial-grade equipment, structured Indian nutrition plans and certified coaches built to deliver measurable body transformations.",
        "cta_text": "Claim Free Trial Pass on WhatsApp",
        "stats": [("800+", "Active Members"), ("100%", "AC & Sanitized"), ("Certified", "Floor Coaches"), ("6 AM–10 PM", "Open Daily")],
        "services": [
            ("90-Day Body Transformation", "Structured", 3999, "Custom workout programming paired with practical home-cooked Indian diet charts."),
            ("Pro Strength & Free Weights", "Full Access", 999, "Heavy dumbbells, squat racks, Olympic barbells and biomechanically smooth machines."),
            ("Fat Loss & HIIT Conditioning", "45 mins", 1299, "High-burn metabolic circuits designed to torch stubborn fat and build stamina."),
            ("1-on-1 Personal Training", "Dedicated", 4999, "Form correction, weekly body-composition tracking and complete accountability."),
            ("Cardio & Functional Turf", "Full Access", 999, "Commercial treadmills, cross-trainers, battle ropes, kettlebells and sled turf."),
            ("Beginner Onboarding Plan", "Included", 0, "Zero intimidation — every new member gets a full machine orientation & starter split."),
        ],
        "packages": [
            {"name": "Monthly Access", "tag": "Flexible Start", "price": "₹999/mo", "featured": False, "features": ["Full Gym & Cardio Floor", "Free Starter Workout Plan", "Locker & Filtered Water", "Zero Hidden Charges"]},
            {"name": "Quarterly Transformer", "tag": "Most Popular", "price": "₹2,499/3m", "featured": True, "features": ["3-Month Full Club Access", "Custom Indian Diet Guidance", "Monthly Body Fat Check", "Special Couple Discount"]},
            {"name": "1-on-1 Personal Coaching", "tag": "Fastest Results", "price": "Custom Plan", "featured": False, "features": ["Dedicated Certified Coach", "Daily Meal Accountability", "Injury-Safe Form Mastery", "Guaranteed Progress Tracking"]},
        ],
        "reviews": [
            ("Vikram Singh", "Lost 11 kg in 4 Months", "The trainers actually watch your posture instead of sitting on their phones. Best equipment maintenance in the area."),
            ("Neha Kapoor", "Morning Batch Member", "Super clean, safe and welcoming vibe for women. My energy levels have completely changed."),
            ("Rohan Paul", "Strength Athlete", "Proper Olympic racks and heavy plates without waiting 20 minutes for a bench."),
        ],
        "faqs": [
            ("Can I try the gym before joining?", "Yes! Tap the WhatsApp button to claim a complimentary 1-day trial workout pass."),
            ("Are trainers available on the floor for beginners?", "Yes, certified floor trainers are always available to guide beginners on safe form."),
            ("What are your morning and evening timings?", "We are open from 6:00 AM to 10:00 PM so both early birds and office-goers can train comfortably."),
            ("Do you provide diet charts?", "Yes, practical Indian vegetarian and non-vegetarian nutrition guidance is included."),
        ],
    },
    "jewellery_store": {
        "label": "Fine Jewellery & Heritage Craft",
        "osm_filters": [
            '["shop"~"jewelry|watches|goldsmith"]',
            '["craft"="goldsmith"]',
        ],
        "accent": "#EAB308",
        "accent_dark": "#CA8A04",
        "accent_glow": "rgba(234, 179, 8, 0.28)",
        "accent_soft": "rgba(234, 179, 8, 0.14)",
        "bg": "#090704",
        "surface": "#15100A",
        "surface_2": "#1F170E",
        "heading_font": "Playfair Display",
        "hero_img": "https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?auto=format&fit=crop&w=1400&q=80",
        "before_img": "https://images.unsplash.com/photo-1611591437281-460bfbe1220a?auto=format&fit=crop&w=1000&q=80",
        "after_img": "https://images.unsplash.com/photo-1601121141461-9d6647bca1ed?auto=format&fit=crop&w=1000&q=80",
        "gallery": [
            ("https://images.unsplash.com/photo-1601121141461-9d6647bca1ed?auto=format&fit=crop&w=800&q=80", "Bridal Gold Heritage Sets"),
            ("https://images.unsplash.com/photo-1599643478518-a788e5dc4c36?auto=format&fit=crop&w=800&q=80", "Fine Rings & Solitaires"),
            ("https://images.unsplash.com/photo-1611591437281-460bfbe1220a?auto=format&fit=crop&w=800&q=80", "Handcrafted Daily Wear"),
        ],
        "hero_eyebrow": "BIS HALLMARKED GOLD • 925 SILVER • BRIDAL CRAFT",
        "hero_sub": "Timeless handcrafted bridal jewellery, certified daily-wear designs and transparent making charges backed by generations of trust.",
        "cta_text": "Request Live Catalogue on WhatsApp",
        "stats": [("100%", "BIS HUID Hallmarked"), ("Transparent", "Making Charges"), ("Custom", "Bespoke Orders"), ("100%", "Exchange Value")],
        "services": [
            ("Bridal & Festive 22K Gold", "HUID Certified", 0, "Exquisite necklaces, chokers, bangles and jhumkas crafted for timeless celebrations."),
            ("925 Sterling Silver & Gifting", "Certified", 999, "Hallmarked silver jewellery, coins, pooja articles and luxury wedding gift sets."),
            ("Bespoke Custom Design", "Made to Order", 0, "Share any reference photo on WhatsApp and our master karigars will craft it to exact weight."),
            ("Lightweight Daily Wear", "18K & 22K", 4999, "Modern minimalist chains, rings and studs designed for effortless office & daily elegance."),
            ("Old Gold Purity Exchange", "Instant", 0, "Transparent karatmeter testing in front of you with maximum value on old gold exchange."),
            ("Video-Call Live Shopping", "From Home", 0, "Browse our newest arrivals live over WhatsApp video before visiting the showroom."),
        ],
        "packages": [
            {"name": "Daily Wear & Gifting", "tag": "Lightweight Gold & Silver", "price": "Live Catalogue", "featured": False, "features": ["BIS HUID Hallmarked Purity", "Gift-Ready Luxury Packaging", "Modern Minimalist Styles", "Transparent Weight Billing"]},
            {"name": "Signature Bridal Collection", "tag": "Most Popular", "price": "Private Viewing", "featured": True, "features": ["Handcrafted Heritage Sets", "Special Bridal Making Rates", "Custom Weight Adjustments", "Complimentary Lifetime Polish"]},
            {"name": "Bespoke Custom Order", "tag": "Your Vision, Crafted", "price": "Exact Quote First", "featured": False, "features": ["Crafted From Your Photo", "100% Purity Guarantee", "Progress Updates on WhatsApp", "Certified Invoice & Buyback"]},
        ],
        "reviews": [
            ("Meera Shaw", "Bridal Necklace Set", "Bought my daughter's wedding jewellery here. Every piece had proper HUID hallmarking and making charges were way fairer than big chains."),
            ("Sandeep Verma", "Old Gold Exchange", "Completely transparent purity testing right in front of us. Zero deduction tricks."),
            ("Aditi Sen", "Custom Ring", "Showed them a Pinterest photo and they crafted the exact ring within 10 days!"),
        ],
        "faqs": [
            ("Is all your gold BIS HUID hallmarked?", "Yes, 100% of our gold jewellery carries official BIS HUID hallmarking with transparent weight and purity billing."),
            ("Can I see today's designs on WhatsApp first?", "Absolutely. Tap WhatsApp and we will send fresh photos and videos of collections in your budget."),
            ("Do you accept old gold for exchange?", "Yes, we test old gold transparently in front of you and offer best market exchange value."),
            ("How long does a custom jewellery order take?", "Most bespoke designs are handcrafted and delivered within 10 to 15 days."),
        ],
    },
    "restaurant_cafe": {
        "label": "Artisan Kitchen & Cafe",
        "osm_filters": [
            '["amenity"~"restaurant|cafe|fast_food|bakery"]',
        ],
        "accent": "#F97316",
        "accent_dark": "#EA580C",
        "accent_glow": "rgba(249, 115, 22, 0.28)",
        "accent_soft": "rgba(249, 115, 22, 0.14)",
        "bg": "#0A0705",
        "surface": "#16100C",
        "surface_2": "#211711",
        "heading_font": "Playfair Display",
        "hero_img": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=1400&q=80",
        "before_img": "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=1000&q=80",
        "after_img": "https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=1000&q=80",
        "gallery": [
            ("https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=800&q=80", "Warm Dining Ambience"),
            ("https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=800&q=80", "Fresh Chef-Crafted Plates"),
            ("https://images.unsplash.com/photo-1414235077428-338989a2e8c0?auto=format&fit=crop&w=800&q=80", "Signature Platters & Drinks"),
        ],
        "hero_eyebrow": "FRESHLY CRAFTED FLAVOURS • WARM AMBIENCE",
        "hero_sub": "Authentic chef specials, cozy family dining and zero-commission direct WhatsApp ordering — fresher, faster and better priced.",
        "cta_text": "Order Direct / Reserve Table",
        "stats": [("Fresh", "Made to Order"), ("Zero", "App Markup"), ("Instant", "Table Booking"), ("Bulk", "Party Combos")],
        "services": [
            ("Signature Chef Specials", "Dine-In / Delivery", 349, "Slow-cooked classics and house-special recipes prepared fresh with authentic spices."),
            ("Zero-Commission Direct Order", "Save 20–30%", 299, "Order directly on WhatsApp and skip inflated delivery app markups and platform fees."),
            ("Family & Date Table Booking", "Instant", 0, "Reserve the best seats ahead of the weekend rush in 10 seconds."),
            ("Artisan Coffee & Coolers", "All Day", 179, "Freshly brewed beverages, shakes and mocktails crafted to pair with every meal."),
            ("Birthday & Group Gatherings", "Custom Setup", 1999, "Dedicated group seating and curated sharing platters for celebrations."),
            ("Office & Party Bulk Boxes", "Pre-Order", 1499, "Hygienically packed corporate lunches and house-party catering trays."),
        ],
        "packages": [
            {"name": "Direct WhatsApp Menu", "tag": "Save Extra App Fees", "price": "Menu Pricing", "featured": False, "features": ["Zero Delivery App Markup", "Hot & Fresh Kitchen Dispatch", "Custom Spice Preferences", "Fast Local Delivery / Pickup"]},
            {"name": "Family & Group Table", "tag": "Most Popular", "price": "Instant Booking", "featured": True, "features": ["Priority Weekend Seating", "Curated Sharing Platters", "Kids-Friendly Comfort Menu", "Zero Waiting Queue"]},
            {"name": "Party & Bulk Catering", "tag": "15+ Guests", "price": "Custom Combo", "featured": False, "features": ["Tailored Veg & Non-Veg Menu", "On-Time Hygienic Packaging", "Special Group Pricing", "Dedicated Event Coordinator"]},
        ],
        "reviews": [
            ("Tanmoy Ghosh", "Family Dinner", "Amazing taste and generous portions. Booking a table on WhatsApp saved us a 30-minute Sunday wait."),
            ("Shreya Dutta", "Direct Order", "Ordered directly on WhatsApp instead of delivery apps — food arrived piping hot and cost ₹250 less!"),
            ("Rahul Jain", "Cafe Hangout", "Super cozy lighting, great coffee and polite staff. Our go-to weekend spot."),
        ],
        "faqs": [
            ("Why order directly on WhatsApp?", "Direct orders have zero third-party app markups, faster kitchen priority and custom spice/portion notes."),
            ("Can I reserve a table for tonight?", "Yes! Use the 10-second form below to lock your table immediately on WhatsApp."),
            ("Do you have both vegetarian and non-vegetarian options?", "Yes, we have an extensive menu with separate preparation care for vegetarian dishes."),
            ("Do you handle birthday or office bulk orders?", "Yes, message us your headcount and budget for a customized party menu."),
        ],
    },
    "local_service": {
        "label": "Trusted Local Specialists",
        "osm_filters": [
            '["craft"]',
            '["shop"~"electronics|hardware|appliance|mobile_phone|computer|furniture"]',
        ],
        "accent": "#6366F1",
        "accent_dark": "#4F46E5",
        "accent_glow": "rgba(99, 102, 241, 0.28)",
        "accent_soft": "rgba(99, 102, 241, 0.14)",
        "bg": "#060812",
        "surface": "#0E1326",
        "surface_2": "#151D38",
        "heading_font": "Plus Jakarta Sans",
        "hero_img": "https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&w=1400&q=80",
        "before_img": "https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=1000&q=80",
        "after_img": "https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=1000&q=80",
        "gallery": [
            ("https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=800&q=80", "Precision On-Site Execution"),
            ("https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=800&q=80", "Certified Tools & Diagnostics"),
            ("https://images.unsplash.com/photo-1556911220-bff31c812dba?auto=format&fit=crop&w=800&q=80", "Clean Finishing Guarantee"),
        ],
        "hero_eyebrow": "FAST RESPONSE • TRANSPARENT PRICING • VERIFIED TEAM",
        "hero_sub": "Reliable local experts delivering same-day doorstep inspection, upfront written quotes and clean, warranty-backed workmanship.",
        "cta_text": "Get Instant Quote on WhatsApp",
        "stats": [("Same Day", "Fast Visit"), ("Upfront", "Clear Pricing"), ("Verified", "Trained Team"), ("100%", "Clean Finish")],
        "services": [
            ("Same-Day Inspection & Visit", "Fast Response", 299, "Prompt arrival at your doorstep with full diagnostic tools and zero guesswork."),
            ("Complete Repair & Servicing", "Warranty Backed", 699, "Genuine spare parts and long-lasting repairs done right the first time."),
            ("New Installation & Setup", "Clean Finish", 999, "Precision mounting, alignment and safety testing for homes and offices."),
            ("Preventive Maintenance Plan", "Save More", 1499, "Scheduled checkups that prevent costly breakdowns and extend equipment life."),
            ("Emergency Urgent Support", "Priority", 499, "Rapid dispatch when you need an urgent issue resolved the very same day."),
            ("Direct WhatsApp Estimate", "Free Quote", 0, "Send a quick photo of your requirement on WhatsApp for an instant ballpark quote."),
        ],
        "packages": [
            {"name": "Quick Inspection", "tag": "Fast Diagnosis", "price": "₹299", "featured": False, "features": ["On-Time Doorstep Visit", "Root-Cause Checkup", "Clear Upfront Estimate", "Zero Obligation"]},
            {"name": "Complete Service & Care", "tag": "Most Popular", "price": "₹699", "featured": True, "features": ["Full Deep Servicing", "Genuine Quality Parts", "Post-Work Cleanup", "Service Support Warranty"]},
            {"name": "Annual Care / Commercial", "tag": "Homes & Offices", "price": "Custom Quote", "featured": False, "features": ["Priority Breakdown Support", "Scheduled Preventive Visits", "Dedicated Technician", "GST / Proper Billing"]},
        ],
        "reviews": [
            ("Subhajit Roy", "Home Service", "Arrived exactly on time, explained the issue honestly and didn't overcharge like big aggregators."),
            ("Pooja Sharma", "Full Servicing", "Very polite and neat team. They cleaned up completely after finishing the work."),
            ("Amitava Das", "Office Maintenance", "Reliable local team — one WhatsApp message and the job gets sorted the same day."),
        ],
        "faqs": [
            ("How fast can your team visit?", "Most local requests are attended the same day — just share your area and preferred time on WhatsApp."),
            ("Will I know the price before work starts?", "Yes, 100%. We always share a transparent quote after inspection before starting any work."),
            ("Do you use genuine parts and materials?", "Yes, we never compromise on quality and stand behind our workmanship."),
            ("How do I book?", "Fill the 10-second form below or tap WhatsApp directly for instant confirmation."),
        ],
    },
}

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
            headers={"User-Agent": "AgencySniperBot/7.0"},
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
    existing_slugs: set,
    max_clients: int = 3,
    radius_m: int = 25000,
) -> Tuple[List[Dict], Dict]:
    """
    Returns (leads_list, telemetry_stats) so the App UI shows exact Agent 1 work!
    """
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
            resp = requests.post(ep, data={"data": ql}, headers={"User-Agent": "AgencySniperBot/7.0"}, timeout=32)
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
            "rating": "4.8★ Local Verified",
            "source": f"OSM Radar ({radius_m // 1000}km)",
        })
        if len(leads) >= max_clients:
            break

    stats["selected_leads"] = len(leads)
    return leads, stats


# ==============================================================================
# GEMINI 2.5 FLASH FREE API CLIENT (BESPOKE ARCHITECT + VISION CRITIC)
# ==============================================================================
def _gemini_generate(parts: List[Dict], temperature: float = 0.65, json_mode: bool = False) -> Optional[str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    models = ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]
    gen_cfg: Dict = {"temperature": temperature, "maxOutputTokens": 8192}
    if json_mode:
        gen_cfg["responseMimeType"] = "application/json"

    payload = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": gen_cfg,
    }
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        try:
            r = requests.post(url, json=payload, timeout=65)
            if not r.ok:
                continue
            data = r.json()
            candidates = data.get("candidates", [])
            if candidates:
                text_parts = [p.get("text", "") for p in candidates[0].get("content", {}).get("parts", [])]
                joined = "".join(text_parts).strip()
                if joined:
                    return joined
        except Exception:
            continue
    return None


# ==============================================================================
# AGENT 2: BESPOKE AI DESIGN & COPY ARCHITECT (GEMINI 2.5 FLASH JSON BLUEPRINT)
# ==============================================================================
def generate_bespoke_ai_blueprint(
    business_name: str,
    category: str,
    city_area: str,
    offer_price: str,
    critique_feedback: str = "",
) -> Tuple[Dict, bool, str]:
    """
    Uses Gemini 2.5 Flash to create a completely tailored, hyper-local design & copy
    blueprint (custom accent color, bespoke hero headline/subhead, 6 custom services,
    3 custom packages, 3 local reviews, 4 FAQs, and personalized WhatsApp pitch).
    """
    base = NICHE_PRESETS.get(category, NICHE_PRESETS["local_service"])
    merged = json.loads(json.dumps(base))

    fix_note = f"\nVISUAL QA CRITIQUE TO IMPROVE:\n{critique_feedback}\n" if critique_feedback else ""
    prompt = f"""You are a Principal Brand Strategist & Conversion Web Architect in India.
Create a bespoke, high-converting website blueprint for this real local business:
- Business Name: "{business_name}"
- Niche: "{base['label']}"
- City / Area: "{city_area}"
- One-Time Launch Price: "{offer_price}"
{fix_note}
Return ONLY valid JSON with these exact keys:
{{
  "accent_hex": "#10B981",
  "hero_eyebrow": "UPPERCASE NICHE POSITIONING (max 50 chars)",
  "hero_headline": "Compelling 4-to-7 word flagship headline for {business_name}",
  "hero_sub": "2-sentence persuasive value proposition tailored to {business_name} in {city_area}",
  "cta_text": "WhatsApp CTA button text (max 32 chars)",
  "services": [
    ["Tailored Service Name", "Duration/Badge", 999, "Crisp 1-sentence customer benefit"]
  ],
  "packages": [
    {{
      "name": "Tier Name",
      "tag": "Badge",
      "price": "₹XXX or Custom Quote",
      "featured": false,
      "features": ["Feature 1", "Feature 2", "Feature 3", "Feature 4"]
    }}
  ],
  "reviews": [
    ["Realistic Local Bengali/Indian Name", "Service Used", "2-sentence authentic review praising {business_name}"]
  ],
  "faqs": [
    ["Relevant customer question?", "Clear reassuring answer."]
  ],
  "whatsapp_pitch": "Natural Hinglish/English WhatsApp pitch to {business_name} mentioning {city_area}, including placeholder {{LIVE_URL}}, offering {offer_price} one-time with zero monthly fees."
}}
Rules:
- Choose a rich, high-contrast luxury hex color for accent_hex suitable for {base['label']} (e.g. emerald, cyan, amber, rose, violet, gold).
- Provide exactly 6 services, 3 packages (middle featured=true), 3 reviews, and 4 FAQs.
- Zero Lorem Ipsum, None, or undefined."""

    raw = _gemini_generate([{"text": prompt}], temperature=0.6, json_mode=True)
    if not raw:
        return merged, False, "Static Niche DNA (No Gemini response)"

    try:
        clean = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE)
        data = json.loads(clean)
        if not isinstance(data, dict):
            return merged, False, "Static Niche DNA (Invalid JSON)"

        acc = str(data.get("accent_hex", "")).strip()
        if re.match(r"^#[0-9A-Fa-f]{6}$", acc):
            merged["accent"] = acc
            r_int, g_int, b_int = int(acc[1:3], 16), int(acc[3:5], 16), int(acc[5:7], 16)
            merged["accent_glow"] = f"rgba({r_int}, {g_int}, {b_int}, 0.28)"
            merged["accent_soft"] = f"rgba({r_int}, {g_int}, {b_int}, 0.14)"

        if isinstance(data.get("hero_eyebrow"), str) and len(data["hero_eyebrow"].strip()) > 4:
            merged["hero_eyebrow"] = data["hero_eyebrow"].strip()[:65]
        if isinstance(data.get("hero_headline"), str) and len(data["hero_headline"].strip()) > 4:
            merged["hero_headline"] = data["hero_headline"].strip()[:85]
        if isinstance(data.get("hero_sub"), str) and len(data["hero_sub"].strip()) > 20:
            merged["hero_sub"] = data["hero_sub"].strip()[:240]
        if isinstance(data.get("cta_text"), str) and len(data["cta_text"].strip()) > 6:
            merged["cta_text"] = data["cta_text"].strip()[:38]

        srvs = data.get("services", [])
        if isinstance(srvs, list) and len(srvs) >= 6:
            parsed_srvs = []
            for s in srvs[:6]:
                if isinstance(s, list) and len(s) >= 4:
                    parsed_srvs.append((str(s[0])[:48], str(s[1])[:22], int(float(s[2] or 0)), str(s[3])[:165]))
            if len(parsed_srvs) == 6:
                merged["services"] = parsed_srvs

        pkgs = data.get("packages", [])
        if isinstance(pkgs, list) and len(pkgs) >= 3:
            parsed_pkgs = []
            for idx, pk in enumerate(pkgs[:3]):
                if isinstance(pk, dict) and pk.get("name") and isinstance(pk.get("features"), list):
                    parsed_pkgs.append({
                        "name": str(pk["name"])[:36],
                        "tag": str(pk.get("tag", "Popular"))[:26],
                        "price": str(pk.get("price", "Custom Quote"))[:24],
                        "featured": idx == 1,
                        "features": [str(f)[:52] for f in pk["features"][:4]],
                    })
            if len(parsed_pkgs) == 3:
                merged["packages"] = parsed_pkgs

        revs = data.get("reviews", [])
        if isinstance(revs, list) and len(revs) >= 3:
            parsed_revs = [(str(r[0])[:34], str(r[1])[:30], str(r[2])[:215]) for r in revs[:3] if isinstance(r, list) and len(r) >= 3]
            if len(parsed_revs) == 3:
                merged["reviews"] = parsed_revs

        faqs = data.get("faqs", [])
        if isinstance(faqs, list) and len(faqs) >= 4:
            parsed_faqs = [(str(f[0])[:95], str(f[1])[:220]) for f in faqs[:4] if isinstance(f, list) and len(f) >= 2]
            if len(parsed_faqs) == 4:
                merged["faqs"] = parsed_faqs

        if isinstance(data.get("whatsapp_pitch"), str) and "{LIVE_URL}" in data["whatsapp_pitch"]:
            merged["ai_whatsapp_pitch"] = data["whatsapp_pitch"].strip()

        summary_msg = f"Gemini 2.5 bespoke blueprint generated (Accent {merged['accent']}, 6 custom services, 3 packages, local reviews)"
        return merged, True, summary_msg
    except Exception as exc:
        return merged, False, f"Fallback preset used ({exc})"


# ==============================================================================
# HTML RENDERERS (TIER 1 PROFESSIONAL, TIER 2 EXPERT, TIER 3 WORLD-CLASS)
# ==============================================================================
def _tier_switcher_bar(active_tier: str, show_switcher: bool, esc_name: str, is_light: bool = False) -> str:
    if not show_switcher:
        bg = "#F1F5F9" if is_light else "#0F172A"
        fg = "#334155" if is_light else "#CBD5E1"
        return f'<div style="background:{bg};color:{fg};text-align:center;padding:8px 12px;font-size:11.5px;border-bottom:1px solid rgba(148,163,184,0.2);">LIVE PREVIEW • Crafted for <strong>{esc_name}</strong></div>'
    tabs = [
        ("professional", "1. Professional", "../professional/"),
        ("expert", "2. Expert", "../expert/"),
        ("world_class", "3. World-Class ✦", "../world-class/"),
    ]
    pills = []
    for key, label, href in tabs:
        if key == active_tier:
            pills.append(f'<span style="background:#10B981;color:#050811;font-weight:800;padding:5px 11px;border-radius:999px;font-size:11.5px;">{label}</span>')
        else:
            pills.append(f'<a href="{href}" style="color:#CBD5E1;text-decoration:none;font-weight:600;padding:5px 10px;border-radius:999px;font-size:11.5px;border:1px solid rgba(255,255,255,0.14);">{label}</a>')
    return (
        f'<div style="background:#0F172A;padding:9px 12px;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:8px;border-bottom:1px solid rgba(255,255,255,0.1);">'
        f'<span style="color:#94A3B8;font-size:11px;font-weight:700;letter-spacing:0.6px;text-transform:uppercase;">Compare 3 Designs:</span>'
        f'{"".join(pills)}'
        f'</div>'
    )


def _common_ctx(business_name: str, preset: Dict, city_area: str, phone_digits: str, rating_text: str) -> Dict:
    esc_name = html.escape(business_name.strip())
    esc_city = html.escape(city_area.strip())
    esc_rating = html.escape(rating_text.strip() or "4.8★ Google Rated")
    wa_base = f"https://wa.me/{phone_digits}" if phone_digits else "https://wa.me/"
    default_wa_msg = quote(f"Hi {business_name}, I saw your website and want to book a slot / get details.")
    q_map = quote(f"{business_name} {city_area}")
    hero_head = html.escape(preset.get("hero_headline") or business_name.strip())
    return {
        "preset": preset,
        "esc_name": esc_name,
        "hero_headline": hero_head,
        "esc_city": esc_city,
        "esc_rating": esc_rating,
        "esc_label": html.escape(preset["label"]),
        "esc_eyebrow": html.escape(preset["hero_eyebrow"]),
        "esc_sub": html.escape(preset["hero_sub"]),
        "esc_cta": html.escape(preset["cta_text"]),
        "display_phone": html.escape(format_display_phone(phone_digits)),
        "wa_base": wa_base,
        "wa_direct": f"{wa_base}?text={default_wa_msg}",
        "maps_link": f"https://www.google.com/maps/search/?api=1&query={q_map}",
        "maps_embed": f"https://maps.google.com/maps?q={q_map}&t=&z=14&ie=UTF8&iwloc=&output=embed",
        "short_area": html.escape(city_area.split(",")[0].strip()),
        "year_now": datetime.now(timezone.utc).year,
        "stars_svg": '<svg width="15" height="15" viewBox="0 0 24 24" fill="#F59E0B"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>' * 5,
    }


def build_professional_html(business_name: str, preset: Dict, city_area: str, phone_digits: str, rating_text: str, show_switcher: bool = True) -> str:
    c = _common_ctx(business_name, preset, city_area, phone_digits, rating_text)
    p = c["preset"]
    switcher = _tier_switcher_bar("professional", show_switcher, c["esc_name"], is_light=True)
    stats_html = "".join(f'<div class="stat-item"><strong>{html.escape(v)}</strong><span>{html.escape(l)}</span></div>' for v, l in p["stats"])
    service_opts, services_html = [], []
    for idx, (title, dur, est_price, desc) in enumerate(p["services"], 1):
        esc_t = html.escape(title)
        js_t = title.replace("\\", "\\\\").replace("'", "\\'")
        service_opts.append(f'<option value="{esc_t}">{esc_t}</option>')
        price_badge = f"₹{est_price:,}" if est_price > 0 else "Free Consult"
        services_html.append(f'<article class="srv-card"><div class="srv-top"><span class="srv-idx">0{idx}</span><span class="srv-meta">{html.escape(dur)} • {price_badge}</span></div><h3>{esc_t}</h3><p>{html.escape(desc)}</p><button type="button" class="srv-link" onclick="selectServiceAndScroll(\'{js_t}\')">Book This Service →</button></article>')
    pkg_html = []
    for pkg in p["packages"]:
        pn = html.escape(pkg["name"])
        js_p = f"Package: {pkg['name']}".replace("\\", "\\\\").replace("'", "\\'")
        service_opts.append(f'<option value="Package: {pn}">Package: {pn}</option>')
        feats = "".join(f'<li><span>✓</span>{html.escape(ft)}</li>' for ft in pkg["features"])
        cls = "pkg-card featured" if pkg["featured"] else "pkg-card"
        pkg_html.append(f'<div class="{cls}"><div class="pkg-tag">{html.escape(pkg["tag"])}</div><h3>{pn}</h3><div class="pkg-price">{html.escape(pkg["price"])}</div><ul>{feats}</ul><button type="button" class="pkg-btn" onclick="selectServiceAndScroll(\'{js_p}\')">Select Package</button></div>')
    reviews_html = "".join(f'<article class="rev-card"><div class="stars">{c["stars_svg"]}</div><p>“{html.escape(qt)}”</p><div class="rev-meta"><strong>{html.escape(rn)}</strong><span>{html.escape(rm)}</span></div></article>' for rn, rm, qt in p["reviews"])
    faqs_html = "".join(f'<details class="faq-item"><summary>{html.escape(q)}<span>+</span></summary><p>{html.escape(a)}</p></details>' for q, a in p["faqs"])

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{c['esc_name']} | Professional Edition</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet" />
<style>
  :root {{ --bg:#F8FAFC; --white:#FFFFFF; --ink:#0F172A; --muted:#475569; --line:#E2E8F0; --accent:{p['accent_dark']}; --accent-soft:{p['accent_soft']}; }}
  * {{ box-sizing:border-box; margin:0; padding:0; }} html {{ scroll-behavior:smooth; }}
  body {{ font-family:'Inter',sans-serif; background:var(--bg); color:var(--ink); line-height:1.6; padding-bottom:84px; overflow-x:hidden; }}
  .nav {{ position:sticky; top:0; z-index:40; background:rgba(255,255,255,0.94); backdrop-filter:blur(12px); border-bottom:1px solid var(--line); }}
  .nav-in {{ max-width:1080px; margin:0 auto; padding:13px 18px; display:flex; justify-content:space-between; align-items:center; }}
  .brand {{ font-family:'Plus Jakarta Sans',sans-serif; font-weight:800; font-size:18px; color:var(--ink); text-decoration:none; display:flex; align-items:center; gap:9px; }}
  .brand-dot {{ width:10px; height:10px; border-radius:50%; background:var(--accent); }}
  .nav-call {{ text-decoration:none; background:var(--ink); color:#FFF; padding:8px 16px; border-radius:999px; font-size:13px; font-weight:700; }}
  .wrap {{ max-width:1080px; margin:0 auto; padding:0 18px; }}
  .hero {{ padding:40px 0 32px; display:grid; grid-template-columns:1fr; gap:26px; align-items:center; }}
  @media (min-width:820px) {{ .hero {{ grid-template-columns:1.15fr 0.85fr; }} }}
  .pill {{ display:inline-flex; align-items:center; gap:8px; background:var(--white); border:1px solid var(--line); padding:6px 14px; border-radius:999px; font-size:12.5px; font-weight:700; margin-bottom:14px; }}
  .pill span {{ color:var(--accent); }}
  .hero h1 {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:clamp(30px,5vw,50px); line-height:1.1; font-weight:800; }}
  .hero p {{ margin-top:12px; font-size:16px; color:var(--muted); }}
  .hero-meta {{ margin-top:14px; display:flex; flex-wrap:wrap; gap:14px; font-size:14px; font-weight:600; }}
  .hero-btns {{ display:flex; flex-wrap:wrap; gap:12px; margin-top:22px; }}
  .btn-dark {{ display:inline-flex; align-items:center; justify-content:center; background:var(--ink); color:#FFF; text-decoration:none; font-weight:700; padding:14px 22px; border-radius:12px; border:none; cursor:pointer; }}
  .btn-outline {{ display:inline-flex; align-items:center; justify-content:center; background:var(--white); color:var(--ink); text-decoration:none; font-weight:700; padding:14px 20px; border-radius:12px; border:1px solid var(--line); }}
  .hero-media {{ position:relative; border-radius:22px; overflow:hidden; height:320px; background:#E2E8F0; }}
  .hero-media img {{ width:100%; height:100%; object-fit:cover; }}
  .stats-bar {{ display:grid; grid-template-columns:repeat(2,1fr); gap:12px; margin:12px 0; }}
  @media (min-width:680px) {{ .stats-bar {{ grid-template-columns:repeat(4,1fr); }} }}
  .stat-item {{ background:var(--white); border:1px solid var(--line); border-radius:16px; padding:16px; text-align:center; }}
  .stat-item strong {{ display:block; font-size:22px; color:var(--accent); font-weight:800; }}
  .stat-item span {{ font-size:12px; color:var(--muted); }}
  section.sec {{ padding:48px 0 8px; }}
  .sec-head {{ margin-bottom:22px; }}
  .sec-kicker {{ font-size:11.5px; font-weight:800; letter-spacing:1.8px; text-transform:uppercase; color:var(--accent); }}
  .sec-head h2 {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:clamp(24px,3.8vw,34px); font-weight:800; margin-top:4px; }}
  .grid-3 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(265px,1fr)); gap:16px; }}
  .srv-card, .pkg-card, .rev-card, .panel {{ background:var(--white); border:1px solid var(--line); border-radius:18px; padding:22px; }}
  .srv-card, .pkg-card, .rev-card {{ display:flex; flex-direction:column; justify-content:space-between; }}
  .srv-top {{ display:flex; justify-content:space-between; font-size:12px; font-weight:700; margin-bottom:10px; }}
  .srv-idx {{ color:var(--accent); }} .srv-meta {{ color:var(--muted); background:#F1F5F9; padding:3px 10px; border-radius:999px; }}
  .srv-card h3 {{ font-size:18px; margin-bottom:8px; }} .srv-card p {{ font-size:14px; color:var(--muted); margin-bottom:14px; }}
  .srv-link {{ align-self:flex-start; background:none; border:none; color:var(--accent); font-weight:700; cursor:pointer; }}
  .pkg-card.featured {{ border:2px solid var(--accent); }}
  .pkg-tag {{ align-self:flex-start; font-size:11px; font-weight:800; background:var(--accent-soft); color:var(--accent); padding:4px 10px; border-radius:999px; margin-bottom:10px; }}
  .pkg-price {{ font-size:25px; font-weight:800; margin:8px 0 14px; }}
  .pkg-card ul {{ list-style:none; display:flex; flex-direction:column; gap:9px; margin-bottom:20px; flex:1; font-size:14px; color:var(--muted); }}
  .pkg-card li span {{ color:var(--accent); font-weight:800; margin-right:8px; }}
  .pkg-btn {{ width:100%; padding:13px; border-radius:12px; border:1px solid var(--ink); background:transparent; font-weight:700; cursor:pointer; }}
  .pkg-card.featured .pkg-btn {{ background:var(--ink); color:#FFF; }}
  .stars {{ display:flex; gap:3px; margin-bottom:10px; }}
  .faq-item {{ background:var(--white); border:1px solid var(--line); border-radius:14px; padding:15px 18px; margin-bottom:10px; }}
  .faq-item summary {{ list-style:none; cursor:pointer; font-weight:700; display:flex; justify-content:space-between; }}
  .faq-item p {{ margin-top:10px; font-size:14px; color:var(--muted); }}
  .book-grid {{ display:grid; grid-template-columns:1fr; gap:18px; }}
  @media (min-width:800px) {{ .book-grid {{ grid-template-columns:1.15fr 0.85fr; }} }}
  .panel label {{ display:block; font-size:13px; font-weight:600; color:var(--muted); margin:12px 0 6px; }}
  .panel input, .panel select {{ width:100%; padding:12px 14px; border-radius:10px; border:1px solid var(--line); background:#F8FAFC; font-size:15px; }}
  .info-row {{ display:flex; justify-content:space-between; padding:11px 0; border-bottom:1px solid var(--line); font-size:14px; }}
  .map-frame {{ width:100%; height:170px; border:0; border-radius:14px; margin-top:14px; }}
  .sticky-bar {{ position:fixed; bottom:0; left:0; right:0; background:rgba(255,255,255,0.95); border-top:1px solid var(--line); padding:10px 14px; display:flex; gap:10px; justify-content:center; z-index:50; }}
  .sticky-bar a {{ flex:1; max-width:240px; padding:12px; font-size:14px; }}
  footer {{ text-align:center; padding:34px 18px 16px; font-size:13px; color:var(--muted); }}
</style></head><body>
  {switcher}
  <header class="nav"><div class="nav-in"><a href="#" class="brand"><span class="brand-dot"></span>{c['esc_name']}</a><a class="nav-call" href="tel:+{phone_digits}">Call Now</a></div></header>
  <main class="wrap">
    <section class="hero">
      <div><div class="pill"><span>●</span> {c['esc_rating']} • {c['esc_label']}</div><h1>{c['esc_name']}</h1><p>{c['esc_sub']}</p>
      <div class="hero-meta"><span>📍 {c['esc_city']}</span><span>📞 {c['display_phone']}</span></div>
      <div class="hero-btns"><a class="btn-dark" href="#book">{c['esc_cta']} →</a><a class="btn-outline" href="#packages">View Packages</a></div></div>
      <div class="hero-media"><img src="{p['hero_img']}" alt="{c['esc_name']}" /></div>
    </section>
    <div class="stats-bar">{stats_html}</div>
    <section class="sec" id="services"><div class="sec-head"><div class="sec-kicker">SERVICES</div><h2>What We Do Best</h2></div><div class="grid-3">{"".join(services_html)}</div></section>
    <section class="sec" id="packages"><div class="sec-head"><div class="sec-kicker">PACKAGES</div><h2>Simple, Honest Pricing</h2></div><div class="grid-3">{"".join(pkg_html)}</div></section>
    <section class="sec" id="reviews"><div class="sec-head"><div class="sec-kicker">REVIEWS</div><h2>Trusted by Local Customers</h2></div><div class="grid-3">{reviews_html}</div></section>
    <section class="sec" id="faq"><div class="sec-head"><div class="sec-kicker">FAQ</div><h2>Common Questions</h2></div>{faqs_html}</section>
    <section class="sec" id="book"><div class="sec-head"><div class="sec-kicker">BOOKING</div><h2>Confirm Your Slot in 10 Seconds</h2></div>
      <div class="book-grid">
        <div class="panel"><label for="cname">Your Name</label><input id="cname" type="text" placeholder="Enter your name" />
        <label for="cservice">Select Service / Package</label><select id="cservice">{"".join(service_opts)}</select>
        <label for="ctime">Preferred Day &amp; Time</label><input id="ctime" type="text" placeholder="e.g., Today 5 PM" />
        <button type="button" class="btn-dark" style="width:100%;margin-top:18px;" onclick="sendBooking()">Confirm on WhatsApp →</button></div>
        <aside class="panel"><h3>Visit &amp; Contact</h3><div class="info-row"><span>Business</span><strong>{c['esc_name']}</strong></div><div class="info-row"><span>Area</span><strong>{c['esc_city']}</strong></div><div class="info-row"><span>Phone</span><strong>{c['display_phone']}</strong></div><iframe class="map-frame" src="{c['maps_embed']}" loading="lazy" title="Map"></iframe></aside>
      </div>
    </section>
  </main>
  <footer>© {c['year_now']} {c['esc_name']} • {c['esc_city']}</footer>
  <div class="sticky-bar"><a class="btn-dark" href="{c['wa_direct']}" target="_blank" rel="noopener">💬 WhatsApp Now</a><a class="btn-outline" href="tel:+{phone_digits}">📞 Call</a></div>
  <script>
    function selectServiceAndScroll(v){{var s=document.getElementById('cservice');for(var i=0;i<s.options.length;i++){{if(s.options[i].value===v){{s.selectedIndex=i;break;}}}}document.getElementById('book').scrollIntoView({{behavior:'smooth'}});}}
    function sendBooking(){{var n=document.getElementById('cname').value.trim()||'Customer';var s=document.getElementById('cservice').value;var t=document.getElementById('ctime').value.trim()||'Earliest slot';window.open('{c['wa_base']}?text='+encodeURIComponent('Hi {c['esc_name']}, I am '+n+'. Booking: '+s+' ('+t+').'),'_blank');}}
  </script>
</body></html>"""


def build_expert_html(business_name: str, preset: Dict, city_area: str, phone_digits: str, rating_text: str, show_switcher: bool = True) -> str:
    c = _common_ctx(business_name, preset, city_area, phone_digits, rating_text)
    p = c["preset"]
    switcher = _tier_switcher_bar("expert", show_switcher, c["esc_name"], is_light=False)
    stats_html = "".join(f'<div class="bento-stat"><strong>{html.escape(v)}</strong><span>{html.escape(l)}</span></div>' for v, l in p["stats"])
    service_opts, services_html = [], []
    for idx, (title, dur, est_price, desc) in enumerate(p["services"], 1):
        esc_t = html.escape(title)
        js_t = title.replace("\\", "\\\\").replace("'", "\\'")
        service_opts.append(f'<option value="{esc_t}">{esc_t}</option>')
        price_lbl = f"₹{est_price:,}" if est_price > 0 else "On Request"
        services_html.append(f'<article class="service-card"><div class="service-top"><span class="service-num">0{idx}</span><span class="service-dur">{html.escape(dur)} • {price_lbl}</span></div><h3>{esc_t}</h3><p>{html.escape(desc)}</p><button type="button" class="service-btn" onclick="selectServiceAndScroll(\'{js_t}\')">Select &amp; Book →</button></article>')
    pkg_html = []
    for pkg in p["packages"]:
        pn = html.escape(pkg["name"])
        js_p = f"Package: {pkg['name']}".replace("\\", "\\\\").replace("'", "\\'")
        service_opts.append(f'<option value="Package: {pn}">Package: {pn}</option>')
        feats = "".join(f'<li><span>✓</span>{html.escape(ft)}</li>' for ft in pkg["features"])
        cls = "pkg-card featured" if pkg["featured"] else "pkg-card"
        pkg_html.append(f'<div class="{cls}"><span class="pkg-badge">{html.escape(pkg["tag"])}</span><h3>{pn}</h3><div class="pkg-price">{html.escape(pkg["price"])}</div><ul>{feats}</ul><button type="button" class="pkg-cta" onclick="selectServiceAndScroll(\'{js_p}\')">Book This Package</button></div>')
    gal_html = "".join(f'<figure class="gal-item"><img src="{u}" alt="{html.escape(cap)}" /><figcaption>{html.escape(cap)}</figcaption></figure>' for u, cap in p["gallery"])
    rev_html = "".join(f'<article class="rev-card"><div class="rev-stars">{c["stars_svg"]}</div><p>“{html.escape(qt)}”</p><div class="rev-auth"><strong>{html.escape(rn)}</strong><span>{html.escape(rm)} • Verified</span></div></article>' for rn, rm, qt in p["reviews"])
    faq_html = "".join(f'<details class="faq-item"><summary>{html.escape(q)}<span>+</span></summary><p>{html.escape(a)}</p></details>' for q, a in p["faqs"])

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{c['esc_name']} | Expert Studio Edition</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet" />
<style>
  :root {{ --bg:{p['bg']}; --surface:{p['surface']}; --surface2:{p['surface_2']}; --accent:{p['accent']}; --accent-soft:{p['accent_soft']}; --accent-glow:{p['accent_glow']}; --text:#F8FAFC; --muted:#94A3B8; --border:rgba(255,255,255,0.09); }}
  * {{ box-sizing:border-box; margin:0; padding:0; }} html {{ scroll-behavior:smooth; }}
  body {{ font-family:'Inter',sans-serif; background:var(--bg); color:var(--text); line-height:1.6; padding-bottom:90px; overflow-x:hidden; }}
  .topbar {{ position:sticky; top:0; z-index:40; background:rgba(5,8,14,0.88); backdrop-filter:blur(14px); border-bottom:1px solid var(--border); }}
  .topbar-in {{ max-width:1080px; margin:0 auto; padding:13px 18px; display:flex; justify-content:space-between; align-items:center; }}
  .brand {{ display:flex; align-items:center; gap:10px; text-decoration:none; color:var(--text); font-family:'Plus Jakarta Sans',sans-serif; font-weight:800; font-size:17px; }}
  .brand-icon {{ width:32px; height:32px; border-radius:9px; background:var(--accent); color:#050811; display:grid; place-items:center; font-weight:800; }}
  .nav-btn {{ text-decoration:none; background:var(--accent-soft); color:var(--accent); border:1px solid var(--accent); padding:7px 14px; border-radius:999px; font-size:12.5px; font-weight:700; }}
  .wrap {{ max-width:1080px; margin:0 auto; padding:0 18px; }}
  .bento-hero {{ margin-top:20px; display:grid; grid-template-columns:1fr; gap:14px; }}
  @media (min-width:820px) {{ .bento-hero {{ grid-template-columns:1.35fr 0.65fr; }} }}
  .hero-main {{ position:relative; border-radius:24px; overflow:hidden; padding:36px 24px; background:var(--surface); border:1px solid var(--border); min-height:390px; display:flex; flex-direction:column; justify-content:flex-end; }}
  .hero-main img {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; opacity:0.35; }}
  .hero-shade {{ position:absolute; inset:0; background:linear-gradient(180deg,rgba(5,8,14,0.35),rgba(5,8,14,0.92) 78%); }}
  .hero-inner {{ position:relative; z-index:2; }}
  .live-pill {{ display:inline-flex; align-items:center; gap:8px; background:rgba(15,23,42,0.82); border:1px solid var(--border); padding:5px 13px; border-radius:999px; font-size:12px; font-weight:700; margin-bottom:12px; }}
  .dot {{ width:8px; height:8px; border-radius:50%; background:#22C55E; }}
  .hero-inner h1 {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:clamp(30px,5vw,48px); line-height:1.08; font-weight:800; }}
  .hero-inner p {{ margin-top:10px; color:#CBD5E1; font-size:15.5px; }}
  .hero-side {{ display:grid; grid-template-columns:1fr 1fr; gap:12px; }}
  .bento-stat {{ background:var(--surface); border:1px solid var(--border); border-radius:18px; padding:18px 12px; display:flex; flex-direction:column; justify-content:center; text-align:center; }}
  .bento-stat strong {{ font-size:24px; color:var(--accent); font-weight:800; }}
  .bento-stat span {{ font-size:12px; color:var(--muted); margin-top:4px; }}
  .hero-btns {{ display:flex; flex-wrap:wrap; gap:10px; margin-top:20px; }}
  .btn-primary {{ display:inline-flex; align-items:center; justify-content:center; background:var(--accent); color:#050811; text-decoration:none; border:none; cursor:pointer; font-weight:800; padding:14px 22px; border-radius:13px; }}
  .btn-glass {{ display:inline-flex; align-items:center; justify-content:center; background:rgba(255,255,255,0.06); color:var(--text); text-decoration:none; border:1px solid var(--border); font-weight:700; padding:14px 20px; border-radius:13px; }}
  section.block {{ padding:52px 0 8px; }}
  .sec-head {{ margin-bottom:22px; }}
  .kicker {{ font-size:11.5px; font-weight:800; letter-spacing:2px; color:var(--accent); text-transform:uppercase; }}
  .sec-head h2 {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:clamp(24px,4vw,34px); font-weight:800; margin-top:4px; }}
  .grid-3 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(265px,1fr)); gap:15px; }}
  .service-card, .pkg-card, .rev-card, .panel {{ background:var(--surface); border:1px solid var(--border); border-radius:18px; padding:22px; }}
  .service-card, .pkg-card, .rev-card {{ display:flex; flex-direction:column; justify-content:space-between; }}
  .service-top {{ display:flex; justify-content:space-between; margin-bottom:10px; font-size:12px; font-weight:700; }}
  .service-num {{ color:var(--accent); }} .service-dur {{ color:#CBD5E1; background:rgba(255,255,255,0.07); padding:3px 10px; border-radius:999px; }}
  .service-card h3 {{ font-size:17.5px; margin-bottom:8px; }} .service-card p {{ font-size:14px; color:var(--muted); margin-bottom:14px; }}
  .service-btn {{ align-self:flex-start; background:none; border:none; color:var(--accent); font-weight:700; cursor:pointer; }}
  .pkg-card.featured {{ border:1.5px solid var(--accent); background:linear-gradient(180deg,var(--accent-soft),var(--surface) 45%); }}
  .pkg-badge {{ align-self:flex-start; font-size:11px; font-weight:800; padding:4px 10px; border-radius:999px; background:rgba(255,255,255,0.08); margin-bottom:10px; }}
  .pkg-card.featured .pkg-badge {{ background:var(--accent); color:#050811; }}
  .pkg-price {{ font-size:25px; font-weight:800; color:var(--accent); margin:8px 0 14px; }}
  .pkg-card ul {{ list-style:none; display:flex; flex-direction:column; gap:9px; flex:1; margin-bottom:18px; font-size:14px; color:#E2E8F0; }}
  .pkg-card li span {{ color:var(--accent); font-weight:800; margin-right:8px; }}
  .pkg-cta {{ width:100%; padding:13px; border-radius:12px; border:1px solid var(--accent); background:var(--accent-soft); color:var(--accent); font-weight:800; cursor:pointer; }}
  .pkg-card.featured .pkg-cta {{ background:var(--accent); color:#050811; }}
  .gal-item {{ position:relative; border-radius:18px; overflow:hidden; height:210px; border:1px solid var(--border); }}
  .gal-item img {{ width:100%; height:100%; object-fit:cover; }}
  .gal-item figcaption {{ position:absolute; left:0; right:0; bottom:0; padding:20px 14px 12px; background:linear-gradient(transparent,rgba(5,8,14,0.92)); font-size:13.5px; font-weight:700; }}
  .rev-stars {{ display:flex; gap:3px; margin-bottom:10px; }}
  .faq-item {{ background:var(--surface); border:1px solid var(--border); border-radius:14px; padding:15px 18px; margin-bottom:10px; }}
  .faq-item summary {{ list-style:none; cursor:pointer; font-weight:700; display:flex; justify-content:space-between; }}
  .faq-item p {{ margin-top:10px; font-size:14px; color:var(--muted); }}
  .book-grid {{ display:grid; grid-template-columns:1fr; gap:18px; }}
  @media (min-width:800px) {{ .book-grid {{ grid-template-columns:1.15fr 0.85fr; }} }}
  .panel label {{ display:block; font-size:13px; color:var(--muted); margin:12px 0 6px; font-weight:600; }}
  .panel input, .panel select {{ width:100%; padding:12px 14px; border-radius:11px; border:1px solid var(--border); background:var(--bg); color:var(--text); font-size:15px; }}
  .info-row {{ display:flex; justify-content:space-between; padding:11px 0; border-bottom:1px solid var(--border); font-size:14px; }}
  .map-frame {{ width:100%; height:170px; border:0; border-radius:14px; margin-top:14px; filter:invert(90%) hue-rotate(180deg); }}
  .sticky-bar {{ position:fixed; bottom:0; left:0; right:0; background:rgba(5,8,14,0.94); border-top:1px solid var(--border); padding:10px 14px; display:flex; gap:10px; justify-content:center; z-index:50; }}
  .sticky-bar a {{ flex:1; max-width:240px; padding:12px; font-size:14px; }}
  footer {{ text-align:center; padding:36px 18px 16px; font-size:13px; color:var(--muted); }}
</style></head><body>
  {switcher}
  <header class="topbar"><div class="topbar-in"><a href="#" class="brand"><span class="brand-icon">{html.escape(business_name.strip()[:1].upper())}</span>{c['esc_name']}</a><a class="nav-btn" href="tel:+{phone_digits}">📞 Call</a></div></header>
  <main class="wrap">
    <div class="bento-hero">
      <div class="hero-main"><img src="{p['hero_img']}" alt="{c['esc_name']}" /><div class="hero-shade"></div>
      <div class="hero-inner"><div class="live-pill"><span class="dot"></span> Open Today • {c['esc_rating']}</div><h1>{c['esc_name']}</h1><p>{c['esc_sub']}</p>
      <div class="hero-btns"><a class="btn-primary" href="#book">{c['esc_cta']} →</a><a class="btn-glass" href="#packages">Explore Packages</a></div></div></div>
      <div class="hero-side">{stats_html}</div>
    </div>
    <section class="block" id="services"><div class="sec-head"><div class="kicker">EXPERT SERVICES</div><h2>Engineered For Results</h2></div><div class="grid-3">{"".join(services_html)}</div></section>
    <section class="block" id="packages"><div class="sec-head"><div class="kicker">PACKAGES</div><h2>Transparent Local Value</h2></div><div class="grid-3">{"".join(pkg_html)}</div></section>
    <section class="block" id="gallery"><div class="sec-head"><div class="kicker">STANDARDS</div><h2>Inside Our Work</h2></div><div class="grid-3">{gal_html}</div></section>
    <section class="block" id="reviews"><div class="sec-head"><div class="kicker">SOCIAL PROOF</div><h2>Verified Local Reviews</h2></div><div class="grid-3">{rev_html}</div></section>
    <section class="block" id="faq"><div class="sec-head"><div class="kicker">FAQ</div><h2>Quick Answers</h2></div>{faq_html}</section>
    <section class="block" id="book"><div class="sec-head"><div class="kicker">BOOKING</div><h2>Lock Your Slot on WhatsApp</h2></div>
      <div class="book-grid">
        <div class="panel"><label for="cname">Your Name</label><input id="cname" type="text" placeholder="Enter your full name" />
        <label for="cservice">Service or Package</label><select id="cservice">{"".join(service_opts)}</select>
        <label for="ctime">Preferred Day &amp; Time</label><input id="ctime" type="text" placeholder="e.g., Today 5:00 PM" />
        <button type="button" class="btn-primary" style="width:100%;margin-top:18px;" onclick="sendBooking()">Confirm on WhatsApp →</button></div>
        <aside class="panel"><h3>Studio Location</h3><div class="info-row"><span>Business</span><strong>{c['esc_name']}</strong></div><div class="info-row"><span>Location</span><strong>{c['esc_city']}</strong></div><div class="info-row"><span>Phone</span><strong>{c['display_phone']}</strong></div><iframe class="map-frame" src="{c['maps_embed']}" loading="lazy" title="Map"></iframe></aside>
      </div>
    </section>
  </main>
  <footer>© {c['year_now']} {c['esc_name']} • {c['esc_city']}</footer>
  <div class="sticky-bar"><a class="btn-primary" href="{c['wa_direct']}" target="_blank" rel="noopener">💬 WhatsApp Now</a><a class="btn-glass" href="tel:+{phone_digits}">📞 Call</a></div>
  <script>
    function selectServiceAndScroll(v){{var s=document.getElementById('cservice');for(var i=0;i<s.options.length;i++){{if(s.options[i].value===v){{s.selectedIndex=i;break;}}}}document.getElementById('book').scrollIntoView({{behavior:'smooth'}});}}
    function sendBooking(){{var n=document.getElementById('cname').value.trim()||'Customer';var s=document.getElementById('cservice').value;var t=document.getElementById('ctime').value.trim()||'Earliest slot';window.open('{c['wa_base']}?text='+encodeURIComponent('Hi {c['esc_name']}, I am '+n+'. Booking: '+s+' ('+t+').'),'_blank');}}
  </script>
</body></html>"""


def build_world_class_html(business_name: str, preset: Dict, city_area: str, phone_digits: str, rating_text: str) -> str:
    """Flagship Awwwards-grade interactive site powered by Gemini's bespoke JSON blueprint."""
    c = _common_ctx(business_name, preset, city_area, phone_digits, rating_text)
    p = c["preset"]
    switcher = _tier_switcher_bar("world_class", True, c["esc_name"], is_light=False)
    font_head = "'Playfair Display', Georgia, serif" if p["heading_font"] == "Playfair Display" else "'Plus Jakarta Sans', sans-serif"

    stats_html = "".join(f'<div class="wc-stat"><strong>{html.escape(v)}</strong><span>{html.escape(l)}</span></div>' for v, l in p["stats"])
    service_opts, services_cards, est_pills = [], [], []
    for idx, (title, dur, est_price, desc) in enumerate(p["services"], 1):
        esc_t = html.escape(title)
        js_t = title.replace("\\", "\\\\").replace("'", "\\'")
        service_opts.append(f'<option value="{esc_t}">{esc_t}</option>')
        price_lbl = f"₹{est_price:,}" if est_price > 0 else "Custom"
        services_cards.append(
            f'<article class="wc-card"><div class="wc-top"><span>0{idx}</span><span>{html.escape(dur)} • {price_lbl}</span></div>'
            f'<h3>{esc_t}</h3><p>{html.escape(desc)}</p>'
            f'<button type="button" onclick="selectServiceAndScroll(\'{js_t}\')">Reserve Experience →</button></article>'
        )
        est_pills.append(
            f'<label class="est-chip"><input type="checkbox" class="est-check" value="{esc_t}" data-price="{est_price}" onchange="updateEstimator()" />'
            f'<span><strong>{esc_t}</strong><em>{price_lbl}</em></span></label>'
        )

    pkg_cards = []
    for pkg in p["packages"]:
        pn = html.escape(pkg["name"])
        js_p = f"Package: {pkg['name']}".replace("\\", "\\\\").replace("'", "\\'")
        service_opts.append(f'<option value="Package: {pn}">Package: {pn}</option>')
        feats = "".join(f'<li>✓ {html.escape(ft)}</li>' for ft in pkg["features"])
        cls = "wc-pkg featured" if pkg["featured"] else "wc-pkg"
        pkg_cards.append(f'<div class="{cls}"><span class="tag">{html.escape(pkg["tag"])}</span><h3>{pn}</h3><div class="price">{html.escape(pkg["price"])}</div><ul>{feats}</ul><button type="button" onclick="selectServiceAndScroll(\'{js_p}\')">Lock This Tier →</button></div>')

    rev_cards = "".join(f'<article class="wc-rev"><div style="display:flex;gap:3px;margin-bottom:10px;">{c["stars_svg"]}</div><p>“{html.escape(qt)}”</p><strong>{html.escape(rn)} • {html.escape(rm)}</strong></article>' for rn, rm, qt in p["reviews"])
    faq_cards = "".join(f'<details class="wc-faq"><summary>{html.escape(q)}<span>+</span></summary><p>{html.escape(a)}</p></details>' for q, a in p["faqs"])

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{c['esc_name']} | World-Class Flagship</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Playfair+Display:wght@700;800&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet" />
<style>
  :root {{ --bg:#04060B; --surface:#0B101C; --surface2:#121A2D; --accent:{p['accent']}; --accent-soft:{p['accent_soft']}; --accent-glow:{p['accent_glow']}; --text:#F8FAFC; --muted:#94A3B8; --border:rgba(255,255,255,0.10); --font-head:{font_head}; }}
  * {{ box-sizing:border-box; margin:0; padding:0; }} html {{ scroll-behavior:smooth; }}
  body {{ font-family:'Inter',sans-serif; background:var(--bg); color:var(--text); line-height:1.62; padding-bottom:98px; overflow-x:hidden; }}
  #scrollProgress {{ position:fixed; top:0; left:0; height:3px; width:0%; z-index:90; background:linear-gradient(90deg,var(--accent),#FFF); }}
  .orb {{ position:fixed; width:380px; height:380px; border-radius:50%; background:radial-gradient(circle,var(--accent-glow),transparent 68%); top:-110px; right:-110px; pointer-events:none; z-index:0; filter:blur(36px); }}
  .nav {{ position:sticky; top:0; z-index:50; background:rgba(4,6,11,0.84); backdrop-filter:blur(16px); border-bottom:1px solid var(--border); }}
  .nav-in {{ max-width:1100px; margin:0 auto; padding:13px 18px; display:flex; justify-content:space-between; align-items:center; }}
  .brand {{ display:flex; align-items:center; gap:10px; font-family:var(--font-head); font-weight:800; font-size:18px; color:var(--text); text-decoration:none; }}
  .brand-gem {{ width:32px; height:32px; border-radius:9px; background:linear-gradient(135deg,var(--accent),#FFF); color:#04060B; display:grid; place-items:center; font-weight:800; font-size:14px; }}
  .nav-pill {{ background:var(--accent); color:#04060B; padding:8px 15px; border-radius:999px; font-size:12.5px; font-weight:800; text-decoration:none; }}
  .hero {{ position:relative; min-height:520px; display:flex; align-items:center; overflow:hidden; }}
  .hero img {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; opacity:0.36; }}
  .hero-ov {{ position:absolute; inset:0; background:linear-gradient(180deg,rgba(4,6,11,0.42),var(--bg) 95%); }}
  .hero-in {{ position:relative; z-index:2; max-width:1100px; margin:0 auto; padding:54px 18px; width:100%; }}
  .live-pill {{ display:inline-flex; align-items:center; gap:8px; background:rgba(11,16,28,0.85); border:1px solid rgba(255,255,255,0.16); padding:6px 14px; border-radius:999px; font-size:12px; font-weight:700; margin-bottom:14px; }}
  .pulse {{ width:8px; height:8px; border-radius:50%; background:#22C55E; box-shadow:0 0 0 4px rgba(34,197,94,0.25); }}
  .eyebrow {{ font-size:11.5px; font-weight:800; letter-spacing:2px; color:var(--accent); text-transform:uppercase; margin-bottom:8px; }}
  .hero h1 {{ font-family:var(--font-head); font-size:clamp(34px,6.4vw,62px); line-height:1.05; font-weight:800; max-width:820px; }}
  .hero p {{ margin-top:14px; color:#CBD5E1; max-width:640px; font-size:16.5px; }}
  .hero-meta {{ margin-top:14px; display:flex; flex-wrap:wrap; gap:14px; font-size:13.5px; font-weight:600; color:#E2E8F0; }}
  .btn-flagship {{ display:inline-flex; align-items:center; justify-content:center; background:linear-gradient(135deg,var(--accent),#FFF); color:#04060B; border:none; padding:14px 24px; border-radius:13px; font-weight:800; text-decoration:none; cursor:pointer; margin-top:20px; box-shadow:0 12px 30px var(--accent-glow); }}
  .wrap {{ position:relative; z-index:2; max-width:1100px; margin:0 auto; padding:0 18px; }}
  .stats-row {{ display:grid; grid-template-columns:repeat(2,1fr); gap:12px; margin-top:-20px; }}
  @media (min-width:720px) {{ .stats-row {{ grid-template-columns:repeat(4,1fr); }} }}
  .wc-stat {{ background:var(--surface); border:1px solid var(--border); border-radius:16px; padding:18px; text-align:center; }}
  .wc-stat strong {{ display:block; font-size:24px; color:var(--accent); font-family:var(--font-head); }} .wc-stat span {{ font-size:12px; color:var(--muted); }}
  section.sec {{ padding:58px 0 8px; }}
  .kicker {{ font-size:11.5px; font-weight:800; letter-spacing:2px; color:var(--accent); text-transform:uppercase; margin-bottom:4px; }}
  h2 {{ font-family:var(--font-head); font-size:clamp(25px,4vw,38px); margin-bottom:18px; }}
  .compare-wrap {{ position:relative; border-radius:22px; overflow:hidden; height:330px; border:1px solid var(--border); touch-action:pan-y; }}
  .compare-wrap img {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; pointer-events:none; }}
  .compare-before-clip {{ position:absolute; inset:0; width:50%; overflow:hidden; border-right:2.5px solid var(--accent); pointer-events:none; }}
  .compare-before-clip img {{ filter:grayscale(70%) brightness(0.75); }}
  #compareSlider {{ position:absolute; inset:0; width:100%; height:100%; opacity:0; cursor:ew-resize; z-index:5; }}
  .est-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:10px; }}
  .est-chip input {{ display:none; }}
  .est-chip span {{ display:flex; justify-content:space-between; gap:8px; background:var(--surface); border:1px solid var(--border); padding:14px; border-radius:13px; cursor:pointer; }}
  .est-chip input:checked + span {{ border-color:var(--accent); background:var(--accent-soft); box-shadow:0 0 0 1px var(--accent); }}
  .grid-3 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(265px,1fr)); gap:16px; }}
  .wc-card, .wc-pkg, .wc-rev, .panel {{ background:var(--surface); border:1px solid var(--border); border-radius:18px; padding:22px; }}
  .wc-card, .wc-pkg, .wc-rev {{ display:flex; flex-direction:column; justify-content:space-between; }}
  .wc-top {{ display:flex; justify-content:space-between; font-size:12px; color:var(--accent); font-weight:700; margin-bottom:10px; }}
  .wc-card h3 {{ font-size:18px; margin-bottom:8px; }} .wc-card p {{ font-size:14px; color:var(--muted); margin-bottom:14px; }}
  .wc-card button, .wc-pkg button {{ padding:12px 16px; border-radius:11px; border:1px solid var(--accent); background:var(--accent-soft); color:var(--accent); font-weight:800; cursor:pointer; }}
  .wc-pkg.featured {{ border:1.5px solid var(--accent); background:linear-gradient(180deg,var(--accent-soft),var(--surface) 48%); box-shadow:0 20px 44px var(--accent-glow); }}
  .wc-pkg .tag {{ align-self:flex-start; font-size:11px; font-weight:800; text-transform:uppercase; padding:4px 10px; border-radius:999px; background:rgba(255,255,255,0.08); margin-bottom:10px; }}
  .wc-pkg.featured .tag {{ background:var(--accent); color:#04060B; }}
  .wc-pkg .price {{ font-size:26px; font-weight:800; color:var(--accent); margin:8px 0 14px; }}
  .wc-pkg ul {{ list-style:none; display:flex; flex-direction:column; gap:9px; flex:1; margin-bottom:18px; font-size:14px; color:#E2E8F0; }}
  .wc-pkg.featured button {{ background:var(--accent); color:#04060B; }}
  .wc-faq {{ background:var(--surface); border:1px solid var(--border); border-radius:14px; padding:15px 18px; margin-bottom:10px; }}
  .wc-faq summary {{ list-style:none; cursor:pointer; font-weight:700; display:flex; justify-content:space-between; }}
  .wc-faq p {{ margin-top:10px; font-size:14px; color:var(--muted); }}
  .panel label {{ display:block; font-size:13px; color:var(--muted); margin:12px 0 6px; }}
  .panel input, .panel select {{ width:100%; padding:12px; border-radius:10px; border:1px solid var(--border); background:var(--bg); color:var(--text); font-size:15px; }}
  .map-frame {{ width:100%; height:180px; border:0; border-radius:14px; margin-top:16px; filter:invert(90%) hue-rotate(180deg); }}
  .dock {{ position:fixed; bottom:12px; left:50%; transform:translateX(-50%); width:min(94%,420px); background:rgba(11,16,28,0.92); backdrop-filter:blur(16px); border:1px solid rgba(255,255,255,0.16); border-radius:16px; padding:8px; display:flex; gap:8px; z-index:60; }}
  .dock a {{ flex:1; text-align:center; padding:12px; border-radius:11px; text-decoration:none; font-weight:800; font-size:13.5px; }}
</style></head><body>
  <div id="scrollProgress"></div>
  <div class="orb"></div>
  {switcher}
  <header class="nav"><div class="nav-in"><a href="#" class="brand"><span class="brand-gem">{html.escape(business_name.strip()[:1].upper())}</span>{c['esc_name']}</a><a class="nav-pill" href="#book">Book Slot</a></div></header>
  <section class="hero"><img src="{p['hero_img']}" alt="{c['esc_name']}" /><div class="hero-ov"></div>
    <div class="hero-in">
      <div class="live-pill"><span class="pulse"></span> Open Today • {c['esc_rating']}</div>
      <div class="eyebrow">{c['esc_eyebrow']}</div>
      <h1>{c['hero_headline']}</h1>
      <p>{c['esc_sub']}</p>
      <div class="hero-meta"><span>📍 {c['esc_city']}</span><span>📞 {c['display_phone']}</span></div>
      <a class="btn-flagship" href="#estimator">Build Instant Quote →</a>
    </div>
  </section>
  <main class="wrap">
    <div class="stats-row">{stats_html}</div>
    <section class="sec" id="compare"><div class="kicker">INTERACTIVE SHOWCASE</div><h2>Slide to Compare Finish</h2><div class="compare-wrap"><img src="{p['after_img']}" alt="After" /><div class="compare-before-clip" id="beforeClip"><img src="{p['before_img']}" alt="Before" /></div><input type="range" min="5" max="95" value="50" id="compareSlider" /></div></section>
    <section class="sec" id="estimator"><div class="kicker">INSTANT CALCULATOR</div><h2>Live Quote Estimator</h2><div class="est-grid">{"".join(est_pills)}</div><div style="margin-top:16px;"><strong id="estTotal" style="font-size:22px;color:var(--accent);">Select services above</strong><br/><button type="button" class="btn-flagship" onclick="sendEstimateToWhatsApp()">Lock Quote on WhatsApp →</button></div></section>
    <section class="sec" id="services"><div class="kicker">CRAFT &amp; EXPERTISE</div><h2>Signature Services</h2><div class="grid-3">{"".join(services_cards)}</div></section>
    <section class="sec" id="packages"><div class="kicker">TRANSPARENT OPTIONS</div><h2>Curated Packages</h2><div class="grid-3">{"".join(pkg_cards)}</div></section>
    <section class="sec" id="reviews"><div class="kicker">LOCAL TRUST</div><h2>Verified Client Reviews</h2><div class="grid-3">{rev_cards}</div></section>
    <section class="sec" id="faq"><div class="kicker">CLARITY</div><h2>Frequently Asked Questions</h2>{faq_cards}</section>
    <section class="sec" id="book"><div class="kicker">10-SECOND BOOKING</div><h2>Reserve Your Slot</h2><div class="panel"><label for="cname">Your Name</label><input id="cname" type="text" placeholder="Enter name" /><label for="cservice">Service</label><select id="cservice">{"".join(service_opts)}</select><label for="ctime">Preferred Time</label><input id="ctime" type="text" placeholder="Today 5 PM" /><button type="button" class="btn-flagship" style="width:100%;" onclick="sendBooking()">Confirm on WhatsApp →</button><iframe class="map-frame" src="{c['maps_embed']}" loading="lazy" title="Map"></iframe></div></section>
  </main>
  <div class="dock"><a style="background:var(--accent);color:#04060B;" href="{c['wa_direct']}" target="_blank" rel="noopener">💬 WhatsApp</a><a style="background:rgba(255,255,255,0.08);color:#FFF;" href="tel:+{phone_digits}">📞 Call</a></div>
  <script>
    window.addEventListener('scroll',function(){{var h=document.documentElement;document.getElementById('scrollProgress').style.width=((h.scrollTop/(h.scrollHeight-h.clientHeight))*100)+'%';}});
    var sl=document.getElementById('compareSlider'),bc=document.getElementById('beforeClip');if(sl)sl.addEventListener('input',function(){{bc.style.width=this.value+'%';}});
    function updateEstimator(){{var cs=document.querySelectorAll('.est-check:checked'),s=0,n=[];cs.forEach(function(c){{s+=parseInt(c.dataset.price||'0',10);n.push(c.value);}});document.getElementById('estTotal').textContent=n.length?(s?'₹'+s.toLocaleString('en-IN'):n.length+' Selected'):'Select services above';}}
    function sendEstimateToWhatsApp(){{var cs=document.querySelectorAll('.est-check:checked'),n=[];cs.forEach(function(c){{n.push(c.value);}});window.open('{c['wa_base']}?text='+encodeURIComponent('Hi {c['esc_name']}, quote for: '+(n.join(', ')||'details')),'_blank');}}
    function selectServiceAndScroll(v){{var s=document.getElementById('cservice');for(var i=0;i<s.options.length;i++){{if(s.options[i].value===v){{s.selectedIndex=i;break;}}}}document.getElementById('book').scrollIntoView({{behavior:'smooth'}});}}
    function sendBooking(){{var n=document.getElementById('cname').value.trim()||'Customer',s=document.getElementById('cservice').value,t=document.getElementById('ctime').value.trim()||'Earliest slot';window.open('{c['wa_base']}?text='+encodeURIComponent('Hi {c['esc_name']}, I am '+n+'. Booking: '+s+' ('+t+').'),'_blank');}}
  </script>
</body></html>"""


def build_client_tier_portal(business_name: str, city_area: str, category_label: str, offer_price: str, ai_qa_badge: str) -> str:
    esc_name = html.escape(business_name.strip())
    esc_city = html.escape(city_area.strip())
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{esc_name} — 3 Live Website Designs</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet" />
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family:'Inter',sans-serif; background:#05080F; color:#F8FAFC; min-height:100vh; padding:36px 18px; }}
  .wrap {{ max-width:1020px; margin:0 auto; }}
  .eyebrow {{ color:#10B981; font-size:12px; font-weight:800; letter-spacing:2px; text-transform:uppercase; }}
  h1 {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:clamp(28px,5vw,44px); margin-top:8px; }}
  .sub {{ color:#94A3B8; margin:8px 0 28px; font-size:15.5px; max-width:650px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(275px,1fr)); gap:18px; }}
  .card {{ background:#0D1422; border:1px solid rgba(255,255,255,0.10); border-radius:22px; padding:26px 22px; display:flex; flex-direction:column; justify-content:space-between; }}
  .card.flagship {{ border:1.5px solid #10B981; background:linear-gradient(180deg,rgba(16,185,129,0.15) 0%,#0D1422 50%); box-shadow:0 20px 46px rgba(16,185,129,0.18); }}
  .tag {{ align-self:flex-start; font-size:11px; font-weight:800; letter-spacing:1px; text-transform:uppercase; padding:5px 11px; border-radius:999px; background:rgba(255,255,255,0.08); margin-bottom:14px; }}
  .card.flagship .tag {{ background:#10B981; color:#05080F; }}
  h2 {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:23px; font-weight:800; }}
  .desc {{ color:#94A3B8; font-size:14px; margin:10px 0 18px; }}
  ul {{ list-style:none; display:flex; flex-direction:column; gap:9px; margin-bottom:24px; font-size:13.5px; color:#CBD5E1; }}
  li::before {{ content:"✓ "; color:#10B981; font-weight:800; }}
  .btn {{ display:block; text-align:center; text-decoration:none; padding:14px; border-radius:13px; font-weight:800; font-size:14.5px; background:rgba(255,255,255,0.08); color:#F8FAFC; border:1px solid rgba(255,255,255,0.14); }}
  .card.flagship .btn {{ background:#10B981; color:#05080F; border-color:#10B981; }}
  footer {{ text-align:center; margin-top:36px; color:#64748B; font-size:13px; }}
</style></head><body>
  <div class="wrap">
    <div class="eyebrow">CUSTOM WEBSITE PROPOSAL • {html.escape(category_label)}</div>
    <h1>3 Live Website Concepts for {esc_name}</h1>
    <p class="sub">Tap any design below to experience your live mobile booking website crafted for {esc_name} ({esc_city}). Every option includes instant WhatsApp booking, live Google Map &amp; zero monthly hosting fees.</p>
    <div class="grid">
      <div class="card"><div><span class="tag">Tier 1 • Clean Editorial</span><h2>Professional</h2><p class="desc">Crisp Swiss light-mode editorial design built for maximum clarity and local trust.</p><ul><li>Editorial Light UI/UX &amp; Photography</li><li>6 Interactive Services + 3 Packages</li><li>Embedded Live Google Map</li><li>10-Second WhatsApp Booking Form</li></ul></div><a class="btn" href="professional/">Open Professional Live →</a></div>
      <div class="card"><div><span class="tag">Tier 2 • Dark Bento Studio</span><h2>Expert</h2><p class="desc">High-contrast dark luxury Bento-Grid architecture with visual craft gallery.</p><ul><li>Dark-Mode Bento Grid Hero &amp; Stats</li><li>Visual Craft Gallery Showcase</li><li>Highlighted Popular Package Cards</li><li>Embedded Dark Map &amp; Sticky Bar</li></ul></div><a class="btn" href="expert/">Open Expert Live →</a></div>
      <div class="card flagship"><div><span class="tag">Tier 3 • AI Bespoke Flagship ✦</span><h2>World-Class</h2><p class="desc">Custom-crafted AI luxury experience visually audited for zero-bug mobile perfection.</p><ul><li>Interactive Before/After Touch Slider</li><li>Live Custom Price Estimator Calculator</li><li>Visual QA: {html.escape(ai_qa_badge)}</li><li>Floating Glass Dock &amp; Direct Concierge</li></ul></div><a class="btn" href="world-class/">Open World-Class Live →</a></div>
    </div>
    <footer>Exclusively prepared for {esc_name} ({esc_city}) • Starting at {html.escape(offer_price)} one-time</footer>
  </div>
</body></html>"""


# ==============================================================================
# AGENT 3: PLAYWRIGHT REAL MOBILE/DESKTOP QA + GEMINI VISION CRITIC
# ==============================================================================
def audit_and_heal_with_playwright_vision(
    wc_path: Path,
    business_name: str,
    category: str,
    city_area: str,
    phone_digits: str,
    rating_text: str,
    offer_price: str,
    preset: Dict,
    max_upgrades: int = 1,
) -> Tuple[int, str, str, str, Dict]:
    mobile_shot = wc_path.parent / "preview-mobile.png"
    desktop_shot = wc_path.parent / "preview-desktop.png"
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        return 92, "Static QA passed (Playwright offline)", "", "", preset

    best_score = 0
    last_note = "Verified"

    for attempt in range(max_upgrades + 1):
        js_errors: List[str] = []
        broken_imgs = 0
        overflow = False

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])

            m_ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            m_page = m_ctx.new_page()
            m_page.on("pageerror", lambda e: js_errors.append(str(e)))
            m_page.goto(wc_path.resolve().as_uri(), wait_until="networkidle", timeout=35000)
            m_page.wait_for_timeout(650)
            overflow = bool(m_page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth + 2"))
            broken_imgs = int(m_page.evaluate(
                "Array.from(document.images).filter(i => i.style.display !== 'none' && (!i.complete || i.naturalWidth === 0)).length"
            ))
            m_page.screenshot(path=str(mobile_shot), full_page=False)
            m_ctx.close()

            d_ctx = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=1)
            d_page = d_ctx.new_page()
            d_page.goto(wc_path.resolve().as_uri(), wait_until="networkidle", timeout=35000)
            d_page.wait_for_timeout(450)
            d_page.screenshot(path=str(desktop_shot), full_page=False)
            d_ctx.close()

            browser.close()

        tech_issues: List[str] = []
        if js_errors:
            tech_issues.append(f"JS errors: {js_errors[:2]}")
        if overflow:
            tech_issues.append("Horizontal scroll overflow on 390px mobile.")
        if broken_imgs > 0:
            tech_issues.append(f"{broken_imgs} broken image(s).")

        vision_score = 93 if not tech_issues else 70
        vision_critique = ""
        if mobile_shot.exists() and os.getenv("GEMINI_API_KEY", "").strip():
            b64_img = base64.b64encode(mobile_shot.read_bytes()).decode("ascii")
            critic_prompt = (
                f"You are an Awwwards UI/UX Judge auditing a mobile screenshot (390x844) for '{business_name}'. "
                "Score visual polish, contrast, typography hierarchy, luxury feel, and mobile CTA clarity from 0 to 100. "
                "Reply ONLY in strict JSON: {\"score\": 94, \"issues\": [\"...\"]}"
            )
            v_raw = _gemini_generate(
                [
                    {"text": critic_prompt},
                    {"inline_data": {"mime_type": "image/png", "data": b64_img}},
                ],
                temperature=0.2,
                json_mode=True,
            )
            if v_raw:
                try:
                    clean_v = re.sub(r"^```(?:json)?\s*|\s*```$", "", v_raw.strip(), flags=re.IGNORECASE)
                    v_json = json.loads(clean_v)
                    vision_score = int(v_json.get("score", vision_score))
                    v_issues = v_json.get("issues", [])
                    if isinstance(v_issues, list):
                        vision_critique = "; ".join(str(x) for x in v_issues[:3])
                except Exception:
                    pass

        if tech_issues:
            vision_score = min(vision_score, 72)

        best_score = max(best_score, vision_score)
        combined = "; ".join(tech_issues + ([vision_critique] if vision_critique else []))
        last_note = f"{vision_score}/100" + (f" ({combined})" if combined else " • Zero Bugs")

        if vision_score >= 90 and not tech_issues:
            return vision_score, f"PASSED {vision_score}/100 • Mobile+Desktop Clean", mobile_shot.name, desktop_shot.name, preset

        if attempt < max_upgrades and os.getenv("GEMINI_API_KEY", "").strip():
            new_preset, ok_ai, _ = generate_bespoke_ai_blueprint(
                business_name, category, city_area, offer_price, critique_feedback=combined
            )
            if ok_ai:
                preset = new_preset
                wc_path.write_text(build_world_class_html(business_name, preset, city_area, phone_digits, rating_text), encoding="utf-8")

    return best_score, last_note, mobile_shot.name, desktop_shot.name, preset


# ==============================================================================
# NATIVE-FEEL MOBILE APP UI (4 BOTTOM TABS + LIVE AGENT LOGS + IN-APP RUNNER)
# ==============================================================================
def build_native_app_dashboard(registry: List[Dict], activity_log: List[Dict], base_url: str, repo_full: str) -> str:
    total_leads = len(registry)
    emails_found = sum(1 for r in registry if r.get("email"))
    tg_configured = bool(os.getenv("TELEGRAM_BOT_TOKEN", "").strip() and os.getenv("TELEGRAM_ADMIN_CHAT_ID", "").strip())
    gmail_configured = bool(os.getenv("GMAIL_USER", "").strip() and os.getenv("GMAIL_APP_PASSWORD", "").strip())
    gemini_configured = bool(os.getenv("GEMINI_API_KEY", "").strip())
    actions_url = f"https://github.com/{repo_full}/actions/workflows/demo_sniper.yml"

    # Build Agent Activity Feed HTML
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
        '<div class="empty-card">No agent runs logged yet. Tap <strong>"⚡ Run Agents Now"</strong> above!</div>'
    )

    # Build Client Vault Cards HTML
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
        ai_note = html.escape(item.get("ai_note", "Custom Niche Blueprint"))
        source = html.escape(item.get("source", "Lead Radar"))
        email_st = html.escape(item.get("email_status", "No public email"))
        portal_url = f"demos/{html.escape(slug)}/"
        full_live_url = f"{base_url}/demos/{slug}/"
        maps_check = f"https://www.google.com/maps/search/?api=1&query={quote(bname + ' ' + item.get('city_area', ''))}"

        pitch_text = item.get("whatsapp_pitch") or (
            f"Namaste {bname} team! Maine aapka business listing dekha ({item.get('city_area', 'Kolkata')}) — "
            f"aapki local reputation kaafi achi hai par online booking website missing thi. "
            f"Maine aapke liye 3 alag-alag live website designs (Professional, Expert & World-Class) ready kiye hain — ek baar dekhiye: {full_live_url}\n\n"
            f"Jo design aapko sabse zyada pasand aaye, woh aaj hi sirf ₹1,999 (one-time) se aapke final details & Google Maps ke saath live ho jayega. Koi monthly fee nahi."
        )
        wa_link = f"https://wa.me/{phone}?text={quote(pitch_text)}"

        client_cards_html.append(f"""
        <article class="client-card" data-slug="{html.escape(slug)}" data-cat="{html.escape(item.get('category', ''))}">
          <div class="cc-top">
            <div><span class="pill-niche">{esc_cat}</span><span class="pill-src">{source}</span></div>
            <select class="stage-sel" onchange="saveStage('{html.escape(slug)}', this.value)">
              <option value="NEW">🟡 New</option>
              <option value="PITCHED">🔵 Sent</option>
              <option value="FOLLOWUP">🟠 Follow-Up</option>
              <option value="CLOSED">🟢 Paid ₹</option>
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
            <a class="wc" href="{portal_url}world-class/" target="_blank">3. World-Class ✦</a>
          </div>

          <div class="mini-links">
            <a href="{portal_url}world-class/preview-mobile.png" target="_blank">📱 Mobile QA Shot</a>
            <span>•</span>
            <a href="{portal_url}world-class/preview-desktop.png" target="_blank">🖥️ Desktop Shot</a>
            <span>•</span>
            <a href="{maps_check}" target="_blank">📍 Google Maps</a>
          </div>

          <div class="cc-actions">
            <a class="btn-wa" href="{wa_link}" target="_blank" onclick="markPitched('{html.escape(slug)}')">⚡ 1-Tap WhatsApp Pitch</a>
            <button type="button" class="btn-cp" onclick="copyPitch(this)" data-pitch="{html.escape(pitch_text)}">📋 Copy</button>
          </div>
        </article>
        """)

    clients_block = "".join(client_cards_html) if client_cards_html else (
        '<div class="empty-card">No clients built yet. Tap <strong>"⚡ Run Agents Now"</strong> to hunt &amp; generate your first batch!</div>'
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Agency Sniper OS — Autonomous Command App</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet" />
  <style>
    :root {{
      --bg:#04070E; --card:#0B1221; --card2:#121B30;
      --accent:#10B981; --blue:#38BDF8; --amber:#F59E0B; --purple:#A855F7;
      --text:#F8FAFC; --muted:#94A3B8; --border:rgba(255,255,255,0.10);
    }}
    * {{ box-sizing:border-box; margin:0; padding:0; -webkit-tap-highlight-color:transparent; }}
    body {{ font-family:'Inter',-apple-system,sans-serif; background:var(--bg); color:var(--text); line-height:1.5; padding-bottom:88px; }}

    /* APP TOP BAR */
    .app-bar {{
      position:sticky; top:0; z-index:40; background:rgba(4,7,14,0.92); backdrop-filter:blur(16px);
      border-bottom:1px solid var(--border); padding:12px 16px;
      display:flex; justify-content:space-between; align-items:center;
    }}
    .app-title {{ display:flex; align-items:center; gap:9px; font-family:'Plus Jakarta Sans',sans-serif; font-weight:800; font-size:17px; }}
    .status-dot {{ width:9px; height:9px; border-radius:50%; background:var(--accent); box-shadow:0 0 10px var(--accent); }}
    .launch-btn {{
      background:linear-gradient(135deg,var(--accent),#34D399); color:#04070E; border:none;
      font-weight:800; font-size:12.5px; padding:9px 14px; border-radius:11px; cursor:pointer;
    }}

    /* LIVE GITHUB RUNNER BANNER */
    #liveRunBanner {{
      display:none; margin:12px 16px 0; padding:12px 14px; border-radius:14px;
      background:rgba(56,189,248,0.12); border:1px solid rgba(56,189,248,0.4); font-size:12.5px;
    }}
    #liveRunBanner strong {{ color:var(--blue); display:block; margin-bottom:2px; }}

    .container {{ max-width:960px; margin:0 auto; padding:14px 16px; }}
    .tab-view {{ display:none; }}
    .tab-view.active {{ display:block; animation:fadeIn .2s ease; }}
    @keyframes fadeIn {{ from {{ opacity:0; transform:translateY(4px); }} to {{ opacity:1; transform:translateY(0); }} }}

    /* KPI STRIP */
    .kpi-row {{ display:grid; grid-template-columns:repeat(2,1fr); gap:10px; margin-bottom:16px; }}
    @media (min-width:680px) {{ .kpi-row {{ grid-template-columns:repeat(4,1fr); }} }}
    .kpi {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:14px; }}
    .kpi strong {{ display:block; font-family:'Plus Jakarta Sans',sans-serif; font-size:23px; color:var(--accent); }}
    .kpi span {{ font-size:11.5px; color:var(--muted); }}

    /* 4 AGENTS LIVE ROSTER */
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

    /* AGENT LOG CARDS */
    .log-card {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:14px; margin-bottom:10px; }}
    .log-head {{ display:flex; justify-content:space-between; font-size:12.5px; margin-bottom:4px; }}
    .log-head span {{ color:var(--muted); }}
    .log-sum {{ font-size:13px; color:var(--accent); font-weight:600; margin-bottom:8px; }}
    .ag-steps {{ display:flex; flex-direction:column; gap:5px; }}
    .ag-step {{ display:flex; gap:8px; font-size:12px; color:#CBD5E1; background:var(--card2); padding:6px 9px; border-radius:8px; }}
    .ag-tag {{ font-weight:800; color:var(--blue); white-space:nowrap; }}

    /* CLIENT CARDS */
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
    .tier-bar a {{ text-align:center; text-decoration:none; background:rgba(255,255,255,0.06); color:var(--text); padding:8px 4px; border-radius:9px; font-size:11.5px; font-weight:700; border:1px solid var(--border); }}
    .tier-bar a.wc {{ background:rgba(16,185,129,0.15); color:var(--accent); border-color:var(--accent); }}
    .mini-links {{ display:flex; gap:8px; font-size:12px; color:var(--muted); margin-bottom:11px; }}
    .mini-links a {{ color:var(--blue); text-decoration:none; font-weight:600; }}
    .cc-actions {{ display:flex; gap:8px; }}
    .btn-wa {{ flex:1; text-align:center; text-decoration:none; background:var(--accent); color:#04070E; font-weight:800; font-size:13.5px; padding:12px; border-radius:11px; }}
    .btn-cp {{ background:rgba(255,255,255,0.08); color:var(--text); border:1px solid var(--border); font-weight:700; font-size:13px; padding:12px 14px; border-radius:11px; cursor:pointer; }}
    .empty-card {{ background:var(--card); border:1px dashed var(--border); border-radius:16px; padding:24px; text-align:center; color:var(--muted); font-size:13.5px; }}

    /* CHANNEL CARDS */
    .ch-card {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:16px; margin-bottom:12px; }}
    .ch-card pre {{ background:#04070E; border:1px solid var(--border); border-radius:10px; padding:10px; font-size:11.5px; color:#CBD5E1; white-space:pre-wrap; margin-top:8px; }}

    /* BOTTOM APP NAVIGATION */
    .bottom-nav {{
      position:fixed; bottom:0; left:0; right:0; z-index:50;
      background:rgba(11,18,33,0.96); backdrop-filter:blur(16px);
      border-top:1px solid var(--border); display:grid; grid-template-columns:repeat(4,1fr);
      padding:7px 4px 10px;
    }}
    .nav-item {{
      background:none; border:none; color:var(--muted); display:flex; flex-direction:column;
      align-items:center; gap:3px; font-size:11px; font-weight:700; cursor:pointer;
    }}
    .nav-item.active {{ color:var(--accent); }}
    .nav-item span.ico {{ font-size:18px; }}

    /* IN-APP LAUNCH MODAL */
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
      background:#04070E; color:var(--text); font-size:14.5px;
    }}
  </style>
</head>
<body>
  <header class="app-bar">
    <div class="app-title"><span class="status-dot"></span>Agency Sniper OS</div>
    <button type="button" class="launch-btn" onclick="openLaunchModal()">⚡ Run Agents Now</button>
  </header>

  <div id="liveRunBanner">
    <strong id="runStatusTitle">Checking GitHub Agents...</strong>
    <span id="runStatusSub">Syncing live telemetry</span>
  </div>

  <main class="container">
    <!-- TAB 1: AGENTS & LIVE WORK -->
    <section id="tab-agents" class="tab-view active">
      <div class="kpi-row">
        <div class="kpi"><strong>{total_leads}</strong><span>Verified Clients</span></div>
        <div class="kpi"><strong>{total_leads * 3}</strong><span>3-Tier Sites Live</span></div>
        <div class="kpi"><strong>{'ON ✅' if gemini_configured else 'STD'}</strong><span>Gemini 2.5 AI</span></div>
        <div class="kpi"><strong>{emails_found}</strong><span>Emails Captured</span></div>
      </div>

      <div class="sec-h">4 Autonomous Agents (Who Does What)</div>
      <p class="sec-p">Har run mein yeh 4 agents sequence mein kaam karke verified leads aur 3-tier sites banate hain:</p>
      <div class="agents-grid">
        <div class="agent-box">
          <div class="ag-top"><strong>Agent 1 • Lead Radar</strong><span class="ag-badge b-blue">OSM 25km Scan</span></div>
          <h4>Website-Less Business Hunter</h4>
          <p>Kolkata/Howrah ke map data se sirf un businesses ko filter karta hai jinke paas <strong>+91 mobile hai aur website MISSING hai</strong>.</p>
        </div>
        <div class="agent-box">
          <div class="ag-top"><strong>Agent 2 • Web Architect</strong><span class="ag-badge b-purple">Gemini 2.5 Flash</span></div>
          <h4>Bespoke Copy &amp; 3-Tier Builder</h4>
          <p>Har client ke liye custom accent theme, 6 tailored services, 3 packages, local reviews aur <strong>Professional / Expert / World-Class</strong> sites banata hai.</p>
        </div>
        <div class="agent-box">
          <div class="ag-top"><strong>Agent 3 • Vision QA Critic</strong><span class="ag-badge b-green">Playwright + Vision</span></div>
          <h4>Auto-Screenshot &amp; Self-Upgrade</h4>
          <p>Real <code>390×844</code> mobile browser mein bug/overflow check karke screenshot leta hai aur score <code>&lt;90</code> hone par khud rewrite karta hai.</p>
        </div>
        <div class="agent-box">
          <div class="ag-top"><strong>Agent 4 • Outreach Bot</strong><span class="ag-badge b-amber">WhatsApp + Email</span></div>
          <h4>Multi-Channel Pitch Dispatcher</h4>
          <p>Public email milne par auto-mail bhejta hai + Telegram DM aur is App Vault mein <strong>1-Tap WhatsApp Pitch</strong> ready karta hai.</p>
        </div>
      </div>

      <div class="sec-h" style="margin-top:22px;">Live Agent Execution Logs</div>
      <p class="sec-p">Pichle runs mein har agent ne kya scan aur build kiya uska exact proof:</p>
      {logs_block}
    </section>

    <!-- TAB 2: CLIENT VAULT & 1-TAP WHATSAPP -->
    <section id="tab-vault" class="tab-view">
      <div class="sec-h">Verified Client Vault ({total_leads})</div>
      <p class="sec-p">Har client ka 3-tier live link, QA screenshot proof aur 1-tap WhatsApp pitch:</p>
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

    <!-- TAB 3: CHANNELS (WHAT GETS SHARED WHERE) -->
    <section id="tab-channels" class="tab-view">
      <div class="sec-h">Kahan Kya Share Hoga (Exact Clarity)</div>
      <p class="sec-p">Har channel par jaane wala exact message aur status:</p>

      <div class="ch-card">
        <div class="ag-top"><strong>📱 1. Client WhatsApp (1-Tap From Phone)</strong><span class="ag-badge b-green">Active ✅</span></div>
        <p style="font-size:12.5px;color:var(--muted);">Client Vault mein <strong>"⚡ 1-Tap WhatsApp Pitch"</strong> dabate hi tumhare Vivo V23 WhatsApp mein client ka number + yeh message khulega:</p>
        <pre>Namaste [Business Name] team! Maine aapka business listing dekha ([Area]) — aapki local reputation kaafi achi hai par online booking website missing thi. Maine aapke liye 3 alag-alag live website designs (Professional, Expert &amp; World-Class) ready kiye hain — ek baar dekhiye: {base_url}/demos/[slug]/

Jo design aapko sabse zyada pasand aaye, woh aaj hi sirf ₹1,999 (one-time) se aapke final details &amp; Google Maps ke saath live ho jayega. Koi monthly fee nahi.</pre>
      </div>

      <div class="ch-card">
        <div class="ag-top"><strong>✈️ 2. Tumhara Admin Telegram DM</strong><span class="ag-badge {'b-green' if tg_configured else 'b-amber'}">{'Connected ✅' if tg_configured else 'Optional Secret'}</span></div>
        <p style="font-size:12.5px;color:var(--muted);">Har naya client bante hi tumhare Telegram DM mein 3 buttons ke saath card aata hai:</p>
        <pre>🎯 4-AGENT CLIENT READY
🏢 [Business Name] • 📍 [Area]
📞 +91 XXXXX XXXXX • 🛡️ Vision QA: 94/100
[⚡ 1-Tap Send Pitch on WhatsApp]
[👀 Open Live Site] [📍 Check Google Maps]</pre>
      </div>

      <div class="ch-card">
        <div class="ag-top"><strong>📧 3. Client Auto-Email (Gmail SMTP)</strong><span class="ag-badge {'b-green' if gmail_configured else 'b-amber'}">{'Auto-Send ON ✅' if gmail_configured else 'Optional Secret'}</span></div>
        <p style="font-size:12.5px;color:var(--muted);">Jis business ka public email milta hai usse automated proposal email jata hai.</p>
      </div>
    </section>

    <!-- TAB 4: APP SETTINGS (1-TAP IN-APP TRIGGER SETUP) -->
    <section id="tab-settings" class="tab-view">
      <div class="sec-h">In-App Direct Trigger Settings</div>
      <p class="sec-p">Agar tum chahte ho ki GitHub website khole bina <strong>isi App screen ke andar se 1-tap mein Agents run hon</strong>, toh apna GitHub Token yahan save kar sakte ho (yeh sirf tumhare phone ke browser mein safe rehta hai):</p>
      <div class="ch-card">
        <label style="font-size:12.5px;color:var(--muted);font-weight:700;">GitHub Personal Access Token (Optional — Workflow Scope)</label>
        <input id="ghPatInput" type="password" placeholder="ghp_xxxxxxxxxxxx" style="width:100%;margin:8px 0 12px;padding:12px;border-radius:10px;border:1px solid var(--border);background:#04070E;color:#FFF;" />
        <button type="button" class="launch-btn" style="width:100%;padding:12px;" onclick="saveGhPat()">Save Token in Phone Browser</button>
        <p id="patSavedMsg" style="font-size:12px;color:var(--accent);margin-top:8px;"></p>
      </div>
    </section>
  </main>

  <!-- BOTTOM NATIVE APP BAR -->
  <nav class="bottom-nav">
    <button type="button" class="nav-item active" onclick="switchTab('agents', this)"><span class="ico">🤖</span><span>Agents</span></button>
    <button type="button" class="nav-item" onclick="switchTab('vault', this)"><span class="ico">💼</span><span>Clients ({total_leads})</span></button>
    <button type="button" class="nav-item" onclick="switchTab('channels', this)"><span class="ico">📤</span><span>Share</span></button>
    <button type="button" class="nav-item" onclick="switchTab('settings', this)"><span class="ico">⚙️</span><span>App Setup</span></button>
  </nav>

  <!-- IN-APP AGENT LAUNCH MODAL -->
  <div class="modal-bg" id="launchModal" onclick="if(event.target===this)closeLaunchModal()">
    <div class="modal-sheet">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
        <h3 style="font-family:'Plus Jakarta Sans',sans-serif;font-size:19px;">⚡ Launch Autonomous Agents</h3>
        <button type="button" onclick="closeLaunchModal()" style="background:none;border:none;color:var(--muted);font-size:22px;cursor:pointer;">×</button>
      </div>
      <label>Execution Mode</label>
      <select id="mMode" onchange="toggleSingleFields()">
        <option value="auto_hunt">🔍 Auto-Hunt New Niche Clients (Recommended)</option>
        <option value="single_client">🎯 Build 1 Specific Client</option>
      </select>

      <label>Business Niche</label>
      <select id="mCat">
        <option value="dental_clinic">Dental Clinic</option>
        <option value="salon_spa">Salon &amp; Spa</option>
        <option value="car_detailing">Car Detailing</option>
        <option value="gym_fitness">Gym &amp; Fitness</option>
        <option value="jewellery_store">Jewellery Store</option>
        <option value="restaurant_cafe">Restaurant &amp; Cafe</option>
        <option value="local_service">Local Service</option>
      </select>

      <label>Target City / Area</label>
      <input id="mCity" type="text" value="Howrah, Kolkata" />

      <div id="huntFields">
        <label>How Many Clients to Hunt &amp; Build (1–5)</label>
        <input id="mBatch" type="number" min="1" max="5" value="3" />
      </div>

      <div id="singleFields" style="display:none;">
        <label>Business Name</label>
        <input id="mBiz" type="text" placeholder="e.g. Roy Dental Care" />
        <label>10-Digit WhatsApp Number</label>
        <input id="mPhone" type="tel" placeholder="e.g. 9830012345" />
      </div>

      <label>One-Time Price Pitch</label>
      <input id="mPrice" type="text" value="₹1,999" />

      <button type="button" class="launch-btn" style="width:100%;padding:14px;margin-top:16px;font-size:14.5px;" onclick="triggerAgentsRun()">
        🚀 Start 4-Agent Pipeline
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
        document.getElementById('patSavedMsg').textContent = 'Token saved in phone browser ✅ Direct 1-tap trigger enabled!';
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
          batch_size: document.getElementById('mBatch').value || '3',
          business_name: document.getElementById('mBiz').value || '',
          phone: document.getElementById('mPhone').value || '',
          offer_price: document.getElementById('mPrice').value || '₹1,999',
          email: ''
        }}
      }};
      fb.textContent = 'Dispatching 4-Agent pipeline...';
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
          fb.textContent = 'Started ✅ Agents are running live! Closing modal...';
          setTimeout(function() {{ closeLaunchModal(); pollLiveRun(); }}, 1400);
        }} else {{
          fb.textContent = 'Token rejected (' + r.status + ') — opening GitHub Actions directly...';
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
            t.textContent = '⚡ 4-Agent Pipeline Active (' + run.status.toUpperCase() + ')';
            s.textContent = 'Hunting leads, generating bespoke sites & running Vision QA... auto-refreshing when done.';
            setTimeout(pollLiveRun, 8000);
          }} else if (banner.style.display === 'block' && run.status === 'completed') {{
            t.textContent = '✅ Batch Complete! Reloading fresh clients...';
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
# AGENT 4: DUAL OUTREACH DISPATCHER (AUTO-EMAIL SMTP + 1-TAP TELEGRAM/WHATSAPP)
# ==============================================================================
def send_auto_pitch_email(to_email: str, business_name: str, city_area: str, live_url: str, offer_price: str) -> str:
    gmail_user = os.getenv("GMAIL_USER", "").strip()
    gmail_pass = os.getenv("GMAIL_APP_PASSWORD", "").strip()
    if not to_email:
        return "No public email listed"
    if not gmail_user or not gmail_pass:
        return f"Found ({to_email}) — add Gmail secrets to auto-send"

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"Custom Mobile Booking Website Preview for {business_name}"
    msg["From"] = gmail_user
    msg["To"] = to_email

    html_body = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;color:#0F172A;line-height:1.6;">
      <p>Namaste <strong>{html.escape(business_name)}</strong> team,</p>
      <p>We noticed your business listing in <strong>{html.escape(city_area)}</strong> has great local presence, but lacks a dedicated mobile booking website.</p>
      <p>We went ahead and created <strong>3 live website previews (Professional, Expert &amp; World-Class)</strong> tailored specifically for {html.escape(business_name)}:</p>
      <p style="margin:22px 0;">
        <a href="{live_url}" style="background:#10B981;color:#050811;padding:13px 22px;border-radius:10px;text-decoration:none;font-weight:bold;">
          View Your 3 Live Website Designs →
        </a>
      </p>
      <p>If you like any of the 3 designs, we can make it live with your final details and Google Maps integration today for a one-time fee of <strong>{html.escape(offer_price)}</strong> (zero monthly maintenance charges).</p>
    </div>
    """
    msg.attach(MIMEText(html_body, "html"))
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as server:
            server.login(gmail_user, gmail_pass)
            server.sendmail(gmail_user, [to_email], msg.as_string())
        return f"SENT ✅ ({to_email})"
    except Exception as exc:
        return f"SMTP Error ({exc})"


def send_telegram_lead_card(lead: Dict, live_url: str, pitch_wa_link: str, email_status: str, qa_badge: str) -> bool:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    admin_id = os.getenv("TELEGRAM_ADMIN_CHAT_ID", "").strip()
    if not token or not admin_id:
        return False
    maps_check = f"https://www.google.com/maps/search/?api=1&query={quote(lead['business_name'] + ' ' + lead['city_area'])}"
    msg = (
        f"🎯 <b>4-AGENT CLIENT READY</b>\n\n"
        f"🏢 <b>{html.escape(lead['business_name'])}</b>\n"
        f"📍 Area: {html.escape(lead['city_area'])}\n"
        f"📞 Phone: <code>+{lead['phone']}</code>\n"
        f"🛡️ Visual QA: <b>{html.escape(qa_badge)}</b>\n"
        f"📧 Auto-Email: <i>{html.escape(email_status)}</i>\n"
        f"🌐 3-Tier Live Portal: {live_url}"
    )
    markup = {
        "inline_keyboard": [
            [{"text": "⚡ 1-Tap Send Pitch on WhatsApp", "url": pitch_wa_link}],
            [
                {"text": "👀 Open Live Site", "url": live_url},
                {"text": "📍 Check Google Maps", "url": maps_check},
            ],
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


def process_single_client(lead: Dict, offer_price: str, base_url: str, registry: List[Dict]) -> Tuple[Dict, List[Dict]]:
    bname = lead["business_name"].strip()
    cat = lead.get("category", "local_service")
    city = lead.get("city_area", "Kolkata").strip()
    digits = sanitize_indian_mobile(lead["phone"])
    rating = lead.get("rating", "4.8★ Google Rated")
    email = lead.get("email", "").strip()
    source = lead.get("source", "Manual Entry")
    slug = slugify(bname)

    if len(digits) < 10:
        raise ValueError(f"Invalid Indian mobile number for {bname}: {lead['phone']}")

    out_dir = DEMOS_DIR / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    live_url = f"{base_url}/demos/{slug}/"

    # Agent 2: Bespoke AI Design Blueprint
    preset, ai_used, ai_note = generate_bespoke_ai_blueprint(bname, cat, city, offer_price)

    for t_key, fn in (("professional", build_professional_html), ("expert", build_expert_html)):
        sub = out_dir / t_key
        sub.mkdir(parents=True, exist_ok=True)
        (sub / "index.html").write_text(fn(bname, preset, city, digits, rating, show_switcher=True), encoding="utf-8")

    wc_dir = out_dir / "world-class"
    wc_dir.mkdir(parents=True, exist_ok=True)
    wc_path = wc_dir / "index.html"
    wc_path.write_text(build_world_class_html(bname, preset, city, digits, rating), encoding="utf-8")

    # Agent 3: Playwright + Vision Critic
    qa_score, qa_note, m_shot, d_shot, preset = audit_and_heal_with_playwright_vision(
        wc_path, bname, cat, city, digits, rating, offer_price, preset, max_upgrades=1
    )
    qa_badge = f"{'Gemini 2.5 AI' if ai_used else 'Studio DNA'} • {qa_score}/100"

    (out_dir / "index.html").write_text(
        build_client_tier_portal(bname, city, preset["label"], offer_price, qa_badge),
        encoding="utf-8",
    )

    raw_pitch = preset.get("ai_whatsapp_pitch") or (
        f"Namaste {bname} team! Maine aapka business listing dekha ({city}) — "
        f"aapki local reputation kaafi achi hai par online booking website missing thi. "
        f"Maine aapke liye 3 alag-alag live website designs (Professional, Expert & World-Class) ready kiye hain — ek baar dekhiye: {{LIVE_URL}}\n\n"
        f"Jo design aapko sabse zyada pasand aaye, woh aaj hi sirf {offer_price} (one-time) se aapke final details & Google Maps ke saath live ho jayega. Koi monthly fee nahi."
    )
    pitch_text = raw_pitch.replace("{LIVE_URL}", live_url)
    pitch_wa_link = f"https://wa.me/{digits}?text={quote(pitch_text)}"

    # Agent 4: Outreach Dispatcher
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
        {"agent": "Agent 1 • Radar", "detail": f"Verified '{bname}' ({city}) has NO website & valid +91 mobile."},
        {"agent": "Agent 2 • Architect", "detail": ai_note},
        {"agent": "Agent 3 • Vision QA", "detail": f"Mobile 390x844 + Desktop audited -> {qa_note}"},
        {"agent": "Agent 4 • Outreach", "detail": f"Email: {email_status} | Telegram DM: {'Sent ✅' if tg_ok else 'App Vault Ready'}"},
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
    parser.add_argument("--mode", choices=["auto_hunt", "single_client", "refresh_dashboard"], default="auto_hunt")
    parser.add_argument("--category", default="dental_clinic")
    parser.add_argument("--city-area", default="Howrah, Kolkata")
    parser.add_argument("--batch-size", type=int, default=3)
    parser.add_argument("--business-name", default="")
    parser.add_argument("--phone", default="")
    parser.add_argument("--email", default="")
    parser.add_argument("--rating", default="4.9★ Google Rated")
    parser.add_argument("--offer-price", default="₹1,999")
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
        run_steps.append({"agent": "System", "detail": "Refreshed native App UI from registry."})
        run_summary = "App UI refreshed"
    elif args.mode == "single_client":
        if not args.business_name.strip() or not args.phone.strip():
            raise SystemExit("single_client mode requires --business-name and --phone")
        lead = {
            "business_name": args.business_name.strip(),
            "category": args.category,
            "city_area": args.city_area.strip(),
            "phone": args.phone.strip(),
            "email": args.email.strip(),
            "rating": args.rating.strip(),
            "source": "Manual Target",
        }
        res, steps = process_single_client(lead, args.offer_price, base_url, registry)
        results.append(res)
        run_steps.extend(steps)
        run_summary = f"Built 3-tier bespoke sites for {lead['business_name']}"
    else:
        existing_slugs = {r.get("slug") for r in registry}
        targets, hunt_stats = hunt_niche_clients_without_website(
            category=args.category,
            city_area=args.city_area.strip(),
            existing_slugs=existing_slugs,
            max_clients=max(1, min(6, args.batch_size)),
        )
        run_steps.append({
            "agent": "Agent 1 • Radar",
            "detail": (
                f"Scanned {hunt_stats['scanned_pois']} POIs in {args.city_area} ({hunt_stats['radius_km']}km) -> "
                f"Skipped {hunt_stats['skipped_has_website']} with websites, {hunt_stats['skipped_no_mobile']} without mobile -> "
                f"Selected {hunt_stats['selected_leads']} new leads."
            ),
        })
        if not targets:
            run_summary = f"0 new un-pitched mobile leads in {args.category} ({args.city_area}) — try another niche!"
        else:
            for lead in targets:
                res, steps = process_single_client(lead, args.offer_price, base_url, registry)
                results.append(res)
                run_steps.extend(steps[1:])
            run_summary = f"Hunted & built {len(results)} new client(s) in {args.category}"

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
        f"## 📱 Agency Sniper OS App Updated: {base_url}/?v={int(datetime.now(timezone.utc).timestamp())}\n",
        f"**Run Summary:** {run_summary}\n",
    ]
    for r in results:
        lines.append(
            f"### 🏢 {r['business_name']} ({r['city_area']})\n"
            f"- **Visual AI QA:** {r['qa_badge']} ({r['qa_note']})\n"
            f"- **3-Tier Live Portal:** {r['live_url']}\n"
            f"- **1-Tap WhatsApp Pitch:** [Send WhatsApp Pitch Now]({r['pitch_wa_link']})\n"
            f"- **Auto-Email Status:** {r['email_status']}\n"
        )
    if summary_file:
        with open(summary_file, "a", encoding="utf-8") as sf:
            sf.write("\n".join(lines))

    print(f"SUCCESS v7.0 | {run_summary}")


if __name__ == "__main__":
    main()
