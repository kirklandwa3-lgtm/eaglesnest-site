// Gallery filter + lightbox
(() => {
  const tiles = [...document.querySelectorAll('.tile')];
  const grid = document.querySelector('.grid'), more = document.querySelector('.more-btn');
  more.addEventListener('click', () => { grid.classList.remove('collapsed'); more.hidden = true; });
  document.querySelectorAll('.tab').forEach(tab => tab.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach(t => t.classList.toggle('active', t === tab));
    const f = tab.dataset.filter;
    if (f !== 'all') { grid.classList.remove('collapsed'); more.hidden = true; }
    tiles.forEach(t => t.classList.toggle('hide', f !== 'all' && t.dataset.cat !== f));
  }));

  const lb = document.querySelector('.lightbox');
  const img = lb.querySelector('img'), cap = lb.querySelector('figcaption');
  let list = [], pos = 0, opener = null;
  const show = i => {
    pos = (i + list.length) % list.length;
    const b = list[pos].querySelector('button');
    img.src = b.dataset.full; img.alt = list[pos].querySelector('img').alt;
    cap.textContent = img.alt + `  (${pos + 1} / ${list.length})`;
  };
  tiles.forEach(t => t.querySelector('button').addEventListener('click', e => {
    list = tiles.filter(x => x.offsetParent !== null);
    opener = e.currentTarget; lb.hidden = false; document.body.style.overflow = 'hidden';
    show(list.indexOf(t)); lb.querySelector('.lb-close').focus();
  }));
  const close = () => { lb.hidden = true; document.body.style.overflow = ''; opener && opener.focus(); };
  lb.querySelector('.lb-close').onclick = close;
  lb.querySelector('.lb-prev').onclick = () => show(pos - 1);
  lb.querySelector('.lb-next').onclick = () => show(pos + 1);
  lb.addEventListener('click', e => { if (e.target === lb) close(); });
  document.addEventListener('keydown', e => {
    if (lb.hidden) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') show(pos - 1);
    if (e.key === 'ArrowRight') show(pos + 1);
  });
  let x0 = null;
  lb.addEventListener('touchstart', e => x0 = e.touches[0].clientX, {passive: true});
  lb.addEventListener('touchend', e => {
    if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0;
    if (Math.abs(dx) > 40) show(pos + (dx < 0 ? 1 : -1)); x0 = null;
  });
})();

// click-to-reveal email (address is stored reversed so scrapers don't find it)
document.querySelectorAll('.reveal-email').forEach(b => b.addEventListener('click', () => {
  const a = document.createElement('a'), m = b.dataset.e.split('').reverse().join('');
  a.href = 'mailto:' + m; a.textContent = m; b.replaceWith(a); a.focus();
}));
