import React, { useState } from "react";
import { motion } from "framer-motion";

const WIRE_LINES = [
  { id: "house-fr", name: "FR PVC House & Building Wire", unit: "90m Coil", base: 1450, tag: "High Demand" },
  { id: "ind-arm", name: "Industrial & Submersible Cable", unit: "100m", base: 3200, tag: "Heavy Duty" },
  { id: "flex-ctl", name: "Flexible Control & Panel Wire", unit: "100m", base: 2100, tag: "B2B Bulk" }
];

export default function App() {
  const brand = "AFT WIRE";
  const phone = "918910684070";
  const addr = "36, Ganga Ram Bairagi Ln, Tikiapara, Howrah 711101";
  const [prodId, setProdId] = useState(WIRE_LINES[0].id);
  const [qty, setQty] = useState(10);
  const [buyer, setBuyer] = useState("");
  const [slotType, setSlotType] = useState("Bulk Quote");
  const [note, setNote] = useState("");

  const item = WIRE_LINES.find((w) => w.id === prodId) || WIRE_LINES[0];
  const safeQty = Math.max(1, Number(qty) || 1);
  const est = safeQty * item.base;
  const msg = encodeURIComponent(
    `Hello ${brand}, I want to connect regarding ${slotType}.\n` +
    `Product: ${item.name} (${item.unit})\nQty: ${safeQty} | Est. Ref: ₹${est.toLocaleString("en-IN")}\n` +
    `Name/Company: ${buyer || "Trade Buyer"}\nNotes: ${note || "Please share best rate & dispatch slot"}`
  );
  const waHref = `https://wa.me/${phone}?text=${msg}`;
  const mapHref = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(brand + " " + addr)}`;

  return (
    <div className="min-h-screen bg-[#07090d] text-[#f4f6f8] antialiased">
      <header className="mx-auto flex max-w-6xl items-center justify-between border-b border-white/10 px-5 py-4">
        <span className="text-sm font-bold tracking-[0.25em] uppercase text-amber-400">{brand}</span>
        <div className="flex items-center gap-3">
          <a href={mapHref} target="_blank" rel="noreferrer" className="hidden rounded-full border border-white/15 px-3.5 py-1.5 text-xs text-zinc-300 sm:inline">Howrah Map</a>
          <a href={`tel:+${phone}`} className="rounded-full bg-amber-400 px-4 py-2 text-xs font-bold text-black">Call 089106 84070</a>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-5 py-12">
        <motion.div initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.55 }} className="max-w-3xl">
          <p className="text-xs font-semibold tracking-[0.25em] uppercase text-amber-400">Tikiapara, Howrah • Mon–Sat 10AM–8PM</p>
          <h1 className="mt-3 text-4xl font-semibold leading-tight tracking-tight sm:text-6xl">
            Precision Wire &amp; Cable Supply Built for Fast B2B Conversion.
          </h1>
          <p className="mt-4 text-sm leading-relaxed text-zinc-300 sm:text-base">
            Direct WhatsApp quotes, instant call routing, sample/dispatch slot booking, and structured trade inquiries for {brand}.
          </p>
        </motion.div>

        <div className="mt-10 grid gap-8 lg:grid-cols-12">
          <div className="space-y-4 lg:col-span-7">
            <h2 className="text-xs font-bold tracking-[0.22em] uppercase text-zinc-400">01 / Select Wire Line &amp; Quantity</h2>
            {WIRE_LINES.map((w) => {
              const active = w.id === prodId;
              return (
                <button key={w.id} onClick={() => setProdId(w.id)}
                  className={`flex w-full items-center justify-between rounded-2xl border p-5 text-left transition ${active ? "border-amber-400 bg-amber-400/10" : "border-white/10 bg-white/[0.02] hover:border-white/25"}`}>
                  <div>
                    <span className="text-[10px] font-bold tracking-[0.2em] uppercase text-amber-400">{w.tag} • {w.unit}</span>
                    <div className="mt-1 text-lg font-semibold">{w.name}</div>
                  </div>
                  <div className="text-right font-mono text-base font-bold text-amber-300">₹{w.base.toLocaleString("en-IN")}</div>
                </button>
              );
            })}
            <div className="grid gap-4 rounded-2xl border border-white/10 bg-white/[0.02] p-5 sm:grid-cols-2">
              <label className="block text-xs text-zinc-300">
                Quantity ({item.unit})
                <input type="number" min="1" value={qty} onChange={(e) => setQty(e.target.value)}
                  className="mt-1.5 w-full rounded-xl border border-white/15 bg-black/50 px-3.5 py-2.5 text-sm text-white" />
              </label>
              <label className="block text-xs text-zinc-300">
                Action Type
                <select value={slotType} onChange={(e) => setSlotType(e.target.value)}
                  className="mt-1.5 w-full rounded-xl border border-white/15 bg-black/50 px-3.5 py-2.5 text-sm text-white">
                  <option>Bulk Quote</option>
                  <option>Sample / Visit Booking</option>
                  <option>Trade Inquiry</option>
                </select>
              </label>
            </div>
          </div>

          <div className="rounded-2xl border border-white/15 bg-white/[0.03] p-6 lg:col-span-5">
            <h2 className="text-xs font-bold tracking-[0.22em] uppercase text-amber-400">02 / Instant WhatsApp Lead &amp; Booking</h2>
            <div className="mt-4 space-y-3">
              <input type="text" placeholder="Your Name / Company" value={buyer} onChange={(e) => setBuyer(e.target.value)}
                className="w-full rounded-xl border border-white/15 bg-black/50 px-3.5 py-2.5 text-sm text-white placeholder:text-zinc-500" />
              <textarea rows="3" placeholder="Size / spec / delivery location note..." value={note} onChange={(e) => setNote(e.target.value)}
                className="w-full rounded-xl border border-white/15 bg-black/50 px-3.5 py-2.5 text-sm text-white placeholder:text-zinc-500" />
            </div>
            <div className="mt-5 flex items-baseline justify-between border-t border-white/10 pt-4">
              <span className="text-xs text-zinc-400">Reference Estimate</span>
              <span className="font-mono text-2xl font-bold text-amber-400">₹{est.toLocaleString("en-IN")}</span>
            </div>
            <div className="mt-5 flex flex-col gap-2.5">
              <a href={waHref} target="_blank" rel="noreferrer"
                className="rounded-full bg-amber-400 px-5 py-3 text-center text-xs font-bold tracking-[0.16em] uppercase text-black">
                Send WhatsApp Lead / Booking →
              </a>
              <a href={`tel:+${phone}`}
                className="rounded-full border border-white/20 px-5 py-2.5 text-center text-xs font-semibold tracking-[0.16em] uppercase text-white">
                Direct Call: 089106 84070
              </a>
            </div>
            <p className="mt-4 text-[11px] text-zinc-400">{addr}</p>
          </div>
        </div>
      </main>
    </div>
  );
}
