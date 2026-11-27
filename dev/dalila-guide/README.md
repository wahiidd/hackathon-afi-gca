# Dalila Guide

Visite guidée façon didacticiel de jeu vidéo pour la carte de l'AFI (https://carte.afi.nat.tn) :

1. la fenêtre de discussion se referme ;
2. Dalila déplace la carte jusqu'à l'endroit dont elle parle ;
3. le reste de la carte s'assombrit, un halo pulse sur le point visé ;
4. Dalila parle dans une bulle qui suit ce point, avec des boutons de choix ;
5. à la fin, la fenêtre de discussion revient (ou la fiche de la zone s'ouvre).

Testé le 26 novembre 2026, en injectant le script dans la vraie page : visite d'accueil et visite
des zones citées dans une réponse, sur écran large et sur petit écran.

## Fichiers

| Fichier | Rôle |
|---|---|
| `dalila-guide.js` | Le module complet (styles inclus). Aucune dépendance en dehors de Leaflet. |
| `demo.html` | Banc d'essai hors ligne qui imite les variables de la vraie page. |

## Tester tout de suite sur le vrai site

1. Ouvrir https://carte.afi.nat.tn dans Chrome.
2. Ouvrir la console (F12, onglet Console).
3. Coller le contenu de `dalila-guide.js`, valider, puis taper `DalilaGuide.visiteAccueil()`.
4. Poser une question au chatbot qui renvoie des zones : le bouton « Montre-moi sur la carte » apparaît sous la réponse.

Pour développer sans le site : ouvrir `demo.html` avec un petit serveur local
(`uv run python -m http.server` dans ce dossier, puis http://localhost:8000/demo.html).

## Intégrer dans l'application Laravel

Une seule ligne dans la vue de la carte, **après** le gros script de la page :

```html
<script src="{{ asset('js/dalila-guide.js') }}" defer></script>
```

Le module lit les noms que la page définit déjà : `map`, `ZONES`, `lang`, `COUNTRY_VIEW`,
`fermerChatPage`, `ouvrirChatPage`, `openZone`, `appendChatMsg`, `getTTS`.
S'ils changent, on ne modifie que l'objet `ADAPTATEUR` en haut du fichier.

## API

```js
DalilaGuide.visiteAccueil();          // découverte de la carte, chiffres calculés depuis ZONES
DalilaGuide.depuisReponse(texte);     // visite des [[ZONE:id:nom]] d'une réponse du chatbot
DalilaGuide.jouer([                   // visite sur mesure
  { cible: null, texte: "Bonjour !", choix: [{ label: "C'est parti" }, { label: "Plus tard", aller: "fin" }] },
  { cible: { zones: [930211, 930607] }, texte: "Ces deux zones correspondent à votre projet." },
  { cible: { zone: 930211 }, zoom: 12, texte: "**Oueslatia** : 17 lots disponibles." },
  { cible: { latlng: [36.8, 10.2] }, zoom: 9, texte: "Le port de Radès est ici." },
]);
DalilaGuide.fermer();
```

Cibles possibles : `null` (tout le pays), `{ zone: id }`, `{ zones: [ids] }`, `{ latlng: [lat, lng] }`,
`{ bounds: [[sud, ouest], [nord, est]] }`. Le texte accepte `**gras**` et les retours à la ligne.

Clavier : → ou Entrée pour avancer (ou finir d'écrire le texte), ← pour revenir, Échap pour quitter.

## Règles respectées

- Aucun chiffre inventé : les nombres de lots, prix et statuts viennent de `ZONES`, donc de la base AFI.
- Le module ne fait aucun appel réseau et n'envoie aucune donnée.
- Si le guide plante, le chat continue de fonctionner (le branchement est entouré d'un `try`).
- Animations coupées si l'utilisateur a demandé « réduire les animations » ; lecture vocale seulement si le haut-parleur du chat est activé.
- Petit écran (< 640 px de carte) : la bulle se pose en bas, comme dans un jeu sur téléphone.

## Prochaines étapes

1. **Laisser le modèle piloter la visite** : ajouter côté serveur une balise `[[VISITE:id,id,id]]`
   (ou un champ `action.visite` dans la réponse JSON de `POST /carte/chatbot`) et la lancer
   automatiquement, sans bouton.
2. **Étapes au niveau du lot** : viser un lot (`openLot`, `lotPolysById`) plutôt que la zone.
3. **Score de compatibilité** affiché dans la bulle, avec la raison et une meilleure zone si le score est bas.
4. **Textes en 8 langues** : compléter l'objet `TXT` (tn, dz, ly, de, tr) et passer les textes des étapes au modèle de langue.
5. **Voix tunisienne** : remplacer `speechSynthesis` par le moteur de synthèse retenu (`parler()`).
