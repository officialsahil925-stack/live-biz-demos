import React, { useEffect, useState } from "react";
import Lenis from "lenis";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { motion, AnimatePresence, useScroll, useSpring } from "framer-motion";
import cfg from "./config.json";
import { HeroCinema, PixelSwirlLens, StudioConfigurator, EditorialCraft } from "./modules/CinemaModules.jsx";

gsap.registerPlugin(ScrollTrigger);

const VEHS = [["Bike / Scooter", 0.65], ["Hatchback", 1.0], ["Sedan", 1.15], ["SUV / Luxury", 1.35]];
const SERVICES = [
  { id: 1, cat: "Exterior", dur: "3 hrs", price: 1499, img: "./assets/ba-after.webp", title: "3-Step Machine Polishing & Swirl Removal", desc: "Rotary & DA paint correction removing circular wash swirls for liquid mirror depth." },
  { id: 2, cat: "Exterior", dur: "2 hrs", price: 999, img: "./assets/polisher-action.webp", title: "Heavy Rubbing & Carnauba Gloss Seal", desc: "Clears oxidation and light scratches finished with hydrophobic carnauba protection." },
  { id: 3, cat: "Interior", dur: "90 mins", price: 799, img: "./assets/interior-rhd.webp", title: "RHD Cabin Deep Extraction & Steam Spa", desc: "Zero greasy shine. Deep seat extraction, roof-liner care & fresh AC vents." },
  { id: 4, cat: "Bikes", dur: "60 mins", price: 499, img: "./assets/bike-tank.webp", title: "Bike Full Detailing & Chrome Revival", desc: "Teardrop tank machine polish, exhaust chrome glow & UV matte trim shield." },
  { id: 5, cat: "Optics", dur: "90 mins", price: 899, img: "./assets/headlight-split.webp", title: "50/50 Headlight Clarity + Teflon Coat", desc: "Removes yellow hazing for sharp night beam throw with smooth Teflon seal." },
  { id: 6, cat: "Flagship", dur: "5 hrs", price: 4999, img: "./assets/ceramic-beads.webp", title: "9H Ceramic, Graphene Coat & PPF", desc: "Multi-year 115° hydrophobic shield engineered for Indian sun, dust & monsoon." },
];
const CHAPTERS = [
  { num: "01", title: "Snow Foam & Clay Decontamination", desc: "pH-neutral blanket lifts Howrah road grit before a single pad touches paint.", img: "./assets/foam-wash.webp" },
  { num: "02", title: "Multi-Stage Paint Correction", desc: "Calibrated 3M/Waxpol compounding levels haze while preserving OEM clear coat.", img: "./assets/polisher-action.webp" },
  { num: "03", title: "RHD Leather & Alloy Architecture", desc: "Perforated leather matte restoration, deep carpet lines & caliper detailing.", img: "./assets/wheel-caliper.webp" },
  { num: "04", title: "9H Ceramic Cure & Daylight Check", desc: "Hydrophobic protection verified in open sunlight outside our Balitikuri studio.", img: "./assets/handover-sunset.webp" },
];

export default function App() {
  const [ready, setReady] = useState(false);
  const [vIdx, setVIdx] = useState(1);
  const [picked, setPicked] = useState(new Set([1]));
  const { scrollYProgress } = useScroll();
  const scaleX = useSpring(scrollYProgress, { stiffness: 140, damping: 24 });

  useEffect(() => {
    const t = setTimeout(() => setReady(true), 680);
    const lenis = new Lenis({ lerp: 0.085, smoothWheel: true });
    lenis.on("scroll", ScrollTrigger.update);
    const tick = (time) => lenis.raf(time * 1000);
    gsap.ticker.add(tick);
    gsap.ticker.lagSmoothing(0);
    return () => { clearTimeout(t); gsap.ticker.remove(tick); lenis.destroy(); };
  }, []);

  const priceFor = (b) => Math.round((b * VEHS[vIdx][1]) / 50) * 50;
  const toggle = (id) => setPicked((prev) => { const n = new Set(prev); if (n.has(id) && n.size > 1) n.delete(id); else n.add(id); return n; });
  const sel = SERVICES.filter((s) => picked.has(s.id));
  const total = sel.reduce((a, s) => a + priceFor(s.price), 0);
  const waUrl = `https://wa.me/${cfg.phone}?text=${encodeURIComponent(`Hi ${cfg.brand}, I explored your flagship studio site.\nVehicle: ${VEHS[vIdx][0]}\nServices: ${sel.map((s) => s.title).join(", ")}\nEstimate: ₹${total}\nPlease confirm today's studio slot.`)}`;
  const mapUrl = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(cfg.brand + " " + cfg.city)}`;

  return (
    <div id="top" className="min-h-screen bg-[#050507] pb-24 text-[#f4f1ea]">
      <AnimatePresence>
        {!ready && (
          <motion.div exit={{ y: "-100%" }} transition={{ duration: 0.72, ease: [0.76, 0, 0.24, 1] }}
            className="fixed inset-0 z-50 flex flex-col items-center justify-center bg-[#050507]">
            <img src="./assets/logo.svg" alt={cfg.brand} className="h-12 object-contain" />
            <span className="mt-4 text-[10px] tracking-[0.34em] uppercase text-[#d4af6a]">Balitikuri Atelier</span>
          </motion.div>
        )}
      </AnimatePresence>
      <motion.div style={{ scaleX }} className="fixed left-0 right-0 top-0 z-40 h-[2.5px] origin-left bg-[#d4af6a]" />
      <HeroCinema brand={cfg.brand} phone={cfg.phone} city={cfg.city} />
      <PixelSwirlLens />
      <StudioConfigurator vehicles={VEHS} services={SERVICES} vIdx={vIdx} setVIdx={setVIdx} picked={picked} toggle={toggle} priceFor={priceFor} />
      <EditorialCraft chapters={CHAPTERS} brand={cfg.brand} city={cfg.city} mapUrl={mapUrl} />
      <div className="fixed bottom-0 left-0 right-0 z-30 border-t border-white/10 bg-[#050507]/90 px-5 py-3 backdrop-blur-xl">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-4">
          <div>
            <span className="block text-[10px] tracking-[0.22em] uppercase text-zinc-400">{VEHS[vIdx][0]} • {sel.length} Selected</span>
            <motion.b key={total} initial={{ scale: 0.9, opacity: 0.6 }} animate={{ scale: 1, opacity: 1 }} className="font-serif text-xl text-[#d4af6a]">₹{total.toLocaleString("en-IN")}</motion.b>
          </div>
          <a href={waUrl} className="rounded-full bg-[#d4af6a] px-5 py-2.5 text-xs font-bold tracking-[0.16em] uppercase text-black">Reserve on WhatsApp →</a>
        </div>
      </div>
    </div>
  );
}
