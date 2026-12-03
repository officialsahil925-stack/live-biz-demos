const TARIFF = {
  bike: [
    { id: "pol", name: "Bike Tank & Fairing Polishing", price: 399, desc: "Restores deep factory gloss on painted panels with swirl-free finishing." },
    { id: "rub", name: "Heavy Rubbing & Compounding", price: 599, desc: "Removes dullness, sun oxidation, and light scuffs cleanly." },
    { id: "vac", name: "Interior / Detail Vacuum & Air Clean", price: 249, desc: "Clears dust and grit from seat seams, panels, and tight crevices." },
    { id: "hl", name: "Headlight Restoration", price: 349, desc: "Clears hazy or yellowed lens for sharp night beam output." },
    { id: "tef", name: "Teflon Coating", price: 699, desc: "Smooth slickness layer that resists dust and everyday road grime." },
    { id: "cer", name: "9H Ceramic & Graphene Coating", price: 2499, desc: "High-gloss hydrophobic and UV barrier for lasting protection." },
    { id: "ppf", name: "Paint Protection Film (PPF)", price: 5999, desc: "Tough protective film for high-impact tank and body panels." }
  ],
  hatch: [
    { id: "pol", name: "Car Machine Polishing", price: 1499, desc: "Multi-stage machine polishing for deep, swirl-free paint clarity." },
    { id: "rub", name: "Heavy Rubbing Compounding", price: 1999, desc: "Intensive rubbing for oxidized clear coat and stubborn surface marks." },
    { id: "vac", name: "Car Interior & Vacuum Cleaning", price: 1199, desc: "Deep vacuum cleaning across seats, carpets, floor mats, and cabin trim." },
    { id: "hl", name: "Headlight Restoration (Pair)", price: 799, desc: "Restores cloudy or oxidized headlights for clearer night visibility." },
    { id: "tef", name: "Teflon Coating", price: 1799, desc: "Protective slick finish with water-beading shine." },
    { id: "cer", name: "9H Ceramic & Graphene Coating", price: 7999, desc: "Ceramic + graphene protection against heat, UV rays, and hard water." },
    { id: "ppf", name: "Paint Protection Film (PPF)", price: 34999, desc: "Protective film shield against stone chips and road scratches." }
  ],
  sedan: [
    { id: "pol", name: "Car Machine Polishing", price: 1799, desc: "Full-body machine polishing for rich, mirror-like paint depth." },
    { id: "rub", name: "Heavy Rubbing Compounding", price: 2399, desc: "Heavy compounding to clear dull oxidation and surface imperfections." },
    { id: "vac", name: "Car Interior & Vacuum Cleaning", price: 1399, desc: "Thorough vacuum and interior cabin cleaning from front to rear." },
    { id: "hl", name: "Headlight Restoration (Pair)", price: 899, desc: "Polishes and seals foggy headlights for crisp night illumination." },
    { id: "tef", name: "Teflon Coating", price: 2099, desc: "Durable polymer slick coat for clean maintenance and gloss." },
    { id: "cer", name: "9H Ceramic & Graphene Coating", price: 9499, desc: "Multi-layered ceramic & graphene barrier for long-lasting gloss." },
    { id: "ppf", name: "Paint Protection Film (PPF)", price: 39999, desc: "High-grade PPF protection across painted sedan panels." }
  ],
  suv: [
    { id: "pol", name: "Car Machine Polishing", price: 2199, desc: "Complete machine polishing for large SUV panels and deep shine." },
    { id: "rub", name: "Heavy Rubbing Compounding", price: 2799, desc: "Heavy rubbing treatment for sun-worn paint and surface marks." },
    { id: "vac", name: "Car Interior & Vacuum Cleaning", price: 1699, desc: "Full multi-row vacuum and interior cabin detailing." },
    { id: "hl", name: "Headlight Restoration (Pair)", price: 999, desc: "Restores clarity on wide SUV headlight lenses." },
    { id: "tef", name: "Teflon Coating", price: 2499, desc: "Protective Teflon shield for daily city and highway driving." },
    { id: "cer", name: "9H Ceramic & Graphene Coating", price: 11499, desc: "Heavy-duty ceramic & graphene coat for deep gloss and protection." },
    { id: "ppf", name: "Paint Protection Film (PPF)", price: 46999, desc: "Full-coverage PPF defense against chips and road wear." }
  ]
};

