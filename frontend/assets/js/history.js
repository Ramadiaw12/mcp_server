(async function () {
  const items = await SaviaAPI.getHistory();
  const box = document.getElementById('hist');
  const META = {
    conversation: { icon: 'message-square', tone: '',      label: 'Conversation', btn: 'Reprendre', href: i => 'assistant.html?q=' + encodeURIComponent(i.q) },
    recherche:    { icon: 'search',         tone: 'teal',  label: 'Recherche',    btn: 'Relancer',  href: i => 'documentation.html?q=' + encodeURIComponent(i.q) },
    garantie:     { icon: 'shield-check',   tone: 'green', label: 'Garantie',     btn: 'Revoir',    href: i => 'warranty.html?q=' + encodeURIComponent(i.q) }
  };

  function draw(kind) {
    const res = items.filter(i => kind === 'all' || i.kind === kind);
    if (!res.length) { box.innerHTML = `<div class="empty"><i data-lucide="inbox"></i>Aucun élément.</div>`; return refreshIcons(); }
    box.innerHTML = res.map(i => {
      const m = META[i.kind];
      return `<div class="list-item">
        <span class="icon-box ${m.tone}"><i data-lucide="${m.icon}"></i></span>
        <div class="grow"><b>${SAVIA.esc(i.title)}</b><small>${m.label} · ${i.date} à ${i.time}</small></div>
        <a class="btn btn-secondary btn-sm" href="${m.href(i)}">${m.btn}</a>
      </div>`;
    }).join('');
    refreshIcons();
  }

  document.getElementById('tabs').addEventListener('click', e => {
    const t = e.target.closest('.tab'); if (!t) return;
    document.querySelectorAll('.tab').forEach(x => x.classList.toggle('active', x === t));
    draw(t.dataset.k);
  });
  draw('all');
})();
