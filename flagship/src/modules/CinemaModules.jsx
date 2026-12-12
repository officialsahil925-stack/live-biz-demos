import React, { useEffect, useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger);

const EASE = [0.16, 1, 0.3, 1];

export function HeroCinema({ brand, phone, city }) {
  const wrapRef = useRef(null);
  const frameRef = useRef(null);
  const imgRef = useRef(null);
  const [istOpen, setIstOpen] = useState(true);

  useEffect(() => {
    const h = new Date(new Date().toLocaleString("en-US", { timeZone: "Asia/Kolkata" })).getHours();
    setIstOpen(h >= 9 && h < 20);
    const ctx = gsap.context(() => {
      gsap.to(frameRef.current, {
        scale: 0.93, borderRadius: "28px", ease: "none",
        scrollTrigger: { trigger: wrapRef.current, start: "top top", end: "bottom top", scrub: true }
      });
      gsap.to(imgRef.current, {
        yPercent: 14, scale: 1.12, ease: "none",
        scrollTrigger: { trigger: wrapRef.current, start: "top top", end: "bottom top", scrub: true }
      });
    }, wrapRef);
    return () => ctx.revert();
  }, []);

  return (
    <section ref={wrapRef} className="relative h-[100svh] w-full bg-[#050507]">
      <div ref={frameRef} className="relative h-full w-full overflow-hidden will-change-transform">
        <picture>
          <source media="(max-width: 640px)" srcSet="./assets/hero-mobile.webp" />
          <img ref={imgRef} src="./assets/hero-car.webp" alt={brand} fetchPriority="high"
            className="absolute inset-0 h-full w-full object-cover scale-105 will-change-transform" />
        </picture>
        <div className="absolute inset-0 bg-gradient-to-b from-black/75 via-black/25 to-[#050507]" />
        <div className="relative z-10 mx-auto flex h-full max-w-6xl flex-col justify-between px-5 py-6 md:px-10">
          <nav className="flex items-center justify-between border-b border-white/10 pb-4">
            <a href="#top" className="inline-flex items-center gap-3">
              <img src="./assets/logo.svg" alt={brand} className="h-10 max-w-[180px] object-contain" />
            </a>
            <div className="flex items-center gap-4 text-xs tracking-[0.2em] uppercase">
              <a href="#lens" className="hidden text-zinc-300 hover:text-[#d4af6a] md:inline">Proof</a>
              <a href="#rates" className="hidden text-zinc-300 hover:text-[#d4af6a] md:inline">Rates</a>
              <motion.a whileTap={{ scale: 0.96 }} href={`tel:+${phone}`}
                className="rounded-full border border-[#d4af6a]/60 bg-black/50 px-4 py-2 font-semibold text-[#d4af6a] backdrop-blur-md">
                Call Studio
              </motion.a>
            </div>
          </nav>
          <div className="max-w-3xl pb-8 md:pb-12">
            <div className="mb-4 inline-flex items-center gap-2 text-[11px] font-semibold tracking-[0.24em] uppercase text-zinc-300">
              <span className={`h-2 w-2 rounded-full ${istOpen ? "bg-emerald-400" : "bg-amber-400"}`} />
              <span>{istOpen ? "Bay Open Now • 9AM–8PM IST" : "Opens 9:00 AM IST • Daily"}</span>
              <span className="text-zinc-500">•</span>
              <span className="text-[#d4af6a]">Howrah Flagship</span>
            </div>
            <div className="overflow-hidden">
              <motion.h1 initial={{ y: "110%" }} animate={{ y: 0 }} transition={{ duration: 0.9, ease: EASE }}
                className="font-serif text-5xl leading-[0.98] tracking-[-0.02em] text-[#f4f1ea] sm:text-6xl md:text-7xl">
                Optical Clarity.<br />Zero Swirls.
              </motion.h1>
            </div>
            <motion.p initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.25, duration: 0.8, ease: EASE }}
              className="mt-5 max-w-xl text-sm leading-relaxed text-zinc-300 md:text-base">
              {brand} — Bespoke Car &amp; Bike Paint Correction, Matte Cabin Restoration &amp; 9H Ceramic Architecture in {city}.
            </motion.p>
            <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4, duration: 0.7 }}
              className="mt-7 flex flex-wrap items-center gap-3">
              <a href="#rates" className="rounded-full bg-[#d4af6a] px-6 py-3 text-xs font-bold tracking-[0.18em] uppercase text-black transition hover:bg-[#e3c07d]">
                Configure Package
              </a>
              <a href="#lens" className="rounded-full border border-white/25 px-6 py-3 text-xs font-semibold tracking-[0.18em] uppercase text-white transition hover:border-[#d4af6a]">
                Inspect 50/50 Lens
              </a>
            </motion.div>
          </div>
        </div>
      </div>
    </section>
  );
}

