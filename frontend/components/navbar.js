const SaviaHeader = (() => {
  function render(el, { title = '', subtitle = '' } = {}) {
    if (!el) return;
    el.innerHTML = `
      <button class="icon-btn menu-toggle" id="menuToggle" aria-label="Ouvrir le menu"><i data-lucide="menu"></i></button>
      <div class="header-title"><h1>${title}</h1><p>${subtitle}</p></div>
      <div class="header-spacer"></div>
      <form class="search-box" id="headerSearch" role="search">
        <i data-lucide="search"></i>
        <input type="search" name="q" placeholder="Rechercher un manuel, un équipement…" aria-label="Recherche">
      </form>
      <button class="icon-btn" aria-label="Notifications" id="notifBtn"><i data-lucide="bell"></i><span class="dot"></span></button>
      <div class="profile">
        <button class="profile-btn" id="profileBtn" aria-haspopup="true">
          <span class="avatar">TS</span><i data-lucide="chevron-down" class="chev"></i>
        </button>
        <div class="dropdown" id="profileMenu">
          <a href="settings.html"><i data-lucide="user"></i>Mon profil</a>
          <a href="settings.html"><i data-lucide="sliders-horizontal"></i>Préférences</a>
          <a href="history.html"><i data-lucide="history"></i>Historique</a>
          <hr>
          <button class="danger" id="logoutBtn"><i data-lucide="log-out"></i>Déconnexion</button>
        </div>
      </div>`;

    const menu = el.querySelector('#profileMenu');
    el.querySelector('#profileBtn').addEventListener('click', e => { e.stopPropagation(); menu.classList.toggle('show'); });
    document.addEventListener('click', () => menu.classList.remove('show'));
    el.querySelector('#headerSearch').addEventListener('submit', e => {
      e.preventDefault();
      const q = new FormData(e.target).get('q').trim();
      if (q) location.href = 'documentation.html?q=' + encodeURIComponent(q);
    });
    el.querySelector('#notifBtn').addEventListener('click', () => SAVIA.toast('Aucune nouvelle notification'));
    el.querySelector('#logoutBtn').addEventListener('click', () => SAVIA.toast('Déconnexion (à connecter à l’API)'));
  }
  return { render };
})();
