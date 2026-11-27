/* Page principale : carte, fenêtre de discussion, lien avec le guide. */
const VUE_TUNISIE = { centre: [34.4, 9.5], zoom: 7 };
const carte = L.map('carte', { zoomControl: true }).setView(VUE_TUNISIE.centre, VUE_TUNISIE.zoom);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '© OpenStreetMap' }).addTo(carte);

let ZONES = [];
const $ = id => document.getElementById(id);
const echapper = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const couleurZone = z => z.taux_subvention === 85 ? '#f59e0b' : z.taux_subvention === 65 ? '#16a34a' : '#075985';

/* ---------------- carte ---------------- */
async function chargerZones() {
  ZONES = await (await fetch('api/zones')).json();
  for (const z of ZONES) {
    const taille = 16 + Math.min(22, Math.sqrt(z.lots_dispo) * 2.4);
    L.marker([z.lat, z.lng], { icon: L.divIcon({ className: '', iconSize: [taille, taille],
        html: `<div class="zone-pt" style="width:${taille}px;height:${taille}px;background:${couleurZone(z)};opacity:${z.lots_dispo ? 1 : .45}">${z.lots_dispo || ''}</div>` }) })
      .bindPopup(`<b>${echapper(z.nom_fr)}</b><br>${echapper(z.gouvernorat)}<br>${z.lots_dispo} lot(s) disponible(s) sur ${z.lots_total}`
               + (z.prix ? `<br>${z.prix_subventionne} DT/m²${z.taux_subvention ? ` (aide ${z.taux_subvention} %)` : ''}` : ''))
      .addTo(carte);
  }
}

/* ---------------- discussion ---------------- */
const historique = [];
function ouvrirChat() { $('chat').hidden = false; document.body.classList.add('chat-ouvert'); setTimeout(() => $('saisie').focus(), 300); }
function fermerChat() { $('chat').hidden = true; document.body.classList.remove('chat-ouvert'); }
$('fab').onclick = () => $('chat').hidden ? ouvrirChat() : fermerChat();
$('chatFermer').onclick = fermerChat;

function formater(texte) {
  return echapper(texte)
    .replace(/\*\*(.+?)\*\*/g, '<b>$1</b>')
    .replace(/\[\[ZONE:(\d+):([^\]]+)\]\]/g, (_, id, nom) => `<button class="zone-lien" data-zone="${id}">${nom}</button>`);
}
function ajouterMessage(qui, texte, reponse) {
  const m = document.createElement('div');
  m.className = 'msg ' + qui;
  m.innerHTML = formater(texte);
  if (reponse && reponse.etapes && reponse.etapes.length) {
    const actions = document.createElement('div'); actions.className = 'actions';
    const b = document.createElement('button'); b.className = 'btn-carte'; b.textContent = '🗺️ Montre-moi sur la carte';
    b.onclick = () => lancerVisite(reponse.etapes);
    actions.append(b); m.append(actions);
  }
  if (reponse && reponse.sources && reponse.sources.length) {
    const src = document.createElement('div'); src.className = 'sources'; src.textContent = 'Sources : ' + reponse.sources.join(' · ');
    m.append(src);
  }
  m.querySelectorAll('.zone-lien').forEach(b => b.onclick = () => montrerZone(+b.dataset.zone));
  $('messages').append(m); $('messages').scrollTop = 1e9;
}
function suggestions(liste = []) {
  $('suggestions').innerHTML = '';
  liste.forEach(t => { const b = document.createElement('button'); b.textContent = t; b.onclick = () => envoyer(t); $('suggestions').append(b); });
}

async function envoyer(texte) {
  texte = texte.trim(); if (!texte) return;
  if (Guide.actif()) Guide.fermer(true);
  ouvrirChat(); suggestions();
  ajouterMessage('moi', texte);
  historique.push({ role: 'user', content: texte });
  const attente = document.createElement('div'); attente.className = 'msg bot ecrit'; attente.innerHTML = '<i></i><i></i><i></i>';
  $('messages').append(attente); $('messages').scrollTop = 1e9;
  let r;
  try {
    r = await (await fetch('api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' },
                                         body: JSON.stringify({ message: texte, historique: historique.slice(-10) }) })).json();
  } catch { r = { message: "Je n'arrive pas à joindre le serveur. Réessayez dans un instant.", etapes: [] }; }
  attente.remove();
  ajouterMessage('bot', r.message, r);
  historique.push({ role: 'assistant', content: r.message });
  suggestions(r.suggestions);
  // Le cœur de l'idée : si Dalila a quelque chose à montrer, elle ferme la bulle et prend la carte.
  if (r.etapes && r.etapes.length) setTimeout(() => lancerVisite(r.etapes), 900);
}
$('formulaire').onsubmit = ev => { ev.preventDefault(); const t = $('saisie').value; $('saisie').value = ''; envoyer(t); };

