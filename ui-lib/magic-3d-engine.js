/* Magic 3D WebGL + 10-Principle Motion Physics + 8 UI Styles Engine v1.0 */
const MOTION_AND_STYLES_CSS = `
/* 10 Motion Principles: Squash & Stretch, Anticipation, Arcs, Follow-Through, Staging, Exaggerated Pop */
@keyframes m-squash-pop {
  0% { transform: scale(1.07, 0.89) translateY(2px); }
  52% { transform: scale(0.95, 1.06) translateY(-2px); }
  80% { transform: scale(1.02, 0.99); }
  100% { transform: scale(1, 1); }
}
@keyframes m-price-pop {
  0% { transform: scale(0.86); }
  55% { transform: scale(1.13); }
  100% { transform: scale(1); }
}
.m-pop { animation: m-price-pop 320ms cubic-bezier(0.34, 1.56, 0.64, 1); }
.m-squash:active { transform: scale(1.06, 0.90) translateY(2px) !important; transition: transform 90ms ease-out !important; }
.m-squash.m-rebound { animation: m-squash-pop 340ms cubic-bezier(0.22, 1, 0.36, 1); }
.m-arc-in { opacity: 0; transform: translate(-14px, 28px) rotate(-1.4deg) scale(0.96); filter: blur(8px); transition: opacity 620ms cubic-bezier(0.22, 1, 0.36, 1), transform 680ms cubic-bezier(0.22, 1, 0.36, 1), filter 620ms ease; }
.m-arc-in.in { opacity: 1; transform: none; filter: blur(0); }
.m-arc-in .m-follow { opacity: 0; transform: translateY(10px); transition: opacity 460ms ease 110ms, transform 520ms cubic-bezier(0.34, 1.56, 0.64, 1) 110ms; }
.m-arc-in.in .m-follow { opacity: 1; transform: none; }
.m-stage-group:has(.m-focus:hover) .m-focus:not(:hover) { opacity: 0.72; filter: saturate(0.85); transition: opacity 220ms ease, filter 220ms ease; }
.m-spark { position: fixed; width: 6px; height: 6px; border-radius: 50%; pointer-events: none; z-index: 9999; background: var(--m-accent, #d4af6a); box-shadow: 0 0 10px var(--m-accent, #d4af6a); }

/* 8 UI Style Presets (Switchable via body[data-ui-style="..."]) */
body[data-ui-style="liquid-glass"] .m-card { background: linear-gradient(135deg, rgba(255,255,255,0.13), rgba(255,255,255,0.03)); backdrop-filter: blur(28px) saturate(190%); -webkit-backdrop-filter: blur(28px) saturate(190%); border: 1px solid rgba(255,255,255,0.26); box-shadow: inset 0 1px 1px rgba(255,255,255,0.42), 0 18px 42px rgba(0,0,0,0.45); border-radius: 24px; }
body[data-ui-style="glassmorphism"] .m-card { background: rgba(15, 23, 42, 0.52); backdrop-filter: blur(18px) saturate(150%); border: 1px solid rgba(148, 163, 184, 0.24); box-shadow: 0 12px 32px rgba(0,0,0,0.38); border-radius: 20px; }
body[data-ui-style="neumorphism"] { --m-bg: #e8edf3; --m-ink: #0f172a; --m-muted: #475569; }
body[data-ui-style="neumorphism"] .m-card { background: #e8edf3; border: 1px solid rgba(255,255,255,0.65); border-radius: 22px; box-shadow: 9px 9px 18px #c5ccd6, -9px -9px 18px #ffffff; color: #0f172a; }
body[data-ui-style="claymorphism"] .m-card { background: linear-gradient(145deg, #1b2234, #111624); border: 1px solid rgba(255,255,255,0.12); border-radius: 28px; box-shadow: 0 16px 28px rgba(0,0,0,0.45), inset 0 -6px 12px rgba(0,0,0,0.45), inset 0 6px 12px rgba(255,255,255,0.12); }
body[data-ui-style="bento"] .m-card { background: #0c101a; border: 1px solid rgba(255,255,255,0.12); border-radius: 20px; box-shadow: 0 4px 20px rgba(0,0,0,0.3); }
body[data-ui-style="brutalism"] { --m-bg: #fef9c3; --m-ink: #09090b; --m-muted: #27272a; --m-accent: #facc15; }
body[data-ui-style="brutalism"] .m-card { background: #ffffff; border: 3px solid #09090b; border-radius: 0; box-shadow: 6px 6px 0 #09090b; color: #09090b; }
body[data-ui-style="minimalism"] { --m-bg: #fafaf9; --m-ink: #0f172a; --m-muted: #57534e; }
body[data-ui-style="minimalism"] .m-card { background: #ffffff; border: 1px solid #e7e5e4; border-radius: 14px; box-shadow: none; color: #0f172a; }
body[data-ui-style="skeuomorphism"] .m-card { background: linear-gradient(180deg, #1e2430, #12161f); border: 1px solid #333c4d; border-radius: 16px; box-shadow: inset 0 1px 0 rgba(255,255,255,0.22), inset 0 -2px 4px rgba(0,0,0,0.6), 0 8px 18px rgba(0,0,0,0.5); }
`;

function injectStyles() {
  if (document.getElementById("magic-physics-css")) return;
  const st = document.createElement("style");
  st.id = "magic-physics-css";
  st.textContent = MOTION_AND_STYLES_CSS;
  document.head.appendChild(st);
}

