window.refreshIcons = () => { if (window.lucide) lucide.createIcons(); };

window.SAVIA = {
  esc: s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])),
  toast(msg) {
    let t = document.querySelector('.toast');
    if (!t) { t = document.createElement('div'); t.className = 'toast'; document.body.appendChild(t); }
    t.innerHTML = `<i data-lucide="check-circle-2"></i><span>${SAVIA.esc(msg)}</span>`;
    refreshIcons(); requestAnimationFrame(() => t.classList.add('show'));
    clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove('show'), 2600);
  },
  badge(status) {
    const map = {
      active:      ['badge-success', 'Active'],
      expired:     ['badge-danger',  'Expirée'],
      pending:     ['badge-warning', 'Non commencée'],
      operational: ['badge-success', 'Opérationnel'],
      maintenance: ['badge-warning', 'En maintenance'],
      out:         ['badge-danger',  'Hors service']
    };
    const [cls, label] = map[status] || ['badge-neutral', status];
    return `<span class="badge ${cls}">${label}</span>`;
  },
  param: k => new URLSearchParams(location.search).get(k)
};

document.addEventListener('DOMContentLoaded', () => {
  const b = document.body;
  SaviaSidebar.render(document.getElementById('sidebar'), b.dataset.page);
  SaviaHeader.render(document.getElementById('header'), { title: b.dataset.title, subtitle: b.dataset.subtitle });

  // Préférences d'affichage
  if (localStorage.getItem('savia.compact') === '1') b.classList.add('compact');
  if (localStorage.getItem('savia.reduceMotion') === '1') b.classList.add('reduce-motion');

  // Menu mobile
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('overlay');
  const close = () => { sidebar.classList.remove('open'); overlay.classList.remove('show'); };
  document.getElementById('menuToggle')?.addEventListener('click', () => {
    sidebar.classList.add('open'); overlay.classList.add('show');
  });
  overlay.addEventListener('click', close);
  sidebar.addEventListener('click', e => { if (e.target.closest('a')) close(); });
  window.addEventListener('resize', () => { if (innerWidth > 900) close(); });

  refreshIcons();
});
