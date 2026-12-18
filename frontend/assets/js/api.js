/* Couche d'accès aux données SAVIA.
   Passer USE_MOCK à false et adapter API_BASE pour connecter les vraies API. */
const SAVIA_CONFIG = { API_BASE: '/api', USE_MOCK: true };

const SAVIA_MOCK = {
  stats: [
    { id: 'equipments', label: 'Équipements enregistrés', value: 128, icon: 'cpu',          tone: '',      trend: '+6 ce mois' },
    { id: 'active',     label: 'Garanties actives',       value: 94,  icon: 'shield-check', tone: 'green', trend: '73 % du parc' },
    { id: 'expired',    label: 'Garanties expirées',      value: 21,  icon: 'shield-alert', tone: 'red',   trend: '' },
    { id: 'docs',       label: 'Documents techniques',    value: 342, icon: 'book-open',    tone: 'teal',  trend: '+12 ajoutés' }
  ],
  activity: [
    { icon: 'sparkles',     tone: '',      title: 'Panne d’alimentation — onduleur UX-900', meta: 'Assistant IA · il y a 12 min' },
    { icon: 'shield-check', tone: 'green', title: 'Garantie vérifiée — SN-48213-A',         meta: 'Garanties · il y a 1 h' },
    { icon: 'cpu',          tone: 'teal',  title: 'Équipement ajouté — Routeur RX-450',     meta: 'Équipements · il y a 3 h' },
    { icon: 'file-text',    tone: 'amber', title: 'Manuel ajouté — Guide de maintenance MX-200', meta: 'Documentation · hier' }
  ],
  consultations: [
    { doc: 'Manuel de maintenance MX-200',   page: 42, date: 'Aujourd’hui, 09:41' },
    { doc: 'Schéma électrique UX-900',       page: 8,  date: 'Aujourd’hui, 08:15' },
    { doc: 'Guide de dépannage RX-450',      page: 17, date: 'Hier, 16:30' },
    { doc: 'Notice d’utilisation TV-55 Pro', page: 3,  date: 'Hier, 11:02' }
  ],
  documents: [
    { id: 1, name: 'Manuel de maintenance MX-200',   type: 'Maintenance',         equipment: 'MX-200',  pages: 148, added: '12/11/2026' },
    { id: 2, name: 'Schéma électrique UX-900',       type: 'Schéma électrique',   equipment: 'UX-900',  pages: 36,  added: '03/11/2026' },
    { id: 3, name: 'Guide de dépannage RX-450',      type: 'Dépannage',           equipment: 'RX-450',  pages: 72,  added: '28/10/2026' },
    { id: 4, name: 'Notice d’utilisation TV-55 Pro', type: 'Manuel d’utilisation',equipment: 'TV-55',   pages: 54,  added: '19/10/2026' },
    { id: 5, name: 'Procédure de remplacement carte mère MX-200', type: 'Maintenance', equipment: 'MX-200', pages: 24, added: '02/10/2026' },
    { id: 6, name: 'Codes d’erreur onduleur UX-900', type: 'Dépannage',           equipment: 'UX-900',  pages: 18,  added: '21/09/2026' }
  ],
  equipment: [
    { serial: 'SN-48213-A', brand: 'Maxtron',  model: 'MX-200',  type: 'Imprimante industrielle', status: 'operational', purchase: '14/03/2025' },
    { serial: 'SN-30917-B', brand: 'Uniplex',  model: 'UX-900',  type: 'Onduleur',                status: 'maintenance', purchase: '02/09/2023' },
    { serial: 'SN-77120-C', brand: 'Routix',   model: 'RX-450',  type: 'Routeur',                 status: 'operational', purchase: '10/01/2027' },
    { serial: 'SN-55102-D', brand: 'Vistara',  model: 'TV-55 Pro', type: 'Écran professionnel',   status: 'out',         purchase: '21/06/2022' }
  ],
  warranties: {
    'SN-48213-A': { serial: 'SN-48213-A', equipment: 'Maxtron MX-200 — Imprimante industrielle', type: 'Garantie constructeur', start: '2025-03-14', end: '2027-03-14', conditions: ['Pièces et main-d’œuvre couvertes', 'Intervention par un technicien agréé uniquement', 'Hors dommages liés à une mauvaise utilisation'] },
    'SN-30917-B': { serial: 'SN-30917-B', equipment: 'Uniplex UX-900 — Onduleur',               type: 'Garantie standard',     start: '2023-09-02', end: '2025-09-02', conditions: ['Pièces uniquement', 'Batteries exclues après 12 mois'] },
    'SN-77120-C': { serial: 'SN-77120-C', equipment: 'Routix RX-450 — Routeur',                 type: 'Garantie étendue',      start: '2027-01-10', end: '2030-01-10', conditions: ['Remplacement standard sous 48 h', 'Mises à jour firmware incluses'] }
  },
  history: [
    { id: 1, kind: 'conversation', title: 'Panne d’alimentation sur onduleur UX-900', date: '18/12/2026', time: '09:41', q: 'Comment diagnostiquer une panne d’alimentation sur un onduleur UX-900 ?' },
    { id: 2, kind: 'conversation', title: 'Remplacement de la carte mère MX-200',     date: '17/12/2026', time: '16:20', q: 'Quelle est la procédure de remplacement de la carte mère du MX-200 ?' },
    { id: 3, kind: 'recherche',    title: 'Codes d’erreur E-21 / E-34',               date: '17/12/2026', time: '11:05', q: 'codes erreur E-21' },
    { id: 4, kind: 'garantie',     title: 'Garantie SN-48213-A',                      date: '16/12/2026', time: '14:12', q: 'SN-48213-A' },
    { id: 5, kind: 'recherche',    title: 'Schéma électrique UX-900',                 date: '15/12/2026', time: '10:30', q: 'schéma électrique UX-900' },
    { id: 6, kind: 'garantie',     title: 'Garantie SN-30917-B',                      date: '14/12/2026', time: '17:48', q: 'SN-30917-B' }
  ],
  answer: {
    text: 'Voici la procédure recommandée pour diagnostiquer une panne d’alimentation, d’après la documentation technique disponible.',
    steps: [
      'Débrancher l’équipement du secteur et attendre 30 secondes.',
      'Contrôler le cordon d’alimentation et le fusible principal (F1).',
      'Mesurer la tension de sortie du bloc d’alimentation : 12 V ± 5 %.',
      'Inspecter visuellement les condensateurs de la carte d’alimentation.',
      'Remettre sous tension et relever le code d’erreur affiché.'
    ],
    warning: 'Risque électrique : travailler uniquement hors tension et décharger les condensateurs avant toute intervention.',
    sources: [
      { doc: 'Manuel de maintenance MX-200', page: 42 },
      { doc: 'Guide de dépannage RX-450',    page: 17 }
    ]
  }
};

