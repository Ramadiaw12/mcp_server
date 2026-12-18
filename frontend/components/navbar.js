(function () {
  const el = document.getElementById('navbar');
  if (!el) return;
  const base = document.body.dataset.base || '';
  const page = document.body.dataset.page;
  const links = [
    { id: 'home',      label: 'Home',          icon: 'house',    href: base + 'index.html' },
    { id: 'assistant', label: 'Diagnostic IA', icon: 'sparkles', href: base + 'pages/assistant.html' }
  ];
  el.innerHTML = `
    <header class="nav" id="nav">
      <div class="nav-in">
        <a class="logo" href="${links[0].href}" aria-label="SAVIA — accueil">
          <span class="logo-mark"><i data-lucide="printer"></i></span><span>SAVIA</span>
        </a>
        <nav class="nav-links" id="navLinks" aria-label="Navigation principale">
          <span class="nav-pill" id="navPill" aria-hidden="true"></span>
          ${links.map(l => `<a class="nav-link ${l.id === page ? 'active' : ''}" href="${l.href}" ${l.id === page ? 'aria-current="page"' : ''}><i data-lucide="${l.icon}"></i><span>${l.label}</span></a>`).join('')}
        </nav>
        <button class="theme-btn" data-theme-toggle aria-label="Changer de thème clair / sombre" title="Thème clair / sombre">
          <span class="ti ti-moon"><i data-lucide="moon"></i></span>
          <span class="ti ti-sun"><i data-lucide="sun"></i></span>
        </button>
      </div>
    </header>`;

  // Pastille qui glisse vers le lien survolé, puis revient sur la page active
  const wrap = document.getElementById('navLinks');
  const pill = document.getElementById('navPill');
  const items = [...wrap.querySelectorAll('.nav-link')];
  const getActive = () => wrap.querySelector('.nav-link.active');

  function moveTo(link) {
    if (!link) { pill.classList.remove('ready'); return; }
    pill.style.width = link.offsetWidth + 'px';
    pill.style.transform = `translateX(${link.offsetLeft}px)`;
    pill.classList.add('ready');
  }
  const place = () => moveTo(getActive());

  items.forEach(l => {
    l.addEventListener('mouseenter', () => moveTo(l));
    l.addEventListener('focus', () => moveTo(l));
    l.addEventListener('blur', place);
  });
  wrap.addEventListener('mouseleave', place);

  document.addEventListener('DOMContentLoaded', () => setTimeout(place, 50));
  window.addEventListener('load', place);
  window.addEventListener('resize', place);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(place);
})();
