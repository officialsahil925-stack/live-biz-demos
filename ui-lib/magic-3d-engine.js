/* Magic 3D Detailing Stage + Connected Story Chain + 10 Motion Physics + 8 UI Styles v2.0 */
const ENGINE_CSS = `
html { background: #040508; }
body { background: transparent !important; position: relative; }
.m-canvas-wrap { position: fixed; inset: 0; z-index: 0; pointer-events: none; }
.m-page-layer { position: relative; z-index: 2; }
#m-hero-3d { position: relative; width: 100%; height: 235px; border-radius: 18px; overflow: hidden; border: 1px solid rgba(212,175,106,.35); background: radial-gradient(circle at 50% 45%, rgba(212,175,106,.18), rgba(4,5,8,.92) 72%); }
#m-hero-3d canvas { width: 100% !important; height: 100% !important; display: block; }
.m-3d-hud { position: absolute; left: 12px; right: 12px; bottom: 10px; display: flex; justify-content: space-between; align-items: center; pointer-events: none; font-size: 10px; font-weight: 800; letter-spacing: .14em; color: #f8fafc; text-transform: uppercase; }
.m-3d-pill { background: rgba(4,5,8,.76); border: 1px solid rgba(212,175,106,.45); color: #d4af6a; padding: 4px 9px; border-radius: 99px; backdrop-filter: blur(8px); }

/* Continuous Story Chain Spine (Connects Every Section Top to Bottom) */
.story-chain { position: relative; padding-left: 24px; }
.chain-rail { position: absolute; left: 8px; top: 10px; bottom: 10px; width: 2.5px; background: rgba(255,255,255,.12); border-radius: 99px; }
.chain-fill { width: 100%; height: 0%; background: linear-gradient(180deg, #d4af6a, #38bdf8, #f59e0b); border-radius: 99px; box-shadow: 0 0 14px rgba(212,175,106,.75); }
.chain-sec { position: relative; margin-top: 26px; }
.chain-node { position: absolute; left: -21px; top: 14px; width: 13px; height: 13px; border-radius: 50%; background: #040508; border: 2.5px solid rgba(255,255,255,.3); transition: all .35s cubic-bezier(.34,1.56,.64,1); z-index: 4; }
.chain-sec.lit .chain-node { background: #d4af6a; border-color: #fff; transform: scale(1.28); box-shadow: 0 0 18px #d4af6a; }

/* 10 Motion Physics: Squash & Stretch, Anticipation, Arcs, Follow-Through, Staging, Pop */
@keyframes m-squash-pop { 0%{transform:scale(1.07,.89) translateY(2px)} 52%{transform:scale(.95,1.06) translateY(-2px)} 80%{transform:scale(1.02,.99)} 100%{transform:scale(1,1)} }
@keyframes m-price-pop { 0%{transform:scale(.85)} 55%{transform:scale(1.16)} 100%{transform:scale(1)} }
.m-pop { animation: m-price-pop 340ms cubic-bezier(.34,1.56,.64,1); }
.m-squash:active { transform: scale(1.06,.90) translateY(2px) !important; transition: transform 85ms ease-out !important; }
.m-squash.m-rebound { animation: m-squash-pop 340ms cubic-bezier(.22,1,.36,1); }
.m-arc-in { opacity: 0; transform: translate(-12px, 26px) rotate(-1.2deg) scale(.96); filter: blur(6px); transition: opacity .6s cubic-bezier(.22,1,.36,1), transform .65s cubic-bezier(.22,1,.36,1), filter .55s ease; }
.m-arc-in.in { opacity: 1; transform: none; filter: blur(0); }
.m-arc-in .m-follow { opacity: 0; transform: translateY(10px); transition: opacity .45s ease 120ms, transform .5s cubic-bezier(.34,1.56,.64,1) 120ms; }
.m-arc-in.in .m-follow { opacity: 1; transform: none; }
.m-stage-group:has(.m-focus:hover) .m-focus:not(:hover) { opacity: .72; transition: opacity .22s ease; }
.m-spark { position: fixed; width: 6px; height: 6px; border-radius: 50%; pointer-events: none; z-index: 9999; background: var(--m-accent,#d4af6a); box-shadow: 0 0 10px var(--m-accent,#d4af6a); }

/* 8 UI Style Presets */
body[data-ui-style="liquid-glass"] .m-card { background: linear-gradient(135deg,rgba(255,255,255,.14),rgba(255,255,255,.04)); backdrop-filter: blur(24px) saturate(180%); -webkit-backdrop-filter: blur(24px) saturate(180%); border: 1px solid rgba(255,255,255,.26); box-shadow: inset 0 1px 1px rgba(255,255,255,.4), 0 16px 38px rgba(0,0,0,.45); border-radius: 22px; }
body[data-ui-style="glassmorphism"] .m-card { background: rgba(15,23,42,.56); backdrop-filter: blur(16px); border: 1px solid rgba(148,163,184,.28); border-radius: 20px; }
body[data-ui-style="bento"] .m-card { background: rgba(11,15,25,.82); backdrop-filter: blur(12px); border: 1px solid rgba(255,255,255,.14); border-radius: 20px; }
body[data-ui-style="claymorphism"] .m-card { background: linear-gradient(145deg,#1d2538,#111624); border: 1px solid rgba(255,255,255,.12); border-radius: 28px; box-shadow: 0 16px 26px rgba(0,0,0,.45), inset 0 -6px 12px rgba(0,0,0,.45), inset 0 6px 12px rgba(255,255,255,.14); }
body[data-ui-style="neumorphism"] { --m-ink: #0f172a; --m-muted: #475569; }
body[data-ui-style="neumorphism"] .m-canvas-wrap { background: #e8edf3 !important; }
body[data-ui-style="neumorphism"] .m-card { background: #e8edf3; border: 1px solid rgba(255,255,255,.7); border-radius: 22px; box-shadow: 8px 8px 16px #c5ccd6, -8px -8px 16px #fff; color: #0f172a; }
body[data-ui-style="brutalism"] { --m-ink: #09090b; --m-muted: #27272a; --m-accent: #facc15; }
body[data-ui-style="brutalism"] .m-canvas-wrap { background: #fef08a !important; }
body[data-ui-style="brutalism"] .m-card { background: #fff; border: 3px solid #09090b; border-radius: 0; box-shadow: 6px 6px 0 #09090b; color: #09090b; }
body[data-ui-style="minimalism"] { --m-ink: #0f172a; --m-muted: #57534e; }
body[data-ui-style="minimalism"] .m-canvas-wrap { background: #fafaf9 !important; }
body[data-ui-style="minimalism"] .m-card { background: #fff; border: 1px solid #e7e5e4; border-radius: 14px; color: #0f172a; }
body[data-ui-style="skeuomorphism"] .m-card { background: linear-gradient(180deg,#202736,#121620); border: 1px solid #394459; border-radius: 16px; box-shadow: inset 0 1px 0 rgba(255,255,255,.24), inset 0 -3px 5px rgba(0,0,0,.6), 0 8px 18px rgba(0,0,0,.5); }
`;

