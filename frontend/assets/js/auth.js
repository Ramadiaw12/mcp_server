(function () {
  const forms = [...document.querySelectorAll('form[data-auth]')];
  const params = new URLSearchParams(location.search);
  const alertEl = document.getElementById('alert');
  const token = params.get('token');

  const showAlert = (type, msg) => {
    if (!alertEl) return;
    alertEl.className = 'alert show ' + type;
    alertEl.querySelector('span').textContent = msg;
  };
  const hideAlert = () => { if (alertEl) alertEl.className = 'alert'; };
  const emailOk = v => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);
  const box = (f, n) => f.elements[n].closest('.field');
  const setErr = (f, n, msg) => { const b = box(f, n); b.classList.add('invalid'); b.querySelector('.err').textContent = msg; };
  const clearErr = f => { f.querySelectorAll('.field.invalid').forEach(b => b.classList.remove('invalid')); hideAlert(); };
  const loading = (f, on) => { const b = f.querySelector('button[type=submit]'); b.classList.toggle('loading', on); b.disabled = on; };

  function validate(f, type) {
    let ok = true;
    const v = n => (f.elements[n] ? f.elements[n].value : '');
    if (type === 'register' && v('name').trim().length < 2) { setErr(f, 'name', 'Indiquez votre nom (2 caractères minimum).'); ok = false; }
    if (['login', 'register', 'forgot'].includes(type) && !emailOk(v('email').trim())) { setErr(f, 'email', 'Saisissez une adresse e-mail valide.'); ok = false; }
    if (type === 'login' && !v('password')) { setErr(f, 'password', 'Saisissez votre mot de passe.'); ok = false; }
    if (type === 'register' || type === 'reset') {
      if (v('password').length < 8) { setErr(f, 'password', 'Le mot de passe doit contenir au moins 8 caractères.'); ok = false; }
      if (v('confirm') !== v('password')) { setErr(f, 'confirm', 'Les mots de passe ne correspondent pas.'); ok = false; }
    }
    return ok;
  }

  function serverError(f, e, fallback) {
    let shown = false;
    Object.entries(e.fields || {}).forEach(([k, msg]) => { if (f.elements[k]) { setErr(f, k, msg); shown = true; } });
    if (!shown) showAlert('error', fallback || e.message);
  }

  const handlers = {
    async login(f) {
      try {
        await SaviaAuth.login(f.elements.email.value.trim(), f.elements.password.value);
        const u = await SaviaAuth.me();
        if (!u) return showAlert('error', 'Connexion acceptée, mais la session n’a pas été conservée. Vérifiez les cookies (CORS / SameSite) côté backend.');
        location.replace('assistant.html');
      } catch (e) {
        serverError(f, e, e.status === 401 ? 'E-mail ou mot de passe incorrect.' : e.message);
      }
    },
    async register(f) {
      const name = f.elements.name.value.trim(), email = f.elements.email.value.trim(), pwd = f.elements.password.value;
      try { await SaviaAuth.register(name, email, pwd); }
      catch (e) {
        if (e.status === 409 && f.elements.email) return setErr(f, 'email', e.message);
        return serverError(f, e);
      }
      try {
        await SaviaAuth.login(email, pwd);
        if (await SaviaAuth.me()) return location.replace('assistant.html');
      } catch (_) {}
      location.replace('login.html?registered=1');
    },
    async forgot(f) {
      try {
        await SaviaAuth.forgot(f.elements.email.value.trim());
        f.reset();
        showAlert('success', 'Si un compte existe pour cette adresse, un lien de réinitialisation vient d’être envoyé. Pensez à vérifier vos courriers indésirables.');
      } catch (e) { serverError(f, e); }
    },
    async reset(f) {
      try {
        await SaviaAuth.reset(token, f.elements.password.value);
        location.replace('login.html?reset=1');
      } catch (e) {
        serverError(f, e, e.status === 400 || e.status === 404 || e.status === 410 ? 'Ce lien est invalide ou a expiré. Demandez-en un nouveau.' : e.message);
      }
    }
  };

  // Page « mot de passe oublié » : mode demande ou mode réinitialisation
  const forgotForm = document.querySelector('form[data-auth="forgot"]');
  const resetForm = document.querySelector('form[data-auth="reset"]');
  if (forgotForm && resetForm) {
    const resetMode = !!token;
    forgotForm.hidden = resetMode; resetForm.hidden = !resetMode;
    if (resetMode) {
      document.getElementById('title').textContent = 'Nouveau mot de passe';
      document.getElementById('sub').textContent = 'Choisissez un mot de passe solide pour sécuriser votre compte.';
    }
  }

  forms.forEach(f => {
    const type = f.dataset.auth;
    f.setAttribute('novalidate', '');
    f.addEventListener('input', e => { const b = e.target.closest('.field'); if (b) b.classList.remove('invalid'); });
    f.addEventListener('submit', async e => {
      e.preventDefault(); clearErr(f);
      if (!validate(f, type)) return;
      loading(f, true);
      try { await handlers[type](f); } finally { loading(f, false); }
    });
  });

  // Afficher / masquer le mot de passe
  document.querySelectorAll('[data-eye]').forEach(b => b.addEventListener('click', () => {
    const input = b.closest('.control').querySelector('input');
    const show = input.type === 'password';
    input.type = show ? 'text' : 'password';
    b.classList.toggle('on', show);
    b.setAttribute('aria-label', show ? 'Masquer le mot de passe' : 'Afficher le mot de passe');
  }));

  // Indicateur de robustesse (indicatif : le backend valide les règles)
  const meter = document.getElementById('strength');
  const pwd = document.querySelector('form[data-auth="register"] input[name=password], form[data-auth="reset"] input[name=password]');
  if (meter && pwd) {
    const bar = meter.querySelector('i'), label = meter.querySelector('small');
    const levels = [['#E5484D', 'Très faible'], ['#E5484D', 'Faible'], ['#F59E0B', 'Moyen'], ['#3A8F5C', 'Bon'], ['#16A36A', 'Excellent']];
    pwd.addEventListener('input', () => {
      const v = pwd.value; meter.classList.toggle('show', !!v);
      let s = 0;
      if (v.length >= 8) s++; if (v.length >= 12) s++;
      if (/[a-z]/.test(v) && /[A-Z]/.test(v)) s++;
      if (/\d/.test(v)) s++; if (/[^A-Za-z0-9]/.test(v)) s++;
      const lv = levels[Math.max(0, Math.min(4, s - 1))] || levels[0];
      bar.style.width = (Math.max(s, 1) / 5 * 100) + '%'; bar.style.background = lv[0]; label.textContent = 'Robustesse : ' + lv[1];
    });
  }

  // Messages contextuels
  if (params.get('need')) showAlert('info', 'Connectez-vous pour accéder au Diagnostic IA.');
  if (params.get('reset')) showAlert('success', 'Mot de passe mis à jour. Vous pouvez maintenant vous connecter.');
  if (params.get('registered')) showAlert('success', 'Compte créé avec succès. Connectez-vous pour continuer.');

  // Déjà connecté : direction le Diagnostic IA
  if (!token && window.SaviaAuth) SaviaAuth.me().then(u => { if (u) location.replace('assistant.html'); }).catch(() => {});
})();
