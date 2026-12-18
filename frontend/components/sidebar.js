const SaviaSidebar = (() => {
  const NAV = [
    { id: 'dashboard',     label: 'Tableau de bord',        icon: 'layout-dashboard', href: 'dashboard.html' },
    { id: 'assistant',     label: 'Assistant IA',           icon: 'sparkles',         href: 'assistant.html' },
    { id: 'documentation', label: 'Documentation technique',icon: 'book-open',        href: 'documentation.html' },
    { id: 'equipment',     label: 'Équipements',            icon: 'cpu',              href: 'equipment.html' },
    { id: 'warranty',      label: 'Garanties',              icon: 'shield-check',     href: 'warranty.html' },
    { id: 'history',       label: 'Historique',             icon: 'history',          href: 'history.html' },
    { id: 'settings',      label: 'Paramètres',             icon: 'settings',         href: 'settings.html' }
  ];

  function render(el, active) {
    if (!el) return;
    el.innerHTML = `
      <a class="brand" href="dashboard.html">
        <div class="brand-logo"><i data-lucide="zap"></i></div>
        <div><div class="brand-name">SAVIA</div><div class="brand-sub">Support après-vente IA</div></div>
      </a>
      <div class="nav-label">Navigation</div>
      <nav class="nav">
        ${NAV.map(n => `
          <a class="nav-link ${n.id === active ? 'active' : ''}" href="${n.href}" ${n.id === active ? 'aria-current="page"' : ''}>
            <i data-lucide="${n.icon}"></i><span>${n.label}</span>
          </a>`).join('')}
      </nav>
      <div class="sidebar-user">
        <div class="avatar">TS</div>
        <div><b>Technicien SAV</b><small>Équipe maintenance</small></div>
      </div>`;
  }
  return { render, NAV };
})();
