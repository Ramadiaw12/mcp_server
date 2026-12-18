(async function () {
  let items = await SaviaAPI.getEquipment();
  const body = document.getElementById('eqBody');
  const dlg = document.getElementById('eqDialog');

  function draw() {
    const t = document.getElementById('eqSearch').value.toLowerCase();
    const res = items.filter(i => Object.values(i).join(' ').toLowerCase().includes(t));
    body.innerHTML = res.length ? res.map(i => `
      <tr>
        <td><b>${SAVIA.esc(i.serial)}</b></td><td>${SAVIA.esc(i.brand)}</td><td>${SAVIA.esc(i.model)}</td>
        <td>${SAVIA.esc(i.type)}</td><td>${SAVIA.badge(i.status)}</td>
        <td><button class="btn btn-secondary btn-sm" data-s="${SAVIA.esc(i.serial)}">Détails</button></td>
      </tr>`).join('') : `<tr><td colspan="6" class="empty">Aucun équipement trouvé.</td></tr>`;
    refreshIcons();
  }

  document.getElementById('eqSearch').addEventListener('input', draw);

  body.addEventListener('click', e => {
    const b = e.target.closest('[data-s]'); if (!b) return;
    const i = items.find(x => x.serial === b.dataset.s);
    document.getElementById('eqDetails').innerHTML = `
      <dt>N° de série</dt><dd>${SAVIA.esc(i.serial)}</dd><dt>Marque</dt><dd>${SAVIA.esc(i.brand)}</dd>
      <dt>Modèle</dt><dd>${SAVIA.esc(i.model)}</dd><dt>Type</dt><dd>${SAVIA.esc(i.type)}</dd>
      <dt>Statut</dt><dd>${SAVIA.badge(i.status)}</dd><dt>Date d’achat</dt><dd>${SAVIA.esc(i.purchase || '—')}</dd>`;
    document.getElementById('dlgWarranty').href = 'warranty.html?q=' + encodeURIComponent(i.serial);
    dlg.showModal(); refreshIcons();
  });
  document.getElementById('closeDlg').onclick = () => dlg.close();
  dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });

  document.getElementById('eqForm').addEventListener('submit', async e => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.target));
    data.purchase = new Date().toLocaleDateString('fr-FR');
    await SaviaAPI.addEquipment(data);
    items.unshift(data); draw(); e.target.reset();
    SAVIA.toast('Équipement ajouté');
  });
  draw();
})();
