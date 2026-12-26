
(async function () {
  const guard = document.getElementById('guard');

  // Authentification temporairement désactivée :
  // les routes /auth ne sont pas encore disponibles dans FastAPI.
  guard?.remove();

  const hist = document.getElementById('hist');
  const overlay = document.getElementById('histOverlay');
  const list = document.getElementById('histList');

  let activeId = null;

  const openDrawer = () => {
    hist?.classList.add('open');
    overlay?.classList.add('show');
  };

  const closeDrawer = () => {
    hist?.classList.remove('open');
    overlay?.classList.remove('show');
  };

  document.getElementById('histOpen')?.addEventListener('click', openDrawer);
  document.getElementById('histClose')?.addEventListener('click', closeDrawer);
  overlay?.addEventListener('click', closeDrawer);

  // L'historique sera connecté lorsque les routes PostgreSQL seront prêtes.
  if (list) {
    list.innerHTML =
      '<p class="hist-empty">L’historique des conversations sera bientôt disponible.</p>';
  }

  document.getElementById('newChat')?.addEventListener('click', () => {
    activeId = null;
    SaviaChat.reset();
    closeDrawer();
  });

  const input = document.getElementById('input');

  SaviaChat.init({
    messages: document.getElementById('messages'),
    form: document.getElementById('composer'),
    input,
    send: document.getElementById('send'),
    newChat: document.getElementById('newChat'),
    onChange: id => {
      activeId = id;
    }
  });

  const question = new URLSearchParams(location.search).get('q');

  if (question) {
    input.value = question;
    input.dispatchEvent(new Event('input'));
  }

  input?.focus();
})();
