import React, { useEffect, useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger);
const EASE = [0.16, 1, 0.3, 1];

export function VideoHero({ brand, phone, city }) {
  const heroRef = useRef(null);
  const frameRef = useRef(null);
  const [istOpen, setIstOpen] = useState(true);

  useEffect(() => {
    const h = new Date(new Date().toLocaleString("en-US", { timeZone: "Asia/Kolkata" })).getHours();
    setIstOpen(h >= 9 && h < 20);
    const ctx = gsap.context(() => {
      gsap.to(frameRef.current, {
        scale: 0.92, borderRadius: "28px", opacity: 0.45, ease: "none",
        scrollTrigger: { trigger: heroRef.current, start: "top top", end: "bottom top", scrub: true }
      });
    }, heroRef);
    return () => ctx.revert();
  }, []);

  return (
    <section ref={heroRef} className="relative h-[100svh] w-full bg-[#07080a]">
      <div ref={frameRef} className="relative h-full w-full overflow-hidden will-change-transform">
        <img src="./assets/hero-car.webp" alt={brand} className="absolute inset-0 h-full w-full object-cover" />
        <video autoPlay muted loop playsInline poster="./assets/hero-car.webp"
          onError={(e) => { e.currentTarget.style.display = "none"; }}
          className="absolute inset-0 h-full w-full object-cover">
          <source src="./assets/hero-loop.mp4" type="video/mp4" />
        </video>
        <div className="absolute inset-0 bg-gradient-to-b from-black/75 via-black/25 to-[#07080a]" />
        <div className="relative z-10 mx-auto flex h-full max-w-6xl flex-col justify-between px-5 py-6 md:px-10">
          <nav className="flex items-center justify-between border-b border-white/10 pb-4">
            <a href="#top"><img src="./assets/logo.svg" alt={brand} className="h-9 max-w-[175px] object-contain" /></a>
            <div className="flex items-center gap-5 text-[11px] font-semibold tracking-[0.22em] uppercase text-zinc-300">
              <a href="#scan" className="hidden hover:text-white md:inline">LED Scan</a>
              <a href="#bay" className="hidden hover:text-white md:inline">Interactive Bay</a>
              <a href={`tel:+${phone}`} className="rounded-full border border-white/25 bg-white/10 px-4 py-2 text-white backdrop-blur-md hover:bg-white hover:text-black">
                Call Studio
              </a>
            </div>
          </nav>
          <div className="max-w-3xl pb-8 md:pb-12">
            <div className="mb-4 inline-flex items-center gap-2.5 text-[10px] font-bold tracking-[0.26em] uppercase text-zinc-300">
              <span className={`h-2 w-2 rounded-full ${istOpen ? "bg-emerald-400" : "bg-red-500"}`} />
              <span>{istOpen ? "Bay Live Now • 9AM–8PM IST" : "Opens 9:00 AM IST"}</span>
              <span className="text-zinc-600">/</span>
              <span className="text-white">Howrah Studio</span>
            </div>
            <motion.h1 initial={{ y: 40, opacity: 0 }} animate={{ y: 0, opacity: 1 }} transition={{ duration: 0.9, ease: EASE }}
              className="font-sans text-5xl font-semibold leading-[0.94] tracking-[-0.04em] text-[#f5f5f3] sm:text-7xl md:text-8xl">
              PURE SURFACE.<br />ZERO NOISE.
            </motion.h1>
            <motion.p initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.25, duration: 0.8 }}
              className="mt-5 max-w-lg text-sm leading-relaxed text-zinc-300 md:text-base">
              {brand} — Precision Paint Correction, RHD Cabin Restoration &amp; 9H Ceramic Lab in {city}.
            </motion.p>
            <div className="mt-7 flex flex-wrap gap-3">
              <a href="#bay" className="rounded-full bg-[#f5f5f3] px-6 py-3 text-xs font-bold tracking-[0.18em] uppercase text-black transition hover:bg-white">
                Enter Interactive Bay ↓
              </a>
              <a href="#scan" className="rounded-full border border-white/25 px-6 py-3 text-xs font-semibold tracking-[0.18em] uppercase text-white hover:border-white">
                Scroll LED Scan
              </a>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

