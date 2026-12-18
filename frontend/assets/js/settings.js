(function () {
  const compact = document.getElementById('optCompact');
  const motion = document.getElementById('optMotion');
  compact.checked = localStorage.getItem('savia.compact') === '1';
  motion.checked = localStorage.getItem('savia.reduceMotion') === '1';

  compact.addEventListener('change', () => {
    document.body.classList.toggle('compact', compact.checked);
    localStorage.setItem('savia.compact', compact.checked ? '1' : '0');
  });
  motion.addEventListener('change', () => {
    document.body.classList.toggle('reduce-motion', motion.checked);
    localStorage.setItem('savia.reduceMotion', motion.checked ? '1' : '0');
  });

  document.getElementById('profileForm').addEventListener('submit', e => {
    e.preventDefault(); SAVIA.toast('Profil enregistré (à connecter à l’API)');
  });
  document.querySelectorAll('[data-t]').forEach(b => b.addEventListener('click', () => SAVIA.toast(b.dataset.t)));
})();
