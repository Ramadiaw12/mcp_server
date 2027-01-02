
/* Configuration de l'API FastAPI SAVIA */
const SAVIA_CONFIG = {
  API_BASE: `http://${window.location.hostname}:8000`,
  TIMEOUT_MS: 600000,

  paths: {
    login: '/api/v1/auth/login',
    register: '/api/v1/auth/register',
    logout: '/api/v1/auth/logout',
    me: '/api/v1/auth/me',
    forgot: '/api/v1/auth/forgot-password',
    reset: '/api/v1/auth/reset-password',

    chat: '/api/v1/chat',
    conversations: '/api/v1/conversations'
  },

  chatPayload: (question, threadId) => ({
    question,
    thread_id: threadId || null
  }),

  chatResult(data) {
    if (typeof data === 'string') {
      return { text: data, sources: [], conversationId: null };
    }

    return {
      text: String(data?.answer ?? ''),
      sources: normSources(data?.sources),
      conversationId: data?.thread_id ?? null
    };
  }
};

function normSources(raw) {
  return (Array.isArray(raw) ? raw : [])
    .map(source => {
      if (typeof source === 'string') return source;

      const name =
        source.source ??
        source.name ??
        source.title ??
        source.document ??
        source.file ??
        '';

      return source.page ? `${name} · p. ${source.page}` : name;
    })
    .filter(Boolean);
}

class ApiError extends Error {
  constructor(message, status, fields) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.fields = fields || {};
  }
}

const DEFAULT_MSG = {
  400: 'Requête invalide.',
  401: 'Identifiants incorrects ou session expirée.',
  403: 'Accès refusé.',
  404: 'Ressource introuvable.',
  409: 'Un compte existe déjà avec cet e-mail.',
  422: 'Certaines informations sont invalides.',
  429: 'Trop de tentatives. Réessayez dans quelques minutes.'
};

function readError(data, status) {
  let message = '';
  const fields = {};

  if (data && typeof data === 'object') {
    const detail = data.detail ?? data.message ?? data.error;

    if (typeof detail === 'string') {
      message = detail;
    } else if (Array.isArray(detail)) {
      detail.forEach(item => {
        const key = Array.isArray(item.loc)
          ? String(item.loc[item.loc.length - 1])
          : '';

        if (key) fields[key] = item.msg || 'Valeur invalide';
      });
    }

    if (data.errors && typeof data.errors === 'object') {
      Object.assign(fields, data.errors);
    }
  } else if (typeof data === 'string' && data.length < 200) {
    message = data;
  }

  if (!message) {
    message = DEFAULT_MSG[status] ||
      (status >= 500
        ? 'Le serveur SAVIA est momentanément indisponible.'
        : 'Une erreur est survenue.');
  }

  return { message, fields };
}

async function http(path, { method = 'GET', body } = {}) {
  const controller = new AbortController();
  const timer = setTimeout(
    () => controller.abort(),
    SAVIA_CONFIG.TIMEOUT_MS
  );

  let response;

  try {
    response = await fetch(SAVIA_CONFIG.API_BASE + path, {
      method,
      credentials: 'include',
      cache: 'no-store',
      signal: controller.signal,
      headers: {
        Accept: 'application/json',
        ...(body ? { 'Content-Type': 'application/json' } : {})
      },
      body: body ? JSON.stringify(body) : undefined
    });
  } catch (error) {
    throw new ApiError(
      error.name === 'AbortError'
        ? 'Le serveur met trop de temps à répondre.'
        : 'Impossible de joindre le serveur SAVIA. Vérifiez votre connexion.',
      0
    );
  } finally {
    clearTimeout(timer);
  }

  let data = null;

  if (response.status !== 204) {
    const contentType = response.headers.get('content-type') || '';

    data = contentType.includes('json')
      ? await response.json().catch(() => null)
      : await response.text().catch(() => null);
  }

  if (!response.ok) {
    const { message, fields } = readError(data, response.status);
    throw new ApiError(message, response.status, fields);
  }

  return data;
}

/* Authentification : conservée pour les futures routes backend */
const SaviaAuth = {
  user: null,

  async me() {
    try {
      const data = await http(SAVIA_CONFIG.paths.me);
      this.user = data?.user ?? data;
      return this.user;
    } catch (error) {
      if (error.status === 401 || error.status === 403) {
        this.user = null;
        return null;
      }
      throw error;
    }
  },

  login: (email, password) =>
    http(SAVIA_CONFIG.paths.login, {
      method: 'POST',
      body: { email, password }
    }),

  register: (name, email, password) =>
    http(SAVIA_CONFIG.paths.register, {
      method: 'POST',
      body: { name, email, password }
    }),

  logout: () =>
    http(SAVIA_CONFIG.paths.logout, { method: 'POST' }),

  forgot: email =>
    http(SAVIA_CONFIG.paths.forgot, {
      method: 'POST',
      body: { email }
    }),

  reset: (token, password) =>
    http(SAVIA_CONFIG.paths.reset, {
      method: 'POST',
      body: { token, password }
    })
};

/* Communication avec le chatbot SAVIA */
const SaviaAPI = {
  async ask(question, threadId) {
    const data = await http(SAVIA_CONFIG.paths.chat, {
      method: 'POST',
      body: SAVIA_CONFIG.chatPayload(question, threadId)
    });

    return SAVIA_CONFIG.chatResult(data);
  },
  async deleteConversation(id) {
    await http(
      SAVIA_CONFIG.paths.conversations + '/' + encodeURIComponent(id),
      { method: 'DELETE' }
    );
  },

  async listConversations() {
    const data = await http(SAVIA_CONFIG.paths.conversations);
    const items = Array.isArray(data)
      ? data
      : (data?.conversations ?? data?.items ?? []);

    return items.map(conversation => ({
      id: conversation.id ?? conversation.thread_id,
      title: conversation.title ?? conversation.name ?? 'Conversation',
      date: conversation.updated_at ?? conversation.created_at ?? null
    }));
  },

  async getConversation(id) {
    const data = await http(
      SAVIA_CONFIG.paths.conversations + '/' + encodeURIComponent(id)
    );

    return (data?.messages ?? data?.history ?? []).map(message => ({
      role: ['user', 'human'].includes(message.role) ? 'user' : 'bot',
      text: String(message.content ?? message.text ?? message.message ?? ''),
      sources: normSources(message.sources)
    }));
  }
};