function spawnSparks(x, y, color) {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  for (let i = 0; i < 7; i++) {
    const d = document.createElement("span");
    d.className = "m-spark";
    if (color) d.style.background = color;
    d.style.left = x + "px";
    d.style.top = y + "px";
    document.body.appendChild(d);
    const ang = (Math.PI * 2 * i) / 7 + Math.random() * 0.4;
    const dist = 22 + Math.random() * 26;
    const dx = Math.cos(ang) * dist, dy = Math.sin(ang) * dist - 10;
    d.animate([
      { transform: "translate(-50%,-50%) scale(1)", opacity: 1 },
      { transform: `translate(calc(-50% + ${dx}px), calc(-50% + ${dy}px)) scale(0.1)`, opacity: 0 }
    ], { duration: 420, easing: "cubic-bezier(0.16, 1, 0.3, 1)" }).onfinish = () => d.remove();
  }
}

function bindMotionPhysics() {
  const io = new IntersectionObserver(entries => {
    entries.forEach(e => { if (e.isIntersecting) e.target.classList.add("in"); });
  }, { threshold: 0.08 });
  document.querySelectorAll(".m-blur-in, .m-arc-in").forEach(el => io.observe(el));

  document.addEventListener("pointermove", e => {
    const card = e.target.closest(".m-spot");
    if (!card) return;
    const r = card.getBoundingClientRect();
    card.style.setProperty("--mx", (e.clientX - r.left) + "px");
    card.style.setProperty("--my", (e.clientY - r.top) + "px");
  }, { passive: true });

  document.addEventListener("pointerup", e => {
    const el = e.target.closest(".m-squash");
    if (!el) return;
    el.classList.remove("m-rebound");
    void el.offsetWidth;
    el.classList.add("m-rebound");
    spawnSparks(e.clientX, e.clientY);
  });
}

async function initWebGLStage() {
  const host = document.getElementById("m-3d-canvas");
  if (!host || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  try {
    const THREE = await import("https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js");
    const themeColor = host.dataset.accent || "#d4af6a";
    const scene = new THREE.Scene();
    const cam = new THREE.PerspectiveCamera(46, window.innerWidth / window.innerHeight, 0.1, 100);
    cam.position.set(0, 0.2, 5.4);

    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true, powerPreference: "high-performance" });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
    renderer.setSize(window.innerWidth, window.innerHeight);
    host.appendChild(renderer.domElement);

    const group = new THREE.Group();
    const knot = new THREE.Mesh(
      new THREE.TorusKnotGeometry(1.08, 0.3, 110, 18),
      new THREE.MeshStandardMaterial({ color: 0x10131c, metalness: 0.92, roughness: 0.18 })
    );
    const halo = new THREE.Mesh(
      new THREE.TorusGeometry(1.95, 0.018, 16, 100),
      new THREE.MeshStandardMaterial({ color: themeColor, metalness: 0.85, roughness: 0.22, emissive: themeColor, emissiveIntensity: 0.35 })
    );
    halo.rotation.x = Math.PI * 0.36;
    group.add(knot, halo);
    scene.add(group);

    const pts = new Float32Array(160 * 3);
    for (let i = 0; i < pts.length; i++) pts[i] = (Math.random() - 0.5) * 14;
    const pGeo = new THREE.BufferGeometry();
    pGeo.setAttribute("position", new THREE.BufferAttribute(pts, 3));
    const stars = new THREE.Points(pGeo, new THREE.PointsMaterial({ color: themeColor, size: 0.032, transparent: true, opacity: 0.65 }));
    scene.add(stars);

    const keyL = new THREE.PointLight(themeColor, 18, 20); keyL.position.set(3.5, 3, 4);
    const rimL = new THREE.PointLight(0x38bdf8, 14, 20); rimL.position.set(-4, -2.5, 3);
    scene.add(keyL, rimL, new THREE.AmbientLight(0xffffff, 0.55));

    let tx = 0, ty = 0, scrollP = 0, curScroll = 0;
    window.addEventListener("pointermove", e => {
      tx = (e.clientX / window.innerWidth - 0.5) * 0.9;
      ty = (e.clientY / window.innerHeight - 0.5) * 0.6;
    }, { passive: true });
    window.addEventListener("scroll", () => {
      const h = document.documentElement;
      scrollP = h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight);
    }, { passive: true });
    window.addEventListener("resize", () => {
      cam.aspect = window.innerWidth / window.innerHeight;
      cam.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });

    const clock = new THREE.Clock();
    function loop() {
      requestAnimationFrame(loop);
      if (document.hidden) return;
      const t = clock.getElapsedTime();
      curScroll += (scrollP - curScroll) * 0.06; // Slow-in slow-out follow-through
      knot.rotation.x = t * 0.22 + curScroll * 2.4;
      knot.rotation.y = t * 0.32 + curScroll * 3.1;
      halo.rotation.z = -t * 0.25 + curScroll * 1.8;
      stars.rotation.y = t * 0.04;
      // Moving in arcs + scroll zoom
      cam.position.x += (Math.sin(curScroll * Math.PI) * 1.2 + tx - cam.position.x) * 0.05;
      cam.position.y += (Math.cos(curScroll * Math.PI) * 0.35 - ty - cam.position.y) * 0.05;
      cam.position.z += (5.4 - curScroll * 1.65 - cam.position.z) * 0.05;
      cam.lookAt(0, 0, 0);
      renderer.render(scene, cam);
    }
    loop();
  } catch (err) {
    console.warn("3D WebGL fallback active:", err);
  }
}

export function bootMagicEngine() {
  injectStyles();
  bindMotionPhysics();
  initWebGLStage();
}
bootMagicEngine();
