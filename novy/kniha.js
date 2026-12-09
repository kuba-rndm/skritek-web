// Book engine for the chapter pages in /novy/.
// Desktop (wide and tall enough): one spread per screen, turn pages by wheel or trackpad,
// arrow keys, PageUp/PageDown, space, the bar buttons, the dots, or a click on the picture.
// Long text scrolls inside its page first; the page turns only with a fresh gesture at the end.
// Phones and small windows: plain scrolling document, nothing is intercepted.
(() => {
  const book = document.querySelector(".kniha");
  if (!book) return;
  const pages = [...book.querySelectorAll(".list")];
  const wide = matchMedia("(min-width: 900px) and (min-height: 560px)");
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");
  const label = document.querySelector(".lista-nazev");
  const dots = [...document.querySelectorAll(".tecky button")];
  const prevB = document.querySelector(".lista-zpet");
  const nextB = document.querySelector(".lista-dal");
  const modeBs = [...document.querySelectorAll("[data-rezim]")];
  let cur = 0, lockUntil = 0, acc = 0, accTimer = 0, lastInnerScroll = 0;

  const text = (p) => p.querySelector(".strana-text");
  const idx = () => { const h = location.hash.slice(1); const i = pages.findIndex((p) => p.id === h); return i < 0 ? 0 : i; };

  function paint() {
    pages.forEach((p, i) => { p.classList.toggle("on", i === cur); p.setAttribute("aria-hidden", wide.matches && i !== cur ? "true" : "false"); p.inert = wide.matches && i !== cur; });
    dots.forEach((d, i) => d.setAttribute("aria-current", i === cur ? "step" : "false"));
    if (label) label.textContent = pages[cur].dataset.nazev || "";
    if (prevB) prevB.disabled = cur === 0;
    if (nextB) nextB.disabled = cur === pages.length - 1;
  }

  function go(i, from) {
    i = Math.max(0, Math.min(pages.length - 1, i));
    if (i === cur) return;
    const dir = i > cur ? 1 : -1;
    const old = pages[cur];
    cur = i;
    if (wide.matches && !reduce.matches) {
      old.classList.remove("in-dal", "in-zpet");
      old.classList.add(dir > 0 ? "out-dal" : "out-zpet");
      const neu = pages[cur];
      neu.classList.add(dir > 0 ? "in-dal" : "in-zpet");
      setTimeout(() => { old.classList.remove("out-dal", "out-zpet"); neu.classList.remove("in-dal", "in-zpet"); }, 520);
    }
    const t = text(pages[cur]);
    if (t) t.scrollTop = dir > 0 || from === "dot" ? 0 : t.scrollHeight;
    paint(); fadeAll();
    history.replaceState(null, "", "#" + pages[cur].id);
    if (wide.matches && (from === "key" || from === "dot")) { const h = [...pages[cur].querySelectorAll("h1, h2")].find((x) => x.offsetParent !== null); if (h) h.focus({ preventScroll: true }); }
  }

  // Wheel and trackpad: inertia never turns more than one page, and never right after the text stopped scrolling.
  addEventListener("wheel", (e) => {
    if (!wide.matches || e.ctrlKey) return;
    const now = performance.now();
    const t = text(pages[cur]);
    const dy = Math.abs(e.deltaY) >= Math.abs(e.deltaX) ? e.deltaY : e.deltaX;
    if (t && t.contains(e.target)) {
      const canDown = t.scrollTop + t.clientHeight < t.scrollHeight - 2;
      const canUp = t.scrollTop > 2;
      if ((dy > 0 && canDown) || (dy < 0 && canUp)) return; // let the text scroll
    }
    e.preventDefault();
    if (now < lockUntil) { lockUntil = now + 220; return; }
    if (now - lastInnerScroll < 380) { lastInnerScroll = now; acc = 0; return; }
    acc += dy;
    clearTimeout(accTimer); accTimer = setTimeout(() => (acc = 0), 200);
    if (Math.abs(acc) > 40) { go(cur + (acc > 0 ? 1 : -1), "wheel"); acc = 0; lockUntil = now + 650; }
  }, { passive: false });
  const fade = (t) => t.classList.toggle("vic", wide.matches && t.scrollTop + t.clientHeight < t.scrollHeight - 8);
  pages.forEach((p) => { const t = text(p); if (t) t.addEventListener("scroll", () => { lastInnerScroll = performance.now(); fade(t); }, { passive: true }); });
  const fadeAll = () => pages.forEach((p) => { const t = text(p); if (t) fade(t); });
  addEventListener("resize", fadeAll);

  addEventListener("keydown", (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.target.closest && e.target.closest("input, textarea, select")) return;
    if (e.key === "t" || e.key === "T") { const on = document.body.classList.contains("rezim-doopravdy"); setMode(on ? "pohadka" : "doopravdy"); return; }
    if (!wide.matches) return;
    if ((e.key === " " || e.key === "Enter") && e.target.closest && e.target.closest("button, a")) return;
    const t = text(pages[cur]);
    const atEnd = !t || t.scrollTop + t.clientHeight >= t.scrollHeight - 2;
    const atTop = !t || t.scrollTop <= 2;
    const fwd = ["ArrowRight", "PageDown"].includes(e.key) || ((e.key === " " && !e.shiftKey) || e.key === "ArrowDown");
    const back = ["ArrowLeft", "PageUp"].includes(e.key) || (e.key === " " && e.shiftKey) || e.key === "ArrowUp";
    if (e.key === "Home") { e.preventDefault(); go(0, "dot"); return; }
    if (e.key === "End") { e.preventDefault(); go(pages.length - 1, "dot"); return; }
    if (fwd) {
      e.preventDefault();
      if ((e.key === " " || e.key === "ArrowDown" || e.key === "PageDown") && !atEnd) { t.scrollBy({ top: t.clientHeight * (e.key === "ArrowDown" ? 0.25 : 0.8), behavior: reduce.matches ? "auto" : "smooth" }); return; }
      go(cur + 1, "key");
    } else if (back) {
      e.preventDefault();
      if ((e.key === " " || e.key === "ArrowUp" || e.key === "PageUp") && !atTop) { t.scrollBy({ top: -t.clientHeight * (e.key === "ArrowUp" ? 0.25 : 0.8), behavior: reduce.matches ? "auto" : "smooth" }); return; }
      go(cur - 1, "key");
    }
  });

  prevB && prevB.addEventListener("click", () => go(cur - 1, "btn"));
  nextB && nextB.addEventListener("click", () => go(cur + 1, "btn"));
  dots.forEach((d, i) => d.addEventListener("click", () => go(i, "dot")));
  book.querySelectorAll(".strana-obr").forEach((o) => o.addEventListener("click", () => { if (wide.matches) go(cur + 1, "btn"); }));
  book.querySelectorAll("[data-skok]").forEach((a) => a.addEventListener("click", (e) => {
    const i = pages.findIndex((p) => p.id === a.dataset.skok);
    if (i < 0) return;
    if (wide.matches) { e.preventDefault(); go(i, "dot"); }
  }));

  // Tale or "how it really works": one switch, remembered while you read.
  function setMode(m) {
    document.body.classList.toggle("rezim-doopravdy", m === "doopravdy");
    modeBs.forEach((b) => b.setAttribute("aria-pressed", b.dataset.rezim === m ? "true" : "false"));
    try { sessionStorage.setItem("rezim", m); } catch (_) {}
    const t = text(pages[cur]); if (t && wide.matches) t.scrollTop = 0;
    fadeAll();
  }
  modeBs.forEach((b) => b.addEventListener("click", () => setMode(b.dataset.rezim)));
  try { const m = sessionStorage.getItem("rezim"); if (m) setMode(m); } catch (_) {}
  if (new URLSearchParams(location.search).get("rezim") === "doopravdy") setMode("doopravdy");

  function sync() { cur = idx(); paint(); fadeAll(); if (!wide.matches && location.hash) { const p = pages[cur]; p && p.scrollIntoView(); } }
  wide.addEventListener("change", () => {
    if (!wide.matches) { paint(); requestAnimationFrame(() => pages[cur].scrollIntoView()); return; }
    paint(); fadeAll(); history.replaceState(null, "", "#" + pages[cur].id);
  });
  addEventListener("hashchange", () => { const i = idx(); if (i !== cur) go(i, "dot"); });
  // phones: remember which page is on screen, so widening the window opens the same page as a spread
  addEventListener("scroll", () => {
    if (wide.matches) return;
    let i = 0; pages.forEach((p, k) => { if (p.getBoundingClientRect().top <= innerHeight * 0.4) i = k; });
    cur = i;
  }, { passive: true });
  document.documentElement.classList.add("js");
  sync();
})();
