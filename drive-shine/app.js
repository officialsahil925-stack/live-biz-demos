const TARIFF = {
  bike: [
    { id: "pol", name: "Precision Tank & Fairing Polishing", price: 399, desc: "Removes light swirls and restores deep factory gloss on painted panels." },
    { id: "rub", name: "Heavy Rubbing & Gloss Compounding", price: 599, desc: "Targets sun dullness, oxidation, and minor surface scuffs safely." },
    { id: "vac", name: "Detail Air-Blow & Surface Vacuum", price: 249, desc: "Dust removal across switchgear, engine fins, and seat seams." },
    { id: "hl", name: "Headlamp Lens Restoration", price: 349, desc: "Clears hazy or yellowed visor/headlamp lens for crisp night output." },
    { id: "tef", name: "Teflon Gloss Shield", price: 699, desc: "Smooth slickness layer that repels dust and road grime." },
    { id: "cer", name: "9H Ceramic & Graphene Coat", price: 2499, desc: "High-gloss hydrophobic and UV barrier for long-term shine." },
    { id: "ppf", name: "Paint Protection Film (PPF)", price: 5999, desc: "Self-healing impact film for high-wear tank and front panels." }
  ],
  hatch: [
    { id: "pol", name: "Machine Polishing (Swirl & Haze Removal)", price: 1499, desc: "Multi-pass dual-action machine polish for mirror-like clear coat." },
    { id: "rub", name: "Heavy Rubbing Compounding", price: 1999, desc: "Deep cut compounding for heavy oxidation and stubborn paint defects." },
    { id: "vac", name: "Deep Car Interior & Vacuum Spa", price: 1199, desc: "High-power floor/seat vacuuming, fabric/leather clean & matte trim care." },
    { id: "hl", name: "Headlight Restoration (Pair)", price: 799, desc: "Restores cloudy or oxidized headlights for brighter night visibility." },
    { id: "tef", name: "Teflon Coating", price: 1799, desc: "Protective polymer slick coat with water-beading finish." },
    { id: "cer", name: "9H Ceramic & Graphene Coating", price: 7999, desc: "Durability-focused ceramic + graphene shield against heat, UV & stains." },
    { id: "ppf", name: "Paint Protection Film (PPF)", price: 34999, desc: "High-grade protective film shielding paint against chips & scratches." }
  ],
  sedan: [
    { id: "pol", name: "Machine Polishing (Swirl & Haze Removal)", price: 1799, desc: "Multi-pass machine polish for long-body mirror reflection." },
    { id: "rub", name: "Heavy Rubbing Compounding", price: 2399, desc: "Intensive rubbing to clear dullness, hard-water marks & light scuffs." },
    { id: "vac", name: "Deep Car Interior & Vacuum Spa", price: 1399, desc: "Full cabin vacuum extraction, upholstery care & odor-free refresh." },
    { id: "hl", name: "Headlight Restoration (Pair)", price: 899, desc: "Polishes and seals foggy headlight lenses for clean beam focus." },
    { id: "tef", name: "Teflon Coating", price: 2099, desc: "Slick protective Teflon layer for easier maintenance and gloss." },
    { id: "cer", name: "9H Ceramic & Graphene Coating", price: 9499, desc: "Multi-layer ceramic & graphene armor for deep wet-look gloss." },
    { id: "ppf", name: "Paint Protection Film (PPF)", price: 39999, desc: "Premium self-healing PPF protection tailored for sedan contours." }
  ],
  suv: [
    { id: "pol", name: "Machine Polishing (Swirl & Haze Removal)", price: 2199, desc: "Full-body machine polishing across large panels for deep reflection." },
    { id: "rub", name: "Heavy Rubbing Compounding", price: 2799, desc: "Heavy compounding for sun-baked clear coat and surface blemishes." },
    { id: "vac", name: "Deep Car Interior & Vacuum Spa (3-Row)", price: 1699, desc: "Thorough vacuuming and interior detailing across all seating rows." },
    { id: "hl", name: "Headlight Restoration (Pair)", price: 999, desc: "Brings back optical clarity on large SUV headlight housings." },
    { id: "tef", name: "Teflon Coating", price: 2499, desc: "Protective Teflon coat for daily dust & rain resistance." },
    { id: "cer", name: "9H Ceramic & Graphene Coating", price: 11499, desc: "Heavy-duty ceramic & graphene protection for highway & city use." },
    { id: "ppf", name: "Paint Protection Film (PPF)", price: 46999, desc: "Full-scale protective film defense against rock chips & road wear." }
  ]
};