export function PinnedScanStage() {
  const wrapRef = useRef(null);
  const beforeRef = useRef(null);
  const beamRef = useRef(null);
  const glossRef = useRef(null);
  const phaseRef = useRef(null);

  useEffect(() => {
    const ctx = gsap.context(() => {
      ScrollTrigger.create({
        trigger: wrapRef.current,
        start: "top top",
        end: "bottom bottom",
        scrub: true,
        onUpdate: (self) => {
          const p = self.progress * 100;
          if (beforeRef.current) beforeRef.current.style.clipPath = `inset(0 0 0 ${p.toFixed(1)}%)`;
          if (beamRef.current) beamRef.current.style.left = `${p.toFixed(1)}%`;
          if (glossRef.current) glossRef.current.textContent = `${Math.round(44 + self.progress * 54)} GU`;
          if (phaseRef.current) {
            phaseRef.current.textContent = p < 34 ? "01 / SWIRL HAZE DETECTED" : p < 72 ? "02 / 3-STAGE OPTICAL LEVELING" : "03 / 9H LIQUID MIRROR LOCKED";
          }
        }
      });
    }, wrapRef);
    return () => ctx.revert();
  }, []);

  return (
    <section id="scan" ref={wrapRef} className="relative h-[220svh] bg-[#07080a]">
      <div className="sticky top-0 flex h-[100svh] flex-col justify-between overflow-hidden px-5 py-8 md:px-10">
        <div className="mx-auto flex w-full max-w-6xl items-end justify-between border-b border-white/10 pb-4">
          <div>
            <p className="text-[10px] font-bold tracking-[0.28em] uppercase text-zinc-400">Pinned Optical Lab / Scroll Down</p>
            <h2 ref={phaseRef} className="mt-1 text-xl font-semibold tracking-tight text-[#f5f5f3] md:text-3xl">01 / SWIRL HAZE DETECTED</h2>
          </div>
          <div className="text-right">
            <span className="block text-[10px] tracking-[0.24em] uppercase text-zinc-500">Gloss Meter</span>
            <b ref={glossRef} className="font-mono text-2xl font-bold text-white md:text-3xl">44 GU</b>
          </div>
        </div>

        <div className="relative mx-auto my-4 h-[58svh] w-full max-w-6xl overflow-hidden rounded-2xl border border-white/15 bg-black">
          <img src="./assets/ba-after.webp" alt="Corrected Mirror Paint" className="h-full w-full object-cover" />
          <div ref={beforeRef} style={{ clipPath: "inset(0 0 0 0%)" }} className="absolute inset-0">
            <img src="./assets/ba-after.webp" alt="Swirl Haze" className="h-full w-full object-cover brightness-[0.72] contrast-[0.8] saturate-[0.55] blur-[0.8px]" />
            <svg viewBox="0 0 800 450" preserveAspectRatio="none" className="pointer-events-none absolute inset-0 h-full w-full opacity-80 mix-blend-screen">
              {[22, 42, 66, 94, 128, 165].map((r) => (
                <g key={r} fill="none" stroke="rgba(255,255,255,0.3)" strokeWidth="0.7" strokeDasharray="14 10 5 12">
                  <circle cx="250" cy="210" r={r} /><circle cx="560" cy="230" r={r * 0.85} />
                </g>
              ))}
            </svg>
          </div>
          <div ref={beamRef} style={{ left: "0%" }} className="pointer-events-none absolute inset-y-0 w-[2px] bg-white shadow-[0_0_28px_6px_rgba(255,255,255,0.85)]" />
          <span className="absolute left-4 bottom-4 rounded-full bg-black/75 px-3 py-1 text-[10px] font-bold tracking-[0.2em] uppercase text-white backdrop-blur">Corrected Clear Coat</span>
          <span className="absolute right-4 bottom-4 rounded-full bg-black/75 px-3 py-1 text-[10px] font-bold tracking-[0.2em] uppercase text-zinc-400 backdrop-blur">Unpolished Swirls</span>
        </div>

        <div className="mx-auto flex w-full max-w-6xl items-center justify-between text-[10px] tracking-[0.24em] uppercase text-zinc-500">
          <span>Clear Coat: 138 µm OEM Safe</span>
          <span>Hydrophobic Angle: 115°</span>
          <span className="hidden sm:inline">3M / Waxpol Calibrated</span>
        </div>
      </div>
    </section>
  );
}

