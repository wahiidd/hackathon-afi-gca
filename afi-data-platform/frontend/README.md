# Carte interactive des zones industrielles — AFI (Angular)

Application Angular (composants standalone, signaux, détection sans zone.js) qui reprend l'en-tête et la structure de https://carte.afi.nat.tn/ à partir de `inventaire_afi_partiel.json`.

## Lancer

```bash
npm install
npm start          # http://localhost:4200; proxies /api to 127.0.0.1:8800
npm run build      # sortie dans dist/carte-afi/browser
```

Pour afficher les données actualisées dans le détail d'une zone, configurez et chargez le data-platform selon les instructions du README racine, puis démarrez son API sur le port 8800. Les requêtes `/api/tools/zone_details` sont relayées en développement vers cette API locale. La recherche et les marqueurs utilisent encore les fichiers JSON locaux; l'API est la source des données AFI actualisées du panneau de détails.

## Architecture

```
src/app/
├── app.ts / app.config.ts          racine + providers (HttpClient)
├── core/
│   ├── models/inventory.model.ts   types du JSON brut et ZoneRecord
│   ├── i18n/dictionary.ts          textes FR / EN / AR
│   ├── utils/text.ts               normalize, uniqueSorted, formatValue
│   └── services/
│       ├── inventory.service.ts    chargement et normalisation de l'inventaire
│       ├── zone-filter.service.ts  état des filtres (signals) + résultats calculés
│       ├── favorites.service.ts    favoris (localStorage)
│       ├── i18n.service.ts         langue, dir=rtl pour l'arabe
│       ├── ui-state.service.ts     onglet actif, focus recherche
│       └── map-config.service.ts   clé MapTiler, statut de la carte
├── layout/       site-header (bannière + navigation), site-footer
├── features/     sidebar, search-panel, zone-list, zone-details,
│                 favorites-panel, map-view (MapLibre), settings-dialog
└── shared/       favorite-button
public/           inventaire_afi_partiel.json, images/entete-carte-fr.png
```

## Notes

- Prix et Superficie filtrent les lots de l'ancienne liste. Avantages financiers et Vente directe/Enchères sont affichés mais désactivés : ces données ne figurent pas dans l'inventaire partiel.
- Aucune clé MapTiler n'est intégrée au dépôt. Configurez la vôtre via « Configurer la carte » et limitez-la à votre domaine dans MapTiler Cloud.
- L'inventaire ne contient pas de coordonnées : aucun marqueur de zone n'est placé sur la carte.
