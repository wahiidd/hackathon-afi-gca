// AFIF front end: VS Code-like workbench. Features on the left, content (tabs) in the middle, chat shell on the right.

import { t, tInline, LANG, LANGS, setLang, startI18n } from './i18n.js';

// ---------- tiny helpers ----------
class Raw { constructor(s) { this.s = s; } }
const raw = (s) => new Raw(s);
const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const val = (v) => (v instanceof Raw ? v.s : Array.isArray(v) ? v.map(val).join('') : v === false || v == null ? '' : esc(v));
const html = (s, ...v) => raw(s.reduce((a, str, i) => a + str + (i < v.length ? val(v[i]) : ''), ''));
const $ = (sel, el = document) => el.querySelector(sel);

const nf = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 0 });
const nf1 = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 1 });
const tnd = (n) => (n == null ? '—' : `${nf.format(n)} TND`);
const kdt = (n) => (n == null ? '—' : `${nf.format(n)} kDT`);
const pct = (n) => (n == null ? '—' : `${nf1.format(n)} %`);
const day = (d) => (d ? new Date(String(d).length === 10 ? `${d}T00:00:00` : d).toLocaleDateString('fr-FR') : '—');
const when = (d) => (d ? new Date(d).toLocaleString('fr-FR', { dateStyle: 'short', timeStyle: 'short' }) : '—');
const today = () => new Date().toISOString().slice(0, 10);
const hasAr = (s) => /[؀-ۿ]/.test(s || '');
const txt = (s) => html`<span dir="auto" class="${hasAr(s) ? 'ar' : ''}">${s}</span>`;
const q100 = (n, thr = 70) => (n == null ? html`<span class="badge">no update</span>` : html`<span class="badge ${n < thr ? 'bad' : n < 85 ? 'warn' : 'ok'}">${nf1.format(n)}</span>`);

async function api(path, opts = {}) {
  const r = await fetch(`/api${path}`, {
    method: opts.method || (opts.body ? 'POST' : 'GET'),
    headers: opts.body ? { 'Content-Type': 'application/json' } : {},
    body: opts.body ? JSON.stringify(opts.body) : undefined,
    keepalive: !!opts.body || opts.method === 'POST',
  });
  const data = await r.json().catch(() => ({}));
  if (!r.ok) {
    if (r.status === 401 && path !== '/login') { state.user = null; renderLogin(); }
    throw Object.assign(new Error(data.error || `HTTP ${r.status}`), { data, status: r.status });
  }
  return data;
}
const formData = (form) => Object.fromEntries(new FormData(form).entries());

// ---------- icons (codicon-like strokes) ----------
const I = {
  send: '<path d="M5 12h13M13 6l6 6-6 6"/>',
  mic: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3M8 21h8"/>',
  dash: '<path d="M4 20V11M10 20V4M16 20v-6M22 20H2"/>',
  pipe: '<path d="M4 6h10M4 12h16M4 18h10"/><circle cx="18" cy="6" r="2"/><circle cx="18" cy="18" r="2"/>',
  offers: '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h7"/>',
  legal: '<path d="M12 3v18M5 7h14M5 7l-3 7a3 3 0 0 0 6 0zM19 7l-3 7a3 3 0 0 0 6 0zM8 21h8"/>',
  decl: '<path d="M4 4h16v12H8l-4 4z"/><path d="M8 9l3 3 5-5"/>',
  ao: '<path d="M3 21V9l9-6 9 6v12"/><path d="M9 21v-7h6v7"/>',
  proj: '<path d="M3 7h18v13H3zM8 7V4h8v3"/><path d="M3 12h18"/>',
  task: '<path d="M9 6h11M9 12h11M9 18h11"/><path d="M3 6l1.5 1.5L7 5M3 12l1.5 1.5L7 11M3 18l1.5 1.5L7 17"/>',
  team: '<circle cx="9" cy="8" r="3.5"/><path d="M2 20c0-4 3-6 7-6s7 2 7 6"/><circle cx="17.5" cy="9" r="2.5"/><path d="M17 14c3 0 5 2 5 5"/>',
  opp: '<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5M11 8v6M8 11h6"/>',
  chat: '<path d="M4 5h16v11H9l-5 4z"/>',
  x: '<path d="M6 6l12 12M18 6L6 18"/>',
  file: '<path d="M6 3h8l4 4v14H6z"/>',
  folder: '<path d="M3 6h7l2 2h9v11H3z"/>',
  money: '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="3"/><path d="M6 10v4M18 10v4"/>',
  cal: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
  risk: '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18h.01"/>',
  check: '<path d="M9 11l3 3 8-8"/><path d="M20 12v7H4V5h11"/>',
  pdf: '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
  csv: '<path d="M12 4v11M7 10l5 5 5-5M4 20h16"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  out: '<path d="M15 4h4v16h-4M10 8l-4 4 4 4M6 12h11"/>',
  chev: '<path d="M6 9l6 6 6-6"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-7 8-7s8 3 8 7"/>',
};
const icon = (name, size = 24) => raw(`<svg viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${I[name] || I.file}</svg>`);

// ---------- state ----------
const state = { user: null, tabs: [], active: null, freshness: [], sideData: {} };

// Features per role, as described: nothing more.
const FEATURES = {
  superadmin: [
    { id: 'pipelines', title: 'Data pipelines', icon: 'pipe' },
    { id: 'offers', title: 'Offers and approvals', icon: 'offers' },
    { id: 'legal', title: 'Legal data', icon: 'legal' },
    { id: 'declarations', title: 'Declarations', icon: 'decl' },
  ],
  admin: [
    { id: 'portfolio', title: 'Portefeuille des marchés', icon: 'folder', group: 'Tableaux de bord' },
    { id: 'finances', title: 'Finances', icon: 'money', group: 'Tableaux de bord' },
    { id: 'planning', title: 'Planification', icon: 'cal', group: 'Tableaux de bord' },
    { id: 'risks', title: 'Risques et décisions', icon: 'risk', group: 'Tableaux de bord' },
    { id: 'compliance', title: 'Plan de passation – conformité', icon: 'check', group: 'Tableaux de bord' },
    { id: 'aos', title: "Appels d'offres", icon: 'ao' },
    { id: 'projects', title: 'Projects', icon: 'proj' },
    { id: 'tasks', title: 'Distribute work', icon: 'task' },
    { id: 'team', title: 'Agents', icon: 'team' },
  ],
  agent: [
    { id: 'tasks', title: 'My tasks', icon: 'task' },
    { id: 'opportunities', title: 'Opportunities (lots)', icon: 'opp' },
    { id: 'aos', title: "Appels d'offres", icon: 'ao' },
    { id: 'projects', title: 'Follow-up', icon: 'proj' },
  ],
};
const ROLE_LABEL = { superadmin: 'Super admin · PDG', admin: 'Admin · DG', agent: 'Agent' };
const initials = (name = '') => name.replace(/\(.*?\)|\d+/g, '').trim().split(/\s+/).map((w) => w[0]).join('').slice(0, 2).toUpperCase() || '?';

// ---------- theme (light / dark, remembered) ----------
function applyTheme(t) {
  if (t) document.documentElement.dataset.theme = t; else delete document.documentElement.dataset.theme;
}
applyTheme(localStorage.getItem('erp-theme'));
function toggleTheme() {
  const dark = document.documentElement.dataset.theme
    ? document.documentElement.dataset.theme === 'dark'
    : matchMedia('(prefers-color-scheme: dark)').matches;
  const next = dark ? 'light' : 'dark';
  localStorage.setItem('erp-theme', next);
  applyTheme(next);
}

// ---------- boot ----------
async function boot() {
  try { state.user = await api('/me'); renderWorkbench(); }
  catch { renderLogin(); }
}

// The sign-in fields always start empty (after sign-out too): no browser autofill of the last account.
// Only a failed attempt keeps the username that was typed.
function renderLogin(error, keepLogin = '') {
  $('#app').innerHTML = html`
    <div class="login"><form class="login-box" id="loginForm" autocomplete="off">
      <h1>AFIF</h1>
      <p>AFI · appels d'offres, project follow-up and dashboard</p>
      ${error ? html`<div class="msg err">${error}</div>` : ''}
      <label for="login">Username or email</label>
      <input id="login" name="login" autocomplete="off" autocapitalize="none" spellcheck="false" required readonly>
      <label for="password">Password</label>
      <input id="password" name="password" type="password" autocomplete="off" required readonly>
      <button class="btn" type="submit">Sign in</button>
    </form></div>`.s;
  const login = $('#login'), pw = $('#password');
  let typed = false;                                        // a real key press: the person is typing, stop clearing
  for (const el of [login, pw]) {
    el.addEventListener('focus', () => el.removeAttribute('readonly'));
    el.addEventListener('pointerdown', () => el.removeAttribute('readonly'));
    el.addEventListener('keydown', (e) => { if (e.isTrusted) typed = true; });
  }
  const clear = () => { if (!typed) { login.value = keepLogin; pw.value = ''; } };
  clear();
  [50, 300, 800].forEach((ms) => setTimeout(clear, ms));   // browsers autofill a moment after the form appears
  (keepLogin ? pw : login).focus();
  $('#loginForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const typedLogin = login.value;
    try {
      state.user = await api('/login', { body: formData(e.target) });
      state.tabs = []; state.active = null;
      renderWorkbench();
    } catch (err) { renderLogin(err.message, typedLogin); }
  });
}

function renderWorkbench() {
  const u = state.user;
  $('#app').innerHTML = html`
    <div class="wb">
      <aside class="sidebar" aria-label="Explorer">
        <div class="brand"><img class="logo" src="img/afi-logo-blanc.png" alt="AFI – Agence Foncière Industrielle"><div><b>AFIF</b><small>${ROLE_LABEL[u.role]}</small></div></div>
        <nav class="side-body" id="side"></nav>
      </aside>
      <section class="center">
        <header class="topbar">
          <div class="crumb" id="crumb"></div>
          <div class="tools">
            <div class="user">
              <button class="me" id="meBtn" aria-haspopup="menu" aria-expanded="false" aria-label="Profil">
                <span class="av">${initials(u.display_name)}</span>
                <span class="who"><b>${u.display_name}</b><small>${ROLE_LABEL[u.role]}</small></span>${icon('chev', 16)}
              </button>
              <div class="menu" id="meMenu" role="menu" hidden>
                <div class="menu-h"><span class="av">${initials(u.display_name)}</span><div><b>${u.display_name}</b><small>${u.email}</small><small>${ROLE_LABEL[u.role]}</small></div></div>
                <button role="menuitem" data-menu="theme">${icon('sun', 17)} Thème clair / sombre</button>
                <div class="menu-lang" role="group" aria-label="Langue"><small>Langue</small><div class="row">
                  ${Object.entries(LANGS).map(([k, name]) => html`<button role="menuitemradio" data-menu="lang" data-lang="${k}" data-i18n-skip lang="${k}" aria-checked="${k === LANG}">${name}</button>`)}
                </div></div>
                <button role="menuitem" class="out" data-menu="logout">${icon('out', 17)} Se déconnecter</button>
              </div>
            </div>
          </div>
        </header>
        <div class="tabs" id="tabs" role="tablist"></div>
        <div class="content" id="content"></div>
      </section>
      <aside class="chat" aria-label="Chat">
        <div class="chat-h"><img class="av" src="img/afif-bulle.svg" alt="" width="34" height="34">Afif agent</div>
        <div class="chat-log" id="chatLog" aria-live="polite"></div>
        <form class="chat-foot" id="chatForm">
          <div class="chat-box">
            <button class="ic mic" type="button" id="micBtn" title="Message vocal" aria-label="Message vocal">${icon('mic', 18)}</button>
            <textarea name="message" rows="1" placeholder="Écrivez à Afif… (Entrée pour envoyer)" aria-label="Message à Afif" dir="auto"></textarea>
            <button class="ic send" type="submit" title="Envoyer" aria-label="Envoyer">${icon('send', 18)}</button>
          </div>
        </form>
      </aside>
      <footer class="statusbar" id="status"></footer>
    </div>`.s;
  document.querySelector('.wb').addEventListener('click', onClick);
  document.querySelector('.wb').addEventListener('submit', onSubmit);
  document.querySelector('.wb').addEventListener('change', onChange);
  document.querySelector('.wb').addEventListener('input', (e) => { if (e.target.matches('[data-change=sim], [data-change=pen]')) onChange(e); });
  initChat();
  open(FEATURES[u.role][0].id);
  refreshSide();
  refreshStatus();
}

