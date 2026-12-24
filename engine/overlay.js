// Captions, the title and text cards, drawn over either style. window.seekStory(seconds, mode) draws one frame; mode 'cover' shows only the picture and the title.
(() => {
  const T = window.__T, mc = window.__STYLE === 'minecraft', ring = (r) => [[-r, 0], [r, 0], [0, -r], [0, r], [-r, -r], [r, -r], [-r, r], [r, r]], sh = (r, d) => 'text-shadow:' + [...ring(r), [d, d], [d * .4, d], [d, d * .4]].map(([x, y]) => `${x}px ${y}px 0 #161616`).join(',');
  const st = document.createElement('style');
  st.textContent = `@font-face{font-family:CapBlock;src:url(engine/fonts/PixelifySans-700-normal.woff2)}@font-face{font-family:CapRound;src:url(engine/fonts/archivo-black-400-normal.woff2)}
.ov{position:fixed;left:50%;width:max-content;text-align:center;white-space:nowrap;color:#fff;z-index:9;font-family:${mc ? 'CapBlock' : 'CapRound'},"Noto Sans Devanagari","Kohinoor Devanagari",sans-serif;${mc ? '' : '-webkit-text-stroke:18px #221c22;paint-order:stroke fill'}}.ov i{font-style:normal;color:#ffd43b}
#cp{top:1500px;height:120px;line-height:120px;font-size:${mc ? 92 : 70}px;${mc ? sh(4, 6) : ''}}#tt{top:262px;line-height:1.04;font-size:${mc ? 168 : 132}px;${mc ? sh(9, 14) : '-webkit-text-stroke:26px #221c22'}}`;
  document.head.append(st);
  const make = (id) => { const e = document.createElement('div'); e.className = 'ov'; e.id = id; document.body.append(e); return e; }, cp = make('cp'), tt = make('tt');
  const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]), line = (s) => s.split(' ').map((w) => w[0] === '*' ? `<i>${esc(w.slice(1))}</i>` : esc(w)).join(' ');
  const back = (x) => { x = Math.min(1, Math.max(0, x)) - 1; return 1 + 2.4 * x ** 3 + 1.4 * x * x; };
  // show() shrinks long text to 930 px, so nothing can run off the sides
  const show = (e, h, s = 1) => { if (e.dataset.h !== h) { e.innerHTML = h; e.dataset.h = h; e.style.transform = 'none'; const r = document.createRange(); r.selectNodeContents(e); e.dataset.k = Math.min(1, 930 / Math.max(1, r.getBoundingClientRect().width)); } e.style.opacity = h ? 1 : 0; e.style.transform = `translateX(-50%) scale(${s * e.dataset.k})`; };
  const title = (T.title || []).map(line).join('<br>');
  window.__overlayReady = Promise.all(['CapBlock', 'CapRound'].map((f) => document.fonts.load('80px ' + f)));
  window.seekStory = (sec, mode) => {
    let i = T.shots.findIndex((l) => sec < l.next - 1e-6); if (i < 0) i = T.shots.length - 1;
    const l = T.shots[i], m = l.maps[window.__STYLE], q = sec - l.cut; let k = m.findIndex((p) => q <= p[0]); if (k < 0) k = m.length - 1; k = Math.max(1, k);
    const [a, b] = [m[k - 1], m[k]]; window.renderShot(i + 1, a[1] + (b[1] - a[1]) * Math.min(1, (q - a[0]) / Math.max(1e-6, b[0] - a[0])));
    if (mode === 'cover') { show(cp, ''); return show(tt, title); }
    const cur = l.words.filter((w) => w.a <= sec + .05).pop(), g = cur ? l.words.filter((w) => w.c === cur.c) : [];
    if (cur && sec < g[g.length - 1].z + .45) show(cp, g.map((w) => w.hot && w.a <= sec + .05 ? `<i>${esc(w.w)}</i>` : esc(w.w)).join(' '), .86 + .14 * back((sec + .05 - g[0].a) / .16)); else show(cp, '');
    const card = (l.cards || []).filter((c) => sec >= c.a - .05 && sec < c.z).pop(), hot = l.words.filter((w) => w.hot).pop();
    if (card) show(tt, card.text.map(line).join('<br>'), .75 * (.86 + .14 * back((sec - card.a + .05) / .25)));
    else if (i === 0 && title) show(tt, title, hot && sec > hot.a ? 1 + .07 * Math.sin(Math.PI * Math.min(1, (sec - hot.a) / .3)) : 1); else show(tt, '');
  };
})();
