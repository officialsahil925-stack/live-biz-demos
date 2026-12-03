const PROGRAMS = {
  bike: [
    {
      id: "prog-1",
      tier: "01 / GLOSS REVIVAL",
      time: "2–3 HRS",
      name: "Signature Paint Correction",
      sub: "Multi-stage machine polishing & swirl removal for tank and fairings.",
      price: 899,
      points: [
        "Safe surface prep & trim masking",
        "Dual-pass machine polishing + light rubbing",
        "High-gloss clear-coat finish & dust blow-out"
      ]
    },
    {
      id: "prog-2",
      tier: "02 / COMPLETE STUDIO",
      time: "3–4 HRS",
      name: "Deep Correction & Optics Spa",
      sub: "Heavy rubbing, headlamp clarity restoration, and slick Teflon shield.",
      price: 1599,
      points: [
        "Heavy rubbing for oxidation & sun haze",
        "Headlamp lens optical restoration",
        "Detail air-vacuum + Teflon hydrophobic coat"
      ]
    },
    {
      id: "prog-3",
      tier: "03 / MOLECULAR ARMOR",
      time: "FULL DAY",
      name: "9H Ceramic & Graphene Shield",
      sub: "Long-term UV, heat, and gloss armor built for daily Kolkata rides.",
      price: 2999,
      points: [
        "2-stage paint correction before bonding",
        "9H Ceramic + Graphene hydrophobic coating",
        "Optional self-healing PPF upgrade on tank"
      ]
    }
  ],
  hatch: [
    {
      id: "prog-1",
      tier: "01 / GLOSS REVIVAL",
      time: "3–4 HRS",
      name: "Signature Paint Correction",
      sub: "Removes swirl marks, dullness, and sun haze for deep mirror clarity.",
      price: 2299,
      points: [
        "Panel-by-panel paint audit & trim masking",
        "Multi-pass machine polishing & rubbing",
        "Deep wet-look clear-coat refinement"
      ]
    },
    {
      id: "prog-2",
      tier: "02 / COMPLETE STUDIO",
      time: "5–6 HRS",
      name: "Exterior, Cabin & Optics Spa",
      sub: "Complete exterior gloss, deep interior vacuum cleaning, and headlight clarity.",
      price: 3699,
      points: [
        "Machine polishing + heavy rubbing zones",
        "Deep interior & cabin vacuum restoration",
        "Headlight pair restoration + Teflon coat"
      ]
    },
    {
      id: "prog-3",
      tier: "03 / MOLECULAR ARMOR",
      time: "1–2 DAYS",
      name: "9H Ceramic & Graphene Armor",
      sub: "Showroom-grade ceramic + graphene bonding against heat, rain & stains.",
      price: 8499,
      points: [
        "Multi-stage swirl & oxidation correction",
        "9H Ceramic + Graphene high-gloss shield",
        "Self-healing PPF available on request"
      ]
    }
  ],
  sedan: [
    {
      id: "prog-1",
      tier: "01 / GLOSS REVIVAL",
      time: "4–5 HRS",
      name: "Signature Paint Correction",
      sub: "Precision machine polishing tailored for long sedan body lines.",
      price: 2699,
      points: [
        "Calibrated clear-coat safe pad selection",
        "Multi-stage polishing & rubbing refinement",
        "Zero-swirl optical reflection check"
      ]
    },
    {
      id: "prog-2",
      tier: "02 / COMPLETE STUDIO",
      time: "6–7 HRS",
      name: "Exterior, Cabin & Optics Spa",
      sub: "Full exterior correction paired with deep cabin vacuuming & headlight clarity.",
      price: 4299,
      points: [
        "Full-body machine polishing & heavy rubbing",
        "Deep seat, carpet & dashboard vacuum spa",
        "Headlight pair clarity + Teflon seal"
      ]
    },
    {
      id: "prog-3",
      tier: "03 / MOLECULAR ARMOR",
      time: "1–2 DAYS",
      name: "9H Ceramic & Graphene Armor",
      sub: "Multi-layer hydrophobic barrier for deep wet reflection and UV defense.",
      price: 9999,
      points: [
        "Full paint correction prior to coating",
        "9H Ceramic & Graphene chemical-resistant coat",
        "Optional Paint Protection Film (PPF)"
      ]
    }
  ],
  suv: [
    {
      id: "prog-1",
      tier: "01 / GLOSS REVIVAL",
      time: "5–6 HRS",
      name: "Signature Paint Correction",
      sub: "Full-size SUV machine polishing for deep, crisp clear-coat gloss.",
      price: 3199,
      points: [
        "Large-panel swirl & hard-water mark removal",
        "Multi-stage machine polishing & compounding",
        "Trim-safe masking & optical inspection"
      ]
    },
    {
      id: "prog-2",
      tier: "02 / COMPLETE STUDIO",
      time: "7–8 HRS",
      name: "Exterior, 3-Row Cabin & Optics",
      sub: "Complete SUV exterior polish, 3-row vacuum spa, and headlight restoration.",
      price: 4999,
      points: [
        "Heavy rubbing + mirror-finish machine polish",
        "Full 3-row interior & floor vacuum detailing",
        "Headlight pair restoration + Teflon shield"
      ]
    },
    {
      id: "prog-3",
      tier: "03 / MOLECULAR ARMOR",
      time: "2 DAYS",
      name: "9H Ceramic & Graphene Armor",
      sub: "Heavy-duty protection built for city traffic, highway grit & monsoon.",
      price: 11999,
      points: [
        "Complete paint correction before coating",
        "High-solids 9H Ceramic + Graphene shield",
        "Full-body or high-impact PPF upgrades"
      ]
    }
  ]
};