// ---------- tabs ----------
function tabMeta(id) {
  const f = FEATURES[state.user.role].find((x) => x.id === id);
  if (f) return { title: f.title, icon: f.icon };
  const [kind, n] = id.split(':');
  if (kind === 'ao') return { title: `Appel d'offre #${n}`, icon: 'ao' };
  if (kind === 'project') return { title: `Project #${n}`, icon: 'proj' };
  return { title: id, icon: 'file' };
}
function open(id) {
  if (!state.tabs.includes(id)) state.tabs.push(id);
  state.active = id;
  renderTabs();
  renderContent();
}
function closeTab(id) {
  const i = state.tabs.indexOf(id);
  state.tabs.splice(i, 1);
  if (state.active === id) state.active = state.tabs[Math.min(i, state.tabs.length - 1)] || null;
  renderTabs();
  renderContent();
}
function renderTabs() {
  $('#tabs').innerHTML = state.tabs.map((id) => {
    const m = tabMeta(id);
    return html`<div class="tab ${id === state.active ? 'on' : ''}" role="tab" aria-selected="${id === state.active}" data-open="${id}" tabindex="0">
      ${icon(m.icon, 16)}<span class="t">${txt(m.title)}</span><span class="x" data-close="${id}" title="Close">${icon('x', 14)}</span></div>`.s;
  }).join('');
  document.querySelectorAll('.side-item[data-open]').forEach((b) => b.classList.toggle('on', b.dataset.open === state.active));
  const m = state.active ? tabMeta(state.active) : null;
  const f = FEATURES[state.user.role].find((x) => x.id === state.active);
  $('#crumb').innerHTML = m ? html`<small>${f?.group || ROLE_LABEL[state.user.role]}</small><b dir="auto">${m.title}</b>`.s : '';
  document.title = m ? `${t(m.title)} — AFIF` : 'AFIF';
}
async function renderContent() {
  const el = $('#content');
  if (!state.active) {
    el.innerHTML = html`<div class="empty-ed"><div><div class="big">AFIF</div><p>Pick a feature on the left.</p></div></div>`.s;
    return;
  }
  const id = state.active;
  const [kind, n] = id.split(':');
  const view = n ? VIEWS[kind] : VIEWS[id];
  el.innerHTML = '<p class="dim">Loading…</p>';
  try {
    const out = await view(n);
    if (state.active === id) el.innerHTML = out.s;
  } catch (e) {
    if (state.active === id) el.innerHTML = html`<div class="msg err">${e.message}</div>`.s;
  }
}
const reload = () => { renderContent(); refreshSide(); };

// ---------- sidebar & status ----------
async function refreshSide() {
  const role = state.user.role;
  const item = (f) => html`<button class="side-item ${state.active === f.id ? 'on' : ''}" data-open="${f.id}" title="${f.title}">${icon(f.icon, 18)}<span class="t" dir="auto">${f.title}</span><span class="cnt" data-count="${f.id}" hidden></span></button>`;
  const groups = [];
  for (const f of FEATURES[role]) {
    const g = f.group || 'Fonctionnalités';
    let entry = groups.find((x) => x.name === g);
    if (!entry) groups.push(entry = { name: g, items: [] });
    entry.items.push(f);
  }
  const feats = groups.map((g) => html`<div class="side-sec"><span>${g.name}</span></div>${g.items.map(item)}`);
  let extra = '';
  try {
    if (role === 'superadmin') {
      const d = await api('/declarations');
      const pend = d.filter((x) => x.sa_status === 'pending').length;
      state.sideData.counts = { declarations: pend };
    } else {
      const [projects, tasks] = await Promise.all([api('/projects'), api('/tasks')]);
      state.sideData.counts = {
        tasks: tasks.filter((t) => t.status === 'open').length,
        projects: projects.reduce((a, p) => a + p.alerts_proposed, 0),
      };
      extra = html`<div class="side-sec"><span>${role === 'agent' ? 'Mes projets' : 'Projets'}</span><span>${projects.length}</span></div>
        ${projects.slice(0, 30).map((p) => html`<button class="side-item" data-open="project:${p.id}" title="${p.title}">
          <span class="ty" title="${p.type}">${p.type === 'libre' ? 'L' : 'C'}</span><span class="t" dir="auto">${p.title}</span>
          ${p.last_quality != null ? html`<span class="q ${p.last_quality < 70 ? 'bad' : p.last_quality < 85 ? 'warn' : 'ok'}">${Math.round(p.last_quality)}</span>` : ''}</button>`)}`;
    }
  } catch { /* side lists are a convenience */ }
  $('#side').innerHTML = html`${feats}${extra}`.s;
  for (const [k, v] of Object.entries(state.sideData.counts || {})) {
    const b = document.querySelector(`[data-count="${k}"]`);
    if (b && v) { b.hidden = false; b.textContent = v; b.className = `cnt ${k === 'projects' ? '' : 'info'}`; }
  }
  renderTabs();
}
async function refreshStatus() {
  try { state.freshness = await api('/freshness'); } catch { state.freshness = []; }
  const f = state.freshness;
  $('#status').innerHTML = html`<span><span class="dot ${f.some((x) => x.state !== 'ok') ? 'stale' : ''}"></span>Data pool ${f.length ? 'connected' : 'unreachable'}</span>
    ${f.map((x) => html`<span title="${x.source_id}: last refresh ${when(x.last_success)}">${x.source_id} ${day(x.last_success)}</span>`)}
    <span class="sp"></span><span>${state.user.email}</span><span>${ROLE_LABEL[state.user.role]}</span>`.s;
}

// ---------- chat with Afif (LLM agent, gca-agents/afif): reads the ERP through /mcp, only PROPOSES ----------
const CHAT_INTRO = {
  fr: {
    agent: "Bonjour, je suis Afif. Demandez-moi par exemple « Qu'est-ce que je dois faire aujourd'hui ? ». "
      + "Je lis l'ERP et je prépare des propositions ; vous seul les appliquez.",
    admin: "Bonjour, je suis Afif. Je peux résumer les projets, les échéances et les alertes. Je ne décide jamais : "
      + "l'attribution d'un marché reste votre choix.",
    superadmin: "Bonjour, je suis Afif. Posez-moi vos questions sur les marchés publics et leurs règles "
      + "(seuils, délais, pénalités). Je ne décide jamais.",
  },
  ar: {
    agent: 'مرحبًا، أنا عفيف. اسألني مثلًا « ماذا عليّ أن أفعل اليوم؟ ». أقرأ النظام وأُعدّ مقترحات؛ أنت وحدك من يطبّقها.',
    admin: 'مرحبًا، أنا عفيف. أستطيع تلخيص المشاريع والآجال والتنبيهات. لا أقرّر أبدًا: إسناد الصفقة يبقى اختيارك.',
    superadmin: 'مرحبًا، أنا عفيف. اسألني عن الصفقات العمومية وقواعدها (العتبات، الآجال، الخطايا). لا أقرّر أبدًا.',
  },
  en: {
    agent: "Hello, I'm Afif. Ask me for example \"What should I do today?\". I read the ERP and prepare proposals; only you apply them.",
    admin: "Hello, I'm Afif. I can sum up projects, deadlines and alerts. I never decide: awarding a contract stays your choice.",
    superadmin: "Hello, I'm Afif. Ask me about public procurement and its rules (thresholds, deadlines, penalties). I never decide.",
  },
};
const chatIntro = () => CHAT_INTRO[LANG][state.user?.role];
function changeLang(l) {
  setLang(l);
  document.querySelectorAll('[data-menu="lang"]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.lang === LANG)));
  const intro = document.querySelector('#chatLog .bub.intro .tx');           // Afif's greeting follows the language
  if (intro && chatIntro()) intro.innerHTML = html`<div dir="auto">${chatIntro()}</div>`.s;
  renderTabs();
}
function initChat() {
  state.chat = [];
  const log = $('#chatLog'), form = $('#chatForm');
  const intro = chatIntro();
  chatBubble('a', { answer: intro }, 'intro');
  const ta = form.querySelector('textarea');
  ta.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); } });
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const message = ta.value.trim();
    if (!message) return;
    ta.value = '';
    chatBubble('u', { answer: message });
    const wait = chatBubble('a', { answer: '…' }, 'typing');
    const btn = form.querySelector('[type=submit]'); btn.disabled = true;
    try {
      const r = await api('/chat', { body: { message, history: state.chat.slice(-10), lang: LANG } });
      wait.remove();
      chatBubble('a', r);
      state.chat.push({ role: 'u', text: message }, { role: 'a', text: r.answer });
    } catch (err) {
      wait.remove();
      chatBubble('a', { answer: err.data?.error === 'Afif indisponible'
        ? t("Afif est indisponible pour le moment (service arrêté). L'ERP reste utilisable normalement.") : err.message }, 'err');
    } finally { btn.disabled = false; ta.focus(); }
  });
  log.addEventListener('click', onProposal);
}
function chatBubble(who, r, cls = '') {
  const log = $('#chatLog');
  const div = document.createElement('div');
  div.className = `bub ${who} ${cls}`;
  const srcs = (r.sources || []).map((s) => html`<li>${s.label}${s.date ? html` · ${day(s.date)}` : ''}</li>`);
  const cards = (r.propositions || []).map((p) => html`<div class="prop" data-prop="${p.id}">
      <b dir="auto">${p.label}</b>${p.rationale ? html`<small dir="auto">${p.rationale}</small>` : ''}
      <div class="acts"><button type="button" class="btn pri sm" data-papply="${p.id}">Appliquer</button>
        <button type="button" class="btn sm" data-preject="${p.id}">Ignorer</button></div></div>`);
  const lines = String(r.answer).split('\n').map((l) => html`<div dir="auto">${tInline(l) || '\u00a0'}</div>`);
  div.innerHTML = html`<div class="tx">${lines}</div>${cards}
    ${srcs.length ? html`<details class="srcs"><summary>Sources (${srcs.length})</summary><ul>${srcs}</ul></details>` : ''}
    ${r.moteur === 'sans_ia' ? html`<small class="eng">Réponse écrite sans IA (modèle indisponible)</small>` : ''}`.s;
  log.append(div);
  log.scrollTop = log.scrollHeight;
  return div;
}
async function onProposal(e) {
  const btn = e.target.closest('[data-papply], [data-preject]');
  if (!btn) return;
  const card = btn.closest('.prop');
  const id = btn.dataset.papply || btn.dataset.preject;
  const done = (text) => { card.querySelector('.acts').innerHTML = html`<span class="badge">${text}</span>`.s; };
  card.querySelectorAll('button').forEach((b) => { b.disabled = true; });
  if (btn.dataset.preject) {
    try { await api(`/proposals/${id}/reject`, { method: 'POST' }); done('Ignorée'); }
    catch (err) { done(err.message); }
    return;
  }
  undoable(`Proposition d'Afif appliquée : ${card.querySelector('b').textContent}`, async () => {
    try { await api(`/proposals/${id}/apply`, { method: 'POST' }); done('Appliquée ✓'); reload(); }
    catch (err) { done(err.message); throw err; }
  }, () => card.querySelectorAll('button').forEach((b) => { b.disabled = false; }));
}

