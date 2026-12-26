const SaviaChat = (() => {
  const SUGGESTIONS = [
    { icon: 'octagon-alert', text: 'Mon imprimante affiche une erreur.' },
    { icon: 'file-warning',  text: 'Mon imprimante ne prend pas le papier.' },
    { icon: 'image',         text: 'Mes impressions sont de mauvaise qualité.' },
    { icon: 'wifi-off',      text: 'Mon imprimante n’est pas détectée.' },
    { icon: 'droplets',      text: 'J’ai un problème de toner ou de cartouche.' }
  ];
  let els = {}, busy = false, conversationId = null;

  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const inline = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/`([^`]+)`/g, '<code>$1</code>');
  const scrollDown = () => { els.messages.scrollTop = els.messages.scrollHeight; };

  function format(text) {
    let html = '', list = null;
    const close = () => { if (list) { html += `</${list}>`; list = null; } };
    String(text).replace(/\r/g, '').split('\n').forEach(raw => {
      const line = raw.trim(); let m;
      if (!line) return close();
      if ((m = line.match(/^(\d+)[.)]\s+(.*)/))) { if (list !== 'ol') { close(); html += '<ol class="steps">'; list = 'ol'; } html += `<li>${inline(m[2])}</li>`; }
      else if ((m = line.match(/^[-•*]\s+(.*)/))) { if (list !== 'ul') { close(); html += '<ul class="bullets">'; list = 'ul'; } html += `<li>${inline(m[1])}</li>`; }
      else { close(); m = line.match(/^#{1,4}\s+(.*)/); html += m ? `<h4>${inline(m[1])}</h4>` : `<p>${inline(line)}</p>`; }
    });
    close(); return html;
  }

  function addMsg(role, inner, extra = '') {
    const n = document.createElement('div');
    n.className = 'msg ' + role;
    n.innerHTML = `<div class="av sm ${role === 'user' ? 'me' : ''}"><i data-lucide="${role === 'user' ? 'user' : 'printer'}"></i></div><div class="bubble ${extra}">${inner}</div>`;
    els.messages.appendChild(n); refreshIcons(); scrollDown();
    return n;
  }

  function addBot(res, isError) {
    const sources = (res.sources || []).length
      ? `<div class="sources"><small>Sources</small>${res.sources.map(s => `<span class="src"><i data-lucide="file-text"></i>${esc(s)}</span>`).join('')}</div>` : '';
    return addMsg('bot', (isError ? `<p>${esc(res.text)}</p>` : format(res.text)) + sources, isError ? 'error' : '');
  }

  function welcome() {
    els.messages.innerHTML = '';
    addMsg('bot', `<p><strong>Bonjour ! Je suis SAVIA 👋</strong></p><p>Quel problème rencontrez-vous avec votre imprimante aujourd’hui ? Décrivez-moi la situation et je vous guiderai.</p>`);
    const s = document.createElement('div');
    s.className = 'suggestions'; s.id = 'suggestions';
    s.innerHTML = SUGGESTIONS.map(x => `<button type="button" class="sugg" data-q="${esc(x.text)}"><i data-lucide="${x.icon}"></i>${esc(x.text)}</button>`).join('');
    els.messages.appendChild(s); refreshIcons();
  }

  function reset() {
    if (busy) return;

    conversationId = null;
    welcome();

    if (els.onChange) {
      els.onChange(null);
    }

    els.input?.focus();
  }
  async function open(id) {
    if (busy) return;
    busy = true; els.send.disabled = true;
    els.messages.innerHTML = '';
    addMsg('bot', `<span class="typing"><i></i><i></i><i></i><em>Chargement de la conversation…</em></span>`);
    try {
      const msgs = await SaviaAPI.getConversation(id);
      conversationId = id;
      els.messages.innerHTML = '';
      if (!msgs.length) welcome();
      msgs.forEach(m => m.role === 'user' ? addMsg('user', `<p>${esc(m.text)}</p>`) : addBot({ text: m.text, sources: m.sources }));
    } catch (e) {
      if (e.status === 401 || e.status === 403) {
      els.messages.innerHTML = '';
      addBot({
        text: 'Votre session a expiré. Rechargez la page pour reprendre une session.',
      }, true);
      return;
      }
      els.messages.innerHTML = '';
      addBot({ text: e.status === 404 ? 'Cette conversation est introuvable.' : 'Impossible de charger cette conversation.' }, true);
    } finally { busy = false; els.send.disabled = false; }
  }

  async function send(text) {
    text = (text || '').trim();
    if (!text || busy) return;
    busy = true; els.send.disabled = true;
    document.getElementById('suggestions')?.remove();
    addMsg('user', `<p>${esc(text)}</p>`);
    els.input.value = ''; els.input.style.height = 'auto';
    const typing = addMsg('bot', `<span class="typing"><i></i><i></i><i></i><em>SAVIA analyse votre problème…</em></span>`);
    try {
      const res = await SaviaAPI.ask(text, conversationId);
      typing.remove();
      if (res.conversationId) conversationId = res.conversationId;
      const empty = !res.text.trim();
      addBot(empty ? { text: 'Je n’ai pas reçu de réponse exploitable. Pouvez-vous reformuler votre problème ?', sources: [] } : res, empty);
      if (els.onChange) els.onChange(conversationId);
    } catch (err) {
      typing.remove();
      if (err.status === 401 || err.status === 403) {
      addBot({
        text: 'Votre session a expiré. Rechargez la page pour continuer.',
      }, true);
      return;
      }
      addBot({ text: err instanceof ApiError ? err.message : 'Impossible de joindre SAVIA pour le moment. Réessayez.' }, true);
    } finally { busy = false; els.send.disabled = false; els.input.focus(); }
  }

  function init(o) {
    els = o; welcome();
    o.form.addEventListener('submit', e => { e.preventDefault(); send(o.input.value); });
    o.input.addEventListener('keydown', e => {
      if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); send(o.input.value); }
    });
    o.input.addEventListener('input', () => { o.input.style.height = 'auto'; o.input.style.height = Math.min(o.input.scrollHeight, 130) + 'px'; });
    o.messages.addEventListener('click', e => { const b = e.target.closest('[data-q]'); if (b) send(b.dataset.q); });
  }
  return { init, send, open, reset };
})();