function injectCSS() {
  if (document.getElementById("magic-v2-css")) return;
  const s = document.createElement("style");
  s.id = "magic-v2-css"; s.textContent = ENGINE_CSS;
  document.head.appendChild(s);
}

function sparks(x, y) {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  for (let i = 0; i < 8; i++) {
    const p = document.createElement("span"); p.className = "m-spark";
    p.style.left = x + "px"; p.style.top = y + "px"; document.body.appendChild(p);
    const a = (Math.PI * 2 * i) / 8 + Math.random() * 0.3, d = 24 + Math.random() * 26;
    p.animate([{ transform: "translate(-50%,-50%) scale(1)", opacity: 1 },
      { transform: `translate(calc(-50% + ${Math.cos(a)*d}px), calc(-50% + ${Math.sin(a)*d - 10}px)) scale(.1)`, opacity: 0 }],
      { duration: 420, easing: "cubic-bezier(.16,1,.3,1)" }).onfinish = () => p.remove();
  }
}

function bindPhysicsAndChain() {
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) e.target.classList.add("in"); }), { threshold: 0.08 });
  document.querySelectorAll(".m-blur-in, .m-arc-in").forEach(el => io.observe(el));

  document.addEventListener("pointermove", e => {
    const c = e.target.closest(".m-spot"); if (!c) return;
    const r = c.getBoundingClientRect();
    c.style.setProperty("--mx", (e.clientX - r.left) + "px");
    c.style.setProperty("--my", (e.clientY - r.top) + "px");
  }, { passive: true });

  document.addEventListener("pointerup", e => {
    const el = e.target.closest(".m-squash"); if (!el) return;
    el.classList.remove("m-rebound"); void el.offsetWidth; el.classList.add("m-rebound");
    sparks(e.clientX, e.clientY);
  });

  const updateChain = () => {
    const wrap = document.getElementById("story-chain"), fill = document.getElementById("chain-fill");
    const vh = window.innerHeight;
    if (wrap && fill) {
      const r = wrap.getBoundingClientRect();
      const prog = Math.max(0, Math.min(1, (vh * 0.62 - r.top) / Math.max(1, r.height)));
      fill.style.height = (prog * 100).toFixed(1) + "%";
    }
    document.querySelectorAll(".chain-sec").forEach(sec => {
      sec.classList.toggle("lit", sec.getBoundingClientRect().top < vh * 0.68);
    });
  };
  window.addEventListener("scroll", updateChain, { passive: true });
  updateChain();
}