const VEH_NAME = { bike: "Bike", hatch: "Hatchback", sedan: "Sedan", suv: "SUV" };
let activeVeh = "bike";
const picked = new Set();

const boardEl = document.getElementById("rateBoard");
const countEl = document.getElementById("qCount");
const totalEl = document.getElementById("qTotal");
const sendEl = document.getElementById("qSend");

function inr(v) {
  return "₹" + Number(v).toLocaleString("en-IN");
}

function drawRates() {
  const list = TARIFF[activeVeh] || TARIFF.bike;
  boardEl.innerHTML = list
    .map((item) => {
      const sel = picked.has(item.id);
      return `
        <article class="r-card ${sel ? "picked" : ""}" onclick="toggleItem('${item.id}')">
          <div>
            <h3>${item.name}</h3>
            <p>${item.desc}</p>
          </div>
          <div class="r-bottom">
            <span class="r-price">${inr(item.price)}</span>
            <span class="r-tag">${sel ? "Selected ✓" : "Select"}</span>
          </div>
        </article>
      `;
    })
    .join("");
  refreshQuote();
}

function refreshQuote() {
  const list = TARIFF[activeVeh] || TARIFF.bike;
  const chosen = list.filter((i) => picked.has(i.id));
  const sum = chosen.reduce((acc, i) => acc + i.price, 0);
  countEl.textContent = `${VEH_NAME[activeVeh]} • ${chosen.length} selected`;
  totalEl.textContent = chosen.length ? `Est. ${inr(sum)}` : "Tap services above";
}

window.toggleItem = function (id) {
  if (picked.has(id)) picked.delete(id);
  else picked.add(id);
  drawRates();
};

document.querySelectorAll(".v-chip").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".v-chip").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    activeVeh = btn.dataset.veh;
    drawRates();
  });
});

sendEl.addEventListener("click", () => {
  const list = TARIFF[activeVeh] || TARIFF.bike;
  const chosen = list.filter((i) => picked.has(i.id));
  const sum = chosen.reduce((acc, i) => acc + i.price, 0);
  const msg = chosen.length
    ? `Hi Drive & Shine, vehicle: ${VEH_NAME[activeVeh]}. Services: ${chosen.map((c) => c.name).join(", ")} (Est. ${inr(sum)}). Please confirm slot.`
    : `Hi Drive & Shine, I want to book a slot for my ${VEH_NAME[activeVeh]}.`;
  window.open("https://wa.me/916292070697?text=" + encodeURIComponent(msg), "_blank");
});

const baStage = document.getElementById("baStage");
const baBeforeWrap = document.getElementById("baBeforeWrap");
const baDivider = document.getElementById("baDivider");
const baSlider = document.getElementById("baSlider");

function updateSlider(pct) {
  const safe = Math.min(95, Math.max(5, Number(pct)));
  if (baBeforeWrap) baBeforeWrap.style.width = safe + "%";
  if (baDivider) baDivider.style.left = safe + "%";
  if (baSlider) baSlider.value = safe;
}

window.jumpSlider = function (pct) {
  updateSlider(pct);
};

if (baSlider) {
  baSlider.addEventListener("input", (e) => updateSlider(e.target.value));
}

if (baStage) {
  baStage.addEventListener("pointermove", (e) => {
    if (e.buttons === 1 || e.pointerType === "touch") {
      const rect = baStage.getBoundingClientRect();
      updateSlider(((e.clientX - rect.left) / rect.width) * 100);
    }
  });
}

drawRates();

if (window.gsap && window.ScrollTrigger) {
  gsap.registerPlugin(ScrollTrigger);
  gsap.from(".split-hero .hero-left > *", {
    y: 18,
    opacity: 0,
    duration: 0.7,
    stagger: 0.09,
    ease: "power3.out",
    clearProps: "transform"
  });
  gsap.utils.toArray(".sec-top").forEach((hd) => {
    gsap.from(hd, {
      y: 20,
      opacity: 0,
      duration: 0.6,
      ease: "power2.out",
      clearProps: "transform",
      scrollTrigger: {
        trigger: hd,
        start: "top 88%",
        once: true
      }
    });
  });
}
