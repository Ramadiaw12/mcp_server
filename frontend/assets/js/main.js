window.refreshIcons = () => { if (window.lucide) lucide.createIcons(); };

document.addEventListener('DOMContentLoaded', () => {
  const root = document.documentElement;

  // Thème clair / sombre (mémorisé)
  document.addEventListener('click', e => {
    if (!e.target.closest('[data-theme-toggle]')) return;
    const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    root.classList.add('theme-anim');
    root.dataset.theme = next;
    try { localStorage.setItem('savia.theme', next); } catch (_) {}
    setTimeout(() => root.classList.remove('theme-anim'), 450);
  });

  // Ombre de la navbar au scroll
  const nav = document.getElementById('nav');
  const onScroll = () => nav && nav.classList.toggle('scrolled', window.scrollY > 6);
  onScroll(); window.addEventListener('scroll', onScroll, { passive: true });

  // Apparition progressive des sections
  const items = document.querySelectorAll('[data-reveal]');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(entries => entries.forEach(en => {
      if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
    }), { threshold: .15, rootMargin: '0px 0px -40px 0px' });
    items.forEach(i => io.observe(i));
  } else items.forEach(i => i.classList.add('in'));

  // Halo lumineux qui suit la souris sur les cartes
  document.querySelectorAll('.spot').forEach(c => c.addEventListener('pointermove', e => {
    const r = c.getBoundingClientRect();
    c.style.setProperty('--mx', (e.clientX - r.left) + 'px');
    c.style.setProperty('--my', (e.clientY - r.top) + 'px');
  }));

  refreshIcons();
});