const VEH_LABELS = { bike: "Bike", hatch: "Hatchback", sedan: "Sedan", suv: "SUV" };
let currentVeh = "bike";
const selectedIds = new Set();

const tariffListEl = document.getElementById("tariffList");
const dockMetaEl = document.getElementById("dockMeta");
const dockTotalEl = document.getElementById("dockTotal");
const dockBtnEl = document.getElementById("dockBtn");

function formatINR(num) {
  return "₹" + Number(num).toLocaleString("en-IN");
}

function renderTariff() {
  const items = TARIFF[currentVeh] || TARIFF.bike;
  tariffListEl.innerHTML = items
    .map((item) => {
      const active = selectedIds.has(item.id);
      return `
        <article class="t-card ${active ? "picked" : ""}" onclick="toggleService('${item.id}')">
          <div>
            <h4>${item.name}</h4>
            <p>${item.desc}</p>
          </div>
          <div class="t-foot">
            <span class="t-price">${formatINR(item.price)}</span>
            <span class="t-pill">${active ? "Selected ✓" : "Add"}</span>
          </div>
        </article>
      `;
    })
    .join("");
  updateDock();
}

function updateDock() {
  const items = TARIFF[currentVeh] || TARIFF.bike;
  const chosen = items.filter((i) => selectedIds.has(i.id));
  const total = chosen.reduce((sum, i) => sum + i.price, 0);
  dockMetaEl.textContent = `${VEH_LABELS[currentVeh]} • ${chosen.length} selected`;
  dockTotalEl.textContent = chosen.length ? `Est. ${formatINR(total)}` : "Select services above";
}

window.toggleService = function (id) {
  if (selectedIds.has(id)) selectedIds.delete(id);
  else selectedIds.add(id);
  renderTariff();
};

document.querySelectorAll(".v-tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".v-tab").forEach((b) => b.classList.remove("on"));
    btn.classList.add("on");
    currentVeh = btn.dataset.v;
    renderTariff();
  });
});

dockBtnEl.addEventListener("click", () => {
  const items = TARIFF[currentVeh] || TARIFF.bike;
  const chosen = items.filter((i) => selectedIds.has(i.id));
  const total = chosen.reduce((sum, i) => sum + i.price, 0);
  const text = chosen.length
    ? `Hi Drive & Shine, I have a ${VEH_LABELS[currentVeh]}. Selected services: ${chosen.map((c) => c.name).join(", ")} (Est. ${formatINR(total)}). Please confirm available slot.`
    : `Hi Drive & Shine, I want to book a slot for my ${VEH_LABELS[currentVeh]}.`;
  window.open("https://wa.me/916292070697?text=" + encodeURIComponent(text), "_blank");
});

const lensBox = document.getElementById("lensBox");
const lensClip = document.getElementById("lensClip");
const lensKnob = document.getElementById("lensKnob");
const lensRange = document.getElementById("lensRange");

function setLens(val) {
  const pct = Math.min(94, Math.max(6, Number(val)));
  if (lensClip) lensClip.style.width = pct + "%";
  if (lensKnob) lensKnob.style.left = pct + "%";
  if (lensRange) lensRange.value = pct;
}

if (lensRange) {
  lensRange.addEventListener("input", (e) => setLens(e.target.value));
}
if (lensBox) {
  lensBox.addEventListener("pointermove", (e) => {
    if (e.buttons === 1 || e.pointerType === "touch") {
      const rect = lensBox.getBoundingClientRect();
      setLens(((e.clientX - rect.left) / rect.width) * 100);
    }
  });
}

renderTariff();

if (window.gsap && window.ScrollTrigger) {
  gsap.registerPlugin(ScrollTrigger);
  gsap.from(".gs-hero", {
    y: 24,
    opacity: 0,
    duration: 0.8,
    stagger: 0.1,
    ease: "power3.out",
    clearProps: "transform"
  });
  gsap.utils.toArray(".gs-up").forEach((el) => {
    gsap.from(el, {
      y: 26,
      opacity: 0,
      duration: 0.65,
      ease: "power2.out",
      clearProps: "transform",
      scrollTrigger: {
        trigger: el,
        start: "top 88%",
        once: true
      }
    });
  });
}