const ALACARTE = {
  bike: [
    { id: "pol", name: "Tank & Fairing Machine Polishing", price: 399, desc: "Removes light swirls and restores factory paint depth." },
    { id: "rub", name: "Heavy Rubbing & Compounding", price: 599, desc: "Clears oxidation, sun dullness, and minor surface scuffs." },
    { id: "vac", name: "Detail Vacuum & Air Clean", price: 249, desc: "Removes trapped dust from seat seams, panels, and crevices." },
    { id: "hl", name: "Headlight Restoration", price: 349, desc: "Restores hazy or yellowed headlamp lens clarity." },
    { id: "tef", name: "Teflon Coating", price: 699, desc: "Slick protective coat that resists dust and grime." },
    { id: "cer", name: "9H Ceramic & Graphene Coating", price: 2499, desc: "High-gloss hydrophobic and UV barrier." },
    { id: "ppf", name: "Paint Protection Film (PPF)", price: 5999, desc: "Self-healing film for tank and high-impact painted panels." }
  ],
  hatch: [
    { id: "pol", name: "Car Machine Polishing", price: 1499, desc: "Multi-pass machine polish for deep, swirl-free gloss." },
    { id: "rub", name: "Heavy Rubbing Compounding", price: 1999, desc: "Intensive rubbing for oxidized paint and stubborn surface marks." },
    { id: "vac", name: "Car Interior & Vacuum Cleaning", price: 1199, desc: "Deep vacuuming across seats, carpets, mats, and cabin trim." },
    { id: "hl", name: "Headlight Restoration (Pair)", price: 799, desc: "Clears cloudy or oxidized lenses for brighter night beams." },
    { id: "tef", name: "Teflon Coating", price: 1799, desc: "Protective slick finish with water-beading shine." },
    { id: "cer", name: "9H Ceramic & Graphene Coating", price: 7999, desc: "Durable ceramic + graphene protection against UV and heat." },
    { id: "ppf", name: "Paint Protection Film (PPF)", price: 34999, desc: "Self-healing film shield against rock chips and scratches." }
  ],
  sedan: [
    { id: "pol", name: "Car Machine Polishing", price: 1799, desc: "Full-body machine polish for rich, mirror-like depth." },
    { id: "rub", name: "Heavy Rubbing Compounding", price: 2399, desc: "Heavy compounding to eliminate dullness and etching." },
    { id: "vac", name: "Car Interior & Vacuum Cleaning", price: 1399, desc: "Thorough front-to-rear cabin vacuum and interior detailing." },
    { id: "hl", name: "Headlight Restoration (Pair)", price: 899, desc: "Polishes and seals foggy headlights for crisp visibility." },
    { id: "tef", name: "Teflon Coating", price: 2099, desc: "Durable polymer slick coat for easier upkeep." },
    { id: "cer", name: "9H Ceramic & Graphene Coating", price: 9499, desc: "Multi-layer ceramic & graphene shield for wet-look gloss." },
    { id: "ppf", name: "Paint Protection Film (PPF)", price: 39999, desc: "High-grade PPF protection across painted sedan bodywork." }
  ],
  suv: [
    { id: "pol", name: "Car Machine Polishing", price: 2199, desc: "Complete machine polishing across large SUV panels." },
    { id: "rub", name: "Heavy Rubbing Compounding", price: 2799, desc: "Heavy rubbing treatment for sun-worn paint and defects." },
    { id: "vac", name: "Car Interior & Vacuum Cleaning (3-Row)", price: 1699, desc: "Deep multi-row vacuuming and complete cabin detailing." },
    { id: "hl", name: "Headlight Restoration (Pair)", price: 999, desc: "Restores optical clarity on large SUV headlight housings." },
    { id: "tef", name: "Teflon Coating", price: 2499, desc: "Protective Teflon barrier for daily dust and rain." },
    { id: "cer", name: "9H Ceramic & Graphene Coating", price: 11499, desc: "Heavy-duty ceramic & graphene armor for deep gloss." },
    { id: "ppf", name: "Paint Protection Film (PPF)", price: 46999, desc: "Full-scale PPF defense against chips and road wear." }
  ]
};

