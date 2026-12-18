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
