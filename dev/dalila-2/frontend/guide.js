/* Moteur « tutoriel de jeu vidéo » de Dalila 2.0.
 *
 *   Guide.jouer(etapes, { carte, zones, surFin(), surChoix(choix) })
 *
 * Pendant la visite : la fenêtre de discussion est cachée (classe body.en-visite),
 * la carte vole vers chaque cible, un voile sombre ne laisse voir que la cible,
 * un halo jaune pulse dessus, et Dalila parle dans une bulle qui suit le point.
 * Les « objets » d'une étape (étiquettes, contours de lots) sont posés sur la carte
 * et retirés à la fin de la visite. Le format des étapes est décrit dans backend/agent.py.
 */
const Guide = (() => {
  const reduit = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const libelles = {
    fr: { name: 'Afifa', previous: 'Précédent', next: 'Suivant ▶', finish: 'Terminer ✓', skip: 'Passer la visite ✕' },
    en: { name: 'Afifa', previous: 'Previous', next: 'Next ▶', finish: 'Finish ✓', skip: 'Skip tour ✕' },
    ar: { name: 'عفيفة', previous: 'السابق', next: 'التالي ▶', finish: 'إنهاء ✓', skip: 'تخطي الجولة ✕' },
  };
  let langue = 'fr';
  let s = null;   // état de la visite en cours
  const libelle = (cle) => libelles[langue][cle];

  const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
  const echapper = t => t.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
  const enGras = t => echapper(t).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');

  function construire() {
    const voile = el('div', 'g-voile');
    voile.innerHTML = `<svg><defs><mask id="g-masque"><rect width="100%" height="100%" fill="#fff"/><g id="g-trou"></g></mask></defs>
      <rect class="ombre" width="100%" height="100%" fill="#0b1220" fill-opacity=".55" mask="url(#g-masque)"/></svg>`;
    const halo = el('div', 'g-halo');
    const carte = el('div', 'g-carte cachee');
    carte.innerHTML = `<img class="g-avatar" src="assets/dalila.png" alt="">
      <div class="g-bulle"><div class="g-nom">${libelle('name')}</div><div class="g-texte"></div><div class="g-choix"></div>
      <div class="g-pied"><div class="g-points"></div><div><button class="g-prec">${libelle('previous')}</button> <button class="g-suiv">${libelle('next')}</button></div></div></div>`;
    const passer = el('button', 'g-passer', libelle('skip'));
    document.body.append(voile, halo, carte, passer);
    return { voile, halo, carte, passer, trou: voile.querySelector('#g-trou'),
             nom: carte.querySelector('.g-nom'),
             texte: carte.querySelector('.g-texte'), choix: carte.querySelector('.g-choix'),
             points: carte.querySelector('.g-points'), prec: carte.querySelector('.g-prec'), suiv: carte.querySelector('.g-suiv') };
  }

  /* --------- où est la cible, en pixels écran ? --------- */
  function zoneLatLng(id) { const z = s.zones.find(z => z.id === id); return z ? L.latLng(z.lat, z.lng) : null; }
  function boundsDe(cible) {
    if (!cible) return null;
    if (cible.zone) { const p = zoneLatLng(cible.zone); return p && L.latLngBounds(p, p); }
    if (cible.zones) { const pts = cible.zones.map(zoneLatLng).filter(Boolean); return pts.length ? L.latLngBounds(pts) : null; }
    if (cible.polygone) return L.latLngBounds(cible.polygone);
    if (cible.latlng) return L.latLngBounds(cible.latlng, cible.latlng);
    return null;
  }
  function rectEcran() {
    const b = s.bounds; if (!b) return null;
    const boite = s.map.getContainer().getBoundingClientRect();
    const a = s.map.latLngToContainerPoint(b.getNorthWest()), c = s.map.latLngToContainerPoint(b.getSouthEast());
    const pad = 26, x1 = Math.min(a.x, c.x) - pad, y1 = Math.min(a.y, c.y) - pad, x2 = Math.max(a.x, c.x) + pad, y2 = Math.max(a.y, c.y) + pad;
    const r = { x: boite.left + x1, y: boite.top + y1, w: x2 - x1, h: y2 - y1 };
    if (r.w < 80 && r.h < 80) return { x: r.x + r.w / 2 - 66, y: r.y + r.h / 2 - 66, w: 132, h: 132, point: true };
    return r;
  }

  /* --------- dessin du voile, du halo et placement de la bulle --------- */
  function redessiner() {
    if (!s) return;
    const r = rectEcran(), d = s.dom;
    d.trou.innerHTML = ''; d.halo.style.display = 'none';
    if (r) {
      const cx = r.x + r.w / 2, cy = r.y + r.h / 2;
      if (r.point) {
        d.trou.innerHTML = `<circle cx="${cx}" cy="${cy}" r="60" fill="#000"/>`;
        Object.assign(d.halo.style, { display: 'block', left: cx - 60 + 'px', top: cy - 60 + 'px', width: '120px', height: '120px' });
        d.halo.classList.remove('rect');
      } else {
        d.trou.innerHTML = `<rect x="${r.x}" y="${r.y}" width="${r.w}" height="${r.h}" rx="14" fill="#000"/>`;
        Object.assign(d.halo.style, { display: 'block', left: r.x + 'px', top: r.y + 'px', width: r.w + 'px', height: r.h + 'px' });
        d.halo.classList.add('rect');
      }
    }
    placerBulle(r);
  }
  function placerBulle(r) {
    const c = s.dom.carte, W = innerWidth, H = innerHeight;
    c.classList.toggle('bas', W < 640);
    if (W < 640) return;
    const cw = c.offsetWidth || 400, ch = c.offsetHeight || 160;
    let x, y, gauche = false;
    if (!r) { x = (W - cw) / 2; y = H / 2 - ch / 2; }
    else {
      const droite = r.x + r.w + 16;
      if (droite + cw < W - 12) x = droite; else { x = r.x - cw - 16; gauche = true; }
      y = r.y + r.h / 2 - ch + 40;
      if (x < 12) { x = Math.max(12, (W - cw) / 2); y = r.y + r.h + 16 > H - ch ? r.y - ch - 16 : r.y + r.h + 16; }
    }
    c.classList.toggle('gauche', gauche);
    c.style.left = Math.round(x) + 'px';
    c.style.top = Math.round(Math.min(Math.max(70, y), H - ch - 12)) + 'px';
  }

  /* --------- objets ajoutés sur la carte --------- */
  function poserObjets(objets = []) {
    for (const o of objets) {
      let couche = null;
      if (o.type === 'etiquette') couche = L.marker(o.latlng, { interactive: false, icon: L.divIcon({ className: '', html: `<span class="etiquette-carte" style="background:${o.couleur || '#16a34a'}">${echapper(o.texte)}</span>`, iconSize: [0, 0] }) });
      if (o.type === 'polygone') couche = L.polygon(o.points, { color: o.couleur || '#22c55e', weight: 2, fillOpacity: .35 });
      if (couche) { couche.addTo(s.map); s.couches.push(couche); }
    }
  }

  /* --------- texte « machine à écrire » --------- */
  function ecrire(texte) {
    clearInterval(s.minuteur);
    const html = enGras(texte), cible = s.dom.texte;
    if (reduit) { cible.innerHTML = html; return; }
    // on écrit le texte brut caractère par caractère, puis on remet le gras à la fin
    const brut = texte.replace(/\*\*/g, ''); let i = 0;
    s.finirEcriture = () => { clearInterval(s.minuteur); cible.innerHTML = html; s.finirEcriture = null; };
    s.minuteur = setInterval(() => {
      i += 2;
      if (i >= brut.length) return s.finirEcriture();
      cible.innerHTML = echapper(brut.slice(0, i)) + '<span class="curseur"></span>';
    }, 18);
  }

  /* --------- dérouler une étape --------- */
  function aller(n) {
    if (n < 0 || n >= s.etapes.length) return fermer();
    s.i = n;
    const e = s.etapes[n], d = s.dom;
    s.bounds = boundsDe(e.cible);
    d.carte.classList.add('cachee');
    d.points.innerHTML = s.etapes.map((_, k) => `<i class="${k === n ? 'on' : ''}"></i>`).join('');
    d.prec.style.visibility = n ? 'visible' : 'hidden';
    d.suiv.style.display = e.choix ? 'none' : '';
    d.suiv.textContent = n === s.etapes.length - 1 ? libelle('finish') : libelle('next');
    d.choix.innerHTML = '';
    (e.choix || []).forEach(c => {
      const b = el('button', '', echapper(c.label));
      b.onclick = () => { fermer(); s0.surChoix && s0.surChoix(c); };
      d.choix.append(b);
    });
    const s0 = s;
    const montrer = () => { if (s !== s0) return; poserObjets(e.objets); redessiner(); d.carte.classList.remove('cachee'); ecrire(e.texte || ''); redessiner(); };
    if (s.bounds) {
      const z = e.zoom || (e.cible.zones || e.cible.polygone ? undefined : 12);
      const opts = { duration: reduit ? 0 : 1.4, padding: [90, 90], maxZoom: e.cible.polygone ? 17 : (z || 12) };
      s.map.once('moveend', montrer);
      if (e.cible.zone || e.cible.latlng) s.map.flyTo(s.bounds.getCenter(), z, { duration: opts.duration });
      else s.map.flyToBounds(s.bounds, opts);
    } else {
      if (e.vueGenerale) { s.map.once('moveend', montrer); s.map.flyTo(e.vueGenerale.centre, e.vueGenerale.zoom, { duration: reduit ? 0 : 1.2 }); }
      else setTimeout(montrer, 120);
    }
  }
  const suivant = () => { if (s.finirEcriture) return s.finirEcriture(); aller(s.i + 1); };
  const precedent = () => aller(s.i - 1);
  function clavier(ev) {
    if (!s) return;
    if (ev.key === 'Escape') fermer();
    else if (ev.key === 'ArrowRight' || ev.key === 'Enter') { ev.preventDefault(); if (!s.etapes[s.i].choix) suivant(); }
    else if (ev.key === 'ArrowLeft') precedent();
  }

  function jouer(etapes, options) {
    if (!etapes || !etapes.length) return;
    if (s) fermer(true);
    s = { etapes, map: options.carte, zones: options.zones, surFin: options.surFin, surChoix: options.surChoix, i: 0, couches: [], dom: construire() };
    document.body.classList.add('en-visite');
    s.dom.suiv.onclick = suivant; s.dom.prec.onclick = precedent; s.dom.passer.onclick = () => fermer();
    s.dom.texte.onclick = () => s.finirEcriture && s.finirEcriture();
    s.suivre = () => redessiner();
    s.map.on('move zoom resize', s.suivre); addEventListener('resize', s.suivre); addEventListener('keydown', clavier);
    aller(0);
  }
  function fermer(silencieux) {
    if (!s) return;
    const fini = s;
    clearInterval(fini.minuteur);
    fini.map.off('move zoom resize', fini.suivre); removeEventListener('resize', fini.suivre); removeEventListener('keydown', clavier);
    fini.couches.forEach(c => fini.map.removeLayer(c));
    Object.values(fini.dom).forEach(n => n.remove && n.parentNode === document.body && n.remove());
    s = null;
    document.body.classList.remove('en-visite');
    if (!silencieux && fini.surFin) fini.surFin();
  }
  function setLangue(nouvelleLangue) {
    langue = libelles[nouvelleLangue] ? nouvelleLangue : 'fr';
    if (!s) return;
    s.dom.carte.dir = langue === 'ar' ? 'rtl' : 'ltr';
    s.dom.nom.textContent = libelle('name');
    s.dom.prec.textContent = libelle('previous');
    s.dom.passer.textContent = libelle('skip');
    s.dom.suiv.textContent = s.etapes[s.i].choix ? '' : (s.i === s.etapes.length - 1 ? libelle('finish') : libelle('next'));
  }

  return { jouer, fermer, actif: () => !!s, setLangue };
})();

window.Guide = Guide;
