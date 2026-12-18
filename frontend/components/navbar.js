(function () {
  const el = document.getElementById('navbar');
  if (!el) return;
  const base = document.body.dataset.base || '';
  const pages = base + 'pages/';
  const page = document.body.dataset.page;
  const links = [
    { id: 'home',      label: 'Home',          href: base + 'index.html' },
    { id: 'assistant', label: 'Diagnostic IA', href: pages + 'assistant.html' }
  ];
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  el.innerHTML = `
    <header class="nav" id="nav">
      <div class="nav-in">
        <a class="logo" href="${links[0].href}" aria-label="SAVIA — accueil">
          <span class="logo-mark"><i data-lucide="printer"></i></span><span class="logo-word">SAVIA</span>
        </a>
        <nav class="nav-right" aria-label="Navigation principale">
          ${links.map(l => `<a class="nav-link ${l.id === page ? 'active' : ''}" href="${l.href}" ${l.id === page ? 'aria-current="page"' : ''}>${l.label}</a>`).join('')}
          <div class="nav-auth" id="navAuth"></div>
          <button class="theme-btn" data-theme-toggle aria-label="Changer de thème clair / sombre" title="Thème clair / sombre">
            <span class="ti ti-moon"><i data-lucide="moon"></i></span>
            <span class="ti ti-sun"><i data-lucide="sun"></i></span>
          </button>
        </nav>
      </div>
    </header>`;

  const slot = document.getElementById('navAuth');
  const icons = () => window.refreshIcons && window.refreshIcons();

  function guest() {
    slot.innerHTML = `
      <a class="nav-login" href="${pages}login.html" aria-label="Connexion"><i data-lucide="log-in"></i><span class="lbl">Connexion</span></a>
      <a class="btn btn-primary btn-sm nav-signup" href="${pages}register.html">S’inscrire</a>`;
    icons();
  }

  function member(u) {
    const name = u.name || u.full_name || u.username || (u.email || '').split('@')[0] || 'Mon compte';
    const ini = name.trim().split(/\s+/).slice(0, 2).map(w => w[0]).join('').toUpperCase() || 'S';
    slot.innerHTML = `
      <div class="user-menu">
        <button class="user-btn" id="userBtn" type="button" aria-haspopup="true" aria-expanded="false" aria-label="Menu du compte"><span class="user-av">${esc(ini)}</span></button>
        <div class="user-drop" id="userDrop" role="menu">
          <div class="user-info"><b>${esc(name)}</b><small>${esc(u.email || '')}</small></div>
          <a href="${pages}assistant.html" role="menuitem"><i data-lucide="sparkles"></i>Diagnostic IA</a>
          <button type="button" id="logoutBtn" role="menuitem"><i data-lucide="log-out"></i>Déconnexion</button>
        </div>
      </div>`;
    icons();
    const btn = document.getElementById('userBtn'), drop = document.getElementById('userDrop');
    const close = () => { drop.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); };
    btn.addEventListener('click', e => { e.stopPropagation(); const o = drop.classList.toggle('open'); btn.setAttribute('aria-expanded', o); });
    document.addEventListener('click', e => { if (!e.target.closest('.user-menu')) close(); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
    document.getElementById('logoutBtn').addEventListener('click', async () => {
      try { await SaviaAuth.logout(); }
      catch (err) {
        if (err.status !== 401) { alert('La déconnexion a échoué : ' + err.message); return; }
      }
      location.href = base + 'index.html';
    });
  }

  if (window.SaviaAuth) SaviaAuth.me().then(u => (u ? member(u) : guest())).catch(guest);
  else guest();
})();