// ---------- events ----------
// ---------- undo toast: an action waits UNDO_MS before it is sent; "Annuler" drops it ----------
const UNDO_MS = 5000;
const pending = new Set();
const UNDO_ACTIONS = {
  applyDecl: () => 'Déclaration appliquée au data pool',
  alert: (d) => (d.action === 'send' ? 'Alerte confirmée et envoyée' : 'Alerte écartée'),
  taskDone: () => 'Tâche marquée terminée',
  agentActive: (d) => (d.on === '1' ? 'Agent restauré' : 'Agent retiré'),
  runPipeline: (d) => `Pipeline ${d.sid} lancé`,
};
const UNDO_FORMS = {
  award: 'Marché attribué', cand: 'Candidature ajoutée', newProject: 'Projet créé', update: 'Mise à jour enregistrée',
  declare: 'Déclaration envoyée au super admin', task: 'Tâche assignée', addAgent: 'Agent ajouté', newAo: "Appel d'offres créé",
};
function toastHost() {
  let h = $('#toasts');
  if (!h) { h = Object.assign(document.createElement('div'), { id: 'toasts', className: 'toasts' }); h.setAttribute('aria-live', 'polite'); document.body.append(h); }
  return h;
}
function undoable(label, commit, onCancel) {
  const t = document.createElement('div');
  t.className = 'toast';
  t.innerHTML = html`<span class="tl">${label}</span><button type="button" class="undo">Annuler</button><i class="tp" style="animation-duration:${UNDO_MS}ms"></i>`.s;
  toastHost().append(t);
  const job = { done: false };
  const finish = (text, cls) => {
    t.querySelector('.undo')?.remove(); t.querySelector('.tp')?.remove();
    t.querySelector('.tl').textContent = text; if (cls) t.classList.add(cls);
    setTimeout(() => t.remove(), 2200);
  };
  job.run = async () => {
    if (job.done) return; job.done = true; clearTimeout(job.timer); pending.delete(job);
    try { await commit(); finish(`${label} ✓`); }
    catch (err) { finish(err.message, 'err'); flash(err.message, true); }
  };
  job.timer = setTimeout(job.run, UNDO_MS);
  pending.add(job);
  t.querySelector('.undo').onclick = () => {
    if (job.done) return; job.done = true; clearTimeout(job.timer); pending.delete(job);
    finish('Action annulée'); onCancel?.();
  };
  return job;
}
const flushUndo = () => Promise.all([...pending].map((j) => j.run()));
addEventListener('pagehide', () => { flushUndo(); });

function setMenu(openIt) {
  const m = $('#meMenu'), b = $('#meBtn');
  if (!m) return;
  m.hidden = !openIt;
  b.setAttribute('aria-expanded', String(openIt));
}
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') setMenu(false); });
async function onClick(e) {
  if (e.target.closest('#meBtn')) { setMenu($('#meMenu').hidden); return; }
  const mi = e.target.closest('[data-menu]');
  if (!e.target.closest('#meMenu')) setMenu(false);
  if (mi) {
    setMenu(false);
    if (mi.dataset.menu === 'theme') toggleTheme();
    if (mi.dataset.menu === 'lang') changeLang(mi.dataset.lang);
    if (mi.dataset.menu === 'logout') { await flushUndo(); await api('/logout', { method: 'POST' }).catch(() => {}); state.user = null; renderLogin(); }
    return;
  }
  const c = e.target.closest('[data-close]');
  if (c) { e.stopPropagation(); closeTab(c.dataset.close); return; }
  const o = e.target.closest('[data-open]');
  if (o) { open(o.dataset.open); return; }
  const a = e.target.closest('[data-act]');
  if (a && ACTIONS[a.dataset.act]) {
    const undo = UNDO_ACTIONS[a.dataset.act];
    if (undo) {
      const data = { ...a.dataset };
      a.disabled = true;
      undoable(undo(data), () => ACTIONS[data.act](data, a), () => { a.disabled = false; });
      return;
    }
    a.disabled = true;
    try { await ACTIONS[a.dataset.act](a.dataset, a); }
    catch (err) { flash(err.message, true); }
    finally { a.disabled = false; }
  }
}
async function onSubmit(e) {
  const f = e.target.closest('form[data-form]');
  if (!f) return;
  e.preventDefault();
  const btn = f.querySelector('[type=submit]');
  if (btn) btn.disabled = true;
  if (UNDO_FORMS[f.dataset.form]) {
    const values = formData(f);
    undoable(UNDO_FORMS[f.dataset.form], async () => {
      try { await FORMS[f.dataset.form](values, f); } finally { if (btn) btn.disabled = false; }
    }, () => { if (btn) btn.disabled = false; });
    return;
  }
  try { await FORMS[f.dataset.form](formData(f), f); }
  catch (err) { flash(err.message, true, f); }
  finally { if (btn) btn.disabled = false; }
}
function onChange(e) {
  const s = e.target.closest('[data-change]');
  if (s && CHANGES[s.dataset.change]) CHANGES[s.dataset.change](s);
}
function flash(text, isErr = false, near) {
  const box = document.createElement('div');
  box.className = `msg ${isErr ? 'err' : 'ok'}`;
  box.textContent = text;
  const host = near || $('#content');
  near ? near.after(box) : host.prepend(box);
  setTimeout(() => box.remove(), 6000);
}

// =====================================================================
// VIEWS
// =====================================================================
const VIEWS = {};
const src = (id) => {
  const f = state.freshness.find((x) => x.source_id === id);
  return html`<div class="src">Source: data pool · <span class="mono">${id}</span>${f ? html` · refreshed ${when(f.last_success)}` : ''}</div>`;
};

// ---------- SUPER ADMIN ----------
VIEWS.pipelines = async () => {
  const d = await api('/pipelines');
  return html`<h2>Data pipelines</h2>
    <p class="lede">Manual trigger of the dedicated pipelines: Offers and approvals (annual plan + tender tracker) and the legal data. Each run re-reads AFI's files into the data pool.</p>
    <div class="tbl-wrap"><table class="t"><thead><tr><th>Pipeline</th><th>Source id</th><th>Last success</th><th>State</th><th></th></tr></thead><tbody>
    ${d.pipelines.map((p) => html`<tr><td>${txt(p.label)}</td><td class="mono">${p.id}</td><td>${when(p.last_success)}</td>
      <td><span class="badge ${p.state === 'ok' ? 'ok' : 'warn'}">${p.state || 'never run'}</span>${p.last_error ? html`<div class="dim">${p.last_error}</div>` : ''}</td>
      <td><button class="btn sm" data-act="runPipeline" data-sid="${p.id}">Run now</button></td></tr>`)}
    </tbody></table></div>
    <div id="runOut"></div>
    <h3>Recent manual runs</h3>
    ${d.runs.length ? html`<div class="tbl-wrap"><table class="t"><thead><tr><th>When</th><th>Pipeline</th><th>By</th><th>Result</th><th class="num">Rows read</th><th class="num">Changed</th></tr></thead><tbody>
      ${d.runs.map((r) => html`<tr><td>${when(r.created_at)}</td><td class="mono">${r.source_id}</td><td>${r.username}</td>
        <td><span class="badge ${r.ok ? 'ok' : 'bad'}">${r.ok ? 'success' : 'failed'}</span>${!r.ok && r.result?.error ? html`<div class="dim">${r.result.error}</div>` : ''}</td>
        <td class="num">${r.result?.seen ?? '—'}</td><td class="num">${r.result?.changed ?? '—'}</td></tr>`)}</tbody></table></div>`
    : html`<p class="dim">No manual run yet.</p>`}`;
};

VIEWS.offers = async () => {
  const [plan, tenders] = await Promise.all([api('/plan'), api('/tenders')]);
  const ao = plan.filter((p) => p.sheet === 'ao'), cs = plan.filter((p) => p.sheet !== 'ao');
  const planTable = (rows) => html`<div class="tbl-wrap"><table class="t"><thead><tr><th>Id</th><th>Subject</th><th class="num">Cost</th><th class="num">Duration</th><th>Procedure</th><th>Funding</th><th>Zone</th></tr></thead><tbody>
    ${rows.map((p) => html`<tr><td class="mono">${p.id}</td><td>${txt(p.subject)}${p.issues?.length ? html` <span class="badge warn" title="${p.issues.join(', ')}">check</span>` : ''}</td>
      <td class="num">${kdt(p.cost_kdt)}</td><td class="num">${p.duration_days ? `${p.duration_days} d` : '—'}</td><td>${p.procedure || '—'}</td><td>${p.funding || '—'}</td><td class="mono">${p.code_zone || '—'}</td></tr>`)}
    </tbody></table></div>`;
  const stBadge = (s) => html`<span class="badge ${s === 'signed' ? 'ok' : s === 'unsuccessful' ? 'bad' : s === 'not_started' ? '' : 'info'}">${s.replaceAll('_', ' ')}</span>`;
  return html`<h2>Offers and approvals</h2>
    <p class="lede">The 2026 annual procurement plan and the tender tracker, as loaded in the data pool.</p>
    <h3>Annual plan 2026 · appels d'offres (${ao.length})</h3>${planTable(ao)}
    <h3>Annual plan 2026 · consultations (${cs.length})</h3>${planTable(cs)}${src('annual_plan')}
    <h3>Tender tracker (${tenders.length})</h3>
    <div class="tbl-wrap"><table class="t"><thead><tr><th>Ref</th><th>Subject</th><th>Procedure</th><th class="num">Amount</th><th>TUNEPS</th><th>Opening</th><th>Status</th><th>J120</th></tr></thead><tbody>
    ${tenders.map((t) => html`<tr><td class="mono">${t.ref}</td><td>${txt(t.subject)}</td><td>${t.procedure || '—'}</td><td class="num">${tnd(t.amount_tnd)}</td>
      <td>${day(t.tuneps_date)}</td><td>${day(t.opening_at)}</td><td>${stBadge(t.status)}</td><td>${day(t.j120)}</td></tr>`)}
    </tbody></table></div>${src('tender_tracker')}`;
};

