import React, { useEffect, useState } from "react";
import Lenis from "lenis";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { motion, AnimatePresence, useScroll, useSpring } from "framer-motion";
import cfg from "./config.json";
import { VideoHero, PinnedScanStage, InteractiveBaySimulator, TitaniumFooter } from "./modules/CinemaModules.jsx";

gsap.registerPlugin(ScrollTrigger);

const VEHS = [["Bike / Scooter", 0.65], ["Hatchback", 1.0], ["Sedan", 1.15], ["SUV / Luxury", 1.35]];
const HOTSPOTS = [
  { id: 1, code: "01", zone: "Bonnet / Paint", x: "26%", y: "48%", dur: "3 hrs", price: 1499, img: "./assets/ba-after.webp", title: "3-Step Machine Polishing & Swirl Removal", desc: "Rotary & DA paint correction removing circular wash swirls for liquid mirror depth." },
  { id: 2, code: "02", zone: "Headlight", x: "14%", y: "58%", dur: "90 mins", price: 899, img: "./assets/headlight-split.webp", title: "50/50 Headlight Clarity + Teflon Coat", desc: "Removes yellow oxidation for sharp night beam throw with hydrophobic Teflon seal." },
  { id: 3, code: "03", zone: "RHD Cabin", x: "52%", y: "36%", dur: "90 mins", price: 799, img: "./assets/interior-rhd.webp", title: "RHD Cabin Deep Extraction & Steam Spa", desc: "Zero greasy polish. Deep seat extraction, roof-liner care & sanitized AC vents." },
  { id: 4, code: "04", zone: "Alloys & 9H", x: "72%", y: "70%", dur: "5 hrs", price: 4999, img: "./assets/ceramic-beads.webp", title: "9H Ceramic, Graphene Coat & Alloy Shield", desc: "Multi-year 115° hydrophobic shield + gloss-black alloy & caliper detailing." },
  { id: 5, code: "05", zone: "Bike / Chrome", x: "86%", y: "50%", dur: "60 mins", price: 499, img: "./assets/bike-tank.webp", title: "Bike Full Detailing & Chrome Revival", desc: "Teardrop tank machine polish, exhaust chrome mirror finish & UV matte shield." },
];

export default function App() {
  const [ready, setReady] = useState(false);
  const [vIdx, setVIdx] = useState(1);
  const [picked, setPicked] = useState(new Set([1]));
  const { scrollYProgress } = useScroll();
  const scaleX = useSpring(scrollYProgress, { stiffness: 140, damping: 24 });

  useEffect(() => {
    const t = setTimeout(() => setReady(true), 580);
    const lenis = new Lenis({ lerp: 0.085, smoothWheel: true });
    lenis.on("scroll", ScrollTrigger.update);
    const tick = (time) => lenis.raf(time * 1000);
    gsap.ticker.add(tick);
    gsap.ticker.lagSmoothing(0);
    return () => { clearTimeout(t); gsap.ticker.remove(tick); lenis.destroy(); };
  }, []);

  const priceFor = (b) => Math.round((b * VEHS[vIdx][1]) / 50) * 50;
  const toggle = (id) => setPicked((prev) => { const n = new Set(prev); if (n.has(id) && n.size > 1) n.delete(id); else n.add(id); return n; });
  const sel = HOTSPOTS.filter((h) => picked.has(h.id));
  const total = sel.reduce((a, h) => a + priceFor(h.price), 0);
  const waUrl = `https://wa.me/${cfg.phone}?text=${encodeURIComponent(`Hi ${cfg.brand}, I configured my Bay Ticket on your flagship site.\nVehicle: ${VEHS[vIdx][0]}\nZones: ${sel.map((s) => s.title).join(", ")}\nEstimate: ₹${total}\nPlease confirm today's studio slot.`)}`;
  const mapUrl = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(cfg.brand + " " + cfg.city)}`;

  return (
    <div id="top" className="min-h-screen bg-[#07080a] pb-24 text-[#f5f5f3]">
      <AnimatePresence>
        {!ready && (
          <motion.div exit={{ y: "-100%" }} transition={{ duration: 0.65, ease: [0.76, 0, 0.24, 1] }}
            className="fixed inset-0 z-50 flex flex-col items-center justify-center bg-[#07080a]">
            <img src="./assets/logo.svg" alt={cfg.brand} className="h-11 object-contain" />
            <span className="mt-3 text-[10px] tracking-[0.34em] uppercase text-zinc-400">Titanium Studio</span>
          </motion.div>
        )}
      </AnimatePresence>
      <motion.div style={{ scaleX }} className="fixed left-0 right-0 top-0 z-40 h-[2px] origin-left bg-[#f5f5f3]" />
      <VideoHero brand={cfg.brand} phone={cfg.phone} city={cfg.city} />
      <PinnedScanStage />
      <InteractiveBaySimulator vehicles={VEHS} hotspots={HOTSPOTS} vIdx={vIdx} setVIdx={setVIdx} picked={picked} toggle={toggle} priceFor={priceFor} />
      <TitaniumFooter brand={cfg.brand} city={cfg.city} mapUrl={mapUrl} />
      <div className="fixed bottom-0 left-0 right-0 z-30 border-t border-white/10 bg-[#07080a]/92 px-5 py-3 backdrop-blur-xl">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-4">
          <div>
            <span className="block text-[10px] tracking-[0.22em] uppercase text-zinc-400">{VEHS[vIdx][0]} • {sel.length} Zone{sel.length > 1 ? "s" : ""}</span>
            <motion.b key={total} initial={{ scale: 0.9, opacity: 0.6 }} animate={{ scale: 1, opacity: 1 }} className="font-mono text-xl font-bold text-white">₹{total.toLocaleString("en-IN")}</motion.b>
          </div>
          <a href={waUrl} className="rounded-full bg-[#f5f5f3] px-5 py-2.5 text-xs font-bold tracking-[0.16em] uppercase text-black hover:bg-white">Book Bay Ticket →</a>
        </div>
      </div>
    </div>
  );
}
