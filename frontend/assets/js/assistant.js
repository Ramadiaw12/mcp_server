(async function () {
  const guard = document.getElementById('guard');
  const toLogin = () => location.replace('login.html?need=1');
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  // 1) Accès réservé : c'est le backend qui répond (GET /auth/me), jamais le navigateur
  let user;
  try { user = await SaviaAuth.me(); }
  catch (e) {
    guard.innerHTML = `<p>${esc(e.message)}</p><button class="btn btn-primary btn-sm" type="button" onclick="location.reload()">Réessayer</button>`;
    return;
  }
  if (!user) return toLogin();
  guard.remove();

  // 2) Historique de l'utilisateur connecté
  const hist = document.getElementById('hist');
  const overlay = document.getElementById('histOverlay');
  const list = document.getElementById('histList');
  let activeId = null;
  const openDrawer = () => { hist.classList.add('open'); overlay.classList.add('show'); };
  const closeDrawer = () => { hist.classList.remove('open'); overlay.classList.remove('show'); };
  document.getElementById('histOpen').addEventListener('click', openDrawer);
  document.getElementById('histClose').addEventListener('click', closeDrawer);
  overlay.addEventListener('click', closeDrawer);

  const fmt = d => { if (!d) return ''; const t = new Date(d); return isNaN(t) ? '' : t.toLocaleDateString('fr-FR', { day: 'numeric', month: 'short' }); };
  const mark = () => list.querySelectorAll('.hist-item').forEach(b => b.classList.toggle('active', activeId != null && b.dataset.id === String(activeId)));

  async function loadHistory(id) {
    if (id != null) activeId = id;
    try {
      const items = await SaviaAPI.listConversations();
      list.innerHTML = items.length
        ? items.map(c => `<button class="hist-item" type="button" data-id="${esc(c.id)}"><i data-lucide="message-square"></i><span class="t">${esc(c.title)}</span><small>${esc(fmt(c.date))}</small></button>`).join('')
        : '<p class="hist-empty">Vos conversations apparaîtront ici.</p>';
      refreshIcons(); mark();
    } catch (e) {
      if (e.status === 401) return toLogin();
      list.innerHTML = '<p class="hist-empty">Historique momentanément indisponible.</p>';
    }
  }

  list.addEventListener('click', e => {
    const b = e.target.closest('.hist-item'); if (!b) return;
    activeId = b.dataset.id; mark(); SaviaChat.open(b.dataset.id); closeDrawer();
  });
  document.getElementById('newChat').addEventListener('click', () => { activeId = null; mark(); closeDrawer(); });

  // 3) Chat
  const input = document.getElementById('input');
  SaviaChat.init({
    messages: document.getElementById('messages'),
    form: document.getElementById('composer'),
    input,
    send: document.getElementById('send'),
    newChat: document.getElementById('newChat'),
    onChange: id => loadHistory(id)
  });
  loadHistory();

  const q = new URLSearchParams(location.search).get('q');
  if (q) { input.value = q; input.dispatchEvent(new Event('input')); }
  input.focus();

  // 4) Retour arrière après déconnexion : revérifier la session
  window.addEventListener('pageshow', e => {
    if (e.persisted) SaviaAuth.me().then(u => { if (!u) toLogin(); }).catch(() => {});
  });
})();