VIEWS.legal = async () => {
  const rules = await api('/legal');
  return html`<h2>Legal data</h2>
    <p class="lede">Rules used for procurement: thresholds, deadlines and late-delivery penalties, each pointing to its text and article.</p>
    <div class="tbl-wrap"><table class="t"><thead><tr><th>Rule</th><th>Kind</th><th>Summary</th><th>Text · article</th><th>Checked</th></tr></thead><tbody>
    ${rules.map((r) => html`<tr><td class="mono">${r.id}</td><td><span class="badge">${r.kind}</span></td><td>${txt(r.summary)}</td>
      <td>${txt(r.text_title || '—')}${r.article ? html` · art. ${r.article}` : ''}</td>
      <td>${r.verified ? html`<span class="badge ok">verified</span>` : html`<span class="badge warn">to check</span>`}</td></tr>`)}
    </tbody></table></div>${src('legal_seed')}`;
};

VIEWS.declarations = async () => {
  const ds = await api('/declarations');
  return html`<h2>Declarations</h2>
    <p class="lede">A contractor or investor declared a project finished (or not). The agent received it and sent it here; applying it updates the project in the data pool.</p>
    ${ds.length ? html`<div class="tbl-wrap"><table class="t"><thead><tr><th>Received</th><th>Project</th><th>Party</th><th>Declared</th><th>Comment</th><th>Agent</th><th>Data pool</th></tr></thead><tbody>
    ${ds.map((d) => html`<tr><td>${when(d.created_at)}</td><td>${txt(d.title)} <span class="badge">${d.type}</span></td><td>${d.party_name}</td>
      <td><span class="badge ${d.status === 'finished' ? 'ok' : 'warn'}">${d.status.replace('_', ' ')}</span></td><td>${d.comment || '—'}</td><td>${d.agent}</td>
      <td>${d.sa_status === 'pending' ? html`<button class="btn sm" data-act="applyDecl" data-id="${d.id}">Apply to data pool</button>`
        : html`<span class="badge ok">applied ${day(d.applied_at)}</span>`}</td></tr>`)}
    </tbody></table></div>` : html`<p class="dim">No declaration yet.</p>`}`;
};