export function PixelSwirlLens() {
  const [tab, setTab] = useState(0);
  const [pos, setPos] = useState(50);
  const boxRef = useRef(null);
  const drag = useRef(false);
  const tabs = ["01 Paint Swirls", "02 Headlight 50/50", "03 9H Water Beading"];
  const move = (x) => {
    if (!boxRef.current || tab !== 0) return;
    const r = boxRef.current.getBoundingClientRect();
    setPos(Math.max(5, Math.min(95, ((x - r.left) / r.width) * 100)));
  };

  return (
    <section id="lens" className="mx-auto max-w-6xl px-5 py-20 md:px-10 md:py-28">
      <div className="mb-8 flex flex-col justify-between gap-5 md:flex-row md:items-end">
        <div>
          <p className="text-[11px] font-semibold tracking-[0.28em] uppercase text-[#d4af6a]">01 / Optical Proof</p>
          <h2 className="mt-2 font-serif text-3xl text-[#f4f1ea] md:text-5xl">Pixel-Locked Surface Inspection</h2>
        </div>
        <div className="flex flex-wrap gap-2">
          {tabs.map((t, i) => (
            <button key={t} onClick={() => setTab(i)} className="relative rounded-full px-4 py-2 text-xs font-semibold tracking-wider uppercase">
              {tab === i && <motion.span layoutId="lensTab" transition={{ type: "spring", stiffness: 380, damping: 30 }}
                className="absolute inset-0 rounded-full bg-[#d4af6a]" />}
              <span className={`relative z-10 ${tab === i ? "text-black" : "text-zinc-400"}`}>{t}</span>
            </button>
          ))}
        </div>
      </div>

      <div ref={boxRef} onPointerDown={(e) => { drag.current = true; e.currentTarget.setPointerCapture(e.pointerId); move(e.clientX); }}
        onPointerMove={(e) => drag.current && move(e.clientX)} onPointerUp={() => (drag.current = false)}
        className="relative h-[300px] w-full touch-none select-none overflow-hidden rounded-2xl border border-white/10 bg-black sm:h-[420px]">
        <img src={tab === 0 ? "./assets/ba-after.webp" : tab === 1 ? "./assets/headlight-split.webp" : "./assets/ceramic-beads.webp"}
          alt="Surface Proof" className="h-full w-full object-cover" />
        {tab === 0 && (
          <>
            <div style={{ clipPath: `inset(0 ${100 - pos}% 0 0)` }} className="absolute inset-0">
              <img src="./assets/ba-after.webp" alt="Before Swirl Haze"
                className="h-full w-full object-cover brightness-[0.76] contrast-[0.82] saturate-[0.58] blur-[0.7px]" />
              <svg viewBox="0 0 800 450" preserveAspectRatio="none" className="pointer-events-none absolute inset-0 h-full w-full opacity-75 mix-blend-screen">
                {[18, 34, 52, 74, 98, 128, 162].map((r) => (
                  <g key={r} fill="none" stroke="rgba(255,255,255,0.28)" strokeWidth="0.7" strokeDasharray="12 10 6 14">
                    <circle cx="240" cy="190" r={r} /><circle cx="520" cy="240" r={r * 0.85} />
                  </g>
                ))}
                <path d="M40 90 L380 260 M110 340 L490 120 M190 60 L580 390 M80 220 L420 310" stroke="rgba(255,255,255,0.18)" strokeWidth="0.8" />
              </svg>
            </div>
            <div style={{ left: `${pos}%` }} className="pointer-events-none absolute inset-y-0 w-[1.5px] -translate-x-1/2 bg-[#d4af6a]">
              <div className="grid h-10 w-10 -translate-x-1/2 translate-y-[130px] place-items-center rounded-full bg-[#d4af6a] text-xs font-black text-black shadow-2xl sm:translate-y-[190px]">↔</div>
            </div>
          </>
        )}
        <span className="absolute left-4 top-4 rounded-full bg-black/75 px-3 py-1 text-[10px] font-bold tracking-[0.2em] uppercase text-zinc-200 backdrop-blur">
          {tab === 0 ? "Before • Wash Swirls & Haze" : tab === 1 ? "50/50 Oxidized vs Restored" : "115° Hydrophobic Beading"}
        </span>
        <span className="absolute right-4 top-4 rounded-full bg-black/75 px-3 py-1 text-[10px] font-bold tracking-[0.2em] uppercase text-[#d4af6a] backdrop-blur">
          {tab === 0 ? "After • 3-Step Mirror Gloss" : tab === 1 ? "Crystal Clear Optics" : "9H Ceramic Shield"}
        </span>
      </div>
    </section>
  );
}

