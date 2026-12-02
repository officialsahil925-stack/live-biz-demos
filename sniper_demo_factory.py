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
# NICHE DESIGN DNA (v3.0 — 3-TIER UI/UX ENGINE: PROFESSIONAL / EXPERT / WORLD-CLASS)
# ==============================================================================
NICHE_PRESETS: Dict[str, Dict] = {
    "car_detailing": {
        "label": "Automotive Detailing Studio",
        "accent": "#10B981",
        "accent_dark": "#059669",
        "accent_glow": "rgba(16, 185, 129, 0.25)",
        "accent_soft": "rgba(16, 185, 129, 0.12)",
        "bg": "#05080E",
        "surface": "#0C121E",
        "surface_2": "#121B2B",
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
            {
                "name": "Express Shine",
                "tag": "Bikes & Quick Refresh",
                "price": "₹499",
                "featured": False,
                "features": ["Machine Gloss Polish", "Full Interior Vacuuming", "Dashboard & Tyre Dressing", "Streak-Free Glass Finish"],
            },
            {
                "name": "Signature Mirror Detail",
                "tag": "Most Popular",
                "price": "₹1,499",
                "featured": True,
                "features": ["3-Step Rubbing & Machine Polish", "Deep Interior Dry-Clean & Spa", "Swirl & Light Scratch Removal", "Hydrophobic Gloss Sealant"],
            },
            {
                "name": "Ceramic & PPF Shield",
                "tag": "Maximum Protection",
                "price": "Custom Quote",
                "featured": False,
                "features": ["Multi-Stage Paint Correction", "Ceramic / Graphene Gloss Coat", "Headlight & Trim Restoration", "Complete Cabin Sanitization"],
            },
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
        "accent": "#0EA5E9",
        "accent_dark": "#0284C7",
        "accent_glow": "rgba(14, 165, 233, 0.25)",
        "accent_soft": "rgba(14, 165, 233, 0.12)",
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
            {
                "name": "Complete Oral Checkup",
                "tag": "First Visit",
                "price": "₹300",
                "featured": False,
                "features": ["Full Clinical Dental Exam", "Digital X-Ray Assessment", "Personalized Treatment Plan", "Zero Hidden Charges"],
            },
            {
                "name": "Smile Refresh & Scaling",
                "tag": "Most Popular",
                "price": "₹999",
                "featured": True,
                "features": ["Ultrasonic Tartar Removal", "Stain & Plaque Polishing", "Gum Health Evaluation", "Oral Hygiene Kit Guidance"],
            },
            {
                "name": "Smile Makeover & Implants",
                "tag": "Advanced Care",
                "price": "EMI Available",
                "featured": False,
                "features": ["Digital Smile Preview", "Zirconia Crowns / Veneers", "Dedicated Specialist Care", "Long-Term Follow-Up"],
            },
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
        "accent": "#F59E0B",
        "accent_dark": "#D97706",
        "accent_glow": "rgba(245, 158, 11, 0.25)",
        "accent_soft": "rgba(245, 158, 11, 0.12)",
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
            {
                "name": "Essential Glow",
                "tag": "Quick Refresh",
                "price": "₹799",
                "featured": False,
                "features": ["Signature Haircut & Wash", "Express Detan Cleanup", "Eyebrow & Threading", "Blowdry Styling"],
            },
            {
                "name": "Luxury Transformation",
                "tag": "Most Popular",
                "price": "₹2,499",
                "featured": True,
                "features": ["Hair Spa / Keratin Boost", "Hydra Glow Facial", "Manicure & Pedicure", "Senior Stylist Consult"],
            },
            {
                "name": "Royal Bridal Suite",
                "tag": "Pre-Bridal + Wedding",
                "price": "Custom Suite",
                "featured": False,
                "features": ["HD / Airbrush Bridal Look", "Trial Session Included", "Full Pre-Bridal Skin Prep", "Hairstyling & Draping"],
            },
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
        "accent": "#EF4444",
        "accent_dark": "#DC2626",
        "accent_glow": "rgba(239, 68, 68, 0.25)",
        "accent_soft": "rgba(239, 68, 68, 0.12)",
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
            {
                "name": "Monthly Access",
                "tag": "Flexible Start",
                "price": "₹999/mo",
                "featured": False,
                "features": ["Full Gym & Cardio Floor", "Free Starter Workout Plan", "Locker & Filtered Water", "Zero Hidden Charges"],
            },
            {
                "name": "Quarterly Transformer",
                "tag": "Most Popular",
                "price": "₹2,499/3m",
                "featured": True,
                "features": ["3-Month Full Club Access", "Custom Indian Diet Guidance", "Monthly Body Fat Check", "Special Couple Discount"],
            },
            {
                "name": "1-on-1 Personal Coaching",
                "tag": "Fastest Results",
                "price": "Custom Plan",
                "featured": False,
                "features": ["Dedicated Certified Coach", "Daily Meal Accountability", "Injury-Safe Form Mastery", "Guaranteed Progress Tracking"],
            },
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
        "accent": "#EAB308",
        "accent_dark": "#CA8A04",
        "accent_glow": "rgba(234, 179, 8, 0.25)",
        "accent_soft": "rgba(234, 179, 8, 0.12)",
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
            {
                "name": "Daily Wear & Gifting",
                "tag": "Lightweight Gold & Silver",
                "price": "Live Catalogue",
                "featured": False,
                "features": ["BIS HUID Hallmarked Purity", "Gift-Ready Luxury Packaging", "Modern Minimalist Styles", "Transparent Weight Billing"],
            },
            {
                "name": "Signature Bridal Collection",
                "tag": "Most Popular",
                "price": "Private Viewing",
                "featured": True,
                "features": ["Handcrafted Heritage Sets", "Special Bridal Making Rates", "Custom Weight Adjustments", "Complimentary Lifetime Polish"],
            },
            {
                "name": "Bespoke Custom Order",
                "tag": "Your Vision, Crafted",
                "price": "Exact Quote First",
                "featured": False,
                "features": ["Crafted From Your Photo", "100% Purity Guarantee", "Progress Updates on WhatsApp", "Certified Invoice & Buyback"],
            },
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
        "accent": "#F97316",
        "accent_dark": "#EA580C",
        "accent_glow": "rgba(249, 115, 22, 0.25)",
        "accent_soft": "rgba(249, 115, 22, 0.12)",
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
            {
                "name": "Direct WhatsApp Menu",
                "tag": "Save Extra App Fees",
                "price": "Menu Pricing",
                "featured": False,
                "features": ["Zero Delivery App Markup", "Hot & Fresh Kitchen Dispatch", "Custom Spice Preferences", "Fast Local Delivery / Pickup"],
            },
            {
                "name": "Family & Group Table",
                "tag": "Most Popular",
                "price": "Instant Booking",
                "featured": True,
                "features": ["Priority Weekend Seating", "Curated Sharing Platters", "Kids-Friendly Comfort Menu", "Zero Waiting Queue"],
            },
            {
                "name": "Party & Bulk Catering",
                "tag": "15+ Guests",
                "price": "Custom Combo",
                "featured": False,
                "features": ["Tailored Veg & Non-Veg Menu", "On-Time Hygienic Packaging", "Special Group Pricing", "Dedicated Event Coordinator"],
            },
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
        "accent": "#6366F1",
        "accent_dark": "#4F46E5",
        "accent_glow": "rgba(99, 102, 241, 0.25)",
        "accent_soft": "rgba(99, 102, 241, 0.12)",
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
            {
                "name": "Quick Inspection",
                "tag": "Fast Diagnosis",
                "price": "₹299",
                "featured": False,
                "features": ["On-Time Doorstep Visit", "Root-Cause Checkup", "Clear Upfront Estimate", "Zero Obligation"],
            },
            {
                "name": "Complete Service & Care",
                "tag": "Most Popular",
                "price": "₹699",
                "featured": True,
                "features": ["Full Deep Servicing", "Genuine Quality Parts", "Post-Work Cleanup", "Service Support Warranty"],
            },
            {
                "name": "Annual Care / Commercial",
                "tag": "Homes & Offices",
                "price": "Custom Quote",
                "featured": False,
                "features": ["Priority Breakdown Support", "Scheduled Preventive Visits", "Dedicated Technician", "GST / Proper Billing"],
            },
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
# LAYER 4: PRE-PUBLISH QA FIREWALL (ALL 3 TIERS VERIFIED)
# ==============================================================================
def verify_generated_html(html_text: str, business_name: str, digits: str, tier: str) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    min_len = 12000 if tier != "world_class" else 16000
    if len(html_text) < min_len:
        errors.append(f"Tier '{tier}' HTML below agency threshold ({len(html_text)} < {min_len} chars).")
    if 'name="viewport"' not in html_text:
        errors.append("Missing mobile viewport meta tag.")
    if html.escape(business_name) not in html_text:
        errors.append("Business name missing from rendered HTML.")
    if digits and f"https://wa.me/{digits}" not in html_text:
        errors.append("WhatsApp booking CTA link missing.")
    for required_id in ('id="services"', 'id="packages"', 'id="reviews"', 'id="book"'):
        if required_id not in html_text:
            errors.append(f"Missing core section: {required_id}")
    if tier == "world_class":
        for wc_marker in ("compareSlider", "updateEstimator", "scrollProgress"):
            if wc_marker not in html_text:
                errors.append(f"Missing World-Class interactive UX component: {wc_marker}")
    for bad in ("None", "undefined", "NaN", "{{", "}}"):
        if bad in html_text:
            errors.append(f"Unresolved template token detected: '{bad}'")
    return len(errors) == 0, errors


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
    bar_bg = "#0F172A"
    pills = []
    for key, label, href in tabs:
        if key == active_tier:
            pills.append(f'<span style="background:#10B981;color:#050811;font-weight:800;padding:5px 11px;border-radius:999px;font-size:11.5px;">{label}</span>')
        else:
            pills.append(f'<a href="{href}" style="color:#CBD5E1;text-decoration:none;font-weight:600;padding:5px 10px;border-radius:999px;font-size:11.5px;border:1px solid rgba(255,255,255,0.14);">{label}</a>')
    return (
        f'<div style="background:{bar_bg};padding:9px 12px;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:8px;border-bottom:1px solid rgba(255,255,255,0.1);">'
        f'<span style="color:#94A3B8;font-size:11px;font-weight:700;letter-spacing:0.6px;text-transform:uppercase;">Compare 3 Designs:</span>'
        f'{"".join(pills)}'
        f'</div>'
    )


def _common_ctx(business_name: str, category: str, city_area: str, phone_digits: str, rating_text: str) -> Dict:
    preset = NICHE_PRESETS.get(category, NICHE_PRESETS["local_service"])
    esc_name = html.escape(business_name.strip())
    esc_city = html.escape(city_area.strip())
    esc_rating = html.escape(rating_text.strip() or "4.8★ Google Rated")
    wa_base = f"https://wa.me/{phone_digits}" if phone_digits else "https://wa.me/"
    default_wa_msg = quote(f"Hi {business_name}, I saw your website and want to book a slot / get details.")
    return {
        "preset": preset,
        "esc_name": esc_name,
        "esc_city": esc_city,
        "esc_rating": esc_rating,
        "esc_label": html.escape(preset["label"]),
        "esc_eyebrow": html.escape(preset["hero_eyebrow"]),
        "esc_sub": html.escape(preset["hero_sub"]),
        "esc_cta": html.escape(preset["cta_text"]),
        "display_phone": html.escape(format_display_phone(phone_digits)),
        "wa_base": wa_base,
        "wa_direct": f"{wa_base}?text={default_wa_msg}",
        "maps_link": f"https://www.google.com/maps/search/?api=1&query={quote(f'{business_name} {city_area}')}",
        "short_area": html.escape(city_area.split(",")[0].strip()),
        "year_now": datetime.now(timezone.utc).year,
        "stars_svg": '<svg width="15" height="15" viewBox="0 0 24 24" fill="#F59E0B"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>' * 5,
    }


# ==============================================================================
# TIER 1: PROFESSIONAL — APPLE-CLEAN SWISS EDITORIAL LIGHT MODE
# ==============================================================================
def build_professional_html(business_name: str, category: str, city_area: str, phone_digits: str, rating_text: str, show_switcher: bool = False) -> str:
    c = _common_ctx(business_name, category, city_area, phone_digits, rating_text)
    p = c["preset"]
    switcher = _tier_switcher_bar("professional", show_switcher, c["esc_name"], is_light=True)

    stats_html = "".join(
        f'<div class="stat-item"><strong>{html.escape(v)}</strong><span>{html.escape(l)}</span></div>'
        for v, l in p["stats"]
    )
    service_opts = []
    services_html = []
    for idx, (title, dur, est_price, desc) in enumerate(p["services"], 1):
        esc_t = html.escape(title)
        js_t = title.replace("\\", "\\\\").replace("'", "\\'")
        service_opts.append(f'<option value="{esc_t}">{esc_t}</option>')
        price_badge = f"₹{est_price:,}" if est_price > 0 else "Free Consult"
        services_html.append(
            f"""<article class="srv-card reveal">
                <div class="srv-top"><span class="srv-idx">0{idx}</span><span class="srv-meta">{html.escape(dur)} • {price_badge}</span></div>
                <h3>{esc_t}</h3>
                <p>{html.escape(desc)}</p>
                <button type="button" class="srv-link" onclick="selectServiceAndScroll('{js_t}')">Book This Service →</button>
            </article>"""
        )

    pkg_html = []
    for pkg in p["packages"]:
        pn = html.escape(pkg["name"])
        js_p = f"Package: {pkg['name']}".replace("\\", "\\\\").replace("'", "\\'")
        service_opts.append(f'<option value="Package: {pn}">Package: {pn}</option>')
        feats = "".join(f'<li><span>✓</span>{html.escape(ft)}</li>' for ft in pkg["features"])
        cls = "pkg-card featured reveal" if pkg["featured"] else "pkg-card reveal"
        pkg_html.append(
            f"""<div class="{cls}">
                <div class="pkg-tag">{html.escape(pkg['tag'])}</div>
                <h3>{pn}</h3>
                <div class="pkg-price">{html.escape(pkg['price'])}</div>
                <ul>{feats}</ul>
                <button type="button" class="pkg-btn" onclick="selectServiceAndScroll('{js_p}')">Select Package</button>
            </div>"""
        )

    reviews_html = "".join(
        f"""<article class="rev-card reveal">
            <div class="stars">{c['stars_svg']}</div>
            <p>“{html.escape(qt)}”</p>
            <div class="rev-meta"><strong>{html.escape(rn)}</strong><span>{html.escape(rm)}</span></div>
        </article>"""
        for rn, rm, qt in p["reviews"]
    )
    faqs_html = "".join(
        f'<details class="faq-item reveal"><summary>{html.escape(q)}<span>+</span></summary><p>{html.escape(a)}</p></details>'
        for q, a in p["faqs"]
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{c['esc_name']} | Professional Edition</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet" />
  <style>
    :root {{
      --bg: #F8FAFC; --white: #FFFFFF; --ink: #0F172A; --muted: #475569;
      --line: #E2E8F0; --accent: {p['accent_dark']}; --accent-soft: {p['accent_soft']};
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ scroll-behavior: smooth; }}
    body {{ font-family: 'Inter', -apple-system, sans-serif; background: var(--bg); color: var(--ink); line-height: 1.6; padding-bottom: 84px; }}
    .nav {{ position: sticky; top: 0; z-index: 40; background: rgba(255,255,255,0.92); backdrop-filter: blur(12px); border-bottom: 1px solid var(--line); }}
    .nav-in {{ max-width: 1080px; margin: 0 auto; padding: 14px 18px; display: flex; justify-content: space-between; align-items: center; }}
    .brand {{ font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800; font-size: 18px; color: var(--ink); text-decoration: none; display: flex; align-items: center; gap: 9px; }}
    .brand-dot {{ width: 10px; height: 10px; border-radius: 50%; background: var(--accent); }}
    .nav-links {{ display: none; gap: 22px; }}
    .nav-links a {{ text-decoration: none; color: var(--muted); font-size: 14px; font-weight: 600; }}
    @media (min-width: 760px) {{ .nav-links {{ display: flex; }} }}
    .nav-call {{ text-decoration: none; background: var(--ink); color: #FFF; padding: 8px 16px; border-radius: 999px; font-size: 13px; font-weight: 700; }}
    .wrap {{ max-width: 1080px; margin: 0 auto; padding: 0 18px; }}
    .hero {{ padding: 42px 0 36px; display: grid; grid-template-columns: 1fr; gap: 28px; align-items: center; }}
    @media (min-width: 820px) {{ .hero {{ grid-template-columns: 1.15fr 0.85fr; padding: 64px 0 46px; }} }}
    .pill {{ display: inline-flex; align-items: center; gap: 8px; background: var(--white); border: 1px solid var(--line); padding: 6px 14px; border-radius: 999px; font-size: 12.5px; font-weight: 700; color: var(--ink); margin-bottom: 16px; }}
    .pill span {{ color: var(--accent); }}
    .hero h1 {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: clamp(32px, 5vw, 52px); line-height: 1.1; letter-spacing: -1px; font-weight: 800; }}
    .hero p {{ margin-top: 14px; font-size: 16.5px; color: var(--muted); max-width: 560px; }}
    .hero-meta {{ margin-top: 16px; display: flex; flex-wrap: wrap; gap: 14px; font-size: 14px; font-weight: 600; color: var(--ink); }}
    .hero-btns {{ display: flex; flex-wrap: wrap; gap: 12px; margin-top: 24px; }}
    .btn-dark {{ display: inline-flex; align-items: center; justify-content: center; background: var(--ink); color: #FFF; text-decoration: none; font-weight: 700; padding: 14px 24px; border-radius: 12px; font-size: 15px; border: none; cursor: pointer; }}
    .btn-outline {{ display: inline-flex; align-items: center; justify-content: center; background: var(--white); color: var(--ink); text-decoration: none; font-weight: 700; padding: 14px 22px; border-radius: 12px; border: 1px solid var(--line); font-size: 15px; }}
    .hero-media {{ position: relative; border-radius: 24px; overflow: hidden; height: 340px; background: #E2E8F0; box-shadow: 0 24px 50px rgba(15,23,42,0.12); }}
    .hero-media img {{ width: 100%; height: 100%; object-fit: cover; }}
    .hero-badge {{ position: absolute; left: 16px; bottom: 16px; background: rgba(255,255,255,0.95); backdrop-filter: blur(8px); padding: 10px 14px; border-radius: 14px; font-size: 12.5px; font-weight: 700; box-shadow: 0 10px 25px rgba(0,0,0,0.1); }}
    .stats-bar {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; margin: 12px 0 10px; }}
    @media (min-width: 680px) {{ .stats-bar {{ grid-template-columns: repeat(4, 1fr); }} }}
    .stat-item {{ background: var(--white); border: 1px solid var(--line); border-radius: 16px; padding: 18px; text-align: center; }}
    .stat-item strong {{ display: block; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 22px; color: var(--accent); font-weight: 800; }}
    .stat-item span {{ font-size: 12.5px; color: var(--muted); font-weight: 500; }}
    section.sec {{ padding: 54px 0 8px; }}
    .sec-head {{ margin-bottom: 24px; }}
    .sec-kicker {{ font-size: 11.5px; font-weight: 800; letter-spacing: 1.8px; text-transform: uppercase; color: var(--accent); }}
    .sec-head h2 {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: clamp(24px, 3.8vw, 34px); font-weight: 800; margin-top: 4px; letter-spacing: -0.6px; }}
    .sec-head p {{ color: var(--muted); font-size: 15px; margin-top: 6px; }}
    .grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 16px; }}
    .srv-card {{ background: var(--white); border: 1px solid var(--line); border-radius: 18px; padding: 22px; display: flex; flex-direction: column; justify-content: space-between; transition: box-shadow .2s, transform .2s; }}
    .srv-card:hover {{ box-shadow: 0 14px 30px rgba(15,23,42,0.07); transform: translateY(-2px); }}
    .srv-top {{ display: flex; justify-content: space-between; font-size: 12px; font-weight: 700; margin-bottom: 12px; }}
    .srv-idx {{ color: var(--accent); }}
    .srv-meta {{ color: var(--muted); background: #F1F5F9; padding: 3px 10px; border-radius: 999px; }}
    .srv-card h3 {{ font-size: 18px; font-weight: 700; margin-bottom: 8px; }}
    .srv-card p {{ font-size: 14px; color: var(--muted); margin-bottom: 16px; }}
    .srv-link {{ align-self: flex-start; background: none; border: none; color: var(--accent); font-weight: 700; font-size: 13.5px; cursor: pointer; }}
    .pkg-card {{ background: var(--white); border: 1px solid var(--line); border-radius: 20px; padding: 26px 22px; display: flex; flex-direction: column; }}
    .pkg-card.featured {{ border: 2px solid var(--accent); box-shadow: 0 18px 40px rgba(15,23,42,0.08); }}
    .pkg-tag {{ align-self: flex-start; font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.8px; background: var(--accent-soft); color: var(--accent); padding: 4px 10px; border-radius: 999px; margin-bottom: 12px; }}
    .pkg-card h3 {{ font-size: 21px; font-weight: 800; }}
    .pkg-price {{ font-size: 26px; font-weight: 800; color: var(--ink); margin: 8px 0 16px; }}
    .pkg-card ul {{ list-style: none; display: flex; flex-direction: column; gap: 10px; margin-bottom: 22px; flex: 1; font-size: 14px; color: var(--muted); }}
    .pkg-card li span {{ color: var(--accent); font-weight: 800; margin-right: 8px; }}
    .pkg-btn {{ width: 100%; padding: 13px; border-radius: 12px; border: 1px solid var(--ink); background: transparent; color: var(--ink); font-weight: 700; cursor: pointer; }}
    .pkg-card.featured .pkg-btn {{ background: var(--ink); color: #FFF; }}
    .rev-card {{ background: var(--white); border: 1px solid var(--line); border-radius: 18px; padding: 22px; display: flex; flex-direction: column; justify-content: space-between; }}
    .stars {{ display: flex; gap: 3px; margin-bottom: 10px; }}
    .rev-card p {{ font-size: 14.5px; color: var(--ink); margin-bottom: 16px; }}
    .rev-meta strong {{ display: block; font-size: 14px; }}
    .rev-meta span {{ font-size: 12px; color: var(--muted); }}
    .faq-item {{ background: var(--white); border: 1px solid var(--line); border-radius: 14px; padding: 15px 18px; margin-bottom: 10px; }}
    .faq-item summary {{ list-style: none; cursor: pointer; font-weight: 700; display: flex; justify-content: space-between; }}
    .faq-item p {{ margin-top: 10px; font-size: 14px; color: var(--muted); }}
    .book-grid {{ display: grid; grid-template-columns: 1fr; gap: 18px; }}
    @media (min-width: 800px) {{ .book-grid {{ grid-template-columns: 1.2fr 0.8fr; }} }}
    .panel {{ background: var(--white); border: 1px solid var(--line); border-radius: 20px; padding: 24px; }}
    .panel label {{ display: block; font-size: 13px; font-weight: 600; color: var(--muted); margin: 12px 0 6px; }}
    .panel input, .panel select {{ width: 100%; padding: 12px 14px; border-radius: 10px; border: 1px solid var(--line); background: #F8FAFC; font-size: 15px; color: var(--ink); }}
    .info-row {{ display: flex; justify-content: space-between; padding: 13px 0; border-bottom: 1px solid var(--line); font-size: 14px; }}
    .sticky-bar {{ position: fixed; bottom: 0; left: 0; right: 0; background: rgba(255,255,255,0.95); backdrop-filter: blur(10px); border-top: 1px solid var(--line); padding: 10px 14px; display: flex; gap: 10px; justify-content: center; z-index: 50; }}
    .sticky-bar a {{ flex: 1; max-width: 240px; padding: 12px; font-size: 14px; }}
    footer {{ text-align: center; padding: 38px 18px 18px; font-size: 13px; color: var(--muted); }}
    .reveal {{ opacity: 0; transform: translateY(14px); transition: opacity .5s ease, transform .5s ease; }}
    .reveal.visible {{ opacity: 1; transform: translateY(0); }}
  </style>
</head>
<body>
  {switcher}
  <header class="nav"><div class="nav-in">
    <a href="#" class="brand"><span class="brand-dot"></span>{c['esc_name']}</a>
    <nav class="nav-links"><a href="#services">Services</a><a href="#packages">Packages</a><a href="#reviews">Reviews</a><a href="#book">Book</a></nav>
    <a class="nav-call" href="tel:+{phone_digits}">Call Now</a>
  </div></header>

  <main class="wrap">
    <section class="hero">
      <div>
        <div class="pill"><span>●</span> {c['esc_rating']} • {c['esc_label']}</div>
        <h1>{c['esc_name']}</h1>
        <p>{c['esc_sub']}</p>
        <div class="hero-meta"><span>📍 {c['esc_city']}</span><span>📞 {c['display_phone']}</span></div>
        <div class="hero-btns">
          <a class="btn-dark" href="#book">{c['esc_cta']} →</a>
          <a class="btn-outline" href="#packages">View Packages</a>
        </div>
      </div>
      <div class="hero-media">
        <img src="{p['hero_img']}" alt="{c['esc_name']}" onerror="this.style.display='none'" />
        <div class="hero-badge">✓ Instant WhatsApp Booking • {c['short_area']}</div>
      </div>
    </section>

    <div class="stats-bar">{stats_html}</div>

    <section class="sec" id="services">
      <div class="sec-head reveal"><div class="sec-kicker">SERVICES</div><h2>What We Do Best</h2><p>Select any service to pre-fill your WhatsApp booking instantly.</p></div>
      <div class="grid-3">{"".join(services_html)}</div>
    </section>

    <section class="sec" id="packages">
      <div class="sec-head reveal"><div class="sec-kicker">TRANSPARENT PACKAGES</div><h2>Simple, Honest Pricing</h2></div>
      <div class="grid-3">{"".join(pkg_html)}</div>
    </section>

    <section class="sec" id="reviews">
      <div class="sec-head reveal"><div class="sec-kicker">VERIFIED FEEDBACK</div><h2>Trusted by Local Customers</h2></div>
      <div class="grid-3">{reviews_html}</div>
    </section>

    <section class="sec" id="faq">
      <div class="sec-head reveal"><div class="sec-kicker">FAQ</div><h2>Common Questions</h2></div>
      {faqs_html}
    </section>

    <section class="sec" id="book">
      <div class="sec-head reveal"><div class="sec-kicker">BOOKING</div><h2>Confirm Your Slot in 10 Seconds</h2></div>
      <div class="book-grid">
        <div class="panel reveal">
          <label for="cname">Your Name</label><input id="cname" type="text" placeholder="Enter your name" />
          <label for="cservice">Select Service / Package</label><select id="cservice">{"".join(service_opts)}</select>
          <label for="ctime">Preferred Day &amp; Time</label><input id="ctime" type="text" placeholder="e.g., Today 5 PM" />
          <button type="button" class="btn-dark" style="width:100%;margin-top:18px;" onclick="sendBooking()">Confirm on WhatsApp →</button>
        </div>
        <aside class="panel reveal">
          <h3 style="margin-bottom:8px;">Visit &amp; Contact</h3>
          <div class="info-row"><span>Business</span><strong>{c['esc_name']}</strong></div>
          <div class="info-row"><span>Area</span><strong>{c['esc_city']}</strong></div>
          <div class="info-row"><span>Phone</span><strong>{c['display_phone']}</strong></div>
          <div class="info-row"><span>Hours</span><strong>Mon–Sun, 9:30 AM – 8:30 PM</strong></div>
          <a class="btn-outline" style="width:100%;margin-top:16px;" href="{c['maps_link']}" target="_blank" rel="noopener">📍 Google Maps Directions</a>
        </aside>
      </div>
    </section>
  </main>

  <footer>© {c['year_now']} {c['esc_name']} • {c['esc_city']}</footer>
  <div class="sticky-bar">
    <a class="btn-dark" href="{c['wa_direct']}" target="_blank" rel="noopener">💬 WhatsApp Now</a>
    <a class="btn-outline" href="tel:+{phone_digits}">📞 Call</a>
  </div>
  <script>
    function selectServiceAndScroll(val) {{
      var sel = document.getElementById('cservice');
      for (var i = 0; i < sel.options.length; i++) {{ if (sel.options[i].value === val) {{ sel.selectedIndex = i; break; }} }}
      document.getElementById('book').scrollIntoView({{ behavior: 'smooth' }});
    }}
    function sendBooking() {{
      var n = document.getElementById('cname').value.trim() || 'Customer';
      var s = document.getElementById('cservice').value;
      var t = document.getElementById('ctime').value.trim() || 'Earliest available slot';
      window.open('{c['wa_base']}?text=' + encodeURIComponent('Hi {c['esc_name']}, I am ' + n + '. Booking: ' + s + ' (' + t + ').'), '_blank');
    }}
    if ('IntersectionObserver' in window) {{
      var o = new IntersectionObserver(function(es){{ es.forEach(function(e){{ if(e.isIntersecting){{ e.target.classList.add('visible'); o.unobserve(e.target); }} }}); }}, {{threshold:0.1}});
      document.querySelectorAll('.reveal').forEach(function(el){{ o.observe(el); }});
    }} else {{ document.querySelectorAll('.reveal').forEach(function(el){{ el.classList.add('visible'); }}); }}
  </script>
</body>
</html>"""


# ==============================================================================
# TIER 2: EXPERT — DARK BENTO-GRID HIGH-CONVERSION STUDIO
# ==============================================================================
def build_expert_html(business_name: str, category: str, city_area: str, phone_digits: str, rating_text: str, show_switcher: bool = False) -> str:
    c = _common_ctx(business_name, category, city_area, phone_digits, rating_text)
    p = c["preset"]
    switcher = _tier_switcher_bar("expert", show_switcher, c["esc_name"], is_light=False)

    stats_html = "".join(
        f'<div class="bento-stat reveal"><strong>{html.escape(v)}</strong><span>{html.escape(l)}</span></div>'
        for v, l in p["stats"]
    )
    service_opts = []
    services_html = []
    for idx, (title, dur, est_price, desc) in enumerate(p["services"], 1):
        esc_t = html.escape(title)
        js_t = title.replace("\\", "\\\\").replace("'", "\\'")
        service_opts.append(f'<option value="{esc_t}">{esc_t}</option>')
        price_lbl = f"₹{est_price:,}" if est_price > 0 else "On Request"
        services_html.append(
            f"""<article class="service-card reveal">
                <div class="service-top"><span class="service-num">0{idx}</span><span class="service-dur">{html.escape(dur)} • {price_lbl}</span></div>
                <h3>{esc_t}</h3>
                <p>{html.escape(desc)}</p>
                <button type="button" class="service-btn" onclick="selectServiceAndScroll('{js_t}')">Select &amp; Book →</button>
            </article>"""
        )

    pkg_html = []
    for pkg in p["packages"]:
        pn = html.escape(pkg["name"])
        js_p = f"Package: {pkg['name']}".replace("\\", "\\\\").replace("'", "\\'")
        service_opts.append(f'<option value="Package: {pn}">Package: {pn}</option>')
        feats = "".join(f'<li><span>✓</span>{html.escape(ft)}</li>' for ft in pkg["features"])
        cls = "pkg-card featured reveal" if pkg["featured"] else "pkg-card reveal"
        pkg_html.append(
            f"""<div class="{cls}">
                <span class="pkg-badge">{html.escape(pkg['tag'])}</span>
                <h3>{pn}</h3>
                <div class="pkg-price">{html.escape(pkg['price'])}</div>
                <ul>{feats}</ul>
                <button type="button" class="pkg-cta" onclick="selectServiceAndScroll('{js_p}')">Book This Package</button>
            </div>"""
        )

    gal_html = "".join(
        f'<figure class="gal-item reveal"><img src="{u}" alt="{html.escape(cap)}" loading="lazy" onerror="this.style.display=\'none\'" /><figcaption>{html.escape(cap)}</figcaption></figure>'
        for u, cap in p["gallery"]
    )
    rev_html = "".join(
        f"""<article class="rev-card reveal">
            <div class="rev-stars">{c['stars_svg']}</div>
            <p>“{html.escape(qt)}”</p>
            <div class="rev-auth"><strong>{html.escape(rn)}</strong><span>{html.escape(rm)} • Verified</span></div>
        </article>"""
        for rn, rm, qt in p["reviews"]
    )
    faq_html = "".join(
        f'<details class="faq-item reveal"><summary>{html.escape(q)}<span>+</span></summary><p>{html.escape(a)}</p></details>'
        for q, a in p["faqs"]
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{c['esc_name']} | Expert Studio Edition</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet" />
  <style>
    :root {{
      --bg: {p['bg']}; --surface: {p['surface']}; --surface2: {p['surface_2']};
      --accent: {p['accent']}; --accent-soft: {p['accent_soft']}; --accent-glow: {p['accent_glow']};
      --text: #F8FAFC; --muted: #94A3B8; --border: rgba(255,255,255,0.09);
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ scroll-behavior: smooth; }}
    body {{ font-family: 'Inter', -apple-system, sans-serif; background: var(--bg); color: var(--text); line-height: 1.6; padding-bottom: 90px; }}
    .topbar {{ position: sticky; top: 0; z-index: 40; background: rgba(5,8,14,0.84); backdrop-filter: blur(14px); border-bottom: 1px solid var(--border); }}
    .topbar-in {{ max-width: 1080px; margin: 0 auto; padding: 13px 18px; display: flex; justify-content: space-between; align-items: center; }}
    .brand {{ display: flex; align-items: center; gap: 10px; text-decoration: none; color: var(--text); font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800; font-size: 17px; }}
    .brand-icon {{ width: 32px; height: 32px; border-radius: 9px; background: var(--accent); color: #050811; display: grid; place-items: center; font-weight: 800; }}
    .nav-links {{ display: none; gap: 22px; }}
    .nav-links a {{ color: var(--muted); text-decoration: none; font-size: 13.5px; font-weight: 600; }}
    @media (min-width: 760px) {{ .nav-links {{ display: flex; }} }}
    .nav-btn {{ text-decoration: none; background: var(--accent-soft); color: var(--accent); border: 1px solid var(--accent); padding: 7px 14px; border-radius: 999px; font-size: 12.5px; font-weight: 700; }}
    .wrap {{ max-width: 1080px; margin: 0 auto; padding: 0 18px; }}
    .bento-hero {{ margin-top: 22px; display: grid; grid-template-columns: 1fr; gap: 14px; }}
    @media (min-width: 820px) {{ .bento-hero {{ grid-template-columns: 1.35fr 0.65fr; }} }}
    .hero-main {{ position: relative; border-radius: 24px; overflow: hidden; padding: 38px 26px; background: var(--surface); border: 1px solid var(--border); min-height: 410px; display: flex; flex-direction: column; justify-content: flex-end; }}
    .hero-main img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; opacity: 0.34; }}
    .hero-shade {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(5,8,14,0.35), rgba(5,8,14,0.92) 78%); }}
    .hero-inner {{ position: relative; z-index: 2; }}
    .live-pill {{ display: inline-flex; align-items: center; gap: 8px; background: rgba(15,23,42,0.82); border: 1px solid var(--border); padding: 5px 13px; border-radius: 999px; font-size: 12px; font-weight: 700; margin-bottom: 14px; }}
    .dot {{ width: 8px; height: 8px; border-radius: 50%; background: #22C55E; }}
    .hero-inner h1 {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: clamp(30px, 5vw, 48px); line-height: 1.08; letter-spacing: -0.9px; font-weight: 800; }}
    .hero-inner p {{ margin-top: 12px; color: #CBD5E1; font-size: 15.5px; max-width: 560px; }}
    .hero-side {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
    .bento-stat {{ background: var(--surface); border: 1px solid var(--border); border-radius: 18px; padding: 20px 14px; display: flex; flex-direction: column; justify-content: center; text-align: center; }}
    .bento-stat strong {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 24px; color: var(--accent); font-weight: 800; }}
    .bento-stat span {{ font-size: 12px; color: var(--muted); margin-top: 4px; }}
    .hero-btns {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 22px; }}
    .btn-primary {{ display: inline-flex; align-items: center; justify-content: center; gap: 8px; background: var(--accent); color: #050811; text-decoration: none; border: none; cursor: pointer; font-weight: 800; font-size: 14.5px; padding: 14px 22px; border-radius: 13px; box-shadow: 0 10px 28px var(--accent-glow); }}
    .btn-glass {{ display: inline-flex; align-items: center; justify-content: center; background: rgba(255,255,255,0.06); color: var(--text); text-decoration: none; border: 1px solid var(--border); font-weight: 700; font-size: 14.5px; padding: 14px 20px; border-radius: 13px; }}
    section.block {{ padding: 56px 0 8px; }}
    .sec-head {{ margin-bottom: 24px; }}
    .kicker {{ font-size: 11.5px; font-weight: 800; letter-spacing: 2px; color: var(--accent); text-transform: uppercase; }}
    .sec-head h2 {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: clamp(24px, 4vw, 34px); font-weight: 800; margin-top: 4px; }}
    .grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(265px, 1fr)); gap: 15px; }}
    .service-card {{ background: linear-gradient(180deg, var(--surface2), var(--surface)); border: 1px solid var(--border); border-radius: 18px; padding: 22px; display: flex; flex-direction: column; justify-content: space-between; }}
    .service-top {{ display: flex; justify-content: space-between; margin-bottom: 12px; font-size: 12px; font-weight: 700; }}
    .service-num {{ color: var(--accent); }}
    .service-dur {{ color: #CBD5E1; background: rgba(255,255,255,0.07); padding: 3px 10px; border-radius: 999px; }}
    .service-card h3 {{ font-size: 17.5px; margin-bottom: 8px; }}
    .service-card p {{ font-size: 14px; color: var(--muted); margin-bottom: 16px; }}
    .service-btn {{ align-self: flex-start; background: none; border: none; color: var(--accent); font-weight: 700; cursor: pointer; }}
    .pkg-card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 20px; padding: 24px 20px; display: flex; flex-direction: column; }}
    .pkg-card.featured {{ border: 1.5px solid var(--accent); background: linear-gradient(180deg, var(--accent-soft), var(--surface) 45%); box-shadow: 0 18px 40px var(--accent-glow); }}
    .pkg-badge {{ align-self: flex-start; font-size: 11px; font-weight: 800; text-transform: uppercase; padding: 4px 10px; border-radius: 999px; background: rgba(255,255,255,0.08); margin-bottom: 12px; }}
    .pkg-card.featured .pkg-badge {{ background: var(--accent); color: #050811; }}
    .pkg-price {{ font-size: 25px; font-weight: 800; color: var(--accent); margin: 8px 0 16px; }}
    .pkg-card ul {{ list-style: none; display: flex; flex-direction: column; gap: 10px; flex: 1; margin-bottom: 20px; font-size: 14px; color: #E2E8F0; }}
    .pkg-card li span {{ color: var(--accent); font-weight: 800; margin-right: 8px; }}
    .pkg-cta {{ width: 100%; padding: 13px; border-radius: 12px; border: 1px solid var(--accent); background: var(--accent-soft); color: var(--accent); font-weight: 800; cursor: pointer; }}
    .pkg-card.featured .pkg-cta {{ background: var(--accent); color: #050811; }}
    .gal-item {{ position: relative; border-radius: 18px; overflow: hidden; height: 215px; border: 1px solid var(--border); background: var(--surface); }}
    .gal-item img {{ width: 100%; height: 100%; object-fit: cover; }}
    .gal-item figcaption {{ position: absolute; left: 0; right: 0; bottom: 0; padding: 20px 14px 12px; background: linear-gradient(transparent, rgba(5,8,14,0.92)); font-size: 13.5px; font-weight: 700; }}
    .rev-card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 18px; padding: 20px; display: flex; flex-direction: column; justify-content: space-between; }}
    .rev-stars {{ display: flex; gap: 3px; margin-bottom: 10px; }}
    .rev-card p {{ font-size: 14px; color: #E2E8F0; margin-bottom: 14px; }}
    .rev-auth strong {{ display: block; font-size: 14px; }}
    .rev-auth span {{ font-size: 12px; color: var(--muted); }}
    .faq-item {{ background: var(--surface); border: 1px solid var(--border); border-radius: 14px; padding: 15px 18px; margin-bottom: 10px; }}
    .faq-item summary {{ list-style: none; cursor: pointer; font-weight: 700; display: flex; justify-content: space-between; }}
    .faq-item p {{ margin-top: 10px; font-size: 14px; color: var(--muted); }}
    .book-grid {{ display: grid; grid-template-columns: 1fr; gap: 18px; }}
    @media (min-width: 800px) {{ .book-grid {{ grid-template-columns: 1.2fr 0.8fr; }} }}
    .panel {{ background: var(--surface); border: 1px solid var(--border); border-radius: 20px; padding: 24px; }}
    .panel label {{ display: block; font-size: 13px; color: var(--muted); margin: 12px 0 6px; font-weight: 600; }}
    .panel input, .panel select {{ width: 100%; padding: 12px 14px; border-radius: 11px; border: 1px solid var(--border); background: var(--bg); color: var(--text); font-size: 15px; }}
    .info-row {{ display: flex; justify-content: space-between; padding: 13px 0; border-bottom: 1px solid var(--border); font-size: 14px; }}
    .sticky-bar {{ position: fixed; bottom: 0; left: 0; right: 0; background: rgba(5,8,14,0.94); backdrop-filter: blur(12px); border-top: 1px solid var(--border); padding: 10px 14px; display: flex; gap: 10px; justify-content: center; z-index: 50; }}
    .sticky-bar a {{ flex: 1; max-width: 240px; padding: 12px; font-size: 14px; }}
    footer {{ text-align: center; padding: 40px 18px 18px; font-size: 13px; color: var(--muted); }}
    .reveal {{ opacity: 0; transform: translateY(16px); transition: opacity .5s ease, transform .5s ease; }}
    .reveal.visible {{ opacity: 1; transform: translateY(0); }}
  </style>
</head>
<body>
  {switcher}
  <header class="topbar"><div class="topbar-in">
    <a href="#" class="brand"><span class="brand-icon">{html.escape(business_name.strip()[:1].upper())}</span>{c['esc_name']}</a>
    <nav class="nav-links"><a href="#services">Services</a><a href="#packages">Packages</a><a href="#gallery">Work</a><a href="#reviews">Reviews</a><a href="#book">Book</a></nav>
    <a class="nav-btn" href="tel:+{phone_digits}">📞 Call</a>
  </div></header>

  <main class="wrap">
    <div class="bento-hero">
      <div class="hero-main">
        <img src="{p['hero_img']}" alt="{c['esc_name']}" onerror="this.style.display='none'" />
        <div class="hero-shade"></div>
        <div class="hero-inner">
          <div class="live-pill"><span class="dot"></span> Open Today • {c['esc_rating']}</div>
          <h1>{c['esc_name']}</h1>
          <p>{c['esc_sub']}</p>
          <div class="hero-btns">
            <a class="btn-primary" href="#book">{c['esc_cta']} →</a>
            <a class="btn-glass" href="#packages">Explore Packages</a>
          </div>
        </div>
      </div>
      <div class="hero-side">{stats_html}</div>
    </div>

    <section class="block" id="services">
      <div class="sec-head reveal"><div class="kicker">EXPERT SERVICES</div><h2>Engineered For Results</h2></div>
      <div class="grid-3">{"".join(services_html)}</div>
    </section>

    <section class="block" id="packages">
      <div class="sec-head reveal"><div class="kicker">CURATED PACKAGES</div><h2>Transparent Local Value</h2></div>
      <div class="grid-3">{"".join(pkg_html)}</div>
    </section>

    <section class="block" id="gallery">
      <div class="sec-head reveal"><div class="kicker">STUDIO STANDARDS</div><h2>Inside Our Work</h2></div>
      <div class="grid-3">{gal_html}</div>
    </section>

    <section class="block" id="reviews">
      <div class="sec-head reveal"><div class="kicker">SOCIAL PROOF</div><h2>Verified Local Reviews</h2></div>
      <div class="grid-3">{rev_html}</div>
    </section>

    <section class="block" id="faq">
      <div class="sec-head reveal"><div class="kicker">FAQ</div><h2>Quick Answers</h2></div>
      {faq_html}
    </section>

    <section class="block" id="book">
      <div class="sec-head reveal"><div class="kicker">INSTANT BOOKING</div><h2>Lock Your Slot on WhatsApp</h2></div>
      <div class="book-grid">
        <div class="panel reveal">
          <label for="cname">Your Name</label><input id="cname" type="text" placeholder="Enter your full name" />
          <label for="cservice">Service or Package</label><select id="cservice">{"".join(service_opts)}</select>
          <label for="ctime">Preferred Day &amp; Time</label><input id="ctime" type="text" placeholder="e.g., Today 5:00 PM" />
          <button type="button" class="btn-primary" style="width:100%;margin-top:18px;" onclick="sendBooking()">Confirm on WhatsApp →</button>
        </div>
        <aside class="panel reveal">
          <h3 style="margin-bottom:10px;">Studio Info</h3>
          <div class="info-row"><span>Business</span><strong>{c['esc_name']}</strong></div>
          <div class="info-row"><span>Location</span><strong>{c['esc_city']}</strong></div>
          <div class="info-row"><span>Phone</span><strong>{c['display_phone']}</strong></div>
          <div class="info-row"><span>Hours</span><strong>Mon–Sun: 9:30 AM – 8:30 PM</strong></div>
          <a class="btn-glass" style="width:100%;margin-top:16px;" href="{c['maps_link']}" target="_blank" rel="noopener">📍 Google Maps Directions</a>
        </aside>
      </div>
    </section>
  </main>

  <footer>© {c['year_now']} {c['esc_name']} • {c['esc_city']}</footer>
  <div class="sticky-bar">
    <a class="btn-primary" href="{c['wa_direct']}" target="_blank" rel="noopener">💬 WhatsApp Now</a>
    <a class="btn-glass" href="tel:+{phone_digits}">📞 Call</a>
  </div>
  <script>
    function selectServiceAndScroll(val) {{
      var sel = document.getElementById('cservice');
      for (var i = 0; i < sel.options.length; i++) {{ if (sel.options[i].value === val) {{ sel.selectedIndex = i; break; }} }}
      document.getElementById('book').scrollIntoView({{ behavior: 'smooth' }});
    }}
    function sendBooking() {{
      var n = document.getElementById('cname').value.trim() || 'Customer';
      var s = document.getElementById('cservice').value;
      var t = document.getElementById('ctime').value.trim() || 'Earliest available slot';
      window.open('{c['wa_base']}?text=' + encodeURIComponent('Hi {c['esc_name']}, my name is ' + n + '. I want to book: ' + s + ' (' + t + ').'), '_blank');
    }}
    if ('IntersectionObserver' in window) {{
      var o = new IntersectionObserver(function(es){{ es.forEach(function(e){{ if(e.isIntersecting){{ e.target.classList.add('visible'); o.unobserve(e.target); }} }}); }}, {{threshold:0.1}});
      document.querySelectorAll('.reveal').forEach(function(el){{ o.observe(el); }});
    }} else {{ document.querySelectorAll('.reveal').forEach(function(el){{ el.classList.add('visible'); }}); }}
  </script>
</body>
</html>"""


# ==============================================================================
# TIER 3: WORLD-CLASS — FLAGSHIP AWWWARDS INTERACTIVE LUXURY EXPERIENCE
# Includes: Scroll Progress Bar, Interactive Before/After Slider, Live Quote
# Estimator Calculator, Animated Ambient Mesh, Glass Dock & Staggered Reveal
# ==============================================================================
def build_world_class_html(business_name: str, category: str, city_area: str, phone_digits: str, rating_text: str, show_switcher: bool = False) -> str:
    c = _common_ctx(business_name, category, city_area, phone_digits, rating_text)
    p = c["preset"]
    switcher = _tier_switcher_bar("world_class", show_switcher, c["esc_name"], is_light=False)
    font_head = "'Playfair Display', Georgia, serif" if p["heading_font"] == "Playfair Display" else "'Plus Jakarta Sans', sans-serif"

    stats_html = "".join(
        f'<div class="wc-stat reveal"><strong>{html.escape(v)}</strong><span>{html.escape(l)}</span></div>'
        for v, l in p["stats"]
    )

    service_opts = []
    services_cards = []
    estimator_pills = []
    for idx, (title, dur, est_price, desc) in enumerate(p["services"], 1):
        esc_t = html.escape(title)
        js_t = title.replace("\\", "\\\\").replace("'", "\\'")
        service_opts.append(f'<option value="{esc_t}">{esc_t}</option>')
        price_lbl = f"₹{est_price:,}" if est_price > 0 else "Custom"
        services_cards.append(
            f"""<article class="wc-card reveal">
                <div class="wc-card-head">
                    <span class="wc-num">0{idx}</span>
                    <span class="wc-pill">{html.escape(dur)} • {price_lbl}</span>
                </div>
                <h3>{esc_t}</h3>
                <p>{html.escape(desc)}</p>
                <button type="button" class="wc-action" onclick="selectServiceAndScroll('{js_t}')">Reserve This Experience <span>→</span></button>
            </article>"""
        )
        estimator_pills.append(
            f"""<label class="est-chip">
                <input type="checkbox" class="est-check" value="{esc_t}" data-price="{est_price}" onchange="updateEstimator()" />
                <span class="est-box">
                    <strong>{esc_t}</strong>
                    <em>{price_lbl}</em>
                </span>
            </label>"""
        )

    pkg_cards = []
    for pkg in p["packages"]:
        pn = html.escape(pkg["name"])
        js_p = f"Package: {pkg['name']}".replace("\\", "\\\\").replace("'", "\\'")
        service_opts.append(f'<option value="Package: {pn}">Package: {pn}</option>')
        feats = "".join(
            f'<li><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg><span>{html.escape(ft)}</span></li>'
            for ft in pkg["features"]
        )
        cls = "wc-pkg featured reveal" if pkg["featured"] else "wc-pkg reveal"
        pkg_cards.append(
            f"""<div class="{cls}">
                <span class="wc-pkg-tag">{html.escape(pkg['tag'])}</span>
                <h3>{pn}</h3>
                <div class="wc-pkg-price">{html.escape(pkg['price'])}</div>
                <ul>{feats}</ul>
                <button type="button" class="wc-pkg-btn" onclick="selectServiceAndScroll('{js_p}')">Lock This Tier →</button>
            </div>"""
        )

    rev_cards = "".join(
        f"""<article class="wc-rev reveal">
            <div class="wc-stars">{c['stars_svg']}</div>
            <p>“{html.escape(qt)}”</p>
            <div class="wc-rev-foot">
                <div class="wc-av">{html.escape(''.join(w[0].upper() for w in rn.split()[:2]))}</div>
                <div><strong>{html.escape(rn)}</strong><span>{html.escape(rm)} • Verified Client</span></div>
            </div>
        </article>"""
        for rn, rm, qt in p["reviews"]
    )

    faq_cards = "".join(
        f'<details class="wc-faq reveal"><summary>{html.escape(q)}<span class="plus">+</span></summary><p>{html.escape(a)}</p></details>'
        for q, a in p["faqs"]
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{c['esc_name']} | World-Class Flagship Experience</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@700;800&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet" />
  <style>
    :root {{
      --bg: #04060B; --surface: #0B101C; --surface2: #121A2D;
      --accent: {p['accent']}; --accent-soft: {p['accent_soft']}; --accent-glow: {p['accent_glow']};
      --text: #F8FAFC; --muted: #94A3B8; --border: rgba(255,255,255,0.10);
      --font-head: {font_head};
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      font-family: 'Inter', -apple-system, sans-serif;
      background: var(--bg); color: var(--text); line-height: 1.62;
      padding-bottom: 100px; overflow-x: hidden;
    }}
    #scrollProgress {{
      position: fixed; top: 0; left: 0; height: 3px; width: 0%; z-index: 90;
      background: linear-gradient(90deg, var(--accent), #F8FAFC);
    }}
    .ambient-orb {{
      position: fixed; width: 420px; height: 420px; border-radius: 50%;
      background: radial-gradient(circle, var(--accent-glow), transparent 68%);
      top: -120px; right: -120px; pointer-events: none; z-index: 0; filter: blur(40px);
    }}
    .nav {{
      position: sticky; top: 0; z-index: 50;
      background: rgba(4,6,11,0.78); backdrop-filter: blur(18px);
      border-bottom: 1px solid var(--border);
    }}
    .nav-in {{ max-width: 1120px; margin: 0 auto; padding: 14px 18px; display: flex; justify-content: space-between; align-items: center; }}
    .brand {{ display: flex; align-items: center; gap: 11px; color: var(--text); text-decoration: none; font-family: var(--font-head); font-weight: 800; font-size: 18px; }}
    .brand-gem {{
      width: 34px; height: 34px; border-radius: 10px;
      background: linear-gradient(135deg, var(--accent), #FFFFFF);
      color: #04060B; display: grid; place-items: center; font-weight: 800; font-size: 15px;
    }}
    .nav-links {{ display: none; gap: 24px; }}
    .nav-links a {{ color: var(--muted); text-decoration: none; font-size: 13.5px; font-weight: 600; transition: color .2s; }}
    .nav-links a:hover {{ color: var(--text); }}
    @media (min-width: 800px) {{ .nav-links {{ display: flex; }} }}
    .nav-pill {{
      text-decoration: none; background: var(--accent); color: #04060B;
      padding: 8px 16px; border-radius: 999px; font-size: 12.5px; font-weight: 800;
      box-shadow: 0 6px 20px var(--accent-glow);
    }}

    /* CINEMATIC HERO */
    .hero {{ position: relative; min-height: 560px; display: flex; align-items: center; overflow: hidden; border-bottom: 1px solid var(--border); }}
    .hero-bg {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; opacity: 0.36; transform: scale(1.04); }}
    .hero-vignette {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(4,6,11,0.45) 0%, rgba(4,6,11,0.88) 72%, var(--bg) 100%); }}
    .hero-in {{ position: relative; z-index: 2; max-width: 1120px; width: 100%; margin: 0 auto; padding: 62px 18px 54px; }}
    .flagship-tag {{
      display: inline-flex; align-items: center; gap: 9px;
      background: rgba(11,16,28,0.82); border: 1px solid rgba(255,255,255,0.16);
      padding: 6px 15px; border-radius: 999px; font-size: 12px; font-weight: 700; margin-bottom: 18px;
    }}
    .pulse {{ width: 8px; height: 8px; border-radius: 50%; background: #22C55E; box-shadow: 0 0 0 5px rgba(34,197,94,0.22); }}
    .hero h1 {{
      font-family: var(--font-head); font-size: clamp(36px, 6.8vw, 66px);
      line-height: 1.04; letter-spacing: -1.4px; font-weight: 800; max-width: 820px;
      background: linear-gradient(180deg, #FFFFFF 0%, #CBD5E1 100%);
      -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }}
    .hero p {{ margin-top: 18px; font-size: clamp(15.5px, 2.2vw, 18.5px); color: #CBD5E1; max-width: 640px; }}
    .hero-meta {{ margin-top: 18px; display: flex; flex-wrap: wrap; gap: 16px; font-size: 14px; font-weight: 600; color: #E2E8F0; }}
    .hero-ctas {{ display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px; }}
    .btn-flagship {{
      display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      background: linear-gradient(135deg, var(--accent), #FFFFFF); color: #04060B;
      text-decoration: none; border: none; cursor: pointer; font-weight: 800; font-size: 15px;
      padding: 15px 26px; border-radius: 14px; box-shadow: 0 12px 34px var(--accent-glow);
      transition: transform .2s ease;
    }}
    .btn-flagship:hover {{ transform: translateY(-2px); }}
    .btn-ghost {{
      display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      background: rgba(255,255,255,0.06); color: var(--text); text-decoration: none;
      border: 1px solid rgba(255,255,255,0.18); backdrop-filter: blur(10px);
      font-weight: 700; font-size: 15px; padding: 15px 22px; border-radius: 14px;
    }}

    .wrap {{ position: relative; z-index: 2; max-width: 1120px; margin: 0 auto; padding: 0 18px; }}
    .stats-row {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; margin-top: -28px; }}
    @media (min-width: 720px) {{ .stats-row {{ grid-template-columns: repeat(4, 1fr); }} }}
    .wc-stat {{
      background: rgba(11,16,28,0.92); backdrop-filter: blur(14px);
      border: 1px solid var(--border); border-radius: 18px; padding: 20px 14px; text-align: center;
      box-shadow: 0 16px 36px rgba(0,0,0,0.45);
    }}
    .wc-stat strong {{ display: block; font-family: var(--font-head); font-size: 25px; color: var(--accent); font-weight: 800; }}
    .wc-stat span {{ font-size: 12px; color: var(--muted); }}

    section.sec {{ padding: 68px 0 8px; }}
    .sec-head {{ margin-bottom: 28px; }}
    .kicker {{ font-size: 11.5px; font-weight: 800; letter-spacing: 2.2px; color: var(--accent); text-transform: uppercase; }}
    .sec-head h2 {{ font-family: var(--font-head); font-size: clamp(26px, 4.4vw, 40px); font-weight: 800; margin-top: 6px; letter-spacing: -0.7px; }}
    .sec-head p {{ color: var(--muted); margin-top: 8px; font-size: 15.5px; max-width: 620px; }}

    /* INTERACTIVE BEFORE/AFTER SLIDER */
    .compare-wrap {{
      position: relative; border-radius: 24px; overflow: hidden; height: 340px;
      border: 1px solid var(--border); background: var(--surface);
      box-shadow: 0 24px 54px rgba(0,0,0,0.5);
    }}
    @media (min-width: 720px) {{ .compare-wrap {{ height: 430px; }} }}
    .compare-img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
    .compare-before-clip {{ position: absolute; inset: 0; width: 50%; overflow: hidden; border-right: 2px solid var(--accent); }}
    .compare-before-clip img {{ width: 100vw; max-width: 1120px; height: 100%; object-fit: cover; filter: grayscale(65%) brightness(0.75); }}
    .compare-tag {{
      position: absolute; top: 16px; padding: 6px 12px; border-radius: 999px;
      font-size: 11.5px; font-weight: 800; letter-spacing: 1px; text-transform: uppercase;
      background: rgba(4,6,11,0.82); border: 1px solid var(--border); z-index: 4;
    }}
    .compare-tag.left {{ left: 16px; color: #CBD5E1; }}
    .compare-tag.right {{ right: 16px; color: var(--accent); }}
    #compareSlider {{
      position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; cursor: ew-resize; z-index: 6;
    }}
    .compare-knob {{
      position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);
      width: 44px; height: 44px; border-radius: 50%; background: var(--accent); color: #04060B;
      display: grid; place-items: center; font-weight: 800; font-size: 16px;
      box-shadow: 0 0 0 6px rgba(16,185,129,0.22); z-index: 5; pointer-events: none;
    }}

    /* INTERACTIVE QUOTE ESTIMATOR */
    .est-panel {{
      background: linear-gradient(145deg, var(--surface2), var(--surface));
      border: 1px solid var(--border); border-radius: 24px; padding: 26px 22px;
    }}
    .est-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; margin-top: 16px; }}
    .est-chip input {{ display: none; }}
    .est-box {{
      display: flex; justify-content: space-between; align-items: center; gap: 10px;
      background: rgba(4,6,11,0.65); border: 1px solid var(--border);
      padding: 14px 15px; border-radius: 14px; cursor: pointer; transition: all .18s ease;
    }}
    .est-box strong {{ font-size: 13.5px; font-weight: 700; }}
    .est-box em {{ font-style: normal; font-size: 12.5px; font-weight: 800; color: var(--accent); white-space: nowrap; }}
    .est-chip input:checked + .est-box {{
      border-color: var(--accent); background: var(--accent-soft);
      box-shadow: 0 0 0 1px var(--accent);
    }}
    .est-bar {{
      margin-top: 20px; padding-top: 18px; border-top: 1px solid var(--border);
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 14px;
    }}
    .est-total {{ font-family: var(--font-head); font-size: 26px; font-weight: 800; color: var(--accent); }}

    /* CARDS & PACKAGES */
    .grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(275px, 1fr)); gap: 16px; }}
    .wc-card {{
      background: linear-gradient(180deg, rgba(18,26,45,0.88), rgba(11,16,28,0.94));
      border: 1px solid var(--border); border-radius: 20px; padding: 24px;
      display: flex; flex-direction: column; justify-content: space-between;
      transition: transform .22s ease, border-color .22s ease;
    }}
    .wc-card:hover {{ transform: translateY(-4px); border-color: var(--accent); }}
    .wc-card-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }}
    .wc-num {{ font-size: 12px; font-weight: 800; color: var(--accent); letter-spacing: 1px; }}
    .wc-pill {{ font-size: 11px; font-weight: 700; color: #CBD5E1; background: rgba(255,255,255,0.07); padding: 4px 10px; border-radius: 999px; }}
    .wc-card h3 {{ font-size: 18.5px; font-weight: 700; margin-bottom: 8px; }}
    .wc-card p {{ font-size: 14px; color: var(--muted); margin-bottom: 18px; }}
    .wc-action {{ align-self: flex-start; background: none; border: none; color: var(--accent); font-weight: 800; font-size: 13.5px; cursor: pointer; }}
    .wc-pkg {{ background: var(--surface); border: 1px solid var(--border); border-radius: 22px; padding: 26px 22px; display: flex; flex-direction: column; }}
    .wc-pkg.featured {{ border: 1.5px solid var(--accent); background: linear-gradient(180deg, var(--accent-soft), var(--surface) 48%); box-shadow: 0 22px 50px var(--accent-glow); }}
    .wc-pkg-tag {{ align-self: flex-start; font-size: 11px; font-weight: 800; text-transform: uppercase; padding: 5px 11px; border-radius: 999px; background: rgba(255,255,255,0.08); margin-bottom: 14px; }}
    .wc-pkg.featured .wc-pkg-tag {{ background: var(--accent); color: #04060B; }}
    .wc-pkg h3 {{ font-family: var(--font-head); font-size: 22px; font-weight: 800; }}
    .wc-pkg-price {{ font-size: 28px; font-weight: 800; color: var(--accent); margin: 8px 0 18px; }}
    .wc-pkg ul {{ list-style: none; display: flex; flex-direction: column; gap: 11px; flex: 1; margin-bottom: 24px; font-size: 14px; color: #E2E8F0; }}
    .wc-pkg li {{ display: flex; gap: 9px; align-items: flex-start; }}
    .wc-pkg svg {{ color: var(--accent); flex-shrink: 0; margin-top: 3px; }}
    .wc-pkg-btn {{ width: 100%; padding: 14px; border-radius: 13px; border: 1px solid var(--accent); background: var(--accent-soft); color: var(--accent); font-weight: 800; cursor: pointer; }}
    .wc-pkg.featured .wc-pkg-btn {{ background: var(--accent); color: #04060B; }}

    .wc-rev {{ background: var(--surface); border: 1px solid var(--border); border-radius: 20px; padding: 22px; display: flex; flex-direction: column; justify-content: space-between; }}
    .wc-stars {{ display: flex; gap: 3px; margin-bottom: 12px; }}
    .wc-rev p {{ font-size: 14.5px; color: #E2E8F0; margin-bottom: 18px; }}
    .wc-rev-foot {{ display: flex; align-items: center; gap: 12px; }}
    .wc-av {{ width: 38px; height: 38px; border-radius: 50%; background: var(--accent-soft); border: 1px solid var(--accent); color: var(--accent); display: grid; place-items: center; font-weight: 800; font-size: 13px; }}
    .wc-rev-foot strong {{ display: block; font-size: 14px; }}
    .wc-rev-foot span {{ font-size: 12px; color: var(--muted); }}

    .wc-faq {{ background: var(--surface); border: 1px solid var(--border); border-radius: 15px; padding: 16px 20px; margin-bottom: 10px; }}
    .wc-faq summary {{ list-style: none; cursor: pointer; font-weight: 700; display: flex; justify-content: space-between; }}
    .wc-faq .plus {{ color: var(--accent); font-size: 20px; line-height: 1; }}
    .wc-faq p {{ margin-top: 10px; font-size: 14px; color: var(--muted); }}

    .book-grid {{ display: grid; grid-template-columns: 1fr; gap: 20px; }}
    @media (min-width: 820px) {{ .book-grid {{ grid-template-columns: 1.25fr 0.75fr; }} }}
    .panel {{ background: var(--surface); border: 1px solid var(--border); border-radius: 22px; padding: 26px 22px; }}
    .panel label {{ display: block; font-size: 13px; color: var(--muted); margin: 13px 0 6px; font-weight: 600; }}
    .panel input, .panel select {{ width: 100%; padding: 13px 14px; border-radius: 12px; border: 1px solid var(--border); background: var(--bg); color: var(--text); font-size: 15px; }}
    .info-row {{ display: flex; justify-content: space-between; padding: 13px 0; border-bottom: 1px solid var(--border); font-size: 14px; }}

    /* FLOATING GLASS DOCK */
    .dock {{
      position: fixed; bottom: 14px; left: 50%; transform: translateX(-50%);
      width: min(94%, 440px); z-index: 60;
      background: rgba(11,16,28,0.88); backdrop-filter: blur(18px);
      border: 1px solid rgba(255,255,255,0.16); border-radius: 18px;
      padding: 8px; display: flex; gap: 8px; box-shadow: 0 18px 44px rgba(0,0,0,0.6);
    }}
    .dock a {{ flex: 1; text-align: center; text-decoration: none; padding: 12px 10px; border-radius: 12px; font-size: 13.5px; font-weight: 800; }}
    .dock-wa {{ background: var(--accent); color: #04060B; }}
    .dock-call {{ background: rgba(255,255,255,0.08); color: var(--text); }}

    footer {{ text-align: center; padding: 48px 18px 22px; font-size: 13px; color: var(--muted); }}
    .reveal {{ opacity: 0; transform: translateY(20px); transition: opacity .6s ease, transform .6s ease; }}
    .reveal.visible {{ opacity: 1; transform: translateY(0); }}
  </style>
</head>
<body>
  <div id="scrollProgress"></div>
  <div class="ambient-orb"></div>
  {switcher}

  <header class="nav"><div class="nav-in">
    <a href="#" class="brand"><span class="brand-gem">{html.escape(business_name.strip()[:1].upper())}</span>{c['esc_name']}</a>
    <nav class="nav-links">
      <a href="#compare">Transformation</a>
      <a href="#estimator">Live Quote</a>
      <a href="#services">Services</a>
      <a href="#packages">Packages</a>
      <a href="#reviews">Reviews</a>
    </nav>
    <a class="nav-pill" href="#book">Book Slot</a>
  </div></header>

  <section class="hero">
    <img class="hero-bg" src="{p['hero_img']}" alt="{c['esc_name']}" onerror="this.style.display='none'" />
    <div class="hero-vignette"></div>
    <div class="hero-in">
      <div class="flagship-tag"><span class="pulse"></span> {c['esc_rating']} • {c['esc_label']}</div>
      <h1>{c['esc_name']}</h1>
      <p>{c['esc_sub']}</p>
      <div class="hero-meta"><span>📍 {c['esc_city']}</span><span>📞 {c['display_phone']}</span></div>
      <div class="hero-ctas">
        <a class="btn-flagship" href="#estimator">Build Instant Quote →</a>
        <a class="btn-ghost" href="#book">{c['esc_cta']}</a>
      </div>
    </div>
  </section>

  <main class="wrap">
    <div class="stats-row">{stats_html}</div>

    <section class="sec" id="compare">
      <div class="sec-head reveal">
        <div class="kicker">INTERACTIVE SHOWCASE</div>
        <h2>Slide to See Our Finish</h2>
        <p>Drag the handle left or right to compare standard condition vs. {c['esc_name']} signature quality.</p>
      </div>
      <div class="compare-wrap reveal">
        <img class="compare-img" src="{p['after_img']}" alt="After Signature Finish" onerror="this.style.display='none'" />
        <div class="compare-before-clip" id="beforeClip">
          <img src="{p['before_img']}" alt="Before Condition" onerror="this.style.display='none'" />
        </div>
        <span class="compare-tag left">Standard</span>
        <span class="compare-tag right">{c['esc_name']} Finish ✦</span>
        <div class="compare-knob" id="compareKnob">⇄</div>
        <input type="range" min="5" max="95" value="50" id="compareSlider" aria-label="Compare before and after" />
      </div>
    </section>

    <section class="sec" id="estimator">
      <div class="sec-head reveal">
        <div class="kicker">INTERACTIVE CALCULATOR</div>
        <h2>Instant Custom Estimate</h2>
        <p>Tap the services you need — see your live estimate and lock it on WhatsApp in 1 tap.</p>
      </div>
      <div class="est-panel reveal">
        <div class="est-grid">{"".join(estimator_pills)}</div>
        <div class="est-bar">
          <div>
            <div style="font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:1px;font-weight:700;">Estimated Total</div>
            <div class="est-total" id="estTotal">Select services above</div>
          </div>
          <button type="button" class="btn-flagship" onclick="sendEstimateToWhatsApp()">Lock This Quote on WhatsApp →</button>
        </div>
      </div>
    </section>

    <section class="sec" id="services">
      <div class="sec-head reveal"><div class="kicker">SIGNATURE CRAFT</div><h2>Our Flagship Services</h2></div>
      <div class="grid-3">{"".join(services_cards)}</div>
    </section>

    <section class="sec" id="packages">
      <div class="sec-head reveal"><div class="kicker">CURATED TIERS</div><h2>Transparent Packages</h2></div>
      <div class="grid-3">{"".join(pkg_cards)}</div>
    </section>

    <section class="sec" id="reviews">
      <div class="sec-head reveal"><div class="kicker">REPUTATION</div><h2>Trusted Across {c['short_area']}</h2></div>
      <div class="grid-3">{rev_cards}</div>
    </section>

    <section class="sec" id="faq">
      <div class="sec-head reveal"><div class="kicker">CLARITY</div><h2>Frequently Asked Questions</h2></div>
      {faq_cards}
    </section>

    <section class="sec" id="book">
      <div class="sec-head reveal"><div class="kicker">DIRECT CONCIERGE</div><h2>Reserve Your Priority Slot</h2></div>
      <div class="book-grid">
        <div class="panel reveal">
          <label for="cname">Your Name</label><input id="cname" type="text" placeholder="Enter your full name" />
          <label for="cservice">Service or Package</label><select id="cservice">{"".join(service_opts)}</select>
          <label for="ctime">Preferred Day &amp; Time</label><input id="ctime" type="text" placeholder="e.g., Today 5:00 PM" />
          <label for="cnote">Quick Note (Optional)</label><input id="cnote" type="text" placeholder="Any specific requirement" />
          <button type="button" class="btn-flagship" style="width:100%;margin-top:20px;" onclick="sendBooking()">Confirm on WhatsApp →</button>
        </div>
        <aside class="panel reveal">
          <h3 style="font-family:var(--font-head);font-size:21px;margin-bottom:10px;">Visit &amp; Direct Line</h3>
          <div class="info-row"><span>Brand</span><strong>{c['esc_name']}</strong></div>
          <div class="info-row"><span>Location</span><strong>{c['esc_city']}</strong></div>
          <div class="info-row"><span>Phone</span><strong>{c['display_phone']}</strong></div>
          <div class="info-row"><span>Hours</span><strong>Mon–Sun, 9:30 AM – 8:30 PM</strong></div>
          <a class="btn-ghost" style="width:100%;margin-top:18px;" href="{c['maps_link']}" target="_blank" rel="noopener">📍 Google Maps Directions</a>
        </aside>
      </div>
    </section>
  </main>

  <footer>© {c['year_now']} {c['esc_name']} • {c['esc_city']} • Flagship Experience</footer>

  <div class="dock">
    <a class="dock-wa" href="{c['wa_direct']}" target="_blank" rel="noopener">💬 WhatsApp Booking</a>
    <a class="dock-call" href="tel:+{phone_digits}">📞 Call Now</a>
  </div>

  <script>
    window.addEventListener('scroll', function() {{
      var h = document.documentElement;
      var pct = (h.scrollTop / (h.scrollHeight - h.clientHeight)) * 100;
      document.getElementById('scrollProgress').style.width = Math.min(100, Math.max(0, pct)) + '%';
    }});

    var slider = document.getElementById('compareSlider');
    var beforeClip = document.getElementById('beforeClip');
    var knob = document.getElementById('compareKnob');
    if (slider) {{
      slider.addEventListener('input', function() {{
        beforeClip.style.width = this.value + '%';
        knob.style.left = this.value + '%';
      }});
    }}

    function updateEstimator() {{
      var checks = document.querySelectorAll('.est-check:checked');
      var sum = 0; var names = [];
      checks.forEach(function(ch) {{ sum += parseInt(ch.dataset.price || '0', 10); names.push(ch.value); }});
      var el = document.getElementById('estTotal');
      if (names.length === 0) {{ el.textContent = 'Select services above'; }}
      else if (sum === 0) {{ el.textContent = names.length + ' Selected • Custom Quote'; }}
      else {{ el.textContent = '₹' + sum.toLocaleString('en-IN') + ' (' + names.length + ' selected)'; }}
    }}

    function sendEstimateToWhatsApp() {{
      var checks = document.querySelectorAll('.est-check:checked');
      var sum = 0; var names = [];
      checks.forEach(function(ch) {{ sum += parseInt(ch.dataset.price || '0', 10); names.push(ch.value); }});
      var msg = names.length
        ? 'Hi {c['esc_name']}, I used your website estimator for: ' + names.join(', ') + (sum ? ' (Est. ₹' + sum.toLocaleString('en-IN') + ').' : '.') + ' Please confirm availability.'
        : 'Hi {c['esc_name']}, I would like to book a slot and get details.';
      window.open('{c['wa_base']}?text=' + encodeURIComponent(msg), '_blank');
    }}

    function selectServiceAndScroll(val) {{
      var sel = document.getElementById('cservice');
      for (var i = 0; i < sel.options.length; i++) {{ if (sel.options[i].value === val) {{ sel.selectedIndex = i; break; }} }}
      document.getElementById('book').scrollIntoView({{ behavior: 'smooth' }});
    }}

    function sendBooking() {{
      var n = document.getElementById('cname').value.trim() || 'Customer';
      var s = document.getElementById('cservice').value;
      var t = document.getElementById('ctime').value.trim() || 'Earliest available slot';
      var note = document.getElementById('cnote').value.trim();
      var msg = 'Hi {c['esc_name']}, my name is ' + n + '. I want to book: ' + s + ' (' + t + ').' + (note ? ' Note: ' + note : '');
      window.open('{c['wa_base']}?text=' + encodeURIComponent(msg), '_blank');
    }}

    if ('IntersectionObserver' in window) {{
      var o = new IntersectionObserver(function(es){{ es.forEach(function(e){{ if(e.isIntersecting){{ e.target.classList.add('visible'); o.unobserve(e.target); }} }}); }}, {{threshold:0.1}});
      document.querySelectorAll('.reveal').forEach(function(el){{ o.observe(el); }});
    }} else {{ document.querySelectorAll('.reveal').forEach(function(el){{ el.classList.add('visible'); }}); }}
  </script>
</body>
</html>"""


# ==============================================================================
# 3-TIER CLIENT PRESENTATION HUB (GOOD / BETTER / BEST CLOSING ENGINE)
# ==============================================================================
def build_client_tier_portal(business_name: str, city_area: str, category_label: str, offer_price: str) -> str:
    esc_name = html.escape(business_name.strip())
    esc_city = html.escape(city_area.strip())
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc_name} — 3 Live Website Designs</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet" />
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Inter', -apple-system, sans-serif; background: #05080F; color: #F8FAFC; min-height: 100vh; padding: 38px 18px; }}
    .wrap {{ max-width: 1020px; margin: 0 auto; }}
    .eyebrow {{ color: #10B981; font-size: 12px; font-weight: 800; letter-spacing: 2px; text-transform: uppercase; }}
    h1 {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: clamp(28px, 5vw, 44px); margin-top: 8px; letter-spacing: -0.8px; }}
    .sub {{ color: #94A3B8; margin-top: 8px; font-size: 15.5px; max-width: 640px; margin-bottom: 30px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(275px, 1fr)); gap: 18px; }}
    .card {{
      background: #0D1422; border: 1px solid rgba(255,255,255,0.10); border-radius: 22px;
      padding: 26px 22px; display: flex; flex-direction: column; justify-content: space-between;
    }}
    .card.flagship {{
      border: 1.5px solid #10B981;
      background: linear-gradient(180deg, rgba(16,185,129,0.14) 0%, #0D1422 50%);
      box-shadow: 0 20px 46px rgba(16,185,129,0.18);
    }}
    .tag {{ align-self: flex-start; font-size: 11px; font-weight: 800; letter-spacing: 1px; text-transform: uppercase; padding: 5px 11px; border-radius: 999px; background: rgba(255,255,255,0.08); color: #E2E8F0; margin-bottom: 14px; }}
    .card.flagship .tag {{ background: #10B981; color: #05080F; }}
    h2 {{ font-family: 'Plus Jakarta Sans', sans-serif; font-size: 23px; font-weight: 800; }}
    .desc {{ color: #94A3B8; font-size: 14px; margin: 10px 0 18px; }}
    ul {{ list-style: none; display: flex; flex-direction: column; gap: 9px; margin-bottom: 24px; font-size: 13.5px; color: #CBD5E1; }}
    li::before {{ content: "✓ "; color: #10B981; font-weight: 800; }}
    .btn {{
      display: block; text-align: center; text-decoration: none; padding: 14px;
      border-radius: 13px; font-weight: 800; font-size: 14.5px;
      background: rgba(255,255,255,0.08); color: #F8FAFC; border: 1px solid rgba(255,255,255,0.14);
    }}
    .card.flagship .btn {{ background: #10B981; color: #05080F; border-color: #10B981; }}
    footer {{ text-align: center; margin-top: 38px; color: #64748B; font-size: 13px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="eyebrow">CUSTOM WEBSITE PROPOSAL • {html.escape(category_label)}</div>
    <h1>3 Live Website Concepts for {esc_name}</h1>
    <p class="sub">Tap any tier below to experience your live mobile booking website built specifically for {esc_name} ({esc_city}). Every design includes instant WhatsApp booking &amp; zero monthly hosting fee.</p>

    <div class="grid">
      <div class="card">
        <div>
          <span class="tag">Tier 1 • Clean Editorial</span>
          <h2>Professional</h2>
          <p class="desc">Crisp Apple-clean light mode design built for maximum clarity, speed, and local trust.</p>
          <ul>
            <li>Editorial Light UI/UX &amp; Photography</li>
            <li>6 Interactive Services + 3 Packages</li>
            <li>Verified Reviews &amp; FAQ Accordion</li>
            <li>10-Second WhatsApp Booking Form</li>
          </ul>
        </div>
        <a class="btn" href="professional/">Open Professional Live →</a>
      </div>

      <div class="card">
        <div>
          <span class="tag">Tier 2 • Dark Bento Studio</span>
          <h2>Expert</h2>
          <p class="desc">High-contrast dark luxury Bento-Grid architecture with glowing visual hierarchy &amp; gallery.</p>
          <ul>
            <li>Dark-Mode Bento Grid Hero &amp; Stats</li>
            <li>Visual Craft Gallery Showcase</li>
            <li>Highlighted Popular Package Cards</li>
            <li>Sticky Mobile Conversion Bar</li>
          </ul>
        </div>
        <a class="btn" href="expert/">Open Expert Live →</a>
      </div>

      <div class="card flagship">
        <div>
          <span class="tag">Tier 3 • Flagship Interactive ✦</span>
          <h2>World-Class</h2>
          <p class="desc">Awwwards-inspired cinematic experience with interactive tools that convert visitors immediately.</p>
          <ul>
            <li>Interactive Before/After Touch Slider</li>
            <li>Live Custom Price Estimator Calculator</li>
            <li>Scroll Progress Bar &amp; Ambient Aura</li>
            <li>Floating Glass Dock &amp; Direct Concierge</li>
          </ul>
        </div>
        <a class="btn" href="world-class/">Open World-Class Live →</a>
      </div>
    </div>

    <footer>Exclusively prepared for {esc_name} ({esc_city}) • Starting at {html.escape(offer_price)} one-time</footer>
  </div>
</body>
</html>"""


def build_portfolio_index(registry: List[Dict]) -> str:
    cards = []
    for item in reversed(registry[-30:]):
        cards.append(
            f"""<a class="card" href="demos/{html.escape(item['slug'])}/">
                <div class="tag">{html.escape(item['category_label'])} • {html.escape(item.get('tier', 'all_three').upper())}</div>
                <h3>{html.escape(item['business_name'])}</h3>
                <p>{html.escape(item['city_area'])} • {html.escape(item['rating_text'])}</p>
                <span>Open Live Presentation →</span>
            </a>"""
        )
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>3-Tier Agency Showcase</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background:#05080F; color:#F8FAFC; margin:0; padding:34px 18px; }}
  .wrap {{ max-width:980px; margin:0 auto; }}
  h1 {{ font-size:30px; margin-bottom:6px; letter-spacing:-0.5px; }}
  .sub {{ color:#94A3B8; margin-bottom:28px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:16px; }}
  .card {{ display:block; text-decoration:none; color:inherit; background:#0D1422; border:1px solid rgba(255,255,255,0.09); border-radius:16px; padding:20px; }}
  .tag {{ font-size:11px; color:#10B981; font-weight:700; text-transform:uppercase; letter-spacing:1.2px; }}
  h3 {{ margin:8px 0 4px; font-size:19px; }}
  p {{ color:#94A3B8; font-size:13.5px; margin:0 0 14px; }}
  span {{ color:#F59E0B; font-size:13.5px; font-weight:700; }}
</style></head>
<body><div class="wrap">
  <h1>Live Client Website Showcase</h1>
  <div class="sub">Professional, Expert &amp; World-Class mobile booking websites.</div>
  <div class="grid">{"".join(cards)}</div>
</div></body></html>"""


def send_telegram_pitch(business_name: str, live_url: str, pitch_wa_link: str, pitch_text: str) -> bool:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    admin_id = os.getenv("TELEGRAM_ADMIN_CHAT_ID", "").strip()
    if not token or not admin_id:
        return False
    msg = (
        f"🎯 <b>3-TIER AGENCY DEMO LIVE: {html.escape(business_name)}</b>\n\n"
        f"🌐 Live Portal: {live_url}\n\n"
        f"<b>Ready Pitch:</b>\n<code>{html.escape(pitch_text)}</code>"
    )
    markup = {
        "inline_keyboard": [
            [{"text": "⚡ 1-Tap Send Pitch on WhatsApp", "url": pitch_wa_link}],
            [{"text": "🌐 Open Live 3-Tier Demo", "url": live_url}],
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
    parser.add_argument("--tier", choices=["all_three", "professional", "expert", "world_class"], default="all_three")
    parser.add_argument("--city-area", default="Kolkata")
    parser.add_argument("--phone", required=True)
    parser.add_argument("--rating", default="4.8★ Google Rated")
    parser.add_argument("--offer-price", default="₹1,999")
    args = parser.parse_args()

    slug = slugify(args.business_name)
    digits = sanitize_phone(args.phone)
    if len(digits) < 10:
        raise SystemExit(f"Invalid phone number: '{args.phone}' (must have at least 10 digits)")

    out_dir = DEMOS_DIR / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    preset = NICHE_PRESETS.get(args.category, NICHE_PRESETS["local_service"])

    builders = {
        "professional": build_professional_html,
        "expert": build_expert_html,
        "world_class": build_world_class_html,
    }

    if args.tier == "all_three":
        for t_key, folder_name in (("professional", "professional"), ("expert", "expert"), ("world_class", "world-class")):
            rendered = builders[t_key](args.business_name, args.category, args.city_area, digits, args.rating, show_switcher=True)
            ok, errs = verify_generated_html(rendered, args.business_name, digits, t_key)
            if not ok:
                raise SystemExit(f"QA Firewall blocked {t_key}: " + "; ".join(errs))
            sub = out_dir / folder_name
            sub.mkdir(parents=True, exist_ok=True)
            (sub / "index.html").write_text(rendered, encoding="utf-8")

        portal_html = build_client_tier_portal(args.business_name, args.city_area, preset["label"], args.offer_price)
        (out_dir / "index.html").write_text(portal_html, encoding="utf-8")
    else:
        rendered = builders[args.tier](args.business_name, args.category, args.city_area, digits, args.rating, show_switcher=False)
        ok, errs = verify_generated_html(rendered, args.business_name, digits, args.tier)
        if not ok:
            raise SystemExit(f"QA Firewall blocked {args.tier}: " + "; ".join(errs))
        (out_dir / "index.html").write_text(rendered, encoding="utf-8")

    # Update Registry & Portfolio
    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    registry: List[Dict] = []
    if REGISTRY_PATH.exists():
        try:
            registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        except Exception:
            registry = []
    registry = [r for r in registry if r.get("slug") != slug]
    registry.append({
        "slug": slug,
        "business_name": args.business_name.strip(),
        "category": args.category,
        "category_label": preset["label"],
        "tier": args.tier,
        "city_area": args.city_area.strip(),
        "phone": digits,
        "rating_text": args.rating.strip(),
        "created_utc": datetime.now(timezone.utc).isoformat(),
    })
    REGISTRY_PATH.write_text(json.dumps(registry, indent=2), encoding="utf-8")
    Path("index.html").write_text(build_portfolio_index(registry), encoding="utf-8")

    repo_full = os.getenv("GITHUB_REPOSITORY", "owner/repo")
    owner, repo = repo_full.split("/", 1) if "/" in repo_full else ("owner", repo_full)
    live_url = f"https://{owner}.github.io/{repo}/demos/{slug}/"

    if args.tier == "all_three":
        pitch_text = (
            f"Namaste {args.business_name} team! Maine Google par aapka profile dekha ({args.city_area}) — "
            f"aapke reviews kaafi strong hain par booking website missing thi. "
            f"Maine aapke liye 3 alag-alag live website designs (Professional, Expert & World-Class) ready kiye hain — ek baar dekhiye: {live_url}\n\n"
            f"Jo design aapko sabse zyada pasand aaye, woh aaj hi sirf {args.offer_price} (one-time) se aapke final details & Google Maps ke saath live ho jayega. Koi monthly fee nahi."
        )
    else:
        pitch_text = (
            f"Namaste {args.business_name} team! Maine Google par aapka profile dekha ({args.city_area}) — "
            f"aapke liye ek custom mobile booking website ready ki hai: {live_url}\n\n"
            f"Agar pasand aaye toh aaj hi sirf {args.offer_price} (one-time) mein live kar sakta hoon. Koi monthly fee nahi."
        )

    pitch_wa_link = f"https://wa.me/{digits}?text={quote(pitch_text)}"
    tg_sent = send_telegram_pitch(args.business_name, live_url, pitch_wa_link, pitch_text)

    summary_file = os.getenv("GITHUB_STEP_SUMMARY", "")
    summary_md = (
        f"## 🎯 3-Tier Agency Demo Live: {args.business_name}\n\n"
        f"- **Main Presentation Link:** {live_url}\n"
        f"- **Tier 1 (Professional):** {live_url}professional/\n"
        f"- **Tier 2 (Expert):** {live_url}expert/\n"
        f"- **Tier 3 (World-Class):** {live_url}world-class/\n"
        f"- **1-Tap WhatsApp Pitch:** [Click Here to Send Pitch on WhatsApp]({pitch_wa_link})\n"
        f"- **Telegram Alert:** {'Sent ✅' if tg_sent else 'Optional'}\n\n"
        f"### Copy-Paste Pitch\n```text\n{pitch_text}\n```\n"
    )
    if summary_file:
        with open(summary_file, "a", encoding="utf-8") as sf:
            sf.write(summary_md)

    print(f"SUCCESS v3.0 | Live Portal: {live_url}")


if __name__ == "__main__":
    main()
