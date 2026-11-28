"""D-LIV3 (suivi livré au jury) : outils/suivi_exigences.py tient « Notes préparatives/suivi_exigences.html » à jour.

La page ne doit plus diverger de la matrice vivante docs/exigences.md : le statut et le détail de chaque exigence
viennent de la matrice ; la liste « déjà fusionné » vient de l'historique Git ; les textes exacts des cahiers
restent dans la page et ne sont jamais réécrits.
"""
import json
import re

from outils.suivi_exigences import (generer, lire_donnees, lire_matrice, lire_fusions, mettre_a_jour,
                                    statut_court)

MATRICE = """
| ID | Résumé | Prio. | Critère | Plateforme | Reste | Test | Statut |
|---|---|---|---|---|---|---|---|
| D-BF1 | Détecter la langue | Oblig. | « n7eb » | — | Module | `test_D_BF1.py` | à faire |
| D-BF6 | Dire quand l'information manque | Oblig. | contact | notes | Réponse | `test_D_BF6_hors_donnees.py` | fait (vérifié sur Mac, CI Windows) : contact sourcé |
| D-BNF2 | Temps | Oblig. | ≤ 35 s | — | Mesures | `mesurer.py` | en cours : p95 15,2 s |
| D-UC10 | Promoteur connecté | Souh. | — | — | Session | — | hors démo |

| ID proposé | Livrable | Fichier | Statut |
|---|---|---|---|
| D-LIV3 | Tableau de mesures | `docs/mesures.md` | en cours : mesures du 27/11 |
"""


def test_la_matrice_donne_statut_detail_et_test(tmp_path):
    chemin = tmp_path / "exigences.md"
    chemin.write_text(MATRICE, encoding="utf-8")
    m = lire_matrice(chemin)
    assert m["D-BF1"]["statut"] == "à faire"
    assert m["D-BF6"]["statut"] == "fait" and m["D-BF6"]["detail"].startswith("fait (vérifié")
    assert m["D-BNF2"]["statut"] == "en cours" and m["D-BNF2"]["test"] == "`mesurer.py`"
    assert m["D-UC10"]["statut"] == "hors démo"
    assert m["D-LIV3"]["statut"] == "en cours" and m["D-LIV3"]["test"] == "`docs/mesures.md`"


def test_statut_court_lit_le_debut_de_la_cellule():
    assert statut_court("fait pour le texte : …") == "fait"
    assert statut_court("En cours (vérifié sur Mac)") == "en cours"
    assert statut_court("hors périmètre de la démo") == "hors démo"
    assert statut_court("à faire") == "à faire"


def test_la_mise_a_jour_change_le_statut_jamais_le_texte_du_cahier():
    donnees = {"afifa_bf": [{"id": "D-BF6", "texte": "Dire clairement quand l'information manque",
                             "statut": "à faire", "detail": "à faire", "test": "ancien"}],
               "afif_rec": [{"id": "A-BF04", "ref": "A-BF04", "texte": "Les quatre catégories", "statut": "à faire",
                             "detail": "", "test": ""}],
               "afif05": [{"titre": "3.1", "items": [{"texte": "La proposition de la procédure", "ref": "A-BF04",
                                                        "statut": "à faire"}]}]}
    matrice = {"D-BF6": {"statut": "fait", "detail": "fait : contact sourcé", "test": "`test_D_BF6.py`"},
               "A-BF04": {"statut": "en cours", "detail": "en cours : B05", "test": "`test_A_BF04.py`"}}
    mettre_a_jour(donnees, matrice)
    ligne = donnees["afifa_bf"][0]
    assert (ligne["statut"], ligne["detail"], ligne["test"]) == ("fait", "fait : contact sourcé", "`test_D_BF6.py`")
    assert ligne["texte"] == "Dire clairement quand l'information manque"
    assert donnees["afif_rec"][0]["statut"] == "en cours"
    assert donnees["afif05"][0]["items"][0]["statut"] == "en cours"


def test_les_fusions_viennent_de_l_historique_git():
    journal = ("a1\t1\tMerge pull request #15 from wahiidd/chore/D-BNF17-jeu-test-mesure\t"
               "[D-BNF17] B07 : jeu de test, mesure, banc\n"
               "b2\t0\tMerge pull request #4 from wahiidd/nfr/D-BNF1-D-BNF13-A-BF02-verificateur\t"
               "[D-BNF1] vérificateur\n"
               "c3\t0\tMerge pull request #7 from AzizGh69/carte-afi\tcarte\n")
    branches = {"B07": {"branche": "chore/D-BNF17-jeu-test-mesure"},
                "B03": {"branche": "nfr/D-BNF1-D-BNF13-A-BF02-verificateur"}}
    fusions = lire_fusions(journal, branches)
    assert ["B03", "[D-BNF1] vérificateur", "gca-agents#4 (ancien dépôt)"] in fusions
    assert ["B07", "[D-BNF17] B07 : jeu de test, mesure, banc", "PR #15"] in fusions
    assert not any("carte" in f[1] for f in fusions)           # l'ancien dépôt d'Aziz n'est pas repris


def test_la_vraie_page_se_regenere_depuis_la_vraie_matrice(racine, tmp_path):
    depot = racine.parent
    page = depot / "Notes préparatives" / "suivi_exigences.html"
    sortie = tmp_path / "suivi.html"
    generer(page=page, matrice=racine / "docs" / "exigences.md", sortie=sortie, journal_git="", commit="abc1234")
    texte = sortie.read_text(encoding="utf-8")
    donnees = lire_donnees(texte)
    statuts = {e["id"]: e["statut"] for e in donnees["afifa_bnf"]}
    attendus = {k: v["statut"] for k, v in lire_matrice(racine / "docs" / "exigences.md").items()}
    assert statuts["D-BNF2"] == attendus["D-BNF2"]
    assert "hackathon-afi-gca" in texte and "abc1234" in texte
    assert re.search(r"<script>\s*const D=", texte) and json.dumps(donnees)        # la page reste lisible


def test_regenerer_deux_fois_ne_double_aucune_fusion(tmp_path):
    """Une PR du dépôt unique déjà listée par une génération précédente n'est pas reprise comme « ancien dépôt »."""
    donnees = {"branches": {}, "fait": [["B00", "Socle du dépôt", "PR #1"],            # écrite à la main avant le script
                                        ["", "[D-BNF9] Contrôle dans un sous-dossier", "PR #11"]]}
    page = tmp_path / "suivi.html"
    page.write_text('<p class="sub">x</p>\n<script>const D=' + json.dumps(donnees, ensure_ascii=False) + ";\n</script>",
                    encoding="utf-8")
    journal = ("a1\t1\tMerge pull request #11 from wahiidd/chore/D-BNF9-verifier-depot-sous-dossier\t"
               "[D-BNF9] Contrôle dans un sous-dossier\n"
               "b2\t1\tMerge pull request #8 from wahiidd/fix/outils-parametres-400\t[fix] HTTP 400\n")
    (tmp_path / "exigences.md").write_text(MATRICE, encoding="utf-8")
    for _ in range(2):
        generer(page=page, matrice=tmp_path / "exigences.md", suivi=tmp_path / "absent.yaml", journal_git=journal,
                commit="abc1234")
    fait = lire_donnees(page.read_text(encoding="utf-8"))["fait"]
    assert fait == [["B00", "Socle du dépôt", "gca-agents#1 (ancien dépôt)"],
                    ["", "[D-BNF9] Contrôle dans un sous-dossier", "PR #11"],
                    ["", "[fix] HTTP 400", "PR #8"]]
