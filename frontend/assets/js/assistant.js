(async function () {
  const guard = document.getElementById('guard');
  const hist = document.getElementById('hist');
  const overlay = document.getElementById('histOverlay');
  const list = document.getElementById('histList');
  const input = document.getElementById('input');

  let activeId = null;

  const openDrawer = () => {
    hist?.classList.add('open');
    overlay?.classList.add('show');
  };

  const closeDrawer = () => {
    hist?.classList.remove('open');
    overlay?.classList.remove('show');
  };

  document.getElementById('histOpen')
    ?.addEventListener('click', openDrawer);

  document.getElementById('histClose')
    ?.addEventListener('click', closeDrawer);

  overlay?.addEventListener('click', closeDrawer);

  function formatDate(value) {
    if (!value) return '';

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) return '';

    return date.toLocaleDateString('fr-FR', {
      day: '2-digit',
      month: 'short'
    });
  }

  async function loadHistory() {
    if (!list) return;

    list.innerHTML = '<p class="hist-empty">Chargement de l’historique…</p>';

    try {
      const conversations = await SaviaAPI.listConversations();

      if (!conversations.length) {
        list.innerHTML =
          '<p class="hist-empty">Aucune conversation pour le moment.</p>';
        return;
      }

      list.innerHTML = '';

      conversations.forEach(conversation => {
        const item = document.createElement('div');
        item.className = 'hist-item';

        if (conversation.id === activeId) {
          item.classList.add('active');
        }

        const openButton = document.createElement('button');
        openButton.type = 'button';
        openButton.className = 'hist-item-open';

        const title = document.createElement('span');
        title.className = 'hist-item-title';
        title.textContent = conversation.title || 'Nouvelle conversation';

        const date = document.createElement('small');
        date.textContent = formatDate(conversation.date);

        openButton.append(title, date);

        openButton.addEventListener('click', async () => {
          activeId = conversation.id;
          await SaviaChat.open(conversation.id);
          closeDrawer();
          renderActiveItem();
        });

        const deleteButton = document.createElement('button');
        deleteButton.type = 'button';
        deleteButton.className = 'hist-item-delete';
        deleteButton.textContent = '×';
        deleteButton.title = 'Supprimer cette conversation';
        deleteButton.setAttribute(
          'aria-label',
          'Supprimer ' + (conversation.title || 'cette conversation')
        );

        deleteButton.addEventListener('click', async event => {
          event.stopPropagation();

          const confirmed = window.confirm(
            'Supprimer définitivement cette conversation ?'
          );

          if (!confirmed) return;

          deleteButton.disabled = true;

          try {
            await SaviaAPI.deleteConversation(conversation.id);

            if (activeId === conversation.id) {
              activeId = null;
              SaviaChat.reset();
            }

            await loadHistory();
          } catch (error) {
            window.alert(error.message || 'Impossible de supprimer la conversation.');
            deleteButton.disabled = false;
          }
        });

        item.append(openButton, deleteButton);
        list.appendChild(item);
      });

    } catch (error) {
      list.innerHTML = '';

      const message = document.createElement('p');
      message.className = 'hist-empty';
      message.textContent =
        error.message || 'Impossible de charger votre historique.';

      list.appendChild(message);
    }
  }

  function renderActiveItem() {
    list?.querySelectorAll('.hist-item').forEach(item => {
      item.classList.remove('active');
    });
  }

  document.getElementById('newChat')?.addEventListener('click', () => {
    activeId = null;
    SaviaChat.reset();
    closeDrawer();
    renderActiveItem();
  });

  SaviaChat.init({
    messages: document.getElementById('messages'),
    form: document.getElementById('composer'),
    input,
    send: document.getElementById('send'),
    onChange: async id => {
      activeId = id;
      await loadHistory();
    }
  });

  guard?.remove();

  await loadHistory();

  const question = new URLSearchParams(location.search).get('q');

  if (question && input) {
    input.value = question;
    input.dispatchEvent(new Event('input'));
    input.focus();
  } else {
    input?.focus();
  }
})();