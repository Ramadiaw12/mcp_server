(function () {
  const form = document.getElementById('wForm');
  const input = document.getElementById('serial');
  const out = document.getElementById('result');
  const fmt = d => new Date(d).toLocaleDateString('fr-FR');

  function statusOf(w) {
    const now = new Date(), s = new Date(w.start), e = new Date(w.end);
    if (now < s) return 'pending';
    if (now > e) return 'expired';
    return 'active';
  }

  function render(w) {
    if (!w) {
      out.innerHTML = `<div class="card empty"><i data-lucide="search-x"></i><b>Aucune garantie trouvée</b><p>Vérifiez le numéro de série saisi.</p></div>`;
      return refreshIcons();
    }
    const st = statusOf(w);
    const banner = {
      active:  ['active',  'shield-check', 'Garantie active',          'Cet équipement est actuellement couvert.'],
      expired: ['expired', 'shield-x',     'Garantie expirée',         'La période de couverture est terminée.'],
      pending: ['pending', 'clock',        'Garantie non commencée',   'La couverture débutera à la date indiquée.']
    }[st];
    const total = new Date(w.end) - new Date(w.start);
    const pct = Math.max(0, Math.min(100, ((Date.now() - new Date(w.start)) / total) * 100));
    out.innerHTML = `
      <div class="card">
        <div class="result-head">
          <div><h3>${SAVIA.esc(w.equipment)}</h3><span class="card-sub">N° de série : ${SAVIA.esc(w.serial)}</span></div>
          ${SAVIA.badge(st)}
        </div>
        <div class="status-banner ${banner[0]}"><i data-lucide="${banner[1]}"></i><div><b>${banner[2]}</b><small>${banner[3]}</small></div></div>
        <div class="info-grid">
          <div class="info"><small>Type de garantie</small><b>${SAVIA.esc(w.type)}</b></div>
          <div class="info"><small>Date de début</small><b>${fmt(w.start)}</b></div>
          <div class="info"><small>Date de fin</small><b>${fmt(w.end)}</b></div>
        </div>
        <div style="margin-top:14px"><small class="muted">Période écoulée · ${Math.round(pct)} %</small><div class="progress"><i style="width:${pct}%"></i></div></div>
        <h4 style="margin:18px 0 6px;font-size:14px">Conditions</h4>
        <ul class="conditions">${w.conditions.map(c => `<li><i data-lucide="check-circle-2"></i><span>${SAVIA.esc(c)}</span></li>`).join('')}</ul>
      </div>`;
    refreshIcons();
  }

  async function search(serial) {
    serial = serial.trim();
    if (!serial) return;
    out.innerHTML = `<div class="card empty"><i data-lucide="loader"></i>Recherche en cours…</div>`;
    refreshIcons();
    render(await SaviaAPI.getWarranty(serial));
  }

  form.addEventListener('submit', e => { e.preventDefault(); search(input.value); });
  document.querySelectorAll('[data-s]').forEach(b => b.addEventListener('click', () => { input.value = b.dataset.s; search(b.dataset.s); }));
  const s = SAVIA.param('q'); if (s) { input.value = s; search(s); }
})();
