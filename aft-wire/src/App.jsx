import React, { useState } from "react";
import { motion } from "framer-motion";

const SERIES = [
  { id: "fr-pvc", code: "01 / FR-PVC", title: "Flame-Retardant Building & House Wire", spec: "1.0–4.0 sq.mm • 90m Coil", rate: 1450, pitch: "Low-smoke insulation for residential, commercial & retail wiring." },
  { id: "sub-3c", code: "02 / SUBMERSIBLE", title: "Heavy-Duty 3-Core Submersible Cable", spec: "1.5–6.0 sq.mm • 100m Roll", rate: 3400, pitch: "Water-resistant outer sheath built for continuous pump & borewell duty." },
  { id: "arm-pwr", code: "03 / ARMOURED", title: "Industrial & Project Power Cable", spec: "4.0–25 sq.mm • 100m Drum", rate: 6800, pitch: "High mechanical strength for factories, workshops & infra feeders." },
  { id: "ctl-fx", code: "04 / CONTROL-FLEX", title: "Multi-Strand Flexible Control Cable", spec: "0.75–2.5 sq.mm • 100m Coil", rate: 2150, pitch: "Tight bend radius for control panels, switchgear & machinery." }
];

const ACTIONS = ["Get Bulk Quote", "Book Sample Kit", "Schedule Godown Visit", "Priority Dispatch"];