function fallbackCanvas3D(host, accent) {
  const cv = document.createElement("canvas"); host.prepend(cv);
  const ctx = cv.getContext("2d"); let t = 0;
  const resize = () => { cv.width = host.clientWidth * 1.5; cv.height = host.clientHeight * 1.5; };
  resize(); window.addEventListener("resize", resize);
  const draw = () => {
    if (!document.hidden) {
      t += 0.02; const w = cv.width, h = cv.height, cx = w / 2, cy = h / 2;
      ctx.clearRect(0, 0, w, h);
      for (let i = 0; i < 6; i++) {
        const z = ((t + i * 0.4) % 2.4) / 2.4, rx = (0.2 + z * 0.9) * w * 0.48, ry = rx * 0.45;
        ctx.strokeStyle = i % 2 ? `rgba(56,189,248,${(1 - z) * 0.7})` : `rgba(212,175,106,${(1 - z) * 0.85})`;
        ctx.lineWidth = 2.5; ctx.beginPath(); ctx.ellipse(cx, cy, rx, ry, Math.sin(t * 0.4) * 0.12, 0, Math.PI * 2); ctx.stroke();
      }
      const g = ctx.createRadialGradient(cx - 25, cy - 25, 10, cx, cy, 78);
      g.addColorStop(0, "#fff"); g.addColorStop(0.28, accent); g.addColorStop(1, "#0b1120");
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy + Math.sin(t * 2) * 8, 68, 0, Math.PI * 2); ctx.fill();
    }
    requestAnimationFrame(draw);
  };
  draw();
}

