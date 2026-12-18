/* Connexion à l'API SAVIA — le backend n'est pas modifié.
   Adapte API_URL, buildPayload et parseResponse à ton API existante. */
const SAVIA_CONFIG = {
  API_URL: '/api/chat',          // ← à remplacer par l'URL réelle de l'API SAVIA
  TIMEOUT_MS: 60000,
  buildPayload: (question) => ({ question }),
  parseResponse(data) {
    if (typeof data === 'string') return { text: data, sources: [] };
    const text = data.answer ?? data.response ?? data.reply ?? data.message ?? data.text ?? data.result ?? '';
    const raw = data.sources ?? data.references ?? data.documents ?? [];
    const sources = (Array.isArray(raw) ? raw : []).map(s => {
      if (typeof s === 'string') return s;
      const name = s.source ?? s.name ?? s.title ?? s.document ?? s.file ?? '';
      return s.page ? `${name} · p. ${s.page}` : name;
    }).filter(Boolean);
    return { text: String(text), sources };
  }
};

const SaviaAPI = {
  async ask(question) {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), SAVIA_CONFIG.TIMEOUT_MS);
    try {
      const res = await fetch(SAVIA_CONFIG.API_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(SAVIA_CONFIG.buildPayload(question)),
        signal: ctrl.signal
      });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const type = res.headers.get('content-type') || '';
      const data = type.includes('json') ? await res.json() : await res.text();
      return SAVIA_CONFIG.parseResponse(data);
    } finally { clearTimeout(timer); }
  }
};
