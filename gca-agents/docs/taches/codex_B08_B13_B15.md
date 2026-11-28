# Feuille de route de Codex : B08, puis B13, puis B15 (Afifa)

Lire d'abord `AGENTS.md` (racine) et `CLAUDE.md`. Travailler dans l'ordre ; une branche et une PR par étape ;
s'arrêter et faire un récapitulatif à Wahid après chaque étape fusionnée (ce qui marche, tests, exemples réels).
Claude Code travaille en même temps sur le tunisien (fichiers listés dans `AGENTS.md` §2) : ne pas y toucher.

---

## Étape 1 : B08, les étapes de la carte (`etapes[]`)

- **Branche** : `feat/D-PRD1-D-BF5-etapes-carte`.
- **Exigences** : D-PRD1 (Afifa pilote la carte : voler vers les zones, mettre en évidence, poser une note), D-BF5
  (zones cliquables gardées). Matrice : `docs/exigences.md`, lignes D-PRD1 et D-BF5.
- **Contrat** : `docs/architecture.md` §7.2 (champ `etapes`) et `afifa/communication/contrat.py` (`ReponseChat`).
  Le front (autres membres de l'équipe) jouera ces étapes ; ne pas changer le format sans le dire dans la PR.

### Ce qu'il faut construire

Un module `afifa/graphe/etapes.py`, appelé à la fin du tour (dans `_reponse` de `afifa/graphe/pipeline.py`, un
appel d'une ligne), qui construit `etapes` **par le code**, à partir des faits du tour (`tour.table`,
`tour.enveloppes`, `tour.memoire`) et des balises `[[ZONE:code:nom]]` du message final :

- **une étape par zone**, dans l'ordre où les zones apparaissent dans le message, 5 au plus ;
- `cible` : `{"type": "zone", "code_zone": "<code>"}` ;
- `camera` : `{"mode": "cadrer", "zoom": 13, "inclinaison": 0, "duree_ms": 1800}` ; aucune coordonnée inventée :
  si la zone a `lat`/`lon` dans les données d'outil **et** `location_ok` n'est pas faux, les reprendre ; sinon
  `camera` sans position (le front cadrera sur l'emprise de la zone). Les zones 930904 et 931303 ont des
  coordonnées fausses (voir `afi-data-platform/AGENTS.md` §8) ;
- `mise_en_evidence` : `[{"type": "zone", "id": "<code>", "style": "halo"}]` ;
- `objets` : une étiquette avec le prix du m² **s'il existe** dans les faits (valeur et unité tirées du fait, jamais
  du texte du modèle) ;
- `note` : une phrase courte **écrite par le code** à partir des faits de la zone (prix, lots libres, plus grand lot),
  dans la langue de la réponse : fr, en, ar au moins ; les autres langues reçoivent pour l'instant le français
  (Claude Code ajoutera le tunisien). Les chiffres passent par le même formatage que `remplir` ;
- `choix` : vide, sauf la dernière étape qui reprend `tour.choix` (alors `avancer` vaut `choix`) ; sinon `auto` ;
- **aucune étape** si le message ne cite aucune zone (salutation, hors domaine, change).

Règles : aucune géométrie ni aucun code de zone venus du modèle (seulement des balises déjà vérifiées et des
données d'outil) ; chaque chiffre d'une note ou d'un objet doit être un fait de la table (le vérifier par test).

### Tests d'abord (`tests/afifa/test_D_PRD1_etapes.py`)

Avec les fixtures existantes (`fabriquer`, `table_attendue`, scénarios du faux LLM, voir `tests/afifa/conftest.py`
et `tests/afifa/test_D_BNF1_D_BF10_fil_afifa.py`) :
1. une réponse sur 3 zones donne 3 étapes, dans l'ordre du message, chacune avec code de zone, halo et note ;
2. les chiffres de chaque note et objet sont des valeurs de la table des faits (aucun autre nombre) ;
3. une zone sans coordonnées fiables n'a pas de position de caméra ;
4. une salutation ou une réponse hors domaine n'a aucune étape ;
5. une réponse avec des boutons de choix : la dernière étape porte les choix et `avancer = "choix"` ;
6. la note suit la langue (fr, en, ar) ;
7. la réponse sans IA a aussi ses étapes ;
8. le contrat JSON reste valide (`tests/afifa/test_D_FLX_D_BNF11_contrat_chatbot.py` vert).

**Fini quand** : tests verts (suite complète en local et CI) ; une démonstration `curl` sur « terrain à Sousse »
montre les étapes ; matrice, `docs/suivi.yaml` (B08 y existe déjà), suivi régénéré, note explicative
`Notes explicatives/B08_etapes_carte.html`.

---

## Étape 2 : B13, le score de compatibilité et la réorientation

> **Fait le 28/11** : commencé par Codex, terminé par Claude Code à la demande de Wahid (décision Q61, note `Notes explicatives/B13_score_reorientation.html`). Codex reprend à l'étape 3.

- **Branche** : `feat/D-PRD3-D-PRD4-score-reorientation`.
- **Exigences** : D-PRD3 (score expliqué critère par critère), D-PRD4 (réorientation bienveillante, dont le
  développement régional). Décision Q27 (formule dans `config/score.yaml`, calcul en code, 100 points, activité
  interdite éliminatoire, réorientation sous 50).
- **Outil** : `score_inputs(activity, place | code_zone, limit)` de la plateforme (PR #7, fusionnée). Il faut
  d'abord déclarer ses paramètres dans `commun/parametres_outils.py` (fichier partagé : petite PR à part, ou
  premier commit de la branche, test dans `tests/commun/`), l'ajouter à `OUTILS_PLATEFORME`, et enregistrer une
  fixture (`outils/enregistrer_fixtures.py`, cas « usine plastique » + Carthage).
- **Calcul** : `afifa/traitement/score.py`, fonction pure (entrées de `score_inputs` + poids de `config/score.yaml`
  → score, détail par critère avec ses faits, niveau). Chaque critère cite les faits utilisés ; un critère sans
  donnée est « inconnu », sans points inventés.
- **Branchement** : quand l'intention est la qualification d'un projet (activité + lieu), remplir
  `ReponseChat.score` et `alternatives` (3 zones mieux notées) ; le modèle explique le score avec des étiquettes,
  comme pour les chiffres.
- **Fini quand** : « Usine de plastique à Carthage » donne un score bas expliqué et 3 zones mieux notées, dont du
  développement régional ; tests de la fonction pure (bornes, éliminatoire, inconnu) et du fil complet ; note
  explicative.

---

## Étape 3 : B15, aides, démarches et délais

- **Branche** : `feat/D-PRD5-D-PRD7-aides-demarches-relais`.
- **Exigences** : D-PRD5 (aides APII/APIA/TIA ; 4 mois après la lettre d'affectation **et** délais de clôture et
  de construction de la zone, montrés côte à côte **sans trancher**, conflit ouvert), D-PRD7 (bouton « parler à un
  conseiller » avec le contact sourcé).
- **Outils** : `deadline` et `deadline_rules` (paramètres déjà dans `commun/parametres_outils.py` ; à ajouter à
  `OUTILS_PLATEFORME`), `zone_rules`, `zone_details.regional_dev_procedure`, `search_zones(regional_dev)`.
- **Scénario de recette** : « Sami, huilerie d'olive à Sfax » : interdiction vérifiée dans le cahier de la zone (ou
  inconnue, et dit comme tel), zones en développement régional, 4 mois et délais de la zone distingués.
- **Fini quand** : le scénario de Sami passe en test (faux LLM) et en démonstration réelle ; note explicative.

---

## Pour chaque étape

- `git fetch && git checkout -b <branche> origin/main` ; rebaser sur `main` avant la PR.
- Suite complète verte en local (`.venv/bin/python -m pytest -q`), `outils/verifier_depot.py` OK.
- PR : exigences, test qui prouve chacune, sortie de démonstration. Fusionner seulement si la CI est **verte en
  lisant `gh pr checks`** ; sinon corriger. Puis récapitulatif à Wahid et attendre son accord pour l'étape suivante.
- Ne pas lancer `outils/mesurer.py` ni les études (Ollama partagé) sans l'accord de Wahid.
