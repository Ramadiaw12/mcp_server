(function () {
  const laptop = document.getElementById('laptop');
  const tilt = document.getElementById('tilt');
  const stage = document.getElementById('stage');
  if (!laptop || !tilt || !stage) return;

  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const hint = document.getElementById('tapHint');

  // Ouverture automatique de l'ordinateur
  setTimeout(() => laptop.classList.add('is-open'), reduce ? 0 : 900);

  // Clic / clavier : fermer et rouvrir (rejoue l'animation de l'écran)
  const toggle = () => {
    laptop.classList.toggle('is-open');
    if (hint) hint.textContent = laptop.classList.contains('is-open') ? 'Cliquez pour refermer l’ordinateur' : 'Cliquez pour l’ouvrir';
  };
  laptop.addEventListener('click', toggle);
  laptop.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); } });

  // Parallaxe : souris + scroll
  let px = 0, py = 0, sc = 0;
  const apply = () => {
    tilt.style.setProperty('--ry', (-18 + px * 18 + sc * 22) + 'deg');
    tilt.style.setProperty('--rx', (16 - py * 10 - sc * 6) + 'deg');
  };
  if (!reduce) {
    stage.addEventListener('pointermove', e => {
      const r = stage.getBoundingClientRect();
      px = (e.clientX - r.left) / r.width - .5;
      py = (e.clientY - r.top) / r.height - .5;
      apply();
    });
    stage.addEventListener('pointerleave', () => { px = 0; py = 0; apply(); });
    window.addEventListener('scroll', () => {
      sc = Math.min(Math.max(window.scrollY / 700, 0), 1); apply();
    }, { passive: true });
  }
})();

/* Titre : découpage en mots + mots clés surlignés */
(function () {
  const h = document.querySelector('[data-split]');
  if (!h) return;
  let i = 0;
  const frag = document.createDocumentFragment();
  [...h.childNodes].forEach(n => {
    if (n.nodeType === 3) {
      n.textContent.split(/(\s+)/).forEach(t => {
        if (!t) return;
        if (/^\s+$/.test(t)) { frag.appendChild(document.createTextNode(' ')); return; }
        const s = document.createElement('span');
        s.className = 'w'; s.style.setProperty('--i', i++); s.textContent = t;
        frag.appendChild(s);
      });
    } else {
      n.classList.add('w'); n.style.setProperty('--i', i++);
      frag.appendChild(n);
    }
  });
  h.replaceChildren(frag);
  h.classList.add('split-ready');

  const lead = document.querySelector('.hero p.lead');
  if (lead) lead.innerHTML = lead.innerHTML.replace('étape par étape', '<em class="hl">étape par étape</em>');
})();
