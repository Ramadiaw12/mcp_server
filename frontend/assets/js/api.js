/* Connexion à l'API SAVIA. La session est un cookie HttpOnly géré par le backend. */
const SAVIA_CONFIG = {
  API_BASE: '/api',            // ← URL de base du backend SAVIA (ex. 'http://localhost:8000/api')
  TIMEOUT_MS: 60000,
  paths: {                     // ← à adapter aux routes réelles du backend
    login: '/auth/login', register: '/auth/register', logout: '/auth/logout', me: '/auth/me',
    forgot: '/auth/forgot-password', reset: '/auth/reset-password',
    chat: '/chat', conversations: '/conversations'
  },
  chatPayload: (question, conversationId) =>
    conversationId ? { question, conversation_id: conversationId } : { question },
  chatResult(data) {
    if (typeof data === 'string') return { text: data, sources: [], conversationId: null };
    return {
      text: String(data.answer ?? data.response ?? data.reply ?? data.message ?? data.text ?? data.result ?? ''),
      sources: normSources(data.sources ?? data.references ?? data.documents),
      conversationId: data.conversation_id ?? data.conversationId ?? null
    };
  }
};

function normSources(raw) {
  return (Array.isArray(raw) ? raw : []).map(s => {
    if (typeof s === 'string') return s;
    const name = s.source ?? s.name ?? s.title ?? s.document ?? s.file ?? '';
    return s.page ? `${name} · p. ${s.page}` : name;
  }).filter(Boolean);
}

class ApiError extends Error {
  constructor(message, status, fields) { super(message); this.name = 'ApiError'; this.status = status; this.fields = fields || {}; }
}

const DEFAULT_MSG = {
  400: 'Requête invalide.', 401: 'Identifiants incorrects ou session expirée.', 403: 'Accès refusé.',
  404: 'Ressource introuvable.', 409: 'Un compte existe déjà avec cet e-mail.',
  422: 'Certaines informations sont invalides.', 429: 'Trop de tentatives. Réessayez dans quelques minutes.'
};

function readError(data, status) {
  let message = '', fields = {};
  if (data && typeof data === 'object') {
    const d = data.detail ?? data.message ?? data.error;
    if (typeof d === 'string') message = d;
    else if (Array.isArray(d)) d.forEach(it => {
      const k = Array.isArray(it.loc) ? String(it.loc[it.loc.length - 1]) : '';
      if (k) fields[k] = it.msg || 'Valeur invalide';
    });
    if (data.errors && typeof data.errors === 'object' && !Array.isArray(data.errors)) Object.assign(fields, data.errors);
  } else if (typeof data === 'string' && data.length < 200) message = data;
  if (!message) message = DEFAULT_MSG[status] || (status >= 500 ? 'Le serveur SAVIA est momentanément indisponible. Réessayez plus tard.' : 'Une erreur est survenue.');
  return { message, fields };
}

async function http(path, { method = 'GET', body } = {}) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), SAVIA_CONFIG.TIMEOUT_MS);
  let res;
  try {
    res = await fetch(SAVIA_CONFIG.API_BASE + path, {
      method, credentials: 'include', cache: 'no-store', signal: ctrl.signal,
      headers: { Accept: 'application/json', ...(body ? { 'Content-Type': 'application/json' } : {}) },
      body: body ? JSON.stringify(body) : undefined
    });
  } catch (e) {
    throw new ApiError(e.name === 'AbortError' ? 'Le serveur met trop de temps à répondre.' : 'Impossible de joindre le serveur SAVIA. Vérifiez votre connexion.', 0);
  } finally { clearTimeout(timer); }
  let data = null;
  if (res.status !== 204) {
    const type = res.headers.get('content-type') || '';
    data = type.includes('json') ? await res.json().catch(() => null) : await res.text().catch(() => null);
  }
  if (!res.ok) { const { message, fields } = readError(data, res.status); throw new ApiError(message, res.status, fields); }
  return data;
}

/* ===== Authentification : toutes les décisions viennent du backend ===== */
const SaviaAuth = {
  user: null,
  async me() {
    try {
      const d = await http(SAVIA_CONFIG.paths.me);
      this.user = d && d.user ? d.user : d;
      return this.user;
    } catch (e) {
      if (e.status === 401 || e.status === 403) { this.user = null; return null; }
      throw e;
    }
  },
  login:    (email, password)       => http(SAVIA_CONFIG.paths.login,    { method: 'POST', body: { email, password } }),
  register: (name, email, password) => http(SAVIA_CONFIG.paths.register, { method: 'POST', body: { name, email, password } }),
  logout:   ()                      => http(SAVIA_CONFIG.paths.logout,   { method: 'POST' }),
  forgot:   (email)                 => http(SAVIA_CONFIG.paths.forgot,   { method: 'POST', body: { email } }),
  reset:    (token, password)       => http(SAVIA_CONFIG.paths.reset,    { method: 'POST', body: { token, password } })
};

/* ===== Chat et historique (propres à l'utilisateur connecté) ===== */
const SaviaAPI = {
  async ask(question, conversationId) {
    const d = await http(SAVIA_CONFIG.paths.chat, { method: 'POST', body: SAVIA_CONFIG.chatPayload(question, conversationId) });
    return SAVIA_CONFIG.chatResult(d);
  },
  async listConversations() {
    const d = await http(SAVIA_CONFIG.paths.conversations);
    const arr = Array.isArray(d) ? d : (d?.conversations ?? d?.items ?? []);
    return arr.map(c => ({ id: c.id ?? c.conversation_id, title: c.title ?? c.name ?? 'Conversation', date: c.updated_at ?? c.created_at ?? c.date ?? null }));
  },
  async getConversation(id) {
    const d = await http(SAVIA_CONFIG.paths.conversations + '/' + encodeURIComponent(id));
    return (d?.messages ?? d?.history ?? []).map(m => ({
      role: (m.role === 'user' || m.role === 'human') ? 'user' : 'bot',
      text: String(m.content ?? m.text ?? m.message ?? ''),
      sources: normSources(m.sources)
    }));
  }
};
