import React, { useEffect, useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger);
const EASE = [0.16, 1, 0.3, 1];

export function VideoHero({ brand, phone, city }) {
  const wrapRef = useRef(null);
  const deckRef = useRef(null);
  const [istOpen, setIstOpen] = useState(true);

  useEffect(() => {
    const h = new Date(new Date().toLocaleString("en-US", { timeZone: "Asia/Kolkata" })).getHours();
    setIstOpen(h >= 9 && h < 20);
    const ctx = gsap.context(() => {
      gsap.to(deckRef.current, {
        scale: 0.94,
        yPercent: 6,
        rotateX: 4,
        transformOrigin: "center top",
        ease: "none",
        scrollTrigger: { trigger: wrapRef.current, start: "top top", end: "bottom top", scrub: true }
      });
    }, wrapRef);
    return () => ctx.revert();
  }, []);

  return (
    <section ref={wrapRef} className="relative min-h-[100svh] w-full overflow-hidden bg-[#06070a] [perspective:1400px]">
      <div ref={deckRef} className="relative min-h-[100svh] w-full overflow-hidden will-change-transform">
        <img src="./assets/hero-car.webp" alt={brand} fetchPriority="high" className="absolute inset-0 h-full w-full object-cover" />
        <video autoPlay muted loop playsInline poster="./assets/hero-car.webp"
          onError={(e) => { e.currentTarget.style.display = "none"; }}
          className="absolute inset-0 h-full w-full object-cover">
          <source src="./assets/hero-loop.mp4" type="video/mp4" />
        </video>
        <div className="absolute inset-0 bg-gradient-to-b from-black/75 via-black/30 to-[#06070a]" />
        <div className="relative z-10 mx-auto flex min-h-[100svh] max-w-6xl flex-col justify-between px-5 py-6 md:px-10">
          <nav className="flex items-center justify-between border-b border-white/10 pb-4">
            <a href="#top" className="inline-flex items-center gap-2">
              <img src="./assets/logo.svg" alt={brand} onError={(e) => { e.currentTarget.style.display = "none"; }} className="h-9 max-w-[170px] object-contain" />
              <span className="text-xs font-bold tracking-[0.26em] uppercase text-[#f5f5f3]">{brand}</span>
            </a>
            <div className="flex items-center gap-4 text-[11px] font-semibold tracking-[0.2em] uppercase text-zinc-300">
              <a href="#scan" className="hidden hover:text-[#d4af6a] md:inline">01 Scan</a>
              <a href="#bay" className="hidden hover:text-[#d4af6a] md:inline">02 3D Bay</a>
              <motion.a whileTap={{ scale: 0.95 }} href={`tel:+${phone}`}
                className="rounded-full border border-[#d4af6a]/60 bg-black/60 px-4 py-2 text-[#d4af6a] backdrop-blur-md">
                Call Studio
              </motion.a>
            </div>
          </nav>

          <div className="py-10 md:py-14">
            <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-white/15 bg-black/55 px-3.5 py-1.5 text-[10px] font-bold tracking-[0.22em] uppercase backdrop-blur-md">
              <span className={`h-2 w-2 rounded-full ${istOpen ? "bg-emerald-400" : "bg-amber-400"}`} />
              <span>{istOpen ? "Bay Active • 9AM–8PM IST" : "Opens 9:00 AM IST"}</span>
              <span className="text-zinc-500">•</span>
              <span className="text-[#d4af6a]">Balitikuri, Howrah</span>
            </div>

            <motion.h1 initial={{ opacity: 0, y: 28 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.85, ease: EASE }}
              className="max-w-4xl text-5xl font-semibold leading-[0.95] tracking-[-0.035em] text-[#f5f5f3] sm:text-7xl md:text-8xl">
              LIQUID MIRROR.<br />FUTURE DETAILING.
            </motion.h1>

            <motion.p initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2, duration: 0.75 }}
              className="mt-5 max-w-xl text-sm leading-relaxed text-zinc-300 md:text-base">
              {brand} — 3-Step Paint Correction, RHD Cabin Restoration, Bike Detailing &amp; 9H Ceramic Shield in {city}.
            </motion.p>

            <div className="mt-7 flex flex-wrap gap-3">
              <a href="#bay" className="rounded-full bg-[#d4af6a] px-6 py-3 text-xs font-bold tracking-[0.18em] uppercase text-black transition hover:bg-[#e5c484]">
                Launch 3D Bay ↓
              </a>
              <a href="#scan" className="rounded-full border border-white/25 bg-black/45 px-6 py-3 text-xs font-semibold tracking-[0.18em] uppercase text-white backdrop-blur hover:border-white">
                Optical Scan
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
  const clipRef = useRef(null);
  const lineRef = useRef(null);
  const guRef = useRef(null);
  const stageRef = useRef(null);

  useEffect(() => {
    const ctx = gsap.context(() => {
      ScrollTrigger.create({
        trigger: wrapRef.current,
        start: "top top",
        end: "bottom bottom",
        scrub: true,
        onUpdate: (self) => {
          const p = self.progress * 100;
          if (clipRef.current) clipRef.current.style.clipPath = `inset(0 0 0 ${p.toFixed(1)}%)`;
          if (lineRef.current) lineRef.current.style.left = `${p.toFixed(1)}%`;
          if (guRef.current) guRef.current.textContent = `${Math.round(42 + self.progress * 56)} GU`;
          if (stageRef.current) {
            stageRef.current.textContent = p < 35 ? "01 / SWIRL & OXIDATION MAP" : p < 72 ? "02 / MULTI-STAGE POLISH LEVELING" : "03 / 9H OPTICAL GLOSS LOCKED";
          }
        }
      });
    }, wrapRef);
    return () => ctx.revert();
  }, []);

  return (
    <section id="scan" ref={wrapRef} className="relative h-[200svh] bg-[#06070a]">
      <div className="sticky top-0 flex h-[100svh] flex-col justify-between overflow-hidden px-5 py-8 md:px-10">
        <div className="mx-auto flex w-full max-w-6xl items-end justify-between border-b border-white/10 pb-4">
          <div>
            <p className="text-[10px] font-bold tracking-[0.28em] uppercase text-[#d4af6a]">Scroll-Pinned Telemetry</p>
            <h2 ref={stageRef} className="mt-1 text-xl font-semibold tracking-tight text-[#f5f5f3] md:text-3xl">01 / SWIRL &amp; OXIDATION MAP</h2>
          </div>
          <div className="text-right">
            <span className="block text-[10px] tracking-[0.22em] uppercase text-zinc-500">Reflectance</span>
            <b ref={guRef} className="font-mono text-2xl font-bold text-[#d4af6a] md:text-3xl">42 GU</b>
          </div>
        </div>

        <div className="relative mx-auto my-3 h-[56svh] w-full max-w-6xl overflow-hidden rounded-2xl border border-white/15 bg-black">
          <img src="./assets/ba-after.webp" alt="Corrected Mirror Surface" className="h-full w-full object-cover" />
          <div ref={clipRef} style={{ clipPath: "inset(0 0 0 0%)" }} className="absolute inset-0">
            <img src="./assets/ba-after.webp" alt="Swirl Haze Layer" className="h-full w-full object-cover brightness-[0.72] contrast-[0.8] saturate-[0.55] blur-[0.7px]" />
            <svg viewBox="0 0 800 450" preserveAspectRatio="none" className="pointer-events-none absolute inset-0 h-full w-full opacity-75 mix-blend-screen">
              {[24, 46, 72, 102, 138].map((r) => (
                <g key={r} fill="none" stroke="rgba(255,255,255,0.28)" strokeWidth="0.75" strokeDasharray="12 9 5 12">
                  <circle cx="250" cy="210" r={r} /><circle cx="550" cy="230" r={r * 0.85} />
                </g>
              ))}
            </svg>
          </div>
          <div ref={lineRef} style={{ left: "0%" }} className="pointer-events-none absolute inset-y-0 w-[2px] bg-[#d4af6a] shadow-[0_0_24px_rgba(212,175,106,0.9)]" />
          <span className="absolute bottom-3 left-3 rounded-full bg-black/75 px-3 py-1 text-[10px] font-bold tracking-[0.18em] uppercase text-[#d4af6a] backdrop-blur">Mirror Finish</span>
          <span className="absolute bottom-3 right-3 rounded-full bg-black/75 px-3 py-1 text-[10px] font-bold tracking-[0.18em] uppercase text-zinc-300 backdrop-blur">Swirl Layer</span>
        </div>

        <div className="mx-auto flex w-full max-w-6xl justify-between text-[10px] tracking-[0.22em] uppercase text-zinc-500">
          <span>OEM Clear Safe</span>
          <span>115° Hydrophobic</span>
          <span>Howrah Lab</span>
        </div>
      </div>
    </section>
  );
}

