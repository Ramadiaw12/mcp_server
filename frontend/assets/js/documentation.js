(async function () {
  const docs = await SaviaAPI.getDocuments();
  const $ = id => document.getElementById(id);
  const list = $('docs'), q = $('q'), fType = $('fType'), fEq = $('fEq');

  [...new Set(docs.map(d => d.type))].forEach(t => fType.add(new Option(t, t)));
  [...new Set(docs.map(d => d.equipment))].forEach(t => fEq.add(new Option(t, t)));
  q.value = SAVIA.param('q') || '';

  function draw() {
    const term = q.value.toLowerCase().trim();
    const res = docs.filter(d =>
      (!term || d.name.toLowerCase().includes(term) || d.equipment.toLowerCase().includes(term)) &&
      (!fType.value || d.type === fType.value) && (!fEq.value || d.equipment === fEq.value));
    if (!res.length) {
      list.innerHTML = `<div class="card empty" style="grid-column:1/-1"><i data-lucide="file-search"></i>Aucun document ne correspond à votre recherche.</div>`;
      return refreshIcons();
    }
    list.innerHTML = res.map(d => `
      <article class="card hover doc-card">
        <div class="doc-top">
          <span class="icon-box red"><i data-lucide="file-text"></i></span>
          <div><h4>${SAVIA.esc(d.name)}</h4><span class="badge badge-info plain">${SAVIA.esc(d.type)}</span></div>
        </div>
        <div class="doc-meta">
          <span><i data-lucide="cpu"></i>${SAVIA.esc(d.equipment)}</span>
          <span><i data-lucide="files"></i>${d.pages} pages</span>
          <span><i data-lucide="calendar"></i>${d.added}</span>
        </div>
        <div class="doc-foot">
          <small class="muted">PDF</small>
          <button class="btn btn-secondary btn-sm" data-open="${d.id}"><i data-lucide="eye"></i>Consulter</button>
        </div>
      </article>`).join('');
    refreshIcons();
  }

  [q, fType, fEq].forEach(el => el.addEventListener('input', draw));
  list.addEventListener('click', e => { if (e.target.closest('[data-open]')) SAVIA.toast('Ouverture du document (à connecter à l’API)'); });
  $('vGrid').onclick = () => { list.classList.remove('is-list'); $('vGrid').classList.add('active'); $('vList').classList.remove('active'); };
  $('vList').onclick = () => { list.classList.add('is-list'); $('vList').classList.add('active'); $('vGrid').classList.remove('active'); };
  draw();
})();
