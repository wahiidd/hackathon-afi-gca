# Afifa : limites et travail restant avant la production (D-LIV5)

État au 29/11/2026, fin du hackathon. Ce qui suit est connu, mesuré, et dit au jury plutôt que caché.

## Données (plateforme)

- **Lots libres** : règle `LOT_ETAPE = 1 et LOT_NATURE = 1` en attente de confirmation par l'AFI (elle correspond à la
  carte publique sur 14 zones). 75 zones n'ont pas de prix : Afifa dit qu'elle ne sait pas.
- **Règles des zones** : seuls 23 cahiers de zone sur 185 existent ; ils sont lus par OCR et vérifiés à la main pour 10
  zones (délais, interdictions). Ailleurs, Afifa ne dit ni « interdit » ni « autorisé ».
- **Coordonnées** : 37 zones sans coordonnées ; 2 zones fausses dans les données de l'AFI (aucune distance donnée).
- **Sources web** : JORT et la carte e-industrie étaient injoignables le 29/11 ; la dernière version reste, avec sa date.
  Deux miroirs OpenStreetMap sont lus sans être déclarés dans `sources.yaml` (à déclarer par l'équipe plateforme).

## Modèle et réponses

- **Un seul poste mesuré** (Mac M4 Pro, 24 Go, `qwen3:14b`) : p50 7,8 s, p95 21,3 s (cible 35 s). Les postes Windows
  de l'équipe n'ont pas été mesurés ; un poste sans GPU sera bien plus lent (prévoir le secours `qwen3:4b-instruct`).
- **Choix d'outil par le modèle** : il n'enchaîne pas toujours deux outils (prix puis conversion en euros).
- **Repli sans IA** : 1 réponse sur 30 quand le vérificateur refuse deux fois ; elle reste juste, mais moins naturelle.
- **Dialectes** : tunisien, algérien et libyen reconnus sur nos jeux (97/99 messages) ; les textes n'ont pas été relus
  par des locuteurs natifs ; les réponses en algérien et en libyen reprennent le vocabulaire tunisien (même
  famille, mais pas leurs mots propres).

## Voix

- Mesurée avec des voix de synthèse (60/60 sous 4 s, 6,9 % d'erreurs par mot) : de vraies voix, des accents et du
  bruit feront plus d'erreurs ; l'allemand et le turc se trompent sur les noms de lieux.
- Pas de modèle local pour le tunisien : il est dicté avec l'arabe et lu en arabe (et c'est annoncé).
- HTTPS local par certificat auto-signé : la tablette affiche un avertissement la première fois.

## Apprentissage

- Le mécanisme est en place et contrôlé (6 contrôles, annulation, versions), mais **aucun ajout n'est publié** : le gain
  mesuré sur les 440 questions réelles est nul. Il faut des semaines de vraies conversations.

## Sécurité et exploitation

- Back-office protégé par **un seul mot de passe local** (`.env`) : pas de comptes ni de rôles par agent de l'AFI.
- Détection des injections par motifs (8 langues) : une formulation nouvelle peut passer ; le vérificateur des chiffres
  reste la défense de fond (un prix inventé est toujours bloqué).
- Limite de requêtes en mémoire, pour un seul processus ; services en HTTP sur la machine locale.
- Pas de supervision (journaux centralisés, alertes) ni de sauvegarde du journal d'apprentissage.

## Avant la production

1. Faire confirmer par l'AFI la règle des lots libres, les prix manquants et les 2 zones mal placées.
2. Vérifier à la main les cahiers de zone restants, et obtenir ceux qui manquent.
3. Installer et mesurer sur le serveur cible (Windows ou Linux), avec un GPU ; refaire `outils/mesurer.py`.
4. Faire relire les réponses en dialecte par des locuteurs ; enregistrer de vraies voix pour mesurer la dictée.
5. Comptes nominatifs pour l'espace agent, HTTPS avec un vrai certificat, journaux et sauvegardes.
6. Laisser l'apprentissage tourner sur de vraies conversations, puis mesurer le gain (`python -m afifa.apprentissage mesurer`).