export function StudioConfigurator({ vehicles, services, vIdx, setVIdx, picked, toggle, priceFor }) {
  const [hoverImg, setHoverImg] = useState(services[0].img);
  return (
    <section id="rates" className="mx-auto max-w-6xl border-t border-white/10 px-5 py-20 md:px-10 md:py-28">
      <p className="text-[11px] font-semibold tracking-[0.28em] uppercase text-[#d4af6a]">02 / Bespoke Studio Menu</p>
      <div className="mt-2 flex flex-col justify-between gap-6 md:flex-row md:items-end">
        <h2 className="font-serif text-3xl text-[#f4f1ea] md:text-5xl">Select Silhouette &amp; Craft</h2>
        <div className="flex flex-wrap gap-2 rounded-full border border-white/10 bg-white/[0.03] p-1">
          {vehicles.map((v, i) => (
            <button key={v[0]} onClick={() => setVIdx(i)} className="relative rounded-full px-4 py-2 text-xs font-semibold">
              {vIdx === i && <motion.span layoutId="vehPill" transition={{ type: "spring", stiffness: 400, damping: 30 }}
                className="absolute inset-0 rounded-full bg-[#f4f1ea]" />}
              <span className={`relative z-10 ${vIdx === i ? "text-black" : "text-zinc-400"}`}>{v[0]}</span>
            </button>
          ))}
        </div>
      </div>

      <div className="mt-10 grid gap-8 lg:grid-cols-12">
        <div className="divide-y divide-white/10 border-y border-white/10 lg:col-span-7">
          {services.map((s) => {
            const on = picked.has(s.id);
            const pr = priceFor(s.price);
            return (
              <motion.div key={s.id} whileTap={{ scale: 0.99 }} onMouseEnter={() => setHoverImg(s.img)}
                onClick={() => { setHoverImg(s.img); toggle(s.id); }}
                className={`group flex cursor-pointer items-center justify-between gap-4 py-5 transition ${on ? "bg-white/[0.04] px-4" : "hover:bg-white/[0.02] hover:px-3"}`}>
                <div>
                  <span className="text-[10px] font-bold tracking-[0.22em] uppercase text-[#d4af6a]">{s.cat} • {s.dur}</span>
                  <h3 className="mt-1 font-serif text-xl text-[#f4f1ea] md:text-2xl">{s.title}</h3>
                  <p className="mt-1 text-xs text-zinc-400">{s.desc}</p>
                </div>
                <div className="text-right shrink-0">
                  <div className="font-serif text-xl font-bold text-[#d4af6a]">₹{pr.toLocaleString("en-IN")}</div>
                  <span className={`mt-1 inline-block text-[10px] font-bold tracking-[0.18em] uppercase ${on ? "text-emerald-400" : "text-zinc-500"}`}>
                    {on ? "✓ Selected" : "+ Add"}
                  </span>
                </div>
              </motion.div>
            );
          })}
        </div>
        <div className="lg:col-span-5">
          <div className="sticky top-24 overflow-hidden rounded-2xl border border-white/10 bg-zinc-950">
            <AnimatePresence mode="wait">
              <motion.img key={hoverImg} src={hoverImg} alt="Studio Service"
                initial={{ opacity: 0.2, scale: 1.06 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0.2 }}
                transition={{ duration: 0.45, ease: EASE }} className="h-[260px] w-full object-cover md:h-[340px]" />
            </AnimatePresence>
            <div className="p-5">
              <p className="text-[11px] tracking-[0.2em] uppercase text-[#d4af6a]">Studio Standard</p>
              <p className="mt-2 text-xs leading-relaxed text-zinc-400">Every vehicle undergoes LED clear-coat inspection, 3M/Waxpol-grade compounding, and daylight handover verification in Balitikuri, Howrah.</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

export function EditorialCraft({ chapters, brand, city, mapUrl }) {
  return (
    <section className="mx-auto max-w-6xl border-t border-white/10 px-5 py-20 md:px-10 md:py-28">
      <p className="text-[11px] font-semibold tracking-[0.28em] uppercase text-[#d4af6a]">03 / The Ritual</p>
      <h2 className="mt-2 font-serif text-3xl text-[#f4f1ea] md:text-5xl">Four Disciplines of Mirror Craft</h2>
      <div className="mt-12 grid gap-10 md:grid-cols-2">
        {chapters.map((c, idx) => (
          <motion.article key={c.num} initial={{ opacity: 0, y: 28 }} whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.2 }} transition={{ duration: 0.7, delay: (idx % 2) * 0.1, ease: EASE }}
            className="group">
            <div className="overflow-hidden rounded-2xl border border-white/10">
              <img src={c.img} alt={c.title} loading="lazy"
                className="h-64 w-full object-cover transition duration-700 ease-out group-hover:scale-105" />
            </div>
            <div className="mt-4 flex items-baseline gap-4">
              <span className="font-serif text-2xl text-[#d4af6a]">{c.num}</span>
              <div>
                <h3 className="font-serif text-2xl text-[#f4f1ea]">{c.title}</h3>
                <p className="mt-1 text-xs leading-relaxed text-zinc-400">{c.desc}</p>
              </div>
            </div>
          </motion.article>
        ))}
      </div>
      <div className="mt-20 flex flex-col justify-between gap-6 border-t border-white/10 pt-10 md:flex-row md:items-center">
        <div>
          <p className="text-[11px] tracking-[0.25em] uppercase text-[#d4af6a]">Visit The Atelier</p>
          <h3 className="mt-1 font-serif text-2xl text-[#f4f1ea]">{brand}</h3>
          <p className="mt-1 text-xs text-zinc-400">{city} • Open Mon–Sun, 9:00 AM – 8:00 PM IST</p>
        </div>
        <a href={mapUrl} target="_blank" rel="noreferrer"
          className="inline-flex w-fit rounded-full border border-[#d4af6a]/60 px-6 py-3 text-xs font-bold tracking-[0.18em] uppercase text-[#d4af6a] hover:bg-[#d4af6a] hover:text-black">
          Open Google Maps →
        </a>
      </div>
    </section>
  );
}