const VEH_LABELS = { bike: "Bike", hatch: "Hatchback", sedan: "Sedan", suv: "SUV" };
let activeVeh = "bike";
const selected = new Set();

const progGridEl = document.getElementById("programGrid");
const alacarteListEl = document.getElementById("alacarteList");
const drawerToggleEl = document.getElementById("drawerToggle");
const drawerArrowEl = document.getElementById("drawerArrow");
const qMetaEl = document.getElementById("qMeta");
const qTotalEl = document.getElementById("qTotal");
const qBookEl = document.getElementById("qBook");

function inr(num) {
  return "₹" + Number(num).toLocaleString("en-IN");
}

function getAllCurrentItems() {
  return [...(PROGRAMS[activeVeh] || []), ...(ALACARTE[activeVeh] || [])];
}

function renderAll() {
  const progs = PROGRAMS[activeVeh] || PROGRAMS.bike;
  progGridEl.innerHTML = progs
    .map((p) => {
      const isPicked = selected.has(p.id);
      return `
        <article class="p-card ${isPicked ? "picked" : ""}" onclick="togglePick('${p.id}')">
          <div>
            <div class="p-head">
              <span class="p-tier">${p.tier}</span>
              <span class="p-time">${p.time}</span>
            </div>
            <h3>${p.name}</h3>
            <p class="p-sub">${p.sub}</p>
            <ul class="p-list">
              ${p.points.map((pt) => `<li>${pt}</li>`).join("")}
            </ul>
          </div>
          <div class="p-foot">
            <span class="p-price">${inr(p.price)}</span>
            <span class="p-status">${isPicked ? "Selected ✓" : "Select"}</span>
          </div>
        </article>
      `;
    })
    .join("");

  const singles = ALACARTE[activeVeh] || ALACARTE.bike;
  alacarteListEl.innerHTML = singles
    .map((item) => {
      const isPicked = selected.has(item.id);
      return `
        <div class="a-row ${isPicked ? "picked" : ""}" onclick="togglePick('${item.id}')">
          <div class="a-info">
            <h4>${item.name}</h4>
            <p>${item.desc}</p>
          </div>
          <div class="a-right">
            <span class="a-price">${inr(item.price)}</span>
            <span class="a-btn">${isPicked ? "Added ✓" : "+ Add"}</span>
          </div>
        </div>
      `;
    })
    .join("");

  updateDock();
}

function updateDock() {
  const chosen = getAllCurrentItems().filter((i) => selected.has(i.id));
  const total = chosen.reduce((sum, i) => sum + i.price, 0);
  qMetaEl.textContent = `${VEH_LABELS[activeVeh]} • ${chosen.length} selected`;
  qTotalEl.textContent = chosen.length ? `Est. ${inr(total)}` : "Select a program above";
}

window.togglePick = function (id) {
  if (selected.has(id)) selected.delete(id);
  else selected.add(id);
  renderAll();
};

document.querySelectorAll(".seg-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".seg-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    activeVeh = btn.dataset.veh;
    renderAll();
  });
});

