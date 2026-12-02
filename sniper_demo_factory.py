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
            "LIVE WHATSAPP VIDEO SHOWROOM VIEWI
