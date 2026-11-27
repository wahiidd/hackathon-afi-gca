/*!
 * Dalila Guide — visite guidée façon didacticiel de jeu vidéo, pour la carte AFI.
 * Équipe GCA · Hackathon AFI 2026
 *
 * Principe : Dalila sort de la fenêtre de discussion, déplace la carte (flyTo), éclaire
 * l'endroit dont elle parle (le reste s'assombrit) et parle dans une bulle qui suit ce point.
 * À la fin, la fenêtre de discussion revient.
 *
 * Aucune dépendance : utilise Leaflet et les fonctions déjà présentes sur carte.afi.nat.tn
 * (map, ZONES, fermerChatPage, ouvrirChatPage, openZone, appendChatMsg, getTTS).
 * Tout passe par l'objet ADAPTATEUR ci-dessous : pour une autre page, on ne change que lui.
 *
 * Utilisation :
 *   DalilaGuide.visiteAccueil();                 // visite de découverte de la carte
 *   DalilaGuide.depuisReponse(texteDuChatbot);   // visite des zones citées dans une réponse
 *   DalilaGuide.jouer([{ cible: { zone: 930211 }, texte: "…" }, …]);
 */
(function () {
    'use strict';
    if (window.DalilaGuide) return;

    /* ------------------------------------------------------------------ adaptateur */
    // Les variables de la page sont déclarées avec let/const dans un script classique :
    // elles sont visibles ici par leur nom, mais pas comme propriétés de window.
    const g = (nom) => { try { return eval(nom); } catch (e) { return undefined; } };
    const ADAPTATEUR = {
        carte: () => g('map'),
        zones: () => g('ZONES') || [],
        zone: (id) => (g('ZONES') || []).find((z) => String(z.id) === String(id)),
        langue: () => g('lang') || document.documentElement.lang || 'fr',
        fermerChat: (apres) => (typeof g('fermerChatPage') === 'function' ? g('fermerChatPage')(apres) : apres()),
        ouvrirChat: () => { const f = g('ouvrirChatPage'); if (typeof f === 'function') f(); },
        ouvrirZone: (id) => { const f = g('openZone'); if (typeof f === 'function') f(id); },
        voixActive: () => { const f = g('getTTS'); return typeof f === 'function' ? !!f() : false; },
        avatar: (document.querySelector('.chatbot-fab-avatar') || {}).src || '/images/chatbot-avatar.png',
    };

    /* ------------------------------------------------------------------ textes */
    const TXT = {
        fr: { suivant: 'Suivant', precedent: 'Précédent', passer: 'Passer la visite', fin: 'Terminer',
              montrer: 'Montre-moi sur la carte', retour: 'Revenir à la discussion', ouvrir: 'Ouvrir' },
        en: { suivant: 'Next', precedent: 'Back', passer: 'Skip the tour', fin: 'Finish',
              montrer: 'Show me on the map', retour: 'Back to the chat', ouvrir: 'Open' },
        ar: { suivant: 'التالي', precedent: 'السابق', passer: 'تخطي الجولة', fin: 'إنهاء',
              montrer: 'أرني على الخريطة', retour: 'العودة إلى المحادثة', ouvrir: 'افتح' },
    };
    const t = (cle) => (TXT[ADAPTATEUR.langue()] || TXT.fr)[cle];

    /* ------------------------------------------------------------------ styles */
    const CSS = `
.dg-racine{position:absolute;inset:0;z-index:1200;pointer-events:none;font-family:inherit}
.dg-voile{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.dg-voile .dg-fond{fill:rgba(8,22,40,.58);transition:opacity .4s}
.dg-voile .dg-trou{transition:cx .5s,cy .5s,r .5s,x .5s,y .5s,width .5s,height .5s}
.dg-halo{position:absolute;width:0;height:0;pointer-events:none}
.dg-halo::before,.dg-halo::after{content:"";position:absolute;left:-18px;top:-18px;width:36px;height:36px;border-radius:50%;
  border:3px solid #ffcf3f;box-shadow:0 0 14px rgba(255,207,63,.8)}
.dg-halo::after{animation:dg-pulse 1.6s ease-out infinite}
@keyframes dg-pulse{from{transform:scale(1);opacity:1}to{transform:scale(2.6);opacity:0}}
.dg-carte{position:absolute;display:flex;align-items:flex-end;gap:10px;max-width:min(380px,calc(100% - 24px));
  pointer-events:auto;transition:left .35s ease,top .35s ease,opacity .25s;opacity:0}
.dg-carte.dg-visible{opacity:1}
.dg-avatar{flex:0 0 64px;width:64px;height:64px;border-radius:50%;background:#fff center/cover no-repeat;
  border:3px solid #ffcf3f;box-shadow:0 4px 14px rgba(0,0,0,.35);animation:dg-flotte 3s ease-in-out infinite}
@keyframes dg-flotte{50%{transform:translateY(-5px)}}
.dg-bulle{position:relative;background:#fff;color:#14233a;border-radius:14px;padding:12px 14px 10px;
  box-shadow:0 10px 30px rgba(0,0,0,.35);font-size:14px;line-height:1.5;min-width:220px}
.dg-bulle::before{content:"";position:absolute;left:-8px;bottom:18px;border:8px solid transparent;border-right-color:#fff;border-left:0}
.dg-nom{font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#1c7ed6;margin-bottom:4px}
.dg-texte{min-height:42px;cursor:pointer}
.dg-texte b{color:#0b5394}
.dg-curseur{display:inline-block;width:7px;height:14px;background:#1c7ed6;margin-left:2px;vertical-align:-2px;animation:dg-clign 1s steps(1) infinite}
@keyframes dg-clign{50%{opacity:0}}
.dg-choix{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.dg-choix button,.dg-nav button{font:inherit;font-size:13px;border-radius:999px;padding:5px 12px;cursor:pointer;border:1px solid #1c7ed6}
.dg-choix button{background:#e8f2fd;color:#0b5394}
.dg-choix button:hover{background:#1c7ed6;color:#fff}
.dg-nav{display:flex;align-items:center;gap:8px;margin-top:10px}
.dg-nav .dg-principal{background:#1c7ed6;color:#fff;margin-left:auto}
.dg-nav .dg-second{background:#fff;color:#1c7ed6}
.dg-passer{background:none!important;border:none!important;color:#6b7a90!important;padding:0!important;font-size:12px!important;text-decoration:underline}
.dg-points{display:flex;gap:4px}
.dg-points i{width:6px;height:6px;border-radius:50%;background:#c9d6e5}
.dg-points i.dg-actif{background:#1c7ed6;width:14px;border-radius:3px}
.dg-btn-montrer{display:inline-flex;align-items:center;gap:6px;margin:4px 0 2px;font:inherit;font-size:13px;cursor:pointer;
  border:1px solid #1c7ed6;background:#e8f2fd;color:#0b5394;border-radius:999px;padding:5px 12px}
.dg-btn-montrer:hover{background:#1c7ed6;color:#fff}
.dg-carte.dg-bas{left:12px!important;right:12px;top:auto!important;bottom:12px;max-width:none}
[dir=rtl] .dg-bulle::before{left:auto;right:-8px;border-right-color:transparent;border-left:8px solid #fff;border-right:0}
body.dg-en-visite #chatbotFab{opacity:0;pointer-events:none;transition:opacity .3s}
@media (prefers-reduced-motion:reduce){.dg-avatar,.dg-halo::after,.dg-curseur{animation:none}.dg-carte{transition:none}}
`;

    /* ------------------------------------------------------------------ état */
    let etapes = [], index = -1, dom = null, frappe = null, cibleCourante = null, surFin = null;
    const echap = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const enHtml = (s) => echap(s).replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>').replace(/\n/g, '<br>');
    const reduit = () => window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

    function installerStyles() {
        if (document.getElementById('dg-styles')) return;
        const st = document.createElement('style');
        st.id = 'dg-styles';
        st.textContent = CSS;
        document.head.appendChild(st);
    }

    function construireDom() {
        const carte = ADAPTATEUR.carte();
        const racine = document.createElement('div');
        racine.className = 'dg-racine';
        racine.innerHTML = `
<svg class="dg-voile"><defs><mask id="dg-masque"><rect width="100%" height="100%" fill="#fff"/>
  <circle class="dg-trou" cx="-200" cy="-200" r="0" fill="#000"/>
  <rect class="dg-trou dg-trou-rect" x="-200" y="-200" width="0" height="0" rx="18" fill="#000"/></mask></defs>
  <rect class="dg-fond" width="100%" height="100%" mask="url(#dg-masque)"/></svg>
<div class="dg-halo"></div>
<div class="dg-carte" role="dialog" aria-live="polite">
  <div class="dg-avatar" aria-hidden="true"></div>
  <div class="dg-bulle"><div class="dg-nom">Dalila</div><div class="dg-texte"></div>
    <div class="dg-choix"></div><div class="dg-nav"></div></div>
</div>`;
        racine.querySelector('.dg-avatar').style.backgroundImage = `url("${ADAPTATEUR.avatar}")`;
        carte.getContainer().appendChild(racine);
        // La bulle ne doit pas faire glisser ni zoomer la carte
        const bulle = racine.querySelector('.dg-carte');
        if (window.L && L.DomEvent) { L.DomEvent.disableClickPropagation(bulle); L.DomEvent.disableScrollPropagation(bulle); }
        racine.querySelector('.dg-texte').addEventListener('click', terminerFrappe);
        dom = {
            racine, bulle,
            texte: racine.querySelector('.dg-texte'), choix: racine.querySelector('.dg-choix'),
            nav: racine.querySelector('.dg-nav'), halo: racine.querySelector('.dg-halo'),
            rond: racine.querySelector('circle.dg-trou'), rect: racine.querySelector('.dg-trou-rect'),
            fond: racine.querySelector('.dg-fond'),
        };
        carte.on('move zoom resize', placer);
        document.addEventListener('keydown', clavier);
        document.body.classList.add('dg-en-visite');   // le bouton du chat s'efface pendant la visite
    }

    function detruireDom() {
        const carte = ADAPTATEUR.carte();
        if (carte) carte.off('move zoom resize', placer);
        document.removeEventListener('keydown', clavier);
        if (dom) dom.racine.remove();
        dom = null;
        document.body.classList.remove('dg-en-visite');
        window.speechSynthesis && speechSynthesis.cancel();
    }

    /* ------------------------------------------------------------------ cibles */
    // Une cible peut être : { zone: id } · { zones: [ids] } · { latlng: [lat, lng] } · { bounds: [[s,o],[n,e]] } · null (pays)
    function resoudre(cible) {
        if (!cible) return null;
        const pt = (z) => z && [parseFloat(z.ZONE_LAT), parseFloat(z.ZONE_LONG)];
        if (cible.zone != null) { const z = ADAPTATEUR.zone(cible.zone); return z ? { point: pt(z), zone: z } : null; }
        if (cible.latlng) return { point: cible.latlng };
        const liste = cible.zones ? cible.zones.map(ADAPTATEUR.zone).filter(Boolean).map(pt) : null;
        const b = cible.bounds || (liste && liste.length ? liste : null);
        if (!b) return null;
        const bornes = L.latLngBounds(b);
        return liste && liste.length === 1 ? { point: liste[0] } : { bornes, points: liste };
    }

    function deplacerCarte(res, zoom, fini) {
        const carte = ADAPTATEUR.carte();
        const opts = { duration: reduit() ? 0 : 1.4, easeLinearity: 0.2 };
        let fait = false;
        const ok = () => { if (!fait) { fait = true; fini(); } };
        carte.once('moveend', ok);
        setTimeout(ok, opts.duration * 1000 + 600);   // filet de sécurité si la carte ne bouge pas
        if (!res) {
            const pays = g('COUNTRY_VIEW');
            pays ? carte.flyTo([pays.lat, pays.lng], pays.zoom, opts) : carte.flyToBounds(g('TUNISIE_BOUNDS') || [[30.2, 7.5], [37.55, 11.6]], opts);
        } else if (res.point) carte.flyTo(res.point, zoom || Math.max(carte.getZoom(), 11), opts);
        else carte.flyToBounds(res.bornes.pad(0.25), Object.assign({ maxZoom: zoom || 10 }, opts));
    }

    /* ------------------------------------------------------------------ placement */
    function placer() {
        if (!dom) return;
        const carte = ADAPTATEUR.carte(), taille = carte.getSize(), res = cibleCourante;
        let x = taille.x / 2, y = taille.y / 2, r = 0;
        dom.rond.setAttribute('r', 0); dom.rect.setAttribute('width', 0); dom.rect.setAttribute('height', 0);
        dom.fond.style.opacity = res ? 1 : 0.55;
        if (res && res.point) {
            const p = carte.latLngToContainerPoint(res.point);
            x = p.x; y = p.y; r = 60;
            dom.rond.setAttribute('cx', x); dom.rond.setAttribute('cy', y); dom.rond.setAttribute('r', r);
            dom.halo.style.display = 'block';
            dom.halo.style.left = x + 'px'; dom.halo.style.top = y + 'px';
        } else if (res && res.bornes) {
            const a = carte.latLngToContainerPoint(res.bornes.getNorthWest()), b = carte.latLngToContainerPoint(res.bornes.getSouthEast());
            const m = 34;
            dom.rect.setAttribute('x', a.x - m); dom.rect.setAttribute('y', a.y - m);
            dom.rect.setAttribute('width', b.x - a.x + 2 * m); dom.rect.setAttribute('height', b.y - a.y + 2 * m);
            x = b.x + m; y = (a.y + b.y) / 2; r = 0;
            dom.halo.style.display = 'none';
        } else dom.halo.style.display = 'none';

        // Petit écran : la bulle se pose en bas, comme dans un jeu sur téléphone
        if (taille.x < 640) { dom.bulle.classList.add('dg-bas'); return; }
        dom.bulle.classList.remove('dg-bas');
        const w = dom.bulle.offsetWidth || 360, h = dom.bulle.offsetHeight || 160;
        let gx = x + r + 16, gy = y - h + 30;
        if (!res) { gx = (taille.x - w) / 2; gy = (taille.y - h) / 2; }
        else if (gx + w > taille.x - 12) gx = Math.max(12, x - r - 16 - w);   // pas de place à droite : à gauche
        gy = Math.min(Math.max(12, gy), taille.y - h - 12);
        dom.bulle.style.left = gx + 'px';
        dom.bulle.style.top = gy + 'px';
    }

    /* ------------------------------------------------------------------ texte et voix */
    function ecrire(texte, fini) {
        terminerFrappe(true);
        const html = enHtml(texte);
        if (reduit()) { dom.texte.innerHTML = html; fini(); return; }
        // On révèle le texte brut caractère par caractère, puis on pose le HTML final
        const brut = texte.replace(/\*\*/g, '');
        let i = 0;
        frappe = { fini, html, timer: setInterval(() => {
            i += 2;
            dom.texte.innerHTML = echap(brut.slice(0, i)) + '<span class="dg-curseur"></span>';
            placer();
            if (i >= brut.length) terminerFrappe();
        }, 18) };
    }
    function terminerFrappe(silencieux) {
        if (!frappe) return;
        clearInterval(frappe.timer);
        const f = frappe; frappe = null;
        if (dom) dom.texte.innerHTML = f.html;
        if (silencieux !== true) f.fini();
    }
    function parler(texte) {
        if (!ADAPTATEUR.voixActive() || !window.speechSynthesis) return;
        speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(texte.replace(/\*\*/g, ''));
        u.lang = { fr: 'fr-FR', en: 'en-US', ar: 'ar-SA' }[ADAPTATEUR.langue()] || 'fr-FR';
        speechSynthesis.speak(u);
    }

    /* ------------------------------------------------------------------ déroulé */
    function afficherEtape(n) {
        if (n < 0 || n >= etapes.length) return fermer();
        index = n;
        const e = etapes[n];
        dom.bulle.classList.remove('dg-visible');
        dom.choix.innerHTML = ''; dom.nav.innerHTML = '';
        cibleCourante = resoudre(e.cible);
        placer();
        deplacerCarte(cibleCourante, e.zoom, () => {
            if (!dom || index !== n) return;
            placer();
            dom.bulle.classList.add('dg-visible');
            parler(e.texte);
            ecrire(e.texte, () => { boutons(e); placer(); });
        });
    }

    function boutons(e) {
        (e.choix || []).forEach((c) => {
            const b = document.createElement('button');
            b.type = 'button'; b.textContent = c.label;
            b.onclick = () => {
                if (typeof c.faire === 'function') c.faire();
                if (c.aller === 'fin') fermer();
                else if (typeof c.aller === 'number') afficherEtape(c.aller);
                else if (c.aller !== 'rester') afficherEtape(index + 1);
            };
            dom.choix.appendChild(b);
        });
        const passer = document.createElement('button');
        passer.type = 'button'; passer.className = 'dg-passer'; passer.textContent = t('passer');
        passer.onclick = fermer;
        const points = document.createElement('div');
        points.className = 'dg-points';
        points.innerHTML = etapes.map((_, i) => `<i class="${i === index ? 'dg-actif' : ''}"></i>`).join('');
        dom.nav.append(passer, points);
        if (index > 0) {
            const p = document.createElement('button');
            p.type = 'button'; p.className = 'dg-second'; p.textContent = t('precedent');
            p.onclick = () => afficherEtape(index - 1);
            dom.nav.appendChild(p);
        }
        if (!(e.choix && e.choix.length)) {
            const s = document.createElement('button');
            s.type = 'button'; s.className = 'dg-principal';
            s.textContent = index === etapes.length - 1 ? t('fin') : t('suivant');
            s.onclick = () => afficherEtape(index + 1);
            dom.nav.appendChild(s);
            s.focus({ preventScroll: true });
        }
    }

    function clavier(ev) {
        if (!dom) return;
        if (ev.key === 'Escape') fermer();
        else if (ev.key === 'ArrowRight' || ev.key === 'Enter') { if (frappe) terminerFrappe(); else if (!(etapes[index].choix || []).length) afficherEtape(index + 1); }
        else if (ev.key === 'ArrowLeft' && index > 0) afficherEtape(index - 1);
    }

    function fermer() {
        terminerFrappe(true);
        detruireDom();
        etapes = []; index = -1; cibleCourante = null;
        const f = surFin; surFin = null;
        (f || ADAPTATEUR.ouvrirChat)();
    }

    /* ------------------------------------------------------------------ API */
    function jouer(liste, options) {
        if (!ADAPTATEUR.carte() || !window.L || !liste || !liste.length) return;
        options = options || {};
        if (dom) detruireDom();
        installerStyles();
        etapes = liste; surFin = options.surFin || null;
        // La fenêtre de discussion se referme, Dalila « sort » sur la carte
        ADAPTATEUR.fermerChat(() => { construireDom(); afficherEtape(0); });
    }

    // Visite des zones citées par Dalila dans une réponse ([[ZONE:id:nom]])
    function depuisReponse(texte) {
        const vus = new Set(), etps = [];
        const phrases = String(texte).replace(/\[\[CHOIX:[^\]]*\]\]/g, '').split(/(?<=[.!?\n])\s+/);
        const re = /\[\[ZONE:(\d+):([^\]]+)\]\]/g;
        let m;
        while ((m = re.exec(texte))) {
            const id = m[1], nom = m[2];
            if (vus.has(id) || !ADAPTATEUR.zone(id)) continue;
            vus.add(id);
            const z = ADAPTATEUR.zone(id);
            const phrase = (phrases.find((p) => p.includes(m[0])) || '').replace(/\[\[(ZONE|LOT):\d+:([^\]]+)\]\]/g, '**$2**').trim();
            const faits = [];
            if (+z.lots_disponibles > 0) faits.push(`**${z.lots_disponibles}** lots disponibles`);
            if (z.ZONE_PRIX) faits.push(`à partir de **${z.ZONE_PRIX} DT/m²**`);
            if (+z.ZONE_DEVREG === 1) faits.push('zone de développement régional');
            const texteEtape = (phrase || `Voici **${nom}**.`) + (faits.length && !/DT|lots?/.test(phrase) ? `\n${faits.join(' · ')}.` : '');
            etps.push({ cible: { zone: id }, zoom: 12, texte: texteEtape,
                choix: [{ label: `${t('ouvrir')} ${nom}`, aller: 'fin', faire: () => { surFin = () => ADAPTATEUR.ouvrirZone(id); } },
                        { label: t('suivant'), aller: undefined }] });
        }
        if (!etps.length) return false;
        if (etps.length > 1) etps.unshift({ cible: { zones: [...vus] }, texte: `Je vous montre les **${etps.length} zones** dont je viens de parler. Suivez-moi !` });
        const der = etps[etps.length - 1];
        der.choix = [der.choix[0], { label: t('retour'), aller: 'fin' }];
        jouer(etps);
        return true;
    }

    // Visite de découverte, construite à partir des données de la carte (aucun chiffre inventé)
    function visiteAccueil() {
        const zs = ADAPTATEUR.zones();
        const dispo = zs.filter((z) => +z.lots_disponibles > 0);
        const devreg = dispo.filter((z) => +z.ZONE_DEVREG === 1);
        const totalLots = dispo.reduce((s, z) => s + (+z.lots_disponibles || 0), 0);
        const top = [...dispo].sort((a, b) => b.lots_disponibles - a.lots_disponibles)[0];
        const moinsCher = [...dispo].filter((z) => z.ZONE_PRIX > 0).sort((a, b) => a.ZONE_PRIX - b.ZONE_PRIX)[0];
        const etps = [{ cible: null, texte: "Bonjour, je suis **Dalila** ! Je vais vous faire visiter la carte des zones industrielles de l'AFI. Prêt ?",
                        choix: [{ label: "C'est parti !" }, { label: 'Plus tard', aller: 'fin' }] },
                      { cible: { zones: dispo.map((z) => z.id) },
                        texte: `Chaque cercle est une zone industrielle. Aujourd'hui, **${dispo.length} zones** proposent **${totalLots} lots disponibles**.` }];
        if (devreg.length) etps.push({ cible: { zones: devreg.map((z) => z.id) },
            texte: `**${devreg.length} de ces zones** sont des zones de développement régional : l'État y prend en charge une partie des frais, ce qui réduit le prix du terrain.` });
        if (top) etps.push({ cible: { zone: top.id }, zoom: 11,
            texte: `**${top.ZONE_NAME_FR}** est la zone avec le plus de lots libres : **${top.lots_disponibles}**${top.ZONE_PRIX ? `, à partir de **${top.ZONE_PRIX} DT/m²**` : ''}.` });
        if (moinsCher && moinsCher !== top) etps.push({ cible: { zone: moinsCher.id }, zoom: 11,
            texte: `Petit budget ? À **${moinsCher.ZONE_NAME_FR}**, le terrain démarre à **${moinsCher.ZONE_PRIX} DT/m²**.` });
        etps.push({ cible: null, texte: 'Dites-moi maintenant votre projet : activité, surface, région… Je vous montrerai les meilleurs emplacements.',
                    choix: [{ label: t('retour'), aller: 'fin' }] });
        jouer(etps);
    }

    /* ------------------------------------------------------------------ branchement au chat */
    // Ajoute « Montre-moi sur la carte » sous chaque réponse de Dalila qui cite des zones
    function brancherChat() {
        const orig = window.appendChatMsg;
        if (typeof orig !== 'function' || orig.__dg) return;
        const rempl = function (texte, cls, conteneurId) {
            const r = orig.apply(this, arguments);
            try {
                if (/\bbot\b/.test(cls || '') && !/typing/.test(cls || '') && /\[\[ZONE:\d+:/.test(texte)) {
                    const box = document.getElementById(conteneurId);
                    const b = document.createElement('button');
                    b.type = 'button'; b.className = 'dg-btn-montrer';
                    b.innerHTML = '&#9654; ' + echap(t('montrer'));
                    b.onclick = () => depuisReponse(texte);
                    box && box.appendChild(b);
                    box && (box.scrollTop = box.scrollHeight);
                }
            } catch (e) { /* le chat continue de fonctionner sans le guide */ }
            return r;
        };
        rempl.__dg = true;
        window.appendChatMsg = rempl;
    }

    window.DalilaGuide = { jouer, depuisReponse, visiteAccueil, fermer, brancherChat, ADAPTATEUR };
    installerStyles();
    brancherChat();
})();
