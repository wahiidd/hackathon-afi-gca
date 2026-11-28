# AFIF – Assistant IA (Angular + TypeScript)

Migration complète du site statique (HTML/CSS/JS) vers **Angular 20** (composants standalone, signals) en **TypeScript strict**.

## Lancer
```bash
npm install
npm start        # http://localhost:4200
npm run build    # production → dist/afif-angular
```

## Structure
```
src/app/
  core/        données et logique, sans UI
    models.ts            interfaces (Lang, Market, Lot, PlanItem, AfifResponse…)
    i18n.data.ts         textes fr / ar / en / tnh
    data.ts              données de démo, CONF (seuils/délais), plan, risques, zones et lots
    rules.ts             règles déterministes : procédure requise, jalons, pénalités, import CSV
    mock.ts              réponses de démonstration
    config.ts            CONFIG.AFIF_URL / CONFIG.MOCK
    i18n.service.ts      langue, t(), formats, RTL
    ui.service.ts        thème clair/sombre, toast
    voice.service.ts     lecture vocale et dictée
    chat.service.ts      historique, pièces jointes, appel API (HttpClient)
    portfolio.service.ts état du tableau de bord, exports CSV/PDF
    three-scenes.ts      scènes three.js (disque d'accueil)
  features/    home, chat-page, board (+ board-tabs), nav, bot
  shared/      icônes, contrôles langue/thème, barre d'export, directive de barres animées
```
Routage par hash (`/#/board`) : fonctionne sur tout hébergement statique.
Les liens `?v=board&t=maq&lang=ar` de l'ancienne version restent pris en charge.

## Connecter le backend
Dans `src/app/core/config.ts` : `MOCK: false` et `AFIF_URL`. Contrat `POST {AFIF_URL}/chat` inchangé.

## Notes
- three.js est épinglé en `0.128.0` (même rendu que la version CDN d'origine).
- Le script Cloudflare Insights présent dans l'ancien `index.html` n'a pas été repris (réinjecté automatiquement par l'hébergeur).

## Design (v2)
Interface alignée sur la charte de la Carte interactive AFI : bandeau institutionnel, barre de navigation blanche (Retour / Accueil / assistants / Tableau de bord / langues / thème), mises en page « panneau latéral + contenu », cartes arrondies, couleur principale teal `#0B5D6E`, pied de page. Les couleurs sont des variables CSS en tête de `src/styles.css` (thèmes clair et sombre). Les textes et la logique des assistants sont inchangés ; les nouveaux libellés sont en fin de `core/i18n.data.ts` (4 langues).

## Évolutions v3
- Maquette 3D retirée du tableau de bord (remplacée par l'onglet **Suivi des marchés** : frise J0 → ouverture → évaluation +15 j → J60 → J90 → J120, calculée par règles fixes dans `core/rules.ts`).
- Disque d'accueil interactif (`core/three-scenes.ts`) : anneaux en rotation, survol « aimant », onde au clic, glisser avec inertie, impulsion radar, parallaxe. Aucune fiche de lot.
- Bandeau AFI (visuels dans `public/img/`) et barre de navigation inspirée de carte.afi.nat.tn : Retour | Accueil, assistants, TUNEPS lecture seule, Tableau de bord, cloche d'alertes J120−45, langue (liste déroulante), thème.
- Accueil : les 8 capacités de l'agent et ses 4 règles permanentes (`X` dans `core/i18n.data.ts`).
- Mode démonstration : la garde A-BF18 refuse « signe / approuve / paie / notifie / attribue » et propose un « PROJET À VALIDER ».

## v5 — Assistant unique, tableau de bord intégré à l'accueil

- Un seul assistant et un seul chat (`/assistant`), accessible par le bouton « Assistant AFIF » ou le robot flottant. Il couvre passation, exécution et pilotage (cf. classification des tâches par nature de données). Le domaine de la réponse est déduit de la question (mock : `core/mock.ts` ; backend : champ `assistant: "afif"`).
- Le tableau de bord est intégré directement sous le disque 3D de l'accueil (`#tableau-de-bord`, composant `Board`). Le bouton « Tableau de bord » (barre de navigation et page assistant) ramène à cette section.
- Anciennes routes `/passation`, `/execution`, `/dg` → `/assistant` ; `/board` → accueil.
