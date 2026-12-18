(function () {
  const input = document.getElementById('input');
  SaviaChat.init({
    messages: document.getElementById('messages'),
    form: document.getElementById('composer'),
    input,
    send: document.getElementById('send'),
    newChat: document.getElementById('newChat')
  });

  // Pré-remplissage depuis la page d'accueil (catégories de problèmes)
  const q = new URLSearchParams(location.search).get('q');
  if (q) {
    input.value = q;
    input.dispatchEvent(new Event('input'));
  }
  input.focus();
})();
