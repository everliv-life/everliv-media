/* EverLiv product orbit, v2 (Dec 7 2026). No dependencies.
   Markup: <section class="ev" data-ev-orbit> ... <script type="application/json" class="ev-data">{model, products}</script>
   products[]: {id, name, flavor, url, available, angles:[{a:-45,src},...,{a:0,src},...], fallback}
   - Only what the server outputs is shown (Shopify: published products in the collection).
   - A product with no usable image is dropped; a missing angle falls back to the nearest loaded angle.
*/
(function () {
  'use strict';
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const ease = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  const wrap = (v, n) => ((v % n) + n) % n;

  function init(root) {
    const cfgEl = root.querySelector('.ev-data');
    if (!cfgEl) return;
    let cfg; try { cfg = JSON.parse(cfgEl.textContent); } catch (e) { return; }
    const opt = Object.assign({ period: 3800, dur: 1100, maxSlots: 8 }, cfg.options || {});
    const hash = location.hash;
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches || /rm/.test(hash);

    // model layer: replaceable without touching anything else
    const mimg = root.querySelector('.ev-model');
    if (cfg.model && mimg) {
      if (cfg.model.srcset) { mimg.sizes = cfg.model.sizes || '(max-width:767px) 100vw, 40vw'; mimg.srcset = cfg.model.srcset; }
      if (cfg.model.src) mimg.src = cfg.model.src;
      ['x', 'xTablet', 'xMobile'].forEach(k => { if (cfg.model[k] != null) root.style.setProperty('--model-' + k, cfg.model[k]); });
    }

    let items = (cfg.products || []).filter(p => p && p.name && p.url && ((p.angles && p.angles.length) || p.fallback));
    const m = hash.match(/n(\d+)/); // demo: neutral placeholders to test spacing
    if (m) for (let i = items.length; i < +m[1]; i++) items.push({ id: 'ph' + i, name: 'Future strip ' + (i - 5), url: '#', ph: true });
    if (!items.length) return; // static fallback markup stays

    const ring = root.querySelector('.ev-ring'), orbit = root.querySelector('.ev-orbit'), cap = root.querySelector('.ev-cap');
    const pauseBtn = root.querySelector('.ev-pause');

    ring.innerHTML = items.map((p, i) => {
      const angs = (p.angles && p.angles.length ? p.angles : [{ a: 0, src: p.fallback }]).slice().sort((x, y) => x.a - y.a);
      p._angs = angs;
      const imgs = p.ph ? '<div class="ev-ph">Future<br>strip</div>' :
        angs.map((g, k) => `<img data-a="${+g.a}" ${g.a === 0 && i < 3 ? 'src' : 'data-src'}="${esc(g.src)}" alt="" decoding="async" draggable="false" style="opacity:${g.a === 0 ? 1 : 0}">`).join('');
      const label = esc(p.name) + (p.flavor && !p.ph ? ', ' + esc(p.flavor) + ' flavor' : '') + (p.available === false ? ', sold out' : '');
      return `<div class="ev-item" data-i="${i}" role="group" aria-roledescription="slide" aria-label="${label}"><a href="${esc(p.url)}" tabindex="-1" aria-label="${label}"><span class="ev-tilt">${imgs}</span><span class="sh"></span></a></div>`;
    }).join('');
    root.classList.add('js');
    let els = [...ring.children];

    // image loading: fronts first, then every angle decoded before it can be shown (no swap flicker)
    els.forEach((el, i) => {
      el._imgs = [...el.querySelectorAll('img')];
      el._ready = new Set();
      el._imgs.forEach(im => {
        const ok = () => (im.decode ? im.decode() : Promise.resolve()).then(() => { el._ready.add(+im.dataset.a); layout(); }, () => {});
        im.addEventListener('load', ok, { once: true });
        im.addEventListener('error', () => { im.remove(); el._imgs = el._imgs.filter(x => x !== im); if (!el._imgs.length && !items[i].ph) prune(el); else layout(); }, { once: true });
        if (im.complete && im.src) ok();
      });
    });
    const loadRest = () => els.forEach(el => el.querySelectorAll('img[data-src]').forEach(im => { im.src = im.dataset.src; im.removeAttribute('data-src'); }));
    // fronts of all products soon, side angles when idle
    setTimeout(() => els.forEach(el => { const f = el.querySelector('img[data-a="0"][data-src]'); if (f) { f.src = f.dataset.src; f.removeAttribute('data-src'); } }), 200);
    ('requestIdleCallback' in window) ? requestIdleCallback(loadRest, { timeout: 2500 }) : setTimeout(loadRest, 1500);

    let N = els.length, SLOTS = Math.min(N, opt.maxSlots), STEP = 2 * Math.PI / SLOTS;
    // a product whose every image failed leaves the orbit entirely; the ring re-spaces itself
    function prune(el) {
      const idx = els.indexOf(el); if (idx < 0) return;
      const keep = items[front] && front !== idx ? items[front] : null;
      el.remove(); els.splice(idx, 1); items.splice(idx, 1);
      els.forEach((e, j) => e.dataset.i = j);
      N = els.length; if (!N) { root.classList.remove('js'); return; }
      SLOTS = Math.min(N, opt.maxSlots); STEP = 2 * Math.PI / SLOTS;
      const ni = keep ? items.indexOf(keep) : wrap(Math.round(pos), N);
      pos = from = to = ni; front = -1; layout();
    }
    let pos = 0, from = 0, to = 0, t0 = 0, playing = !reduce, hover = false, visible = true, front = -1, anim = false, spd = 0, last = 0, raf = null, holdUntil = 0;

    function layout() {
      const W = orbit.clientWidth, H = orbit.clientHeight, mob = innerWidth < 768;
      const S = Math.min(W * (mob ? .78 : .50), H * (mob ? .50 : .54));
      const Rx = W * (mob ? .27 : .31), cy = H * .5, lift = H * (mob ? .16 : .20);
      els.forEach((el, i) => {
        if (el.hidden) return;
        let r = i - pos; r = r - N * Math.round(r / N);          // signed distance in slots
        const out = Math.max(0, Math.abs(r) - (SLOTS / 2 - .5));   // beyond the visible window (N > maxSlots)
        const th = r * STEP, z = Math.cos(th), s = Math.sin(th), d = (z + 1) / 2;
        const k = .28 + .72 * Math.pow(d, 2.8);
        const x = W / 2 + s * Rx - S / 2, y = cy + z * lift * .55 - (1 - d) * lift * .5 - S / 2;
        el.style.setProperty('--s', S + 'px');
        el.style.transform = `translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0) scale(${k.toFixed(4)})`;
        el.style.zIndex = Math.round(d * 100);
        el.style.filter = d > .93 ? 'none' : `blur(${((1 - d) * 3.2).toFixed(2)}px) saturate(${(.75 + .25 * d).toFixed(2)}) brightness(${(.86 + .14 * d).toFixed(2)})`;
        el.style.opacity = Math.max(0, (.35 + .65 * d) * (1 - Math.min(1, out))).toFixed(3);
        el.style.visibility = out >= 1 ? 'hidden' : 'visible';
        // view angle: the tin turns with the ring; nearest decoded render + small CSS residual
        const want = Math.max(-50, Math.min(50, s * 52));
        let best = null;
        el._imgs.forEach(im => { const a = +im.dataset.a; if (el._ready.has(a) && (best === null || Math.abs(a - want) < Math.abs(best - want))) best = a; });
        if (best === null) best = 0;
        if (el._shown !== best) { el._shown = best; el._imgs.forEach(im => { im.style.opacity = +im.dataset.a === best ? 1 : 0; }); }
        const resid = Math.max(-12, Math.min(12, want - best));
        el.firstChild.firstChild.style.transform = `perspective(${(S * 4).toFixed(0)}px) rotateY(${(-resid).toFixed(2)}deg)`;
      });
      const fi = wrap(Math.round(pos), N);
      if (fi !== front) {
        front = fi; const p = items[fi];
        els.forEach((el, i) => { el.querySelector('a').tabIndex = i === fi ? 0 : -1; el.setAttribute('aria-hidden', i === fi ? 'false' : 'true'); });
        const html = p.ph ? `<div><span>${esc(p.name)}</span></div>` :
          `<div><a href="${esc(p.url)}">${esc(p.name)}</a><span>${esc(p.flavor || '')}${p.flavor ? ' flavor' : ''}${p.available === false ? ' · Sold out' : ''}</span></div>`;
        // caption crossfade: out, swap, in (no jump)
        clearTimeout(cap._t); cap.classList.add('out');
        cap._t = setTimeout(() => { cap.innerHTML = html; cap.classList.remove('out'); }, reduce ? 0 : 180);
      }
    }
    // Continuous orbit: constant drift with a gentle slow-down while a tin passes the front.
    // Average speed = one product per opt.period. Pause/hover/focus/touch glides to a stop on the nearest tin.
    const PROF_MEAN = 0.42 + 0.58 / 2.3;
    function loop(now) {
      raf = null;
      if (!visible) return;
      const dt = Math.min(64, now - (last || now)); last = now;
      if (anim) {
        const t = Math.min(1, (now - t0) / opt.dur); pos = from + (to - from) * ease(t);
        if (t >= 1) { anim = false; }
      } else {
        const want = (playing && !hover && now > holdUntil) ? 1 : 0;
        spd += (want - spd) * Math.min(1, dt / 500);
        if (want) {
          const fr = Math.abs(pos - Math.round(pos)) / 0.5;
          const prof = 0.42 + 0.58 * Math.pow(Math.min(1, fr), 1.3);
          pos += dt / opt.period * prof / PROF_MEAN * spd;
        } else {
          // settle on the nearest product so it can be read and clicked
          const tgt = Math.round(pos); pos += (tgt - pos) * Math.min(1, dt / 260);
          if (Math.abs(tgt - pos) < 0.0005) pos = tgt;
        }
      }
      layout();
      const idle = !anim && spd < 0.002 && Math.abs(pos - Math.round(pos)) < 0.0006 && !(playing && !hover);
      if (!idle || (playing && !hover)) raf = requestAnimationFrame(loop);
    }
    function kick() { if (!raf && visible) { last = 0; raf = requestAnimationFrame(loop); } }
    function go(dir) { from = pos; to = Math.round(anim ? to : pos) + dir; t0 = performance.now(); anim = true; spd = 0; kick(); }
    const ICON_PAUSE = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></svg>';
    const ICON_PLAY = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5l11 7-11 7z"/></svg>';
    function setPlay(v) { playing = v; pauseBtn.setAttribute('aria-label', v ? 'Pause rotation' : 'Play rotation'); pauseBtn.innerHTML = v ? ICON_PAUSE : ICON_PLAY; kick(); }
    root.querySelector('.ev-next').onclick = () => go(1);
    root.querySelector('.ev-prev').onclick = () => go(-1);
    pauseBtn.onclick = () => setPlay(!playing);
    orbit.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') { hover = true; kick(); } });
    orbit.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') { hover = false; kick(); } });
    root.addEventListener('focusin', e => { if (e.target.matches(':focus-visible')) { hover = true; kick(); } });
    root.addEventListener('focusout', () => { hover = false; kick(); });
    root.addEventListener('keydown', e => { if (!e.target.closest('.ev-orbit')) return; if (e.key === 'ArrowRight') { go(1); e.preventDefault(); } if (e.key === 'ArrowLeft') { go(-1); e.preventDefault(); } });
    let sx = null, sy = null, moved = false;
    orbit.addEventListener('pointerdown', e => { sx = e.clientX; sy = e.clientY; moved = false; if (e.pointerType !== 'mouse') { holdUntil = performance.now() + 5000; kick(); setTimeout(kick, 5050); } });
    orbit.addEventListener('pointerup', e => {
      if (sx === null) return; const dx = e.clientX - sx, dy = e.clientY - sy; sx = null;
      if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.3) { moved = true; go(dx < 0 ? 1 : -1); }
    });
    ring.addEventListener('click', e => {
      const it = e.target.closest('.ev-item');
      if (moved) { e.preventDefault(); moved = false; return; }
      if (it && +it.dataset.i !== front) { e.preventDefault(); const d = wrap(+it.dataset.i - front, N); go(d <= N / 2 ? d : d - N); }
    }, true);
    const io = new IntersectionObserver(es => { visible = es[0].isIntersecting; kick(); });
    io.observe(root);
    document.addEventListener('visibilitychange', () => { visible = !document.hidden; kick(); });
    const ro = new ResizeObserver(() => layout()); ro.observe(orbit);
    if (reduce) setPlay(false);
    layout(); kick();
  }
  const start = () => document.querySelectorAll('[data-ev-orbit]').forEach(init);
  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', start) : start();
})();
