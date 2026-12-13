// Web layout pre-flight: paste into the built-in browser (javascript_tool) on the rendered page,
// once per viewport: 1440x790, 1024x768, 390x844 (resize_window first, then reload).
// Returns numbers, not opinions. Every "fail" entry must be fixed or explained before showing Kuba.
// Rule source: .claude/skills/designing-visuals/SKILL.md, section "Web pages: pre-flight".
(() => {
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const fail = [], info = {};
  const W = innerWidth, H = innerHeight;
  info.viewport = `${W}x${H}`;
  info.pageHeight = document.documentElement.scrollHeight;
  info.screens = +(info.pageHeight / H).toFixed(2);
  if (document.documentElement.scrollWidth > W + 1) fail.push(`horizontal scroll: page ${document.documentElement.scrollWidth}px wide`);

  // 1. Stretched or squashed images (width/height attributes without object-fit)
  const srcCount = {};
  document.querySelectorAll('img').forEach(img => {
    if (!vis(img) || !img.naturalWidth) return;
    const r = img.getBoundingClientRect();
    const fit = getComputedStyle(img).objectFit;
    const nat = img.naturalWidth / img.naturalHeight, ren = r.width / r.height;
    if (fit === 'fill' && Math.abs(nat / ren - 1) > 0.02)
      fail.push(`stretched image ${img.src.split('/').pop()}: natural ${nat.toFixed(2)} vs rendered ${ren.toFixed(2)}`);
    if (img.naturalWidth < r.width * (devicePixelRatio > 1 ? 1.5 : 1) * 0.9)
      fail.push(`blurry image ${img.src.split('/').pop()}: ${img.naturalWidth}px source shown at ${Math.round(r.width)}px`);
    const key = img.currentSrc || img.src; srcCount[key] = (srcCount[key] || 0) + 1;
  });
  // 2. The same picture used twice on one page
  Object.entries(srcCount).filter(([, n]) => n > 1)
    .forEach(([s, n]) => fail.push(`same image ${n}x on page: ${s.split('/').pop()}`));

  // 3. Inner scroll areas (a page inside a page)
  document.querySelectorAll('body *').forEach(el => {
    const s = getComputedStyle(el);
    if (!vis(el) || !/(auto|scroll)/.test(s.overflowY + s.overflowX)) return;
    if (el.scrollHeight > el.clientHeight + 2 || el.scrollWidth > el.clientWidth + 2)
      fail.push(`inner scroll in <${el.tagName.toLowerCase()} class="${el.className}">: ${el.scrollHeight}px content in ${el.clientHeight}px box`);
  });

  // 4. Content cut off or off-screen
  document.querySelectorAll('h1,h2,h3,p,a,button,img,svg').forEach(el => {
    if (!vis(el)) return; const r = el.getBoundingClientRect();
    if (r.right > W + 1 || r.left < -1) fail.push(`off the edge: <${el.tagName.toLowerCase()}> "${(el.textContent || '').trim().slice(0, 30)}"`);
  });

  // 5. Distinct left edges of text blocks (target 2 to 3 anchor lines)
  const lefts = new Set();
  document.querySelectorAll('h1,h2,h3,p,li,figcaption').forEach(el => { if (vis(el)) lefts.add(Math.round(el.getBoundingClientRect().left)); });
  info.leftEdges = [...lefts].sort((a, b) => a - b);
  if (lefts.size > 4) fail.push(`${lefts.size} different left edges: ${info.leftEdges.join(', ')}`);

  // 6. Type sizes (target 2 to 3, ceiling 5; neighbours at least 1.15x apart)
  const sizes = new Set();
  document.querySelectorAll('body *').forEach(el => {
    if (vis(el) && [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()))
      sizes.add(parseFloat(getComputedStyle(el).fontSize));
  });
  info.fontSizes = [...sizes].sort((a, b) => a - b);
  if (sizes.size > 5) fail.push(`${sizes.size} font sizes: ${info.fontSizes.join(', ')}`);
  info.fontSizes.forEach((s, i, a) => { if (i && s / a[i - 1] < 1.15) fail.push(`font sizes too close: ${a[i - 1]} and ${s}`); });

  // 7. First screen: is there a heading and an action above the fold?
  const above = sel => [...document.querySelectorAll(sel)].some(el => vis(el) && el.getBoundingClientRect().top < H);
  if (!above('h1')) fail.push('no h1 on the first screen');
  if (!above('a,button')) fail.push('no action on the first screen');

  return { info, fail, verdict: fail.length ? 'FIX BEFORE SHOWING' : 'clean (still look at the screenshot)' };
})();