// ---------- ADMIN ----------
// ---------- ADMIN: the 5 dashboards ----------
const DASH = {};                                   // last data per dashboard, for the CSV export
const nf2 = new Intl.NumberFormat('fr-FR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const dt = (n) => (n == null ? '—' : `${nf.format(n)} DT`);
const STATE = { on_time: ['ok', 'Dans les délais'], late: ['bad', 'Retard'], watch: ['warn', 'À surveiller'], finished: ['mute', 'Réceptionné'], tender: ['info', 'En passation'] };
const stateTag = (s) => { const [c, l] = STATE[s] || ['mute', s]; return html`<span class="st ${c}">${l}</span>`; };
const jn = (d) => (d == null ? '—' : d < 0 ? `J${d}` : `J+${d}`);
const jBadge = (d) => html`<span class="badge ${d < 0 ? 'bad' : d <= 14 ? 'warn' : 'info'}">${jn(d)}</span>`;
const kpi = (label, v, unit = '', cls = '') => html`<div class="kpi ${cls}"><span class="v">${v}${unit ? html`<small> ${unit}</small>` : ''}</span><span class="l">${label}</span></div>`;
const lbl = (ref, title, open) => html`<div class="lbl" ${open ? raw(`data-open="${esc(open)}"`) : ''}><b>${ref}</b><span dir="auto" title="${title}">${title}</span></div>`;
const w = (x) => Math.max(0, Math.min(100, Number(x) || 0));
function penaltyCalc(amount, days, rate, capPct) {      // same fixed rule as src/rules.js
  const gross = Math.round(amount * rate * Math.max(0, days));
  const cap = Math.round(amount * capPct / 100);
  return { gross, cap, applied: Math.min(gross, cap), capped: gross > cap };
}
async function loadDash(name) {
  const d = await api(`/dash/${name}`);
  DASH[name] = d;
  return d;
}
function dashHead(name, title, lede, d) {
  return html`<div class="print-head"><b>AFI · AFIF</b><span>${title}<br>Généré le ${when(d.generated_at)} · ${state.user.display_name}</span></div>
    <div class="dash-h"><div><h2>${title}</h2><p class="lede">${lede}</p></div>
      <div class="acts"><button class="btn sec" data-act="pdf">${icon('pdf', 16)} Rapport PDF</button>
        <button class="btn sec" data-act="csv" data-dash="${name}">${icon('csv', 16)} Export CSV</button></div></div>`;
}

VIEWS.portfolio = async () => {
  const d = await loadDash('portfolio');
  const k = d.kpis;
  return html`${dashHead('portfolio', 'Portefeuille des marchés', "Vue d'ensemble des marchés suivis : avancement, échéances et décisions qui attendent la Direction Générale.", d)}
    <div class="kpis">${kpi('Marchés suivis', k.markets)}${kpi('Montant', nf1.format(k.amount_mdt), 'M DT')}
      ${kpi('Marchés en retard', k.late, '', k.late ? 'bad' : 'ok')}${kpi('Décisions attendues', k.decisions, '', k.decisions ? 'warn' : '')}</div>
    <div class="dgrid">
      <div class="pn"><h3>Avancement par marché</h3>
        <div class="legend"><span><i style="background:var(--phys)"></i>Physique</span><span><i style="background:var(--fin)"></i>Financier</span></div>
        ${d.progress.length ? d.progress.map((m) => html`<div class="bar">${lbl(m.ref, m.title, `project:${m.id}`)}
          <div><div class="tr"><i class="phys" style="width:${w(m.phys)}%"></i></div><div class="tr"><i class="fin" style="width:${w(m.fin)}%"></i></div>
          <small>Physique ${nf1.format(m.phys)} % · Financier ${nf1.format(m.fin)} %</small></div></div>`) : html`<p class="dim">Aucun marché en exécution.</p>`}
      </div>
      <div>
        <div class="pn"><h3>Échéances proches</h3><ul class="al">
          ${d.deadlines.map((x) => html`<li class="click" data-open="project:${x.id}"><div class="main"><b>${x.ref}</b> · ${x.label}<small dir="auto">${x.title}</small></div>
            <div style="text-align:end">${jBadge(x.days)}<small class="dim" style="display:block">${day(x.date)}</small></div></li>`)}
        </ul></div>
        <div class="pn"><h3>Décisions attendues</h3>
          ${d.decisions.length ? html`<ul class="al">${d.decisions.map((x) => html`<li><div class="main"><b>Attribution ${x.ref}</b><small dir="auto">${x.title}</small>
              <small>${x.candidatures} candidature(s)${x.best ? html` · meilleur score : ${x.best.name} (${nf1.format(x.best.score)})` : ''}</small></div>
              <div class="acts"><button class="btn sm" data-open="ao:${x.ao_id}" title="Ouvrir l'appel d'offres pour choisir l'attributaire">Valider</button></div></li>`)}</ul>
            <div class="src">Valider ouvre l'appel d'offres : le score est calculé par l'ERP, l'attributaire est choisi par vous.</div>`
          : html`<p class="dim">Aucune décision en attente.</p>`}
        </div>
      </div>
    </div>
    <div class="pn"><h3>Tous les marchés</h3><div class="tbl-wrap"><table class="t"><thead><tr><th>ID</th><th>Objet</th><th>Phase</th><th class="num">Montant (M DT)</th><th>Avancement physique / financier</th><th>Échéance</th><th>Statut</th></tr></thead><tbody>
      ${d.rows.map((r) => html`<tr class="click" data-open="${r.kind === 'ao' ? `ao:${r.id}` : `project:${r.id}`}"><td class="mono">${r.ref}</td>
        <td class="obj"><span dir="auto">${r.title}</span><div class="dim">${r.party}</div></td><td>${r.phase}</td><td class="num">${nf2.format(r.amount_tnd / 1e6)}</td>
        <td>${r.phys == null ? '—' : html`<div style="min-width:110px"><div class="tr"><i class="phys" style="width:${w(r.phys)}%"></i></div><div class="tr"><i class="fin" style="width:${w(r.fin)}%"></i></div><small class="dim">${nf1.format(r.phys)} % / ${nf1.format(r.fin)} %</small></div>`}</td>
        <td>${day(r.deadline)}</td><td>${stateTag(r.state)}</td></tr>`)}
    </tbody></table></div>
    <div class="src">Sources : ${d.sources.join(', ')}. Statut : Retard = fin projetée après la fin prévue ; À surveiller = qualité &lt; 85, checkpoint dépassé ou écart financier − physique &gt; 10 pts.</div></div>`;
};

VIEWS.finances = async () => {
  const d = await loadDash('finances');
  const k = d.kpis;
  const gapCls = (g) => (g > 10 ? 'bad' : g > 5 ? 'warn' : 'ok');
  return html`${dashHead('finances', 'Finances', 'Montants engagés et payés par marché, écart entre avancement financier et physique, pénalités de retard estimées.', d)}
    <div class="kpis">${kpi('Engagé', nf1.format(k.engaged_mdt), 'M DT')}${kpi('Payé', nf1.format(k.paid_mdt), 'M DT', 'ok')}
      ${kpi('Reste à payer', nf1.format(k.rest_mdt), 'M DT')}${kpi('Pénalités estimées', nf1.format(k.penalties_kdt), 'k DT', k.penalties_kdt ? 'bad' : '')}</div>
    <div class="pn"><h3>Payé par rapport au montant engagé</h3>
      ${d.rows.map((r) => { const p = r.engaged_tnd ? (r.paid_tnd / r.engaged_tnd) * 100 : 0;
        return html`<div class="bar">${lbl(r.ref, r.title, `project:${r.id}`)}<div><div class="tr" style="height:12px"><i class="${gapCls(r.gap) === 'ok' ? 'ok' : 'warn'}" style="width:${w(p)}%"></i></div>
          <small>${nf2.format(r.paid_tnd / 1e6)} / ${nf2.format(r.engaged_tnd / 1e6)} M DT (${nf1.format(p)} %)</small></div></div>`; })}
    </div>
    <div class="pn"><h3>Détail par marché</h3><div class="tbl-wrap"><table class="t"><thead><tr><th>ID</th><th>Objet</th><th class="num">Engagé (DT)</th><th class="num">Payé (DT)</th><th class="num">Reste (DT)</th><th class="num">Écart financier − physique</th><th class="num">Pénalités estimées (DT)</th></tr></thead><tbody>
      ${d.rows.map((r) => html`<tr class="click" data-open="project:${r.id}"><td class="mono">${r.ref}</td><td class="obj"><span dir="auto">${r.title}</span><div class="dim">${r.party}</div></td>
        <td class="num">${nf.format(r.engaged_tnd)}</td><td class="num">${nf.format(r.paid_tnd)}</td><td class="num">${nf.format(r.rest_tnd)}</td>
        <td class="num"><span class="st ${gapCls(r.gap)}">${r.gap > 0 ? '+' : ''}${nf1.format(r.gap)} pts</span></td>
        <td class="num">${r.penalty_tnd ? html`<b style="color:var(--bad)">${nf.format(r.penalty_tnd)}</b><div class="dim">${r.late_days} j de retard</div>` : '—'}</td></tr>`)}
    </tbody></table></div>
    <div class="src">${d.note} Règle : <span class="mono">${d.rule.id}</span>${d.rule.summary ? ` (${d.rule.summary})` : ''}.</div></div>`;
};

VIEWS.planning = async () => {
  const d = await loadDash('planning');
  const k = d.kpis;
  const max = Math.max(1, ...d.delays.map((x) => x.days));
  return html`${dashHead('planning', 'Planification', 'Retards projetés et prochaines échéances de chaque marché et projet.', d)}
    <div class="kpis">${kpi('Marchés en retard', k.late, '', k.late ? 'bad' : 'ok')}${kpi('Retard moyen', k.avg_delay, 'jours', k.avg_delay ? 'warn' : '')}
      ${kpi('Échéances sous 14 jours', k.due_14, k.overdue ? `· ${k.overdue} dépassée(s)` : '', k.overdue ? 'bad' : '')}
      ${kpi('Prochaine échéance', k.next_days == null ? '—' : jn(k.next_days), 'jours')}</div>
    <div class="grid2">
      <div class="pn"><h3>Retard cumulé par marché</h3>
        ${d.delays.length ? d.delays.map((x) => html`<div class="bar">${lbl(x.ref, x.title, `project:${x.id}`)}<div><div class="tr" style="height:12px"><i class="bad" style="width:${(x.days / max) * 100}%"></i></div><small>${x.days} jours</small></div></div>`)
          : html`<p class="dim">Aucun retard projeté.</p>`}</div>
      <div class="pn"><h3>Échéances</h3><ul class="al">
        ${d.deadlines.map((x) => html`<li class="click" data-open="project:${x.id}"><div class="main"><b>${x.ref}</b> · ${x.label}<small dir="auto">${x.title}</small>
            <small>Fin prévue ${day(x.planned_end)}${x.predicted_end ? ` · fin projetée ${day(x.predicted_end)}` : ''}</small></div>
          <div style="text-align:end">${jBadge(x.days)}<small class="dim" style="display:block">${day(x.date)}</small></div></li>`)}
      </ul></div>
    </div>
    <div class="src">${d.note}</div>`;
};

VIEWS.risks = async () => {
  const d = await loadDash('risks');
  const sc = (s) => (s >= 6 ? 'bad' : s >= 3 ? 'warn' : 'ok');
  const cell = (p, i) => d.risks.filter((r) => r.p === p && r.i === i);
  const zone = (p, i) => (p * i >= 6 ? 'r' : p * i >= 3 ? 'y' : 'g');
  const sim = d.simulation;
  const first = sim.markets[0];
  return html`${dashHead('risks', 'Risques et décisions', 'Registre des risques calculé par règles fixes, matrice probabilité × impact et recommandations pour la Direction Générale.', d)}
    <div class="dgrid">
      <div class="pn"><h3>Registre des risques</h3>
        ${d.risks.length ? html`<ul class="al">${d.risks.map((r) => html`<li class="click" data-open="${r.ao_id ? `ao:${r.ao_id}` : `project:${r.project_id}`}">
            <div class="main"><b>${r.code}</b> · ${r.title}<div>${r.tags.map((t) => html`<span class="tag">${t}</span> `)}</div></div>
            <span class="badge ${sc(r.score)}">${r.score}/9</span></li>`)}</ul>`
          : html`<p class="dim">Aucun risque détecté.</p>`}
        <div class="src">${d.scale}</div></div>
      <div class="pn"><h3>Matrice probabilité × impact</h3>
        <div style="display:flex;gap:8px"><div class="axis" style="writing-mode:vertical-rl;transform:rotate(180deg);margin:0">Impact →</div>
          <div style="flex:1"><div class="matrix">${[3, 2, 1].map((i) => [1, 2, 3].map((p) => html`<div class="c ${zone(p, i)}" title="P${p} × I${i}">${cell(p, i).map((r) => html`<span>${r.code}</span>`)}</div>`))}</div>
          <div class="axis"><span>Faible</span><span>Probabilité →</span><span>Forte</span></div></div></div>
      </div>
    </div>
    <div class="grid2">
      <div class="pn"><h3>Recommandations pour la Direction Générale</h3>
        ${d.risks.length ? html`<ul class="al">${d.risks.map((r) => html`<li><div class="main"><b>${r.code}</b> · ${r.reco}</div></li>`)}</ul>` : html`<p class="dim">Rien à signaler.</p>`}
        <div class="src">Propositions issues de règles fixes ; la décision revient à la Direction Générale.</div></div>
      <div class="pn"><h3>Simulation de prorogation</h3>
        ${first ? html`<div class="form" style="grid-template-columns:minmax(0,1fr);box-shadow:none;margin:0" id="simForm">
            <label>Marché<select name="m" data-change="sim">${sim.markets.map((m) => html`<option value="${m.id}" data-late="${m.late_days}" data-amount="${m.amount_tnd}">${m.ref} · ${m.late_days} j de retard</option>`)}</select></label>
            <label><span>Prorogation accordée : <b id="simDays">0</b> jours</span><input type="range" name="days" min="0" max="${first.late_days}" value="0" data-change="sim"></label>
          </div>
          <div class="sim"><div class="kpi warn"><span class="v" id="simRest">${first.late_days} <small>j</small></span><span class="l">Retard résiduel</span></div>
            <div class="kpi bad"><span class="v" id="simPen">${nf.format(penaltyCalc(first.amount_tnd, first.late_days, sim.rule.rate, sim.rule.cap_pct).applied)} <small>DT</small></span><span class="l">Pénalité estimée</span></div></div>
          <div class="src">Taux ${sim.rule.rate_label} par jour, plafond ${sim.rule.cap_pct} % du montant (règle <span class="mono">${sim.rule.id}</span>). L'octroi relève de la personne habilitée.</div>`
          : html`<p class="dim">Aucun marché en retard à simuler.</p>`}
      </div>
    </div>`;
};

const RATES = { '1/600': 1 / 600, '1/1000': 1 / 1000, '1/400': 1 / 400 };
VIEWS.compliance = async () => {
  const d = await loadDash('compliance');
  const k = d.kpis;
  const CONF = { conform: ['ok', 'Conforme'], not_conform: ['bad', 'Non conforme'], to_check: ['warn', 'À vérifier'] };
  const conf = (c) => { const [cl, l] = CONF[c]; return html`<span class="st ${cl}">${l}</span>`; };
  const pen = d.penalty;
  const cap = Number(pen?.params?.cap_pct ?? 5);
  const rates = pen?.params?.daily_rate_examples?.length ? pen.params.daily_rate_examples : Object.keys(RATES);
  const first = penaltyCalc(1000000, 30, 1 / 1000, cap);
  return html`${dashHead('compliance', 'Plan de passation – conformité', "Vérification ligne à ligne du plan annuel 2026 : procédure déclarée contre procédure requise par les seuils de l'art. 50, et délais J0 → J120.", d)}
    <div class="kpis">${kpi('Lignes vérifiées', k.lines)}${kpi('Conformes', k.conform, '', 'ok')}
      ${kpi('Non conformes', k.not_conform, '', k.not_conform ? 'bad' : '')}${kpi('À vérifier', k.to_check, '', k.to_check ? 'warn' : '')}
      ${kpi('Notification après J120', k.late_notif, '', k.late_notif ? 'bad' : '')}</div>
    <div class="pn"><h3>Vérification ligne à ligne</h3><div class="tbl-wrap" style="max-height:560px;overflow:auto"><table class="t"><thead><tr><th>ID</th><th>Objet</th><th class="num">Montant (DT)</th><th>Procédure déclarée</th><th>Procédure requise</th><th>Conformité</th><th>J0 / notification / J120</th></tr></thead><tbody>
      ${d.rows.map((r) => html`<tr><td class="mono">${r.id}</td><td class="obj"><span dir="auto">${r.subject}</span>${r.tax_open ? html` <span class="badge warn" title="Le plan ne précise pas HT ou TTC">HT/TTC ?</span>` : ''}</td>
        <td class="num">${nf.format(r.amount_tnd)}</td><td>${r.declared_label}</td>
        <td>${r.required_label}${r.rule ? html`<div class="dim mono">${r.rule}</div>` : html`<div class="dim">catégorie non reconnue</div>`}</td>
        <td>${conf(r.conformity)}</td>
        <td>${r.j0 ? html`<span class="mono">${day(r.j0)}</span> → ${r.notification ? html`<span class="${r.notif_after_j120 ? 'badge bad' : 'mono'}">${day(r.notification)}</span>` : '—'} → <span class="mono">${day(r.j120)}</span>` : '—'}</td></tr>`)}
    </tbody></table></div><div class="src">${d.note}</div></div>
    <div class="grid2">
      <div class="pn"><h3>Seuils (art. 50)</h3><div class="tbl-wrap"><table class="t"><thead><tr><th>Catégorie</th><th class="num">Procédure simplifiée</th><th>Au-delà</th></tr></thead><tbody>
        ${d.thresholds.map((t) => html`<tr><td>${t.summary.replace(/\s[\d\s–-]+DT.*$/, '')}<div class="dim mono">${t.id}</div></td>
          <td class="num">${nf.format(t.params.min)} – ${nf.format(t.params.max)} DT ${t.params.tax}</td><td>Appel d'offres</td></tr>`)}
      </tbody></table></div><div class="src">${d.thresholds[0]?.text_title || ''}, art. 50.${d.thresholds.some((t) => !t.verified) ? ' Seuils à confirmer par le juriste.' : ''}</div></div>
      <div class="pn"><h3>Délais (J0 + n jours)</h3><ul class="al">
        <li><div class="main"><b>J0</b> · ouverture des plis + 1 jour</div></li>
        <li><div class="main"><b>J60 · J90 · J120</b> · jalons de validité des offres<small>Notification attendue au plus tard à J120</small></div></li>
        ${d.deadlines.map((x) => html`<li><div class="main">${x.summary}<small>art. ${x.article} · <span class="mono">${x.id}</span></small></div><span class="badge info">${x.params?.days ?? '—'} j</span></li>`)}
      </ul></div>
    </div>
    <div class="pn"><h3>Calcul des pénalités (règle fixe, non-IA)</h3>
      <div class="form" id="penForm" style="box-shadow:none">
        <label>Montant du marché (DT)<input type="number" name="amount" min="0" step="any" value="1000000" data-change="pen"></label>
        <label>Jours de retard<input type="number" name="days" min="0" value="30" data-change="pen"></label>
        <label>Taux journalier<select name="rate" data-change="pen">${rates.map((r) => html`<option value="${r}" ${r === '1/1000' ? raw('selected') : ''}>${r}</option>`)}</select></label>
        <input type="hidden" name="cap" value="${cap}">
      </div>
      <div class="kpis" style="margin-bottom:0">
        <div class="kpi"><span class="v" id="penGross">${nf.format(first.gross)} <small>DT</small></span><span class="l">Pénalité brute (montant × taux × jours)</span></div>
        <div class="kpi"><span class="v" id="penCap">${nf.format(first.cap)} <small>DT</small></span><span class="l">Plafond ${cap} % du montant</span></div>
        <div class="kpi bad"><span class="v" id="penApplied">${nf.format(first.applied)} <small>DT</small></span><span class="l" id="penNote">Pénalité applicable${first.capped ? ' (plafonnée)' : ''}</span></div>
      </div>
      <div class="src">${pen ? html`Règle <span class="mono">${pen.id}</span> : ${pen.summary}${pen.article ? ` · art. ${pen.article}` : ''}.` : ''} Le taux réel est fixé par le cahier des charges de chaque marché.</div></div>
    ${d.conflicts.length ? html`<div class="pn"><h3>Points ouverts du plan</h3><ul class="al">${d.conflicts.map((c) => html`<li><div class="main">${c.subject}<small>${c.side_a} · ${c.side_b}</small></div><span class="badge warn">à trancher</span></li>`)}</ul></div>` : ''}`;
};

// CSV export: one table per dashboard, ';' separator and a UTF-8 BOM so Excel (fr) opens it right.
const CSV = {
  portfolio: (d) => [['ID', 'Objet', 'Titulaire', 'Phase', 'Montant (DT)', 'Avancement physique (%)', 'Avancement financier (%)', 'Échéance', 'Statut'],
    ...d.rows.map((r) => [r.ref, r.title, r.party, r.phase, r.amount_tnd, r.phys ?? '', r.fin ?? '', r.deadline ?? '', (STATE[r.state] || [0, r.state])[1]])],
  finances: (d) => [['ID', 'Objet', 'Titulaire', 'Engagé (DT)', 'Payé (DT)', 'Reste (DT)', 'Physique (%)', 'Financier (%)', 'Écart (pts)', 'Retard (j)', 'Pénalités estimées (DT)'],
    ...d.rows.map((r) => [r.ref, r.title, r.party, r.engaged_tnd, r.paid_tnd, r.rest_tnd, r.phys, r.fin, r.gap, r.late_days, r.penalty_tnd])],
  planning: (d) => [['ID', 'Objet', 'Type', 'Échéance', 'Date', 'Jours', 'Fin prévue', 'Fin projetée'],
    ...d.deadlines.map((r) => [r.ref, r.title, r.type, r.label, r.date, r.days, r.planned_end, r.predicted_end ?? ''])],
  risks: (d) => [['Code', 'Risque', 'Catégories', 'Probabilité', 'Impact', 'Score /9', 'Recommandation'],
    ...d.risks.map((r) => [r.code, r.title, r.tags.join(', '), r.p, r.i, r.score, r.reco])],
  compliance: (d) => [['ID', 'Objet', 'Montant (DT)', 'Catégorie', 'Règle', 'Procédure déclarée', 'Procédure requise', 'Conformité', 'J0', 'Notification', 'J120', 'Notification après J120', 'HT/TTC à préciser'],
    ...d.rows.map((r) => [r.id, r.subject, r.amount_tnd, r.category ?? '', r.rule ?? '', r.declared_label, r.required_label, ({ conform: 'Conforme', not_conform: 'Non conforme', to_check: 'À vérifier' })[r.conformity], r.j0 ?? '', r.notification ?? '', r.j120 ?? '', r.notif_after_j120 ? 'oui' : 'non', r.tax_open ? 'oui' : 'non'])],
};
function downloadCsv(name) {
  const d = DASH[name];
  if (!d) return;
  const cell = (v) => { const s = String(v ?? ''); return /[";\n\r]/.test(s) ? `"${s.replaceAll('"', '""')}"` : s; };
  const body = CSV[name](d).map((row, i) => (i ? row : row.map(t)).map(cell).join(';')).join('\r\n');
  const url = URL.createObjectURL(new Blob(['﻿', body], { type: 'text/csv;charset=utf-8' }));
  const a = Object.assign(document.createElement('a'), { href: url, download: `afif-${name}-${today()}.csv` });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

const aoBadge = (s) => html`<span class="badge ${s === 'open' ? 'info' : s === 'awarded' ? 'ok' : ''}">${s}</span>`;
function candTable(ao, pickable) {
  if (!ao.candidatures.length) return html`<p class="dim">No candidature yet.</p>`;
  return html`<div class="tbl-wrap"><table class="t"><thead><tr>${pickable ? html`<th>Pick</th>` : ''}<th class="num">Rank</th><th>Contractor</th><th class="num">Price</th><th class="num">Delay</th>
    <th class="num">Price score</th><th class="num">Delay score</th><th class="num">Technical</th><th class="num">Score</th></tr></thead><tbody>
    ${ao.candidatures.map((c) => html`<tr class="${ao.awarded_candidature_id === c.id ? 'hl' : ''}">
      ${pickable ? html`<td><input type="radio" name="candidature_id" value="${c.id}" ${c.rank === 1 ? raw('checked') : ''} aria-label="Pick ${c.contractor_name}"></td>` : ''}
      <td class="num">${c.rank}</td><td>${c.contractor_name}${ao.awarded_candidature_id === c.id ? html` <span class="badge ok">winner</span>` : ''}</td>
      <td class="num">${tnd(c.price_tnd)}</td><td class="num">${c.delay_days} d</td><td class="num">${c.price_score}</td><td class="num">${c.delay_score}</td>
      <td class="num">${c.technical_score}</td><td class="num"><strong>${c.score}</strong></td></tr>`)}
    </tbody></table></div><div class="src">Score = average of price (lowest price / price), delay (shortest delay / delay) and technical mark, each 0–100. Computed by the ERP.</div>`;
}

VIEWS.aos = async () => {
  const aos = await api('/aos');
  const role = state.user.role;
  return html`<h2>Appels d'offres</h2>
    <p class="lede">${role === 'agent' ? "Appels d'offres created from an opportunity on a lot. Open one to add the candidatures received." : 'Open an appel d\'offre to compare scored candidatures and pick the winner.'}</p>
    ${role === 'agent' ? html`<div class="toolbar"><button class="btn" data-open="opportunities">${icon('opp', 16)} New from a lot</button></div>` : ''}
    ${aos.length ? html`<div class="tbl-wrap"><table class="t"><thead><tr><th>#</th><th>Title</th><th>Zone</th><th class="num">Budget</th><th class="num">Duration</th><th class="num">Candidatures</th><th>Status</th><th>Created by</th></tr></thead><tbody>
    ${aos.map((a) => html`<tr class="click" data-open="ao:${a.id}"><td class="mono">${a.id}</td><td>${txt(a.title)}</td><td class="mono">${a.code_zone || '—'}</td>
      <td class="num">${tnd(a.budget_tnd)}</td><td class="num">${a.duration_days} d</td><td class="num">${a.candidatures}</td><td>${aoBadge(a.status)}</td><td>${a.created_by_name}</td></tr>`)}
    </tbody></table></div>` : html`<p class="dim">No appel d'offre yet.</p>`}`;
};

VIEWS.ao = async (id) => {
  const a = await api(`/aos/${id}`);
  const role = state.user.role;
  let award = '';
  if (role === 'admin' && a.status === 'open' && a.candidatures.length) {
    const agents = (await api('/agents')).filter((x) => x.active);
    award = html`<h3>Pick the winner</h3>
      <form data-form="award" data-id="${a.id}">${candTable(a, true)}
        <div class="form"><label>Follow-up agent<select name="agent_id" required>${agents.map((g) => html`<option value="${g.id}">${g.display_name} (${g.projects} projects)</option>`)}</select></label>
        <label>Project start<input type="date" name="start_date" value="${today()}" required></label>
        <div class="actions"><button class="btn" type="submit">Award to selected contractor</button><span class="note">Creates the contractor project with 4 planned checkpoints.</span></div></div></form>`;
  }
  return html`<h2>${txt(a.title)}</h2>
    <div class="toolbar">${aoBadge(a.status)}<span class="dim">#${a.id} · zone ${a.code_zone || '—'}${a.lot_id ? ` · lot ${a.lot_id}` : ''}${a.plan_ref ? ` · plan ${a.plan_ref}` : ''} · created by ${a.created_by_name} on ${day(a.created_at)}</span></div>
    <div class="kpis"><div class="kpi"><div class="l">Budget</div><div class="v">${tnd(a.budget_tnd)}</div></div>
      <div class="kpi"><div class="l">Duration</div><div class="v">${a.duration_days}<small> days</small></div></div>
      <div class="kpi"><div class="l">Candidatures</div><div class="v">${a.candidatures.length}</div></div></div>
    ${a.analysis ? html`<h3>Opportunity analysis</h3><p dir="auto" style="white-space:pre-wrap">${a.analysis}</p>` : ''}
    ${a.status === 'awarded' ? html`<div class="msg ok">Awarded by ${a.awarded_by_name} on ${day(a.awarded_at)}.${a.project ? html` <a href="#" data-open="project:${a.project.id}">Open project #${a.project.id}</a>` : ''}</div>` : ''}
    ${award || html`<h3>Candidatures</h3>${candTable(a, false)}`}
    ${role === 'agent' && a.status === 'open' ? html`<h3>Add a candidature</h3>
      <form class="form" data-form="cand" data-id="${a.id}">
        <label class="wide">Contractor<input name="contractor_name" required></label>
        <label>Price (TND)<input name="price_tnd" type="number" min="1" step="any" required></label>
        <label>Delay (days)<input name="delay_days" type="number" min="1" required></label>
        <label>Technical mark (0–100)<input name="technical_mark" type="number" min="0" max="100" step="any" required></label>
        <div class="actions"><button class="btn" type="submit">Add candidature</button><span class="note">The ERP computes the score; the admin picks the winner.</span></div></form>` : ''}`;
};

VIEWS.projects = async () => {
  const ps = await api('/projects');
  const agent = state.user.role === 'agent';
  return html`<h2>${agent ? 'Follow-up' : 'Projects'}</h2>
    <p class="lede">${agent ? 'Projects you follow. Record each checkpoint update, confirm the alerts the ERP proposes, and pass on declarations.' : 'All projects: libre (investor on a lot) and contractor (winner of an appel d\'offre).'}</p>
    ${agent ? html`<details ${ps.length ? '' : raw('open')}><summary class="btn sec" style="display:inline-flex">New project libre</summary>
      <form class="form" data-form="newProject">
        <label class="wide">Project<input name="title" required placeholder="e.g. Unité de conditionnement"></label>
        <label>Investor<input name="party_name" required></label>
        <label>Zone code<input name="code_zone" placeholder="e.g. 931104"></label>
        <label>Lot id<input name="lot_id" type="number"></label>
        <label>Budget (TND)<input name="budget_tnd" type="number" min="1" step="any" required></label>
        <label>Start<input name="start_date" type="date" value="${today()}" required></label>
        <label>Planned end<input name="planned_end" type="date" required></label>
        <label>Checkpoints<input name="checkpoints" type="number" min="1" max="8" value="4"></label>
        <div class="actions"><button class="btn" type="submit">Create project</button><span class="note">Recorded from what the investor told AFI.</span></div></form></details>` : ''}
    ${ps.length ? html`<div class="tbl-wrap" style="margin-top:12px"><table class="t"><thead><tr><th>#</th><th>Type</th><th>Project</th><th>Party</th>${agent ? '' : html`<th>Agent</th>`}<th class="num">Scope</th><th class="num">Quality</th><th>Planned end</th><th>Predicted end</th><th>Status</th></tr></thead><tbody>
    ${ps.map((p) => html`<tr class="click" data-open="project:${p.id}"><td class="mono">${p.id}</td><td><span class="badge ${p.type === 'libre' ? 'info' : ''}">${p.type}</span></td>
      <td>${txt(p.title)}${p.alerts_proposed ? html` <span class="badge bad">${p.alerts_proposed} alert${p.alerts_proposed > 1 ? 's' : ''} to confirm</span>` : ''}</td><td>${p.party_name}</td>${agent ? '' : html`<td>${p.agent_name}</td>`}
      <td class="num">${pct(p.last_scope)}</td><td class="num">${q100(p.last_quality)}</td><td>${day(p.planned_end)}</td>
      <td>${p.predicted_end ? html`<span class="${p.predicted_end > p.planned_end ? 'badge bad' : ''}">${day(p.predicted_end)}</span>` : '—'}</td><td>${statusBadge(p.status)}</td></tr>`)}
    </tbody></table></div>` : html`<p class="dim">No project yet.</p>`}`;
};
const statusBadge = (s) => html`<span class="badge ${s === 'finished' ? 'ok' : s === 'declared_finished' ? 'warn' : 'info'}">${s.replace('_', ' ')}</span>`;

VIEWS.project = async (id) => {
  const p = await api(`/projects/${id}`);
  const agent = state.user.role === 'agent';
  const last = p.updates[p.updates.length - 1];
  const done = new Set(p.updates.map((u) => u.checkpoint_id));
  const nextCp = p.checkpoints.find((c) => !done.has(c.id)) || p.checkpoints[p.checkpoints.length - 1];
  return html`<h2>${txt(p.title)}</h2>
    <div class="toolbar"><span class="badge ${p.type === 'libre' ? 'info' : ''}">${p.type}</span>${statusBadge(p.status)}
      <span class="dim">${p.type === 'libre' ? 'Investor' : 'Contractor'}: ${p.party_name} · zone ${p.code_zone || '—'}${p.lot_id ? ` · lot ${p.lot_id}` : ''} · agent ${p.agent_name}</span>
      ${p.ao_id ? html`<a href="#" data-open="ao:${p.ao_id}">Appel d'offre #${p.ao_id}</a>` : ''}</div>
    <div class="kpis"><div class="kpi"><div class="l">Budget</div><div class="v">${tnd(p.budget_tnd)}</div></div>
      <div class="kpi"><div class="l">Start → planned end</div><div class="v" style="font-size:15px">${day(p.start_date)} → ${day(p.planned_end)}</div></div>
      <div class="kpi"><div class="l">Predicted end</div><div class="v" style="font-size:15px">${last?.predicted_end ? day(last.predicted_end) : '—'}</div></div></div>
    ${last ? html`<h3>Quality at last checkpoint (${last.label}, ${day(last.report_date)})</h3>
      <div class="idx"><div class="kpi"><div class="l">Quality</div><div class="v">${q100(last.quality, p.danger_threshold)}</div></div>
        <div class="kpi"><div class="l">Scope index</div><div class="v">${nf1.format(last.scope_index)}</div></div>
        <div class="kpi"><div class="l">Cost index</div><div class="v">${nf1.format(last.cost_index)}</div></div>
        <div class="kpi"><div class="l">Duration index</div><div class="v">${nf1.format(last.duration_index)}</div></div></div>
      <div class="src">Scope = actual / target scope · Cost = earned value (budget × scope %) / cost spent · Duration = planned days / actual days to the checkpoint. Quality = their average; below ${p.danger_threshold} or a predicted end after the planned end = deadline danger.</div>` : ''}

    <h3>Alerts</h3>
    ${p.alerts.length ? p.alerts.map((a) => html`<div class="alertbox ${a.status}"><div>${a.message}</div>
      <div class="row"><span class="badge ${a.status === 'proposed' ? 'bad' : a.status === 'sent' ? 'warn' : ''}">${a.status === 'proposed' ? 'proposed by the ERP' : a.status === 'sent' ? `sent to ${p.party_name}` : 'dismissed'}</span><span class="dim">${when(a.created_at)}</span>
      ${agent && a.status === 'proposed' ? html`<button class="btn sm" data-act="alert" data-id="${a.id}" data-action="send">Confirm and send</button><button class="btn sm sec" data-act="alert" data-id="${a.id}" data-action="dismiss">Dismiss</button>` : ''}</div></div>`)
    : html`<p class="dim">No alert.</p>`}

    <h3>Checkpoints</h3>
    <div class="tbl-wrap"><table class="t"><thead><tr><th>Checkpoint</th><th>Due</th><th class="num">Target scope</th><th class="num">Target cost</th><th>Reported</th><th class="num">Scope</th><th class="num">Spent</th><th class="num">Quality</th></tr></thead><tbody>
    ${p.checkpoints.map((c) => { const u = [...p.updates].reverse().find((x) => x.checkpoint_id === c.id);
      return html`<tr><td>${c.label}</td><td>${day(c.due_date)}</td><td class="num">${pct(c.target_scope_pct)}</td><td class="num">${tnd(c.target_cost_tnd)}</td>
        <td>${u ? day(u.report_date) : '—'}</td><td class="num">${u ? pct(u.actual_scope_pct) : '—'}</td><td class="num">${u ? tnd(u.actual_cost_tnd) : '—'}</td><td class="num">${u ? q100(u.quality, p.danger_threshold) : '—'}</td></tr>`; })}
    </tbody></table></div>

    ${agent && p.status !== 'finished' ? html`<h3>Record an update</h3>
      <form class="form" data-form="update" data-id="${p.id}">
        <label>Checkpoint<select name="checkpoint_id">${p.checkpoints.map((c) => html`<option value="${c.id}" ${c.id === nextCp?.id ? raw('selected') : ''}>${c.label} · due ${day(c.due_date)}</option>`)}</select></label>
        <label>Report date<input type="date" name="report_date" value="${today()}" required></label>
        <label>Scope done (%)<input type="number" name="actual_scope_pct" min="0" max="100" step="any" required></label>
        <label>Cost spent (TND)<input type="number" name="actual_cost_tnd" min="0" step="any" required></label>
        <label class="wide">Comment<input name="comment" placeholder="What the ${p.type === 'libre' ? 'investor' : 'contractor'} reported"></label>
        <div class="actions"><button class="btn" type="submit">Record update</button><span class="note">From the ${p.type === 'libre' ? 'investor' : 'contractor'} at the checkpoint. The ERP computes quality and proposes an alert if needed.</span></div></form>` : ''}

    <h3>Declarations</h3>
    ${p.declarations.length ? html`<div class="feed">${p.declarations.map((d) => html`<div class="it"><span class="badge ${d.status === 'finished' ? 'ok' : 'warn'}">${d.status.replace('_', ' ')}</span> ${d.comment || ''}
      <div class="meta"><span>${when(d.created_at)}</span><span>${d.sa_status === 'applied' ? `applied to the data pool on ${day(d.applied_at)}` : 'sent to the super admin, pending'}</span></div></div>`)}</div>` : html`<p class="dim">No declaration.</p>`}
    ${agent && p.status !== 'finished' ? html`<form class="form" data-form="declare" data-id="${p.id}">
        <label>Declared status<select name="status"><option value="finished">Finished</option><option value="not_finished">Not finished</option></select></label>
        <label class="wide">Comment<input name="comment" placeholder="What the ${p.type === 'libre' ? 'investor' : 'contractor'} declared"></label>
        <div class="actions"><button class="btn" type="submit">Send to super admin</button></div></form>` : ''}`;
};

VIEWS.tasks = async () => {
  const tasks = await api('/tasks');
  const admin = state.user.role === 'admin';
  let form = '';
  if (admin) {
    const [agents, projects, zones] = await Promise.all([api('/agents'), api('/projects'), api('/zones')]);
    form = html`<form class="form" data-form="task">
      <label>Kind<select name="kind" data-change="taskKind"><option value="opportunity">Task 1 · analyse lots and create an appel d'offre</option><option value="follow_up">Task 2 · follow up a project</option></select></label>
      <label>Agent<select name="agent_id" required>${agents.filter((a) => a.active).map((a) => html`<option value="${a.id}">${a.display_name} · ${a.open_tasks} open</option>`)}</select></label>
      <label data-for="opportunity">Zone<select name="code_zone"><option value="">Any</option>${zones.map((z) => html`<option value="${z.code_zone}">${z.name_fr} (${z.code_zone}) · ${z.available_lots} lots</option>`)}</select></label>
      <label data-for="follow_up" hidden>Project<select name="project_id">${projects.filter((p) => p.status !== 'finished').map((p) => html`<option value="${p.id}">#${p.id} ${p.title.slice(0, 60)}</option>`)}</select></label>
      <label class="wide">Title<input name="title" required></label>
      <label class="wide">Note<input name="note"></label>
      <div class="actions"><button class="btn" type="submit">Assign task</button><span class="note">A follow-up task also makes the agent the project's follow-up agent.</span></div></form>`;
  }
  return html`<h2>${admin ? 'Distribute work' : 'My tasks'}</h2>
    <p class="lede">${admin ? 'Give each agent work: analyse lots and launch appels d\'offres (task 1) or follow a project (task 2).' : 'Work the admin gave you.'}</p>
    ${form}
    ${tasks.length ? html`<div class="tbl-wrap" style="margin-top:12px"><table class="t"><thead><tr><th>Kind</th><th>Task</th>${admin ? html`<th>Agent</th>` : ''}<th>About</th><th>Given</th><th>Status</th></tr></thead><tbody>
    ${tasks.map((t) => html`<tr><td><span class="badge ${t.kind === 'opportunity' ? 'info' : ''}">${t.kind === 'opportunity' ? 'task 1 · opportunity' : 'task 2 · follow-up'}</span></td>
      <td>${txt(t.title)}${t.note ? html`<div class="dim">${t.note}</div>` : ''}</td>${admin ? html`<td>${t.agent_name}</td>` : ''}
      <td>${t.project_id ? html`<a href="#" data-open="project:${t.project_id}">${txt(t.project_title)}</a>` : t.code_zone ? html`${t.zone_name || ''} <span class="mono">${t.code_zone}</span>${!admin ? html` <a href="#" data-act="oppZone" data-zone="${t.code_zone}">see lots</a>` : ''}` : '—'}</td>
      <td>${day(t.created_at)}</td>
      <td>${t.status === 'done' ? html`<span class="badge ok">done</span>` : !admin ? html`<button class="btn sm sec" data-act="taskDone" data-id="${t.id}">Mark done</button>` : html`<span class="badge info">open</span>`}</td></tr>`)}
    </tbody></table></div>` : html`<p class="dim">No task.</p>`}`;
};