/* ---------------- lien avec le guide ---------------- */
function lancerVisite(etapes) {
  fermerChat();
  setTimeout(() => Guide.jouer(etapes, {
    carte, zones: ZONES,
    surFin: () => ouvrirChat(),
    surChoix: c => c.envoyer ? envoyer(c.envoyer) : ouvrirChat(),
  }), 380);   // laisse la bulle se refermer avant que Dalila ne parte
}
function montrerZone(id) {
  const z = ZONES.find(z => z.id === id); if (!z) return;
  lancerVisite([{ cible: { zone: id }, zoom: 13,
    texte: `Voici **${z.nom_fr}** (${z.gouvernorat}) : **${z.lots_dispo} lot(s) disponible(s)** sur ${z.lots_total}`
         + (z.prix ? `, ${z.prix_subventionne} DT/m²${z.taux_subvention ? ` après une aide de ${z.taux_subvention} %` : ''}.` : '.') }]);
}

function visiteAccueil() {
  const dispo = ZONES.filter(z => z.lots_dispo), aidees = ZONES.filter(z => z.taux_subvention);
  const total = dispo.reduce((n, z) => n + z.lots_dispo, 0);
  const plus = [...dispo].sort((a, b) => b.lots_dispo - a.lots_dispo)[0];
  const moinsCher = [...dispo].filter(z => z.prix_subventionne).sort((a, b) => a.prix_subventionne - b.prix_subventionne)[0];
  lancerVisite([
    { cible: null, vueGenerale: VUE_TUNISIE, texte: `Bienvenue ! Je suis **Dalila**, votre conseillère à l'AFI. Je vous fais faire le tour de la carte en quelques étapes.` },
    { cible: { zones: dispo.map(z => z.id) }, texte: `Chaque cercle est une **zone industrielle**. Aujourd'hui, **${dispo.length} zones** ont des lots libres, soit **${total} lots** au total.` },
    { cible: { zones: aidees.map(z => z.id) }, texte: `Les cercles **orange** et **verts** sont des zones de développement régional : l'État y prend en charge **65 à 85 %** du prix du terrain.` },
    { cible: { zone: plus.id }, zoom: 12, texte: `**${plus.nom_fr}** est la zone qui a le plus de lots libres : **${plus.lots_dispo}**.`,
      objets: [{ type: 'etiquette', latlng: [plus.lat, plus.lng], texte: `${plus.lots_dispo} lots` }] },
    ...(moinsCher ? [{ cible: { zone: moinsCher.id }, zoom: 12, texte: `Petit budget ? À **${moinsCher.nom_fr}**, le m² revient à **${moinsCher.prix_subventionne} DT** après aide.`,
      objets: [{ type: 'etiquette', latlng: [moinsCher.lat, moinsCher.lng], texte: `${moinsCher.prix_subventionne} DT/m²`, couleur: '#f59e0b' }] }] : []),
    { cible: null, vueGenerale: VUE_TUNISIE, texte: `À vous ! Décrivez-moi votre projet et je vous montre les terrains qui lui conviennent.`,
      choix: [{ label: "J'ai besoin de 3000 m² près d'un port", envoyer: "J'ai besoin de 3000 m² près d'un port" },
              { label: 'Les zones avec le plus d’aides', envoyer: 'Quelles zones ont le plus d’aides de l’État ?' },
              { label: 'Je vais écrire moi-même' }] },
  ]);
}
$('btnVisite').onclick = () => ZONES.length && visiteAccueil();

chargerZones().then(() => {
  ajouterMessage('bot', "Bonjour, je suis **Dalila** 👋\nDites-moi ce que vous cherchez : surface, région, besoin d'un port ou d'une autoroute, budget…");
  suggestions(["J'ai besoin de 3000 m² près d'un port à Sfax", "Un petit lot pas cher à Kairouan", "Quelles zones ont le plus d'aides ?"]);
  if (!sessionStorageSafe('dalila-vue')) setTimeout(visiteAccueil, 700);
});
function sessionStorageSafe(cle) { try { const v = sessionStorage.getItem(cle); sessionStorage.setItem(cle, '1'); return v; } catch { return null; } }
