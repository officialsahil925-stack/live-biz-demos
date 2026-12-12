import React, { useState } from "react";
import { motion } from "framer-motion";

const CATALOG = [
  { id: "fr-pvc", cat: "Building", name: "FR PVC House & Building Wire", size: "1.0 – 4.0 sq.mm", unit: "90m Coil", base: 1450, sla: "Same-Day Howrah Dispatch" },
  { id: "sub-flat", cat: "Industrial", name: "3-Core Submersible & Pump Cable", size: "1.5 – 6.0 sq.mm", unit: "100m Roll", base: 3400, sla: "Heavy Duty Insulation" },
  { id: "arm-pwr", cat: "Industrial", name: "Armoured & Industrial Power Cable", size: "4.0 – 25 sq.mm", unit: "100m Drum", base: 6800, sla: "Project & Factory Grade" },
  { id: "ctl-flex", cat: "Control", name: "Multi-Strand Flexible Control Wire", size: "0.75 – 2.5 sq.mm", unit: "100m Coil", base: 2150, sla: "Panel & Machinery Ready" }
];
const MODES = ["Bulk Quote", "Sample Kit Booking", "Godown / Visit Slot", "Urgent Dispatch"];
const PROOF = [
  ["Direct Buyer Conversion", "Har wire selection aur quantity ke baad pre-filled WhatsApp quote + one-tap call 089106 84070."],
  ["Howrah Trade Presence", "Tikiapara, Howrah (711101) location, clear Mon–Sat 10AM–8PM hours, aur Google Maps route."],
  ["GBP & Trust Scale", "Reviews velocity, real dispatch photos, aur structured trade inquiry flow jo ₹1.5L investment justify kare."]
];

