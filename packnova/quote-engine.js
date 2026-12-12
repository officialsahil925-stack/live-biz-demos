/* Packnova B2B Jewellery Packaging Quote & MOQ Calculator (Kolkata) */
export const PACKNOVA_CATALOG = [
  { id: "rigid-box", label: "Rigid Hinged & Drawer Boxes", moq: 250, unitInr: 145, leadDays: "12-15 days" },
  { id: "pouch", label: "Velvet & Microfiber Jewellery Pouches", moq: 500, unitInr: 38, leadDays: "7-10 days" },
  { id: "tray", label: "Bridal & Export Display Trays", moq: 100, unitInr: 420, leadDays: "10-14 days" }
];

export function buildPacknovaQuote({ brandName = "Packnova", itemId, qty, phone = "910000000000" }) {
  const item = PACKNOVA_CATALOG.find((x) => x.id === itemId) || PACKNOVA_CATALOG[0];
  const safeQty = Math.max(item.moq, Number(qty) || item.moq);
  const estTotal = safeQty * item.unitInr;
  const text = encodeURIComponent(
    `Hello ${brandName} Team (Kolkata), I need a B2B jewellery packaging quote.\n` +
    `Product: ${item.label}\nQty: ${safeQty} units (MOQ ${item.moq})\n` +
    `Estimated Unit/Total: ₹${item.unitInr}/unit (~₹${estTotal.toLocaleString("en-IN")})\n` +
    `Lead Time: ${item.leadDays}`
  );
  return { item, safeQty, estTotal, waUrl: `https://wa.me/${phone}?text=${text}` };
}
