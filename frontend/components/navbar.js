(function () {
  const el = document.getElementById('navbar');
  if (!el) return;
  const base = document.body.dataset.base || '';
  const page = document.body.dataset.page;
  const links = [
    { id: 'home',      label: 'Home',          href: base + 'index.html' },
    { id: 'assistant', label: 'Diagnostic IA', href: base + 'pages/assistant.html' }
  ];
  el.innerHTML = `
    <header class="nav" id="nav">
      <div class="nav-in">
        <a class="logo" href="${links[0].href}" aria-label="SAVIA — accueil">
          <span class="logo-mark"><i data-lucide="printer"></i></span><span>SAVIA</span>
        </a>
        <nav class="nav-right" aria-label="Navigation principale">
          ${links.map(l => `<a class="nav-link ${l.id === page ? 'active' : ''}" href="${l.href}" ${l.id === page ? 'aria-current="page"' : ''}>${l.label}</a>`).join('')}
          <button class="theme-btn" data-theme-toggle aria-label="Changer de thème clair / sombre" title="Thème clair / sombre">
            <span class="ti ti-moon"><i data-lucide="moon"></i></span>
            <span class="ti ti-sun"><i data-lucide="sun"></i></span>
          </button>
        </nav>
      </div>
    </header>`;
})();