export default function App() {
  const brand = "AFT WIRE";
  const phone = "918910684070";
  const addr = "36, Ganga Ram Bairagi Ln, Tikiapara, Howrah 711101";
  const [filter, setFilter] = useState("All");
  const [selId, setSelId] = useState(CATALOG[0].id);
  const [qty, setQty] = useState(12);
  const [mode, setMode] = useState(MODES[0]);
  const [name, setName] = useState("");
  const [city, setCity] = useState("Howrah / Kolkata");
  const [notes, setNotes] = useState("");

  const visible = filter === "All" ? CATALOG : CATALOG.filter((c) => c.cat === filter);
  const prod = CATALOG.find((c) => c.id === selId) || CATALOG[0];
  const nQty = Math.max(1, Number(qty) || 1);
  const est = nQty * prod.base;
  const waText = encodeURIComponent(
    `Hello ${brand}, new website lead (${mode}).\n` +
    `Product: ${prod.name} (${prod.size}, ${prod.unit})\nQty: ${nQty} | Ref. Est.: ₹${est.toLocaleString("en-IN")}\n` +
    `Buyer/Firm: ${name || "Trade Inquiry"} | Area: ${city}\nDetails: ${notes || "Please share best rate & availability"}`
  );
  const waUrl = `https://wa.me/${phone}?text=${waText}`;
  const mapUrl = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(brand + " " + addr)}`;

  return (
    <div className="min-h-screen bg-[#06080c] text-[#f5f7fa] antialiased">
      <header className="sticky top-0 z-20 border-b border-white/10 bg-[#06080c]/90 backdrop-blur-md">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-5 py-4">
          <div>
            <span className="text-sm font-extrabold tracking-[0.26em] uppercase text-amber-400">{brand}</span>
            <span className="ml-2 hidden text-[11px] text-zinc-400 sm:inline">• Tikiapara, Howrah</span>
          </div>
          <div className="flex items-center gap-2.5">
            <a href={mapUrl} target="_blank" rel="noreferrer" className="rounded-full border border-white/15 px-3.5 py-1.5 text-xs text-zinc-300 hover:border-white">Maps</a>
            <a href={`tel:+${phone}`} className="rounded-full bg-amber-400 px-4 py-2 text-xs font-bold text-black">Call 089106 84070</a>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-5 py-10">
        <motion.section initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5 }}
          className="rounded-3xl border border-white/10 bg-gradient-to-br from-white/[0.05] to-transparent p-6 sm:p-10">
          <p className="text-[11px] font-bold tracking-[0.26em] uppercase text-amber-400">Commercial &amp; Industrial Wire Architecture</p>
          <h1 className="mt-3 max-w-4xl text-3xl font-semibold leading-tight tracking-tight sm:text-5xl">
            Turn Every Wire &amp; Cable Visitor Into a Direct WhatsApp Lead, Call &amp; Booking.
          </h1>
          <p className="mt-4 max-w-2xl text-sm leading-relaxed text-zinc-300">
            Engineered for {brand} ({addr}, Mon–Sat 10AM–8PM) with instant specification estimates, sample/visit scheduling, and high-trust buyer conversion.
          </p>
        </motion.section>

        <section className="mt-10 grid gap-8 lg:grid-cols-12">
          <div className="space-y-4 lg:col-span-7">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-xs font-bold tracking-[0.22em] uppercase text-zinc-400">01 / Wire &amp; Cable Lines</h2>
              <div className="flex flex-wrap gap-1.5">
                {["All", "Building", "Industrial", "Control"].map((f) => (
                  <button key={f} onClick={() => setFilter(f)}
                    className={`rounded-full px-3 py-1 text-xs font-semibold ${filter === f ? "bg-amber-400 text-black" : "bg-white/10 text-zinc-300"}`}>
                    {f}
                  </button>
                ))}
              </div>
            </div>

            {visible.map((c) => {
              const picked = c.id === selId;
              return (
                <button key={c.id} onClick={() => setSelId(c.id)}
                  className={`flex w-full items-start justify-between gap-4 rounded-2xl border p-5 text-left transition ${picked ? "border-amber-400 bg-amber-400/10" : "border-white/10 bg-white/[0.02] hover:border-white/25"}`}>
                  <div>
                    <span className="text-[10px] font-bold tracking-[0.2em] uppercase text-amber-400">{c.cat} • {c.size}</span>
                    <div className="mt-1 text-lg font-semibold">{c.name}</div>
                    <div className="mt-1 text-xs text-zinc-400">{c.sla} ({c.unit})</div>
                  </div>
                  <div className="shrink-0 text-right">
                    <div className="font-mono text-lg font-bold text-amber-300">₹{c.base.toLocaleString("en-IN")}</div>
                    <div className="text-[11px] text-zinc-400">per {c.unit}</div>
                  </div>
                </button>
              );
            })}
          </div>

          <div className="rounded-2xl border border-white/15 bg-white/[0.03] p-6 lg:col-span-5">
            <h2 className="text-xs font-bold tracking-[0.22em] uppercase text-amber-400">02 / Lead, Quote &amp; Slot Booking</h2>
            <div className="mt-4 flex flex-wrap gap-1.5">
              {MODES.map((m) => (
                <button key={m} onClick={() => setMode(m)}
                  className={`rounded-full px-3 py-1.5 text-[11px] font-semibold ${mode === m ? "bg-white text-black" : "bg-white/10 text-zinc-300"}`}>
                  {m}
                </button>
              ))}
            </div>

            <div className="mt-4 space-y-3">
              <div className="grid gap-3 sm:grid-cols-2">
                <label className="text-xs text-zinc-300">
                  Quantity ({prod.unit})
                  <input type="number" min="1" value={qty} onChange={(e) => setQty(e.target.value)}
                    className="mt-1 w-full rounded-xl border border-white/15 bg-black/50 px-3 py-2 text-sm text-white" />
                </label>
                <label className="text-xs text-zinc-300">
                  Location / Zone
                  <input type="text" value={city} onChange={(e) => setCity(e.target.value)}
                    className="mt-1 w-full rounded-xl border border-white/15 bg-black/50 px-3 py-2 text-sm text-white" />
                </label>
              </div>
              <input type="text" placeholder="Your Name / Company / Contractor" value={name} onChange={(e) => setName(e.target.value)}
                className="w-full rounded-xl border border-white/15 bg-black/50 px-3 py-2 text-sm text-white placeholder:text-zinc-500" />
              <textarea rows="2" placeholder="Gauge, color, sample/visit timing, or delivery note..." value={notes} onChange={(e) => setNotes(e.target.value)}
                className="w-full rounded-xl border border-white/15 bg-black/50 px-3 py-2 text-sm text-white placeholder:text-zinc-500" />
            </div>

            <div className="mt-5 flex items-baseline justify-between border-t border-white/10 pt-4">
              <span className="text-xs text-zinc-400">Est. Order Reference</span>
              <span className="font-mono text-2xl font-bold text-amber-400">₹{est.toLocaleString("en-IN")}</span>
            </div>

            <div className="mt-4 grid gap-2.5">
              <a href={waUrl} target="_blank" rel="noreferrer"
                className="rounded-full bg-amber-400 px-5 py-3 text-center text-xs font-bold tracking-[0.16em] uppercase text-black">
                Send {mode} on WhatsApp →
              </a>
              <a href={`tel:+${phone}`}
                className="rounded-full border border-white/20 px-5 py-2.5 text-center text-xs font-semibold tracking-[0.16em] uppercase text-white">
                Direct Call: 089106 84070
              </a>
            </div>
          </div>
        </section>

        <section className="mt-12 grid gap-4 border-t border-white/10 pt-10 md:grid-cols-3">
          {PROOF.map(([t, d]) => (
            <div key={t} className="rounded-2xl border border-white/10 bg-white/[0.02] p-5">
              <h3 className="text-sm font-bold text-amber-400">{t}</h3>
              <p className="mt-2 text-xs leading-relaxed text-zinc-300">{d}</p>
            </div>
          ))}
        </section>
      </main>
    </div>
  );
}
