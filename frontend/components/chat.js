const SaviaChat = (() => {
  let els = {};
  const esc = s => SAVIA.esc(s);
  const scroll = () => { els.messages.scrollTop = els.messages.scrollHeight; };

  function addUser(text) {
    const n = document.createElement('div');
    n.className = 'msg user';
    n.innerHTML = `<div class="avatar">TS</div><div class="bubble">${esc(text)}</div>`;
    els.messages.appendChild(n); scroll();
  }

  function addTyping() {
    const n = document.createElement('div');
    n.className = 'msg bot';
    n.innerHTML = `<div class="avatar"><i data-lucide="sparkles"></i></div>
      <div class="bubble"><span class="typing"><i></i><i></i><i></i></span><span class="typing-label">SAVIA analyse la documentation…</span></div>`;
    els.messages.appendChild(n); refreshIcons(); scroll();
    return n;
  }

  function addAssistant(a) {
    const n = document.createElement('div');
    n.className = 'msg bot';
    const steps = (a.steps || []).length ? `<ol class="steps">${a.steps.map(s => `<li>${esc(s)}</li>`).join('')}</ol>` : '';
    const warn = a.warning ? `<div class="callout"><i data-lucide="triangle-alert"></i><span>${esc(a.warning)}</span></div>` : '';
    const src = (a.sources || []).length ? `
      <div class="sources"><h5>Sources documentaires</h5>
        ${a.sources.map(s => `
          <a class="source" href="documentation.html?q=${encodeURIComponent(s.doc)}">
            <span class="icon-box sm"><i data-lucide="file-text"></i></span>
            <span class="grow">${esc(s.doc)}</span>
            <span class="badge badge-info plain">p. ${esc(s.page)}</span>
          </a>`).join('')}
      </div>` : '';
    n.innerHTML = `<div class="avatar"><i data-lucide="sparkles"></i></div>
      <div class="bubble"><div>${esc(a.text)}</div>${steps}${warn}${src}</div>`;
    els.messages.appendChild(n); refreshIcons(); scroll();
  }

  async function send(text) {
    text = (text || '').trim();
    if (!text) return;
    addUser(text);
    els.input.value = ''; els.input.style.height = 'auto';
    els.send.disabled = true;
    const typing = addTyping();
    try {
      const answer = await SaviaAPI.askAssistant(text);
      typing.remove(); addAssistant(answer);
    } catch (e) {
      typing.remove();
      addAssistant({ text: 'Une erreur est survenue lors de la génération de la réponse. Veuillez réessayer.' });
    } finally { els.send.disabled = false; els.input.focus(); }
  }

  function init(opts) {
    els = opts;
    els.form.addEventListener('submit', e => { e.preventDefault(); send(els.input.value); });
    els.input.addEventListener('keydown', e => {
      if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(els.input.value); }
    });
    els.input.addEventListener('input', () => {
      els.input.style.height = 'auto';
      els.input.style.height = Math.min(els.input.scrollHeight, 120) + 'px';
    });
    if (els.suggestions) els.suggestions.addEventListener('click', e => {
      const c = e.target.closest('[data-q]'); if (c) send(c.dataset.q);
    });
  }
  return { init, send, addAssistant, addUser };
})();
