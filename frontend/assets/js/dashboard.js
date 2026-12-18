(async function () {
  document.getElementById('quickAsk').addEventListener('submit', e => {
    e.preventDefault();
    const q = new FormData(e.target).get('q').trim();
    location.href = 'assistant.html' + (q ? '?q=' + encodeURIComponent(q) : '');
  });

  const [stats, activity, consult] = await Promise.all([
    SaviaAPI.getStats(), SaviaAPI.getActivity(), SaviaAPI.getConsultations()
  ]);

  document.getElementById('stats').innerHTML = stats.map(s => `
    <div class="card stat hover">
      <span class="icon-box ${s.tone}"><i data-lucide="${s.icon}"></i></span>
      <div><div class="value">${s.value}</div><div class="label">${s.label}</div>
      ${s.trend ? `<div class="trend">${s.trend}</div>` : ''}</div>
    </div>`).join('');

  document.getElementById('activity').innerHTML = activity.map(a => `
    <div class="list-item">
      <span class="icon-box sm ${a.tone}"><i data-lucide="${a.icon}"></i></span>
      <div class="grow"><b>${SAVIA.esc(a.title)}</b><small>${SAVIA.esc(a.meta)}</small></div>
    </div>`).join('');

  document.getElementById('consultations').innerHTML = consult.map(c => `
    <a class="list-item" href="documentation.html?q=${encodeURIComponent(c.doc)}">
      <span class="icon-box sm"><i data-lucide="file-text"></i></span>
      <div class="grow"><b>${SAVIA.esc(c.doc)}</b><small>${SAVIA.esc(c.date)}</small></div>
      <span class="badge badge-info plain">p. ${c.page}</span>
    </a>`).join('');

  refreshIcons();
})();