async function saviaRequest(path, options = {}) {
  const res = await fetch(SAVIA_CONFIG.API_BASE + path, {
    headers: { 'Content-Type': 'application/json' }, ...options
  });
  if (!res.ok) throw new Error('Erreur API ' + res.status);
  return res.json();
}
const saviaMock = (data, ms = 350) => new Promise(r => setTimeout(() => r(structuredClone(data)), ms));

const SaviaAPI = {
  getStats:          () => SAVIA_CONFIG.USE_MOCK ? saviaMock(SAVIA_MOCK.stats)         : saviaRequest('/stats'),
  getActivity:       () => SAVIA_CONFIG.USE_MOCK ? saviaMock(SAVIA_MOCK.activity)      : saviaRequest('/activity'),
  getConsultations:  () => SAVIA_CONFIG.USE_MOCK ? saviaMock(SAVIA_MOCK.consultations) : saviaRequest('/consultations'),
  getDocuments:      () => SAVIA_CONFIG.USE_MOCK ? saviaMock(SAVIA_MOCK.documents)     : saviaRequest('/documents'),
  getEquipment:      () => SAVIA_CONFIG.USE_MOCK ? saviaMock(SAVIA_MOCK.equipment)     : saviaRequest('/equipment'),
  addEquipment:      (eq) => SAVIA_CONFIG.USE_MOCK ? saviaMock(eq, 250) : saviaRequest('/equipment', { method: 'POST', body: JSON.stringify(eq) }),
  getHistory:        () => SAVIA_CONFIG.USE_MOCK ? saviaMock(SAVIA_MOCK.history)       : saviaRequest('/history'),
  getWarranty:       (serial) => SAVIA_CONFIG.USE_MOCK
                        ? saviaMock(SAVIA_MOCK.warranties[serial.toUpperCase()] || null, 400)
                        : saviaRequest('/warranty/' + encodeURIComponent(serial)),
  askAssistant:      (question) => SAVIA_CONFIG.USE_MOCK
                        ? saviaMock(SAVIA_MOCK.answer, 1600)
                        : saviaRequest('/assistant', { method: 'POST', body: JSON.stringify({ question }) })
};
