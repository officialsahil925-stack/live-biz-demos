/* Cinema FX v1.0: Smooth Loader, Cursor + Touch Halo, Magnetic Hover, 3D Tilt, Masked Reveal, Parallax & Micro-Interactions */
(() => {
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const css = `
  #cfx-loader{position:fixed;inset:0;z-index:9999;background:#040508;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:14px;transition:transform .78s cubic-bezier(.76,0,.24,1),opacity .5s ease}
  #cfx-loader.done{transform:translateY(-100%);pointer-events:none}
  .cfx-brand{font-family:var(--hf,Cinzel,serif);font-size:clamp(1.3rem,5vw,2.2rem);letter-spacing:.26em;color:#f8fafc;text-transform:uppercase}
  .cfx-track{width:min(240px,62vw);height:2px;background:rgba(255,255,255,.12);border-radius:99px;overflow:hidden}
  .cfx-fill{height:100%;width:0;background:linear-gradient(90deg,var(--ac,#d4af6a),var(--ac2,#38bdf8));transition:width .08s linear}
  .cfx-pct{font-size:11px;font-weight:800;letter-spacing:.22em;color:var(--ac,#d4af6a);font-family:Inter,sans-serif}
  .cfx-dot,.cfx-ring{display:none}
  @media (hover:hover) and (pointer:fine){
    body.cfx-cur,body.cfx-cur a,body.cfx-cur button{cursor:none}
    .cfx-dot{display:block;position:fixed;top:0;left:0;width:7px;height:7px;border-radius:50%;background:var(--ac,#d4af6a);pointer-events:none;z-index:9998;transform:translate(-50%,-50%)}
    .cfx-ring{display:grid;place-items:center;position:fixed;top:0;left:0;width:34px;height:34px;border-radius:50%;border:1.5px solid rgba(212,175,106,.75);pointer-events:none;z-index:9997;transform:translate(-50%,-50%);transition:width .22s cubic-bezier(.16,1,.3,1),height .22s,background .22s,border-color .22s;font-size:9px;font-weight:800;letter-spacing:.12em;color:#040508}
    .cfx-ring.act{width:54px;height:54px;background:rgba(212,175,106,.16);border-color:var(--ac,#d4af6a)}
    .cfx-ring.lbl{width:64px;height:64px;background:var(--ac,#d4af6a);border-color:var(--ac,#d4af6a)}
  }
  .cfx-tap{position:fixed;width:14px;height:14px;border-radius:50%;border:1.5px solid var(--ac,#d4af6a);pointer-events:none;z-index:9996;transform:translate(-50%,-50%)}
  .cfx-3d{position:relative;transform-style:preserve-3d;transition:transform .26s cubic-bezier(.16,1,.3,1),box-shadow .26s}
  .cfx-3d::after{content:"";position:absolute;inset:0;background:radial-gradient(260px circle at var(--cx,50%) var(--cy,50%),rgba(212,175,106,.18),transparent 68%);opacity:0;transition:opacity .25s;pointer-events:none;border-radius:inherit}
  .cfx-3d:hover::after{opacity:1}
  .cfx-rev{opacity:0;transform:translateY(26px) scale(.97);clip-path:inset(0 0 18% 0);filter:blur(5px);transition:opacity .7s cubic-bezier(.16,1,.3,1),transform .75s cubic-bezier(.16,1,.3,1),clip-path .75s cubic-bezier(.16,1,.3,1),filter .6s ease}
  .cfx-rev.show{opacity:1;transform:none;clip-path:inset(0 0 0 0);filter:blur(0)}
  .cfx-mag{transition:transform .22s cubic-bezier(.16,1,.3,1)}
  .cfx-pulse{animation:cfxP 2.6s ease-in-out infinite}
  @keyframes cfxP{0%,100%{box-shadow:0 0 0 0 rgba(212,175,106,.45)}60%{box-shadow:0 0 0 12px rgba(212,175,106,0)}}
  @keyframes cfxSquash{0%{transform:scale(1.06,.91)}55%{transform:scale(.96,1.05)}100%{transform:scale(1,1)}}
  .cfx-pop{animation:cfxSquash 320ms cubic-bezier(.22,1,.36,1)}
  `;
  const st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);

  /* 1. Smooth Cinema Loader (Guaranteed < 0.85s non-blocking lift) */
  const title = (document.title.split("—")[0] || "STUDIO").trim();
  const ld = document.createElement("div"); ld.id = "cfx-loader";
  ld.innerHTML = `<div class="cfx-brand">${title}</div><div class="cfx-track"><div class="cfx-fill" id="cfx-f"></div></div><div class="cfx-pct" id="cfx-p">0%</div>`;
  document.body.prepend(ld);
  let p = 0;
  const fill = document.getElementById("cfx-f"), pct = document.getElementById("cfx-p");
  const lift = () => { if (ld.classList.contains("done")) return; fill.style.width = "100%"; pct.textContent = "100%"; setTimeout(() => ld.classList.add("done"), 140); setTimeout(() => ld.remove(), 950); };
  const iv = setInterval(() => { p = Math.min(96, p + Math.floor(14 + Math.random() * 18)); fill.style.width = p + "%"; pct.textContent = p + "%"; if (p >= 96) { clearInterval(iv); lift(); } }, 65);
  window.addEventListener("load", () => { clearInterval(iv); lift(); });
  setTimeout(() => { clearInterval(iv); lift(); }, 850);

  /* 2. Custom Luxury Cursor (Desktop) + Touch Halo Ripple (Vivo V23 Mobile) */
  if (!reduced) {
    document.body.classList.add("cfx-cur");
    const dot = document.createElement("div"); dot.className = "cfx-dot";
    const ring = document.createElement("div"); ring.className = "cfx-ring";
    document.body.append(dot, ring);
    let mx = -99, my = -99, rx = -99, ry = -99;
    window.addEventListener("pointermove", e => {
      if (e.pointerType !== "mouse") return;
      mx = e.clientX; my = e.clientY;
      dot.style.left = mx + "px"; dot.style.top = my + "px";
      const t = e.target;
      if (t.closest(".ba-box")) { ring.className = "cfx-ring lbl"; ring.textContent = "DRAG"; }
      else if (t.closest(".rcard,.spot")) { ring.className = "cfx-ring lbl"; ring.textContent = "VIEW"; }
      else if (t.closest("a,button,.scard,.pill")) { ring.className = "cfx-ring act"; ring.textContent = ""; }
      else { ring.className = "cfx-ring"; ring.textContent = ""; }
    }, { passive: true });
    (function curLoop() {
      rx += (mx - rx) * 0.16; ry += (my - ry) * 0.16;
      ring.style.left = rx.toFixed(1) + "px"; ring.style.top = ry.toFixed(1) + "px";
      requestAnimationFrame(curLoop);
    })();
    document.addEventListener("pointerdown", e => {
      const rp = document.createElement("span"); rp.className = "cfx-tap";
      rp.style.left = e.clientX + "px"; rp.style.top = e.clientY + "px";
      document.body.appendChild(rp);
      rp.animate([{ transform: "translate(-50%,-50%) scale(.5)", opacity: .95 }, { transform: "translate(-50%,-50%) scale(3.4)", opacity: 0 }],
        { duration: 460, easing: "cubic-bezier(.16,1,.3,1)" }).onfinish = () => rp.remove();
    }, { passive: true });
  }

  /* 3. Hover Effect (Magnetic Pull + Specular Glow) & 4. 3D Card Tilt */
  const bindCards = () => {
    document.querySelectorAll(".scard,.step,.spot,.kpi,.loc").forEach(c => {
      if (c.dataset.cfx3d) return; c.dataset.cfx3d = "1"; c.classList.add("cfx-3d");
      c.addEventListener("pointermove", e => {
        if (reduced) return;
        const r = c.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
        c.style.setProperty("--cx", x + "px"); c.style.setProperty("--cy", y + "px");
        const rx = ((y / r.height) - 0.5) * -7, ry = ((x / r.width) - 0.5) * 7;
        c.style.transform = `perspective(900px) rotateX(${rx.toFixed(1)}deg) rotateY(${ry.toFixed(1)}deg) translateY(-2px)`;
      }, { passive: true });
      c.addEventListener("pointerleave", () => { c.style.transform = ""; });
    });
    document.querySelectorAll(".m-shimmer,.btn-ghost,.pill").forEach(b => {
      if (b.dataset.cfxMag) return; b.dataset.cfxMag = "1"; b.classList.add("cfx-mag");
      b.addEventListener("pointermove", e => {
        if (reduced || e.pointerType !== "mouse") return;
        const r = b.getBoundingClientRect();
        b.style.transform = `translate(${((e.clientX - r.left - r.width / 2) * 0.22).toFixed(1)}px,${((e.clientY - r.top - r.height / 2) * 0.22).toFixed(1)}px)`;
      }, { passive: true });
      b.addEventListener("pointerleave", () => { b.style.transform = ""; });
    });
  };

  /* 5. Entrance Reveal (Staggered Masked Clip-Path) & 6. Micro-Interaction */
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add("show"); io.unobserve(e.target); }
  }), { threshold: 0.08 });
  const bindReveals = () => {
    document.querySelectorAll(".csec h2,.scard,.step,.spot,.kpi,.loc").forEach((el, i) => {
      if (el.dataset.cfxRev) return; el.dataset.cfxRev = "1";
      el.classList.add("cfx-rev");
      el.style.transitionDelay = ((i % 4) * 55) + "ms";
      io.observe(el);
    });
  };
  document.addEventListener("pointerup", e => {
    const el = e.target.closest(".m-shimmer,.pill,.scard,.rcard");
    if (!el || reduced) return;
    el.classList.remove("cfx-pop"); void el.offsetWidth; el.classList.add("cfx-pop");
  });
  document.querySelectorAll(".dock .m-shimmer").forEach(b => b.classList.add("cfx-pulse"));

  /* 7. Multi-Layer Smooth Parallax Engine (rAF Lerp) */
  if (!reduced) {
    let curY = window.scrollY || 0, tgtY = curY;
    window.addEventListener("scroll", () => { tgtY = window.scrollY || 0; }, { passive: true });
    (function pxLoop() {
      curY += (tgtY - curY) * 0.1;
      const vh = window.innerHeight;
      document.querySelectorAll(".spot img,.simg img,.step img").forEach(img => {
        const r = img.getBoundingClientRect();
        if (r.bottom < -60 || r.top > vh + 60) return;
        const off = ((r.top + r.height / 2 - vh / 2) / vh) * -22;
        img.style.transform = `translate3d(0,${off.toFixed(1)}px,0) scale(1.12)`;
      });
      requestAnimationFrame(pxLoop);
    })();
  }

  bindCards(); bindReveals();
  new MutationObserver(() => { bindCards(); bindReveals(); }).observe(document.body, { childList: true, subtree: true });
})();