if (drawerToggleEl && alacarteListEl) {
  drawerToggleEl.addEventListener("click", () => {
    const isHidden = alacarteListEl.hidden;
    alacarteListEl.hidden = !isHidden;
    if (drawerArrowEl) drawerArrowEl.textContent = isHidden ? "CLOSE ↑" : "OPEN ↓";
    if (window.ScrollTrigger) ScrollTrigger.refresh();
  });
}

if (qBookEl) {
  qBookEl.addEventListener("click", () => {
    const chosen = getAllCurrentItems().filter((i) => selected.has(i.id));
    const total = chosen.reduce((sum, i) => sum + i.price, 0);
    const text = chosen.length
      ? `Hi Drive & Shine, Vehicle: ${VEH_LABELS[activeVeh]}. Selected: ${chosen.map((c) => c.name).join(", ")} (Est. ${inr(total)}). Please confirm available bay slot.`
      : `Hi Drive & Shine, I want to book a bay slot for my ${VEH_LABELS[activeVeh]}.`;
    window.open("https://wa.me/916292070697?text=" + encodeURIComponent(text), "_blank");
  });
}

/* 1:1 GPU clip-path Optical Lens */
const baStage = document.getElementById("baStage");
const baBeforeLayer = document.getElementById("baBeforeLayer");
const baLine = document.getElementById("baLine");
const baSlider = document.getElementById("baSlider");
let lensPct = 50;

function setLens(pct) {
  lensPct = Math.min(95, Math.max(5, Number(pct)));
  const clipRight = (100 - lensPct).toFixed(2) + "%";
  if (baBeforeLayer) {
    baBeforeLayer.style.clipPath = `inset(0 ${clipRight} 0 0)`;
    baBeforeLayer.style.webkitClipPath = `inset(0 ${clipRight} 0 0)`;
  }
  if (baLine) baLine.style.left = lensPct + "%";
  if (baSlider) baSlider.value = lensPct;
}

window.jumpSlider = function (targetPct) {
  if (window.gsap) {
    const state = { val: lensPct };
    gsap.to(state, {
      val: targetPct,
      duration: 0.45,
      ease: "power2.out",
      onUpdate: () => setLens(state.val)
    });
  } else {
    setLens(targetPct);
  }
};

function pointerToLens(e) {
  if (!baStage) return;
  const rect = baStage.getBoundingClientRect();
  setLens(((e.clientX - rect.left) / rect.width) * 100);
}

if (baSlider) {
  baSlider.addEventListener("input", (e) => setLens(e.target.value));
}
if (baStage) {
  baStage.addEventListener("pointerdown", (e) => pointerToLens(e));
  baStage.addEventListener("pointermove", (e) => {
    if (e.buttons === 1 || e.pointerType === "touch") pointerToLens(e);
  });
}

setLens(50);
renderAll();

/* Lenis Smooth Scroll + GSAP Choreography */
let lenis = null;
if (window.Lenis) {
  lenis = new Lenis({ duration: 1.05, smoothWheel: true, touchMultiplier: 1.4 });
  if (window.gsap && window.ScrollTrigger) {
    lenis.on("scroll", ScrollTrigger.update);
    gsap.ticker.add((time) => lenis.raf(time * 1000));
    gsap.ticker.lagSmoothing(0);
  } else {
    function raf(time) {
      lenis.raf(time);
      requestAnimationFrame(raf);
    }
    requestAnimationFrame(raf);
  }

  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener("click", (e) => {
      const target = document.querySelector(anchor.getAttribute("href"));
      if (target) {
        e.preventDefault();
        lenis.scrollTo(target, { offset: -70 });
      }
    });
  });
}

if (window.gsap && window.ScrollTrigger) {
  gsap.registerPlugin(ScrollTrigger);

  gsap.from(".gs-in", {
    y: 22,
    opacity: 0,
    duration: 0.78,
    stagger: 0.09,
    ease: "power3.out",
    clearProps: "transform"
  });

  gsap.to(".hero-img", {
    yPercent: 12,
    ease: "none",
    scrollTrigger: {
      trigger: ".hero",
      start: "top top",
      end: "bottom top",
      scrub: true
    }
  });

  gsap.utils.toArray(".gs-up").forEach((el) => {
    gsap.from(el, {
      y: 24,
      opacity: 0,
      duration: 0.68,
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