async function initHero3D() {
  const host = document.getElementById("m-hero-3d");
  if (!host) return;
  const accent = host.dataset.accent || "#d4af6a";
  try {
    const THREE = await import("https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js");
    const w = host.clientWidth || 340, h = host.clientHeight || 235;
    const scene = new THREE.Scene();
    const cam = new THREE.PerspectiveCamera(44, w / h, 0.1, 60);
    cam.position.set(0, 0.55, 5.2);
    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true, powerPreference: "high-performance" });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
    renderer.setSize(w, h);
    host.prepend(renderer.domElement);

    const rig = new THREE.Group();
    // Sculpted 9H Clear-Coat Gloss Core + Dual LED Detailing Bay Rings
    const core = new THREE.Mesh(
      new THREE.IcosahedronGeometry(1.05, 3),
      new THREE.MeshPhysicalMaterial({ color: 0x1e293b, emissive: 0x111827, metalness: 0.38, roughness: 0.1, clearcoat: 1.0, clearcoatRoughness: 0.04 })
    );
    const wire = new THREE.Mesh(
      new THREE.IcosahedronGeometry(1.16, 1),
      new THREE.MeshBasicMaterial({ color: accent, wireframe: true, transparent: true, opacity: 0.32 })
    );
    const ring1 = new THREE.Mesh(new THREE.TorusGeometry(1.75, 0.032, 16, 80), new THREE.MeshBasicMaterial({ color: accent }));
    const ring2 = new THREE.Mesh(new THREE.TorusGeometry(2.15, 0.022, 16, 80), new THREE.MeshBasicMaterial({ color: 0x38bdf8 }));
    ring1.rotation.x = Math.PI * 0.42; ring2.rotation.x = -Math.PI * 0.34; ring2.rotation.y = 0.5;
    rig.add(core, wire, ring1, ring2);
    scene.add(rig);

    // 4 Glowing Studio Detailing Light-Tunnel Arches
    const arches = [];
    for (let i = 0; i < 4; i++) {
      const arch = new THREE.Mesh(new THREE.TorusGeometry(2.8, 0.02, 8, 48, Math.PI), new THREE.MeshBasicMaterial({ color: i % 2 ? 0x38bdf8 : accent, transparent: true, opacity: 0.48 }));
      arch.position.set(0, -1.1, -i * 2.2); scene.add(arch); arches.push(arch);
    }

    const l1 = new THREE.DirectionalLight(0xffffff, 2.8); l1.position.set(4, 6, 5);
    const l2 = new THREE.PointLight(accent, 12, 18); l2.position.set(-4, 2, 4);
    const l3 = new THREE.PointLight(0x38bdf8, 10, 18); l3.position.set(4, -2, 3);
    scene.add(l1, l2, l3, new THREE.HemisphereLight(0xf8fafc, 0x0b0f19, 1.4));

    let tx = 0, ty = 0, sp = 0, cs = 0;
    host.addEventListener("pointermove", e => {
      const r = host.getBoundingClientRect();
      tx = ((e.clientX - r.left) / r.width - 0.5) * 1.4;
      ty = ((e.clientY - r.top) / r.height - 0.5) * 0.9;
    }, { passive: true });
    window.addEventListener("scroll", () => {
      const d = document.documentElement;
      sp = d.scrollTop / Math.max(1, d.scrollHeight - d.clientHeight);
    }, { passive: true });
    window.addEventListener("resize", () => {
      const nw = host.clientWidth || 340, nh = host.clientHeight || 235;
      cam.aspect = nw / nh; cam.updateProjectionMatrix(); renderer.setSize(nw, nh);
    });

    const clk = new THREE.Clock();
    const tick = () => {
      requestAnimationFrame(tick);
      if (document.hidden) return;
      const t = clk.getElapsedTime();
      cs += (sp - cs) * 0.08;
      rig.rotation.y = t * 0.48 + tx + cs * 3.2;
      rig.rotation.x = Math.sin(t * 0.6) * 0.18 + ty + cs * 1.1;
      ring1.rotation.z = t * 0.6; ring2.rotation.z = -t * 0.45;
      arches.forEach(a => { a.position.z += 0.035; if (a.position.z > 2.5) a.position.z = -6.3; });
      cam.position.z = 5.2 - cs * 1.3;
      cam.lookAt(0, 0, 0);
      renderer.render(scene, cam);
    };
    tick();
  } catch (e) {
    fallbackCanvas3D(host, accent);
  }
}

export function bootMagicEngine() {
  injectCSS();
  bindPhysicsAndChain();
  initHero3D();
}
bootMagicEngine();