export function InteractiveBaySimulator({ vehicles, hotspots, vIdx, setVIdx, picked, toggle, priceFor }) {
  const [activeId, setActiveId] = useState(hotspots[0].id);
  const [tilt, setTilt] = useState({ rx: 0, ry: 0, lx: 50, ly: 35 });
  const active = hotspots.find((h) => h.id === activeId) || hotspots[0];
  const isOn = picked.has(active.id);

  const onMove = (e) => {
    const r = e.currentTarget.getBoundingClientRect();
    const px = (e.clientX - r.left) / r.width;
    const py = (e.clientY - r.top) / r.height;
    setTilt({ rx: (0.5 - py) * 8, ry: (px - 0.5) * 10, lx: px * 100, ly: py * 100 });
  };

  return (
    <section id="bay" className="mx-auto max-w-6xl border-t border-white/10 px-5 py-20 md:px-10 [perspective:1400px]">
      <div className="mb-8 flex flex-col justify-between gap-5 md:flex-row md:items-end">
        <div>
          <p className="text-[10px] font-bold tracking-[0.28em] uppercase text-[#d4af6a]">02 / Spatial Bay Configurator</p>
          <h2 className="mt-1 text-3xl font-semibold tracking-tight md:text-5xl">Tap Vehicle Zones &amp; Sweep Light</h2>
        </div>
        <div className="flex flex-wrap gap-1.5 rounded-full border border-white/15 bg-black/40 p-1">
          {vehicles.map((v, i) => (
            <button key={v[0]} onClick={() => setVIdx(i)}
              className={`rounded-full px-4 py-2 text-xs font-semibold transition ${vIdx === i ? "bg-[#d4af6a] text-black" : "text-zinc-400 hover:text-white"}`}>
              {v[0]}
            </button>
          ))}
        </div>
      </div>

      <div onPointerMove={onMove} onPointerLeave={() => setTilt({ rx: 0, ry: 0, lx: 50, ly: 35 })}
        style={{ transform: `rotateX(${tilt.rx.toFixed(1)}deg) rotateY(${tilt.ry.toFixed(1)}deg)` }}
        className="relative h-[300px] w-full overflow-hidden rounded-2xl border border-white/15 bg-zinc-950 transition-transform duration-200 ease-out sm:h-[420px]">
        <img src="./assets/suv-profile.webp" onError={(e) => { e.currentTarget.src = "./assets/hero-car.webp"; }} alt="3D Bay Vehicle" className="h-full w-full object-cover" />
        <div style={{ background: `radial-gradient(280px circle at ${tilt.lx}% ${tilt.ly}%, rgba(212,175,106,0.28), transparent 68%)` }}
          className="pointer-events-none absolute inset-0 mix-blend-screen" />
        {hotspots.map((h) => {
          const sel = h.id === activeId;
          const added = picked.has(h.id);
          return (
            <button key={h.id} onClick={() => setActiveId(h.id)} style={{ left: h.x, top: h.y }}
              className={`absolute -translate-x-1/2 -translate-y-1/2 flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-[10px] font-bold tracking-wider uppercase backdrop-blur-md transition ${sel ? "z-20 scale-110 border-[#d4af6a] bg-[#d4af6a] text-black shadow-[0_0_24px_rgba(212,175,106,0.65)]" : added ? "z-10 border-emerald-400 bg-black/80 text-emerald-300" : "z-10 border-white/35 bg-black/70 text-white hover:border-[#d4af6a]"}`}>
              <span className={`h-2 w-2 rounded-full ${sel ? "bg-black" : added ? "bg-emerald-400" : "bg-[#d4af6a] animate-ping"}`} />
              <span>{h.zone}</span>
            </button>
          );
        })}
      </div>

      <AnimatePresence mode="wait">
        <motion.div key={active.id} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -8 }} transition={{ duration: 0.28, ease: EASE }}
          className="mt-5 grid overflow-hidden rounded-2xl border border-white/15 bg-black/45 backdrop-blur-md md:grid-cols-12">
          <div className="h-56 md:col-span-5 md:h-auto">
            <img src={active.img} alt={active.title} className="h-full w-full object-cover" />
          </div>
          <div className="flex flex-col justify-between p-6 md:col-span-7">
            <div>
              <span className="text-[10px] font-bold tracking-[0.26em] uppercase text-[#d4af6a]">{active.code} • {active.dur} • {vehicles[vIdx][0]}</span>
              <h3 className="mt-2 text-2xl font-semibold md:text-3xl">{active.title}</h3>
              <p className="mt-2 text-sm leading-relaxed opacity-80">{active.desc}</p>
            </div>
            <div className="mt-6 flex flex-wrap items-center justify-between gap-4 border-t border-white/10 pt-5">
              <div>
                <span className="block text-[10px] tracking-[0.22em] uppercase opacity-60">Estimated Rate</span>
                <b className="font-mono text-2xl font-bold text-[#d4af6a]">₹{priceFor(active.price).toLocaleString("en-IN")}</b>
              </div>
              <motion.button whileTap={{ scale: 0.95 }} onClick={() => toggle(active.id)}
                className={`rounded-full px-6 py-3 text-xs font-bold tracking-[0.18em] uppercase transition ${isOn ? "border border-emerald-400 bg-emerald-400/15 text-emerald-300" : "bg-[#d4af6a] text-black hover:bg-[#e5c484]"}`}>
                {isOn ? "✓ In Bay Ticket" : "+ Add to Bay Ticket"}
              </motion.button>
            </div>
          </div>
        </motion.div>
      </AnimatePresence>
    </section>
  );
}

export function TitaniumFooter({ brand, city, mapUrl }) {
  return (
    <footer className="mx-auto max-w-6xl border-t border-white/10 px-5 py-14 md:px-10">
      <div className="flex flex-col justify-between gap-6 md:flex-row md:items-center">
        <div>
          <p className="text-[10px] font-bold tracking-[0.28em] uppercase text-[#d4af6a]">Drive &amp; Shine Studio</p>
          <h3 className="mt-1 text-2xl font-semibold">{brand}</h3>
          <p className="mt-1 text-xs opacity-75">{city} • Mon–Sun, 9:00 AM – 8:00 PM IST</p>
        </div>
        <a href={mapUrl} target="_blank" rel="noreferrer"
          className="w-fit rounded-full border border-[#d4af6a]/60 px-6 py-3 text-xs font-bold tracking-[0.18em] uppercase text-[#d4af6a] transition hover:bg-[#d4af6a] hover:text-black">
          Open Google Maps →
        </a>
      </div>
    </footer>
  );
}