VIEWS.team = async () => {
  const agents = await api('/agents');
  return html`<h2>Agents</h2>
    <p class="lede">Demo: change how many agents you have. New agents sign in with password <span class="mono">agent</span>.</p>
    <form class="form" data-form="addAgent"><label>Username<input name="username" required pattern="[a-z0-9._-]{3,30}"></label>
      <label>Display name<input name="display_name"></label><div class="actions"><button class="btn" type="submit">Add agent</button></div></form>
    <div class="tbl-wrap" style="margin-top:12px"><table class="t"><thead><tr><th>Agent</th><th>Email</th><th class="num">Open tasks</th><th class="num">Projects</th><th>Status</th><th></th></tr></thead><tbody>
    ${agents.map((a) => html`<tr><td>${a.display_name} <span class="dim mono">${a.username}</span></td><td>${a.email}</td><td class="num">${a.open_tasks}</td><td class="num">${a.projects}</td>
      <td>${a.active ? html`<span class="badge ok">active</span>` : html`<span class="badge">removed</span>`}</td>
      <td>${a.active ? html`<button class="btn sm danger" data-act="agentActive" data-id="${a.id}" data-on="0">Remove</button>` : html`<button class="btn sm sec" data-act="agentActive" data-id="${a.id}" data-on="1">Restore</button>`}</td></tr>`)}
    </tbody></table></div>`;
};

