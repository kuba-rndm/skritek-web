// Hub loop: Kuba types a short prompt at his desk, then an elf runs the loop clockwise,
// sometimes pausing at a station. A new elf leaves every 5 to 13 s, at most one pair per lap.
(function () {
  var scr = document.querySelector('.ht .scr');
  if (!scr || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var tip = scr.querySelector('.prompt'), tipText = tip && tip.querySelector('b');
  var PROMPTS = ['udělej exploration, 10 verzí', 'víc bold a modré', 'projdi komentáře', 'přidej do todolistu',
    'make no mistakes', 'tohle je basic', 'zkus tři směry', 'ověř ta čísla', 'zkrať to na půl', 'napiš to lidsky',
    'zapamatuj si to', 'udělej z toho skill', 'ukliď mi Stažené', 'připrav mi den', 'co jsme řešili včera?'];
  var IMGS = ['skritek-kniha', 'skritek', 'skritek-lupa'];
  // white paper elves tinted with the route colours (null = plain white)
  var TINTS = [null, 'sepia(1) saturate(2.6) hue-rotate(290deg)', 'sepia(1) saturate(2.4) hue-rotate(170deg)',
    'sepia(1) saturate(2.6) hue-rotate(50deg)', 'sepia(1) saturate(3) hue-rotate(345deg)', 'sepia(1) saturate(3) hue-rotate(10deg)'];
  var SPEED = 0.42;          // px per ms at 1440 wide, scaled with the board width (one loop about 10 s)
  var PAUSE_P = 0.3;         // chance to stop at a station
  // Kuba 16. 12.: one elf every 4 to 10 s; at most once per lap two in a row, half a second apart
  var GAP_MIN = 5200, GAP_MAX = 13000, BURST_GAP = 500, LAP = 10000, MAX_ON = 3;   // gaps +30 % (Kuba, later the same day)
  var bag = [], sent = 0, lastBurst = 0;
  function nextGap() { return GAP_MIN + Math.random() * (GAP_MAX - GAP_MIN); }

  function geo() {           // the loop is inset(7.78% 4.17% round 50px) of the board, as in the SVG
    var w = scr.clientWidth, h = scr.clientHeight, x0 = w * 0.0417, x1 = w - x0, y0 = h * 0.0778, y1 = h - y0;
    var r = 50 * w / 1440, sx = x1 - x0 - 2 * r, sy = y1 - y0 - 2 * r, q = Math.PI * r / 2;
    return { w: w, x0: x0, x1: x1, y0: y0, y1: y1, r: r, segs: [sx, q, sy, q, sx, q, sy, q] };
  }
  function len(g) { return g.segs.reduce(function (a, b) { return a + b; }, 0); }
  // distance 0 = middle of the top-left corner, where Kuba sits; clockwise
  function at(g, d) {
    var L = len(g); d = ((d + g.segs[7] / 2) % L + L) % L;
    var i = 0; while (d > g.segs[i]) { d -= g.segs[i]; i++; }
    var r = g.r, a;
    switch (i) {
      case 0: return [g.x0 + r + d, g.y0, 1];
      case 1: a = -Math.PI / 2 + d / r; return [g.x1 - r + r * Math.cos(a), g.y0 + r + r * Math.sin(a), 1];
      case 2: return [g.x1, g.y0 + r + d, 1];
      case 3: a = d / r; return [g.x1 - r + r * Math.cos(a), g.y1 - r + r * Math.sin(a), -1];
      case 4: return [g.x1 - r - d, g.y1, -1];
      case 5: a = Math.PI / 2 + d / r; return [g.x0 + r + r * Math.cos(a), g.y1 - r + r * Math.sin(a), -1];
      case 6: return [g.x0, g.y1 - r - d, -1];
      default: a = Math.PI + d / r; return [g.x0 + r + r * Math.cos(a), g.y0 + r + r * Math.sin(a), 1];
    }
  }
  function stops(g) {        // loop distance of every station, found by sampling
    var L = len(g), out = [];
    scr.querySelectorAll('.st').forEach(function (s) {
      var b = s.getBoundingClientRect(), o = scr.getBoundingClientRect();
      var cx = b.left + b.width / 2 - o.left, cy = b.top + b.height / 2 - o.top, best = 0, bd = 1e9;
      for (var d = 0; d < L; d += 4) { var p = at(g, d), e = (p[0] - cx) * (p[0] - cx) + (p[1] - cy) * (p[1] - cy); if (e < bd) { bd = e; best = d; } }
      out.push(best);
    });
    return out.sort(function (a, b) { return a - b; });
  }
  function pick(list, last) { var x; do { x = list[Math.floor(Math.random() * list.length)]; } while (list.length > 1 && x === last); return x; }

  function run() {
    var g = geo(), L = len(g), st = stops(g), speed = SPEED * g.w / 1440;
    var el = document.createElement('span'); el.className = 'runner'; el.setAttribute('aria-hidden', 'true');
    var im = document.createElement('img'); im.alt = ''; im.src = '/novy/obrazky/kusy/' + IMGS[Math.floor(Math.random() * IMGS.length)] + '.webp';
    var t = TINTS[Math.floor(Math.random() * TINTS.length)]; if (t) im.style.filter = t;
    el.appendChild(im); scr.appendChild(el);
    var d = 0, next = 0, wait = 0, last = performance.now();
    function frame(now) {
      var dt = Math.min(now - last, 60); last = now;
      if (wait > 0) { wait -= dt; el.classList.add('stoji'); }
      else {
        el.classList.remove('stoji'); d += dt * speed;
        if (next < st.length && d >= st[next]) { d = st[next]; next++; if (Math.random() < PAUSE_P) wait = 350 + Math.random() * 900; }
      }
      if (el.dataset.stop) return;
      if (d >= L) { el.classList.add('pryc'); setTimeout(function () { el.remove(); }, 400); return; }
      var p = at(g, d);
      el.style.transform = 'translate(' + p[0] + 'px,' + p[1] + 'px) translate(-50%,-100%) translateY(6px)';
      im.style.transform = p[2] < 0 ? 'scaleX(-1)' : '';
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  var typing = 0;
  function say(text, done) {   // type the prompt into the terminal tooltip, then send the elf
    if (!tip) { done(); return; }
    var my = ++typing, i = 0; tipText.textContent = ''; tip.classList.add('on');
    (function step() {
      if (my !== typing) return;
      tipText.textContent = text.slice(0, ++i);
      if (i < text.length) setTimeout(step, 28 + Math.random() * 45);
      else setTimeout(function () { done(); setTimeout(function () { if (my === typing) tip.classList.remove('on'); }, 1600); }, 260);
    })();
  }
  function nextPrompt() { if (!bag.length) bag = PROMPTS.slice().sort(function () { return Math.random() - 0.5; }); return bag.pop(); }
  // pause: hover Kuba at his desk, the button stops the elves and sends him for a coffee on the terrace
  var KEY = 'skritci-pauza', paused = false, timer = 0, btn = scr.querySelector('.kuba .pauza');
  try { paused = localStorage.getItem(KEY) === '1'; } catch (e) {}
  function show() {
    scr.classList.toggle('pauza', paused);
    if (btn) { btn.setAttribute('aria-pressed', paused ? 'true' : 'false'); btn.setAttribute('aria-label', paused ? 'Pustit skřítky' : 'Zastavit skřítky'); }
  }
  if (btn) btn.addEventListener('click', function () {
    paused = !paused; try { paused ? localStorage.setItem(KEY, '1') : localStorage.removeItem(KEY); } catch (e) {}
    show(); clearTimeout(timer); typing++;
    if (paused) { if (tip) tip.classList.remove('on'); scr.querySelectorAll('.runner').forEach(function (r) { r.classList.add('pryc'); r.dataset.stop = '1'; setTimeout(function () { r.remove(); }, 400); }); }
    else timer = setTimeout(loop, 600);
  });
  show();
  function loop() {
    if (paused) return;
    // no elves pile up in a background tab or a frozen pane, never more than MAX_ON on the loop
    if (document.hidden || scr.querySelectorAll('.runner').length >= MAX_ON) { timer = setTimeout(loop, 2000); return; }
    say(nextPrompt(), function () {
      if (paused) return;
      run(); sent++;
      var now = Date.now(), burst = sent > 2 && now - lastBurst > LAP && Math.random() < 0.35, gap = BURST_GAP;
      if (burst) lastBurst = now;
      if (burst) setTimeout(run, gap);
      timer = setTimeout(loop, (burst ? gap : 0) + nextGap());
    });
  }
  if (!paused) timer = setTimeout(loop, 900);
})();