export default function App() {
  const brand = "AFT WIRE";
  const phone = "918910684070";
  const loc = "36, Ganga Ram Bairagi Ln, Tikiapara, Howrah 711101";
  const [activeId, setActiveId] = useState(SERIES[0].id);
  const [qty, setQty] = useState(15);
  const [mode, setMode] = useState(ACTIONS[0]);
  const [firm, setFirm] = useState("");
  const [area, setArea] = useState("Howrah / Kolkata");
  const [reqNote, setReqNote] = useState("");

  const item = SERIES.find((s) => s.id === activeId) || SERIES[0];
  const nQty = Math.max(1, Number(qty) || 1);
  const est = nQty * item.rate;
  const waMsg = encodeURIComponent(
    `*${brand} — ${mode}*\nProduct: ${item.title}\nSpec: ${item.spec}\nQuantity: ${nQty}\nEst. Ref: ₹${est.toLocaleString("en-IN")}\nBuyer/Firm: ${firm || "Direct Buyer"} (${area})\nNote: ${reqNote || "Share rate & availability"}`
  );
  const waHref = `https://wa.me/${phone}?text=${waMsg}`;
  const mapHref = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(brand + " " + loc)}`;

  return (
    <div className="min-h-screen bg-[#05070b] text-[#f4f6f9] selection:bg-amber-400 selection:text-black">
      <nav className="sticky top-0 z-30 border-b border-white/10 bg-[#05070b]/85 backdrop-blur-xl">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-5 py-4">
          <a href="#top" className="flex items-center gap-2.5">
            <span className="h-2.5 w-2.5 rounded-full bg-amber-400" />
            <span className="text-sm font-extrabold tracking-[0.28em] uppercase">{brand}</span>
          </a>
          <div className="flex items-center gap-3 text-xs">
            <a href="#catalog" className="hidden text-zinc-400 hover:text-white sm:inline">Catalog</a>
            <a href="#quote" className="hidden text-zinc-400 hover:text-white sm:inline">Quote &amp; Booking</a>
            <a href={mapHref} target="_blank" rel="noreferrer" className="rounded-full border border-white/15 px-3.5 py-1.5 text-zinc-200">Howrah Map</a>
            <a href={`tel:+${phone}`} className="rounded-full bg-amber-400 px-4 py-2 font-bold text-black">Call 089106 84070</a>
          </div>
        </div>
      </nav>

      <header id="top" className="relative overflow-hidden border-b border-white/10 px-5 py-16 sm:py-24">
        <div className="pointer-events-none absolute -top-24 right-0 h-80 w-80 rounded-full bg-amber-500/15 blur-3xl" />
        <div className="mx-auto max-w-6xl">
          <motion.p initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="text-[11px] font-bold tracking-[0.3em] uppercase text-amber-400">
            Tikiapara, Howrah • Mon–Sat 10:00 AM – 8:00 PM
          </motion.p>
          <motion.h1 initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.08 }}
            className="mt-4 max-w-4xl text-4xl font-semibold leading-[1.03] tracking-tight sm:text-6xl lg:text-7xl">
            Engineered Wire &amp; Cable Systems Built to Close B2B Orders.
          </motion.h1>
          <motion.p initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.16 }}
            className="mt-5 max-w-2xl text-sm leading-relaxed text-zinc-300 sm:text-base">
            {brand} ({loc}) connects contractors, dealers, and industrial buyers directly to instant coil/drum estimates, sample/visit slots, and one-tap WhatsApp or phone closure.
          </motion.p>
          <div className="mt-8 flex flex-wrap gap-3.5">
            <a href="#quote" className="rounded-full bg-amber-400 px-6 py-3 text-xs font-extrabold tracking-[0.18em] uppercase text-black">Build Quote &amp; Booking ↓</a>
            <a href={waHref} target="_blank" rel="noreferrer" className="rounded-full border border-white/20 bg-white/5 px-6 py-3 text-xs font-bold tracking-[0.18em] uppercase text-white">Direct WhatsApp →</a>
          </div>

          <div className="mt-14 grid grid-cols-2 gap-4 border-t border-white/10 pt-8 sm:grid-cols-4">
            {[["4 Core Lines", "House to Industrial"], ["Instant Quote", "Live Qty Calculator"], ["4 Booking Modes", "Quote, Sample, Visit, Rush"], ["Howrah Hub", "Tikiapara 711101"]].map(([k, v]) => (
              <div key={k}><div className="text-lg font-bold text-amber-400">{k}</div><div className="text-xs text-zinc-400">{v}</div></div>
            ))}
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-5 py-14">
        <section id="catalog" className="grid gap-8 lg:grid-cols-12">
          <div className="space-y-3.5 lg:col-span-7">
            <h2 className="text-xs font-bold tracking-[0.25em] uppercase text-amber-400">01 / Select Specification Line</h2>
            {SERIES.map((s) => {
              const sel = s.id === activeId;
              return (
                <button key={s.id} onClick={() => setActiveId(s.id)}
                  className={`w-full rounded-2xl border p-5 text-left transition ${sel ? "border-amber-400 bg-amber-400/10 shadow-[0_0_30px_rgba(251,191,36,0.08)]" : "border-white/10 bg-white/[0.02] hover:border-white/25"}`}>
                  <div className="flex items-start justify-between gap-4">
                    <div>
                      <span className="text-[10px] font-bold tracking-[0.24em] uppercase text-amber-400">{s.code} • {s.spec}</span>
                      <h3 className="mt-1 text-lg font-semibold sm:text-xl">{s.title}</h3>
                      <p className="mt-1.5 text-xs leading-relaxed text-zinc-400">{s.pitch}</p>
                    </div>
                    <div className="shrink-0 text-right">
                      <div className="font-mono text-lg font-bold text-amber-300">₹{s.rate.toLocaleString("en-IN")}</div>
                      <div className="text-[10px] text-zinc-500">ref / unit</div>
                    </div>
                  </div>
                </button>
              );
            })}
          </div>

          <div id="quote" className="rounded-3xl border border-white/15 bg-white/[0.03] p-6 sm:p-7 lg:col-span-5">
            <h2 className="text-xs font-bold tracking-[0.25em] uppercase text-amber-400">02 / Live Quote, Call &amp; Slot Booking</h2>
            <div className="mt-4 flex flex-wrap gap-1.5">
              {ACTIONS.map((a) => (
                <button key={a} onClick={() => setMode(a)}
                  className={`rounded-full px-3 py-1.5 text-[11px] font-semibold transition ${mode === a ? "bg-amber-400 text-black" : "bg-white/10 text-zinc-300"}`}>
                  {a}
                </button>
              ))}
            </div>

            <div className="mt-5 space-y-3">
              <div className="grid grid-cols-2 gap-3">
                <label className="text-xs text-zinc-300">
                  Quantity
                  <input type="number" min="1" value={qty} onChange={(e) => setQty(e.target.value)}
                    className="mt-1 w-full rounded-xl border border-white/15 bg-black/50 px-3 py-2.5 text-sm text-white" />
                </label>
                <label className="text-xs text-zinc-300">
                  Buyer Area
                  <input type="text" value={area} onChange={(e) => setArea(e.target.value)}
                    className="mt-1 w-full rounded-xl border border-white/15 bg-black/50 px-3 py-2.5 text-sm text-white" />
                </label>
              </div>
              <input type="text" placeholder="Your Name / Company / Contractor" value={firm} onChange={(e) => setFirm(e.target.value)}
                className="w-full rounded-xl border border-white/15 bg-black/50 px-3.5 py-2.5 text-sm text-white placeholder:text-zinc-500" />
              <textarea rows="2" placeholder="Gauge, color, sample/godown visit slot, or delivery note..." value={reqNote} onChange={(e) => setReqNote(e.target.value)}
                className="w-full rounded-xl border border-white/15 bg-black/50 px-3.5 py-2.5 text-sm text-white placeholder:text-zinc-500" />
            </div>

            <div className="mt-6 flex items-baseline justify-between border-t border-white/10 pt-4">
              <span className="text-xs text-zinc-400">Estimated Reference</span>
              <span className="font-mono text-2xl font-bold text-amber-400">₹{est.toLocaleString("en-IN")}</span>
            </div>

            <div className="mt-5 grid gap-2.5">
              <a href={waHref} target="_blank" rel="noreferrer"
                className="rounded-full bg-amber-400 px-5 py-3.5 text-center text-xs font-extrabold tracking-[0.18em] uppercase text-black">
                {mode} on WhatsApp →
              </a>
              <a href={`tel:+${phone}`}
                className="rounded-full border border-white/20 px-5 py-3 text-center text-xs font-bold tracking-[0.18em] uppercase text-white">
                Call {brand}: 089106 84070
              </a>
            </div>
          </div>
        </section>
      </main>

      <footer className="border-t border-white/10 px-5 py-8 text-xs text-zinc-400">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4">
          <span>{brand} • {loc}</span>
          <a href={mapHref} target="_blank" rel="noreferrer" className="text-amber-400 underline">Open Google Maps →</a>
        </div>
      </footer>
    </div>
  );
}