export function InteractiveBaySimulator({ vehicles, hotspots, vIdx, setVIdx, picked, toggle, priceFor }) {
  const [activeId, setActiveId] = useState(hotspots[0].id);
  const [light, setLight] = useState({ x: 50, y: 30 });
  const active = hotspots.find((h) => h.id === activeId) || hotspots[0];
  const isOn = picked.has(active.id);

  const moveLight = (e) => {
    const r = e.currentTarget.getBoundingClientRect();
    setLight({ x: ((e.clientX - r.left) / r.width) * 100, y: ((e.clientY - r.top) / r.height) * 100 });
  };

  return (
    <section id="bay" className="mx-auto max-w-6xl border-t border-white/10 px-5 py-20 md:px-10">
      <div className="mb-8 flex flex-col justify-between gap-5 md:flex-row md:items-end">
        <div>
          <p className="text-[10px] font-bold tracking-[0.28em] uppercase text-zinc-400">Interactive Detailing Bay / Tap Any Zone</p>
          <h2 className="mt-1 text-3xl font-semibold tracking-tight text-[#f5f5f3] md:text-5xl">Inspect Vehicle &amp; Drag Studio Light</h2>
        </div>
        <div className="flex flex-wrap gap-1.5 rounded-full border border-white/15 bg-white/[0.03] p-1">
          {vehicles.map((v, i) => (
            <button key={v[0]} onClick={() => setVIdx(i)} className={`rounded-full px-4 py-2 text-xs font-semibold transition ${vIdx === i ? "bg-[#f5f5f3] text-black" : "text-zinc-400 hover:text-white"}`}>
              {v[0]}
            </button>
          ))}
        </div>
      </div>

      <div onPointerMove={moveLight} className="relative h-[300px] w-full overflow-hidden rounded-2xl border border-white/15 bg-zinc-950 sm:h-[420px]">
        <img src="./assets/suv-profile.webp" onError={(e) => { e.currentTarget.src = "./assets/hero-car.webp"; }} alt="Studio Car Silhouette" className="h-full w-full object-cover opacity-90" />
        <div style={{ background: `radial-gradient(280px circle at ${light.x}% ${light.y}%, rgba(255,255,255,0.28), transparent 68%)` }} className="pointer-events-none absolute inset-0 mix-blend-screen" />
        {hotspots.map((h) => {
          const sel = h.id === activeId;
          const added = picked.has(h.id);
          return (
            <button key={h.id} onClick={() => setActiveId(h.id)} style={{ left: h.x, top: h.y }}
              className={`absolute -translate-x-1/2 -translate-y-1/2 flex items-center gap-1.5 rounded-full border px-2.5 py-1.5 text-[10px] font-bold tracking-wider uppercase backdrop-blur-md transition ${sel ? "z-20 scale-110 border-white bg-[#f5f5f3] text-black shadow-[0_0_24px_rgba(255,255,255,0.65)]" : added ? "z-10 border-emerald-400 bg-black/80 text-emerald-300" : "z-10 border-white/40 bg-black/70 text-white hover:border-white"}`}>
              <span className={`h-2 w-2 rounded-full ${sel ? "bg-red-500" : added ? "bg-emerald-400" : "bg-white animate-pulse"}`} />
              <span className="hidden sm:inline">{h.zone}</span>
            </button>
          );
        })}
        <span className="pointer-events-none absolute left-4 top-4 rounded-full bg-black/70 px-3 py-1 text-[10px] font-semibold tracking-[0.2em] uppercase text-zinc-300 backdrop-blur">
          Move Finger / Cursor to Sweep Overhead LED
        </span>
      </div>

      <div className="mt-4 flex gap-2 overflow-x-auto pb-2">
        {hotspots.map((h) => (
          <button key={h.id} onClick={() => setActiveId(h.id)} className={`shrink-0 rounded-full border px-4 py-2 text-[11px] font-semibold uppercase tracking-wider transition ${activeId === h.id ? "border-white bg-white text-black" : "border-white/15 text-zinc-400 hover:border-white/40"}`}>
            {h.code} {h.zone} {picked.has(h.id) ? "✓" : ""}
          </button>
        ))}
      </div>

      <AnimatePresence mode="wait">
        <motion.div key={active.id} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -8 }} transition={{ duration: 0.3, ease: EASE }}
          className="mt-4 grid overflow-hidden rounded-2xl border border-white/15 bg-white/[0.03] md:grid-cols-12">
          <div className="h-56 md:col-span-5 md:h-auto">
            <img src={active.img} alt={active.title} className="h-full w-full object-cover" />
          </div>
          <div className="flex flex-col justify-between p-6 md:col-span-7">
            <div>
              <span className="text-[10px] font-bold tracking-[0.26em] uppercase text-zinc-400">{active.code} • {active.dur} • {vehicles[vIdx][0]}</span>
              <h3 className="mt-2 text-2xl font-semibold text-[#f5f5f3] md:text-3xl">{active.title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-zinc-400">{active.desc}</p>
            </div>
            <div className="mt-6 flex flex-wrap items-center justify-between gap-4 border-t border-white/10 pt-5">
              <div>
                <span className="block text-[10px] tracking-[0.22em] uppercase text-zinc-500">Live Studio Rate</span>
                <b className="font-mono text-2xl font-bold text-white">₹{priceFor(active.price).toLocaleString("en-IN")}</b>
              </div>
              <button onClick={() => toggle(active.id)} className={`rounded-full px-6 py-3 text-xs font-bold tracking-[0.18em] uppercase transition ${isOn ? "border border-emerald-400 bg-emerald-400/15 text-emerald-300" : "bg-[#f5f5f3] text-black hover:bg-white"}`}>
                {isOn ? "✓ Added to Bay Ticket" : "+ Add to Bay Ticket"}
              </button>
            </div>
          </div>
        </motion.div>
      </AnimatePresence>
    </section>
  );
}

export function TitaniumFooter({ brand, city, mapUrl }) {
  return (
    <footer className="mx-auto max-w-6xl border-t border-white/10 px-5 py-16 md:px-10">
      <div className="flex flex-col justify-between gap-6 md:flex-row md:items-center">
        <div>
          <p className="text-[10px] font-bold tracking-[0.28em] uppercase text-zinc-500">Studio Coordinates</p>
          <h3 className="mt-1 text-2xl font-semibold text-[#f5f5f3]">{brand}</h3>
          <p className="mt-1 text-xs text-zinc-400">{city} • Mon–Sun, 9:00 AM – 8:00 PM IST</p>
        </div>
        <a href={mapUrl} target="_blank" rel="noreferrer" className="w-fit rounded-full border border-white/25 px-6 py-3 text-xs font-bold tracking-[0.18em] uppercase text-white hover:bg-white hover:text-black">
          Open Google Maps →
        </a>
      </div>
    </footer>
  );
}