// ---------- AGENT: task 1, opportunity on a lot -> appel d'offre ----------
let oppZone = null;
VIEWS.opportunities = async () => {
  const [zones, plan] = await Promise.all([api('/zones'), api('/plan')]);
  const z = zones.find((x) => x.code_zone === oppZone) || null;
  const lots = z ? await api(`/zones/${z.code_zone}/lots`) : [];
  return html`<h2>Opportunities</h2>
    <p class="lede">Task 1: look at AFI's available lots, analyse what is missing, and create an appel d'offre to prepare something AFI can sell (storage unit, road, building…).</p>
    <div class="toolbar"><label>Zone <select data-change="oppZone"><option value="">Pick a zone…</option>${zones.map((x) => html`<option value="${x.code_zone}" ${x.code_zone === oppZone ? raw('selected') : ''}>${x.name_fr} (${x.code_zone}) · ${x.available_lots} lots${x.regional_dev ? ' · regional dev.' : ''}</option>`)}</select></label></div>
    ${z ? html`<div class="kpis"><div class="kpi"><div class="l">Zone</div><div class="v" style="font-size:15px">${z.name_fr}</div><div class="dim ar" dir="rtl">${z.name_ar}</div></div>
      <div class="kpi"><div class="l">Available lots</div><div class="v">${z.available_lots}</div></div>
      <div class="kpi"><div class="l">Available area</div><div class="v">${nf.format(z.available_m2)}<small> m²</small></div></div></div>
      <div class="grid2"><div><h3>Available lots</h3><div class="tbl-wrap" style="max-height:420px;overflow:auto"><table class="t"><thead><tr><th>Lot</th><th class="num">Area</th><th>Sector</th><th></th></tr></thead><tbody>
        ${lots.map((l) => html`<tr><td class="mono">${l.lot_num}</td><td class="num">${nf.format(l.area_lotted_m2 || 0)} m²</td><td>${l.project_sector || '—'}</td>
          <td><button class="btn sm sec" data-act="pickLot" data-lot="${l.lot_id}" data-num="${l.lot_num}" data-area="${l.area_lotted_m2}">Use</button></td></tr>`)}
        </tbody></table></div>${src('afi_dump')}</div>
      <div><h3>Create the appel d'offre</h3>
        <form class="form" data-form="newAo" style="grid-template-columns:minmax(0,1fr)">
          <input type="hidden" name="code_zone" value="${z.code_zone}"><input type="hidden" name="lot_id" id="aoLot">
          <label>Lot<input id="aoLotLabel" readonly placeholder="Pick a lot in the list (optional)"></label>
          <label>Title<input name="title" required placeholder="e.g. Construction d'une unité de stockage"></label>
          <label>Opportunity analysis<textarea name="analysis" rows="4" placeholder="What is missing on this lot and why AFI should prepare it"></textarea></label>
          <label>Annual plan line (optional)<select name="plan_ref" data-change="planRef"><option value="">None</option>${plan.filter((p) => p.sheet === 'ao').map((p) => html`<option value="${p.id}" data-cost="${p.cost_kdt}" data-days="${p.duration_days}" data-subject="${p.subject}">${p.id} · ${String(p.subject).slice(0, 70)}</option>`)}</select></label>
          <label>Budget (TND)<input name="budget_tnd" type="number" min="1" step="any" required></label>
          <label>Duration (days)<input name="duration_days" type="number" min="1" required></label>
          <div class="actions"><button class="btn" type="submit">Create appel d'offre</button></div></form></div></div>`
    : html`<p class="dim">Pick a zone to see its available lots.</p>`}`;
};

// =====================================================================
// ACTIONS / FORMS
// =====================================================================
const ACTIONS = {
  async pdf() { window.print(); },
  async csv(d) { downloadCsv(d.dash); },
  async runPipeline(d, btn) {
    btn.textContent = 'Running…';
    const out = $('#runOut') || document.createElement('div');
    try {
      const r = await api(`/pipelines/${d.sid}/run`, { method: 'POST' });
      out.innerHTML = html`<div class="msg ok">${d.sid}: ${r.result.status} · ${r.result.seen ?? 0} rows read, ${r.result.changed ?? 0} changed.</div>`.s;
    } catch (e) {
      out.innerHTML = html`<div class="msg err">${d.sid} failed: ${e.data?.result?.error || e.data?.result?.detail || e.message}</div>`.s;
    }
    setTimeout(() => { renderContent(); refreshStatus(); }, 1500);
  },
  async applyDecl(d) { await api(`/declarations/${d.id}/apply`, { method: 'POST' }); reload(); },
  async alert(d) { await api(`/alerts/${d.id}/decide`, { body: { action: d.action } }); reload(); },
  async taskDone(d) { await api(`/tasks/${d.id}/done`, { method: 'POST' }); reload(); },
  async agentActive(d) { await api(`/agents/${d.id}/active`, { body: { active: d.on === '1' } }); reload(); },
  async oppZone(d) { oppZone = d.zone; open('opportunities'); renderContent(); },
  async pickLot(d) {
    $('#aoLot').value = d.lot;
    $('#aoLotLabel').value = `Lot ${d.num} · ${nf.format(d.area || 0)} m²`;
  },
};
const FORMS = {
  async award(v, f) {
    const r = await api(`/aos/${f.dataset.id}/award`, { body: v });
    refreshSide();
    open(`project:${r.project.id}`);
  },
  async cand(v, f) { await api(`/aos/${f.dataset.id}/candidatures`, { body: v }); renderContent(); },
  async newProject(v) { const p = await api('/projects', { body: v }); refreshSide(); open(`project:${p.id}`); },
  async update(v, f) {
    const r = await api(`/projects/${f.dataset.id}/updates`, { body: v });
    await renderContent(); refreshSide();
    flash(r.alert ? `Quality ${r.result.quality}/100: deadline danger. The ERP proposed an alert, confirm or dismiss it.` : `Quality ${r.result.quality}/100: on track.`, !!r.alert);
  },
  async declare(v, f) { await api(`/projects/${f.dataset.id}/declarations`, { body: v }); await renderContent(); flash('Declaration sent to the super admin.'); },
  async task(v) {
    if (v.kind === 'opportunity') delete v.project_id; else delete v.code_zone;
    await api('/tasks', { body: v }); reload();
  },
  async addAgent(v) { await api('/agents', { body: v }); reload(); },
  async newAo(v) { const a = await api('/aos', { body: v }); open(`ao:${a.id}`); },
};
const CHANGES = {
  sim(s) {
    const f = $('#simForm'), sim = DASH.risks.simulation;
    const o = f.querySelector('select').selectedOptions[0], range = f.querySelector('[type=range]');
    const late = Number(o.dataset.late), amount = Number(o.dataset.amount);
    if (s.tagName === 'SELECT') { range.max = late; range.value = Math.min(Number(range.value), late); }
    const days = Number(range.value), rest = Math.max(0, late - days);
    $('#simDays').textContent = days;
    $('#simRest').innerHTML = `${rest} <small>j</small>`;
    $('#simPen').innerHTML = `${nf.format(penaltyCalc(amount, rest, sim.rule.rate, sim.rule.cap_pct).applied)} <small>DT</small>`;
  },
  pen() {
    const f = $('#penForm');
    const v = (n) => f.querySelector(`[name=${n}]`).value;
    const p = penaltyCalc(Number(v('amount')) || 0, Number(v('days')) || 0, RATES[v('rate')] ?? 1 / 1000, Number(v('cap')));
    $('#penGross').innerHTML = `${nf.format(p.gross)} <small>DT</small>`;
    $('#penCap').innerHTML = `${nf.format(p.cap)} <small>DT</small>`;
    $('#penApplied').innerHTML = `${nf.format(p.applied)} <small>DT</small>`;
    $('#penNote').textContent = `Pénalité applicable${p.capped ? ' (plafonnée à ' + v('cap') + ' %)' : ''}`;
  },
  oppZone(s) { oppZone = s.value || null; renderContent(); },
  taskKind(s) {
    const f = s.form;
    f.querySelectorAll('[data-for]').forEach((l) => { l.hidden = l.dataset.for !== s.value; });
  },
  planRef(s) {
    const o = s.selectedOptions[0];
    if (!o?.dataset.cost) return;
    const f = s.form;
    f.budget_tnd.value = Math.round(Number(o.dataset.cost) * 1000);
    f.duration_days.value = o.dataset.days || '';
    if (!f.title.value) f.title.value = o.dataset.subject || '';
  },
};

startI18n();
boot();
