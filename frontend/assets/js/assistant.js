(function () {
  const messages = document.getElementById('messages');
  SaviaChat.init({
    messages,
    form: document.getElementById('composer'),
    input: document.getElementById('input'),
    send: document.getElementById('send'),
    suggestions: document.getElementById('suggestions')
  });

  function welcome() {
    messages.innerHTML = '';
    SaviaChat.addAssistant({
      text: 'Bonjour ! Je suis l’assistant SAVIA. Décrivez-moi la panne ou l’équipement concerné : je m’appuie sur vos manuels techniques et je cite toujours mes sources.'
    });
  }
  welcome();

  document.getElementById('newChat').addEventListener('click', welcome);

  const q = SAVIA.param('q');
  if (q) SaviaChat.send(q);
})();
