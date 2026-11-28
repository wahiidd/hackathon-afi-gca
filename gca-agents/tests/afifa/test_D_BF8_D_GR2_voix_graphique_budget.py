"""D-BF8 (texte lu par la voix) et D-GR2 / D-GR6 (graphique du budget), demande de Wahid du 28/11 au soir.

- Chaque réponse porte `voix` : le texte prononçable (balises, tableau, boutons et contact remplacés ; unités en toutes
  lettres ; nombres recollés), la voix de la langue et, pour un dialecte, le repli ANNONCÉ (Q8).
- Une réponse de budget joint un graphique : coût indicatif de chaque zone (faits des outils et faits dérivés) et le
  budget du visiteur en ligne de référence. Aucun appel au LLM (faux.requetes vide).
"""
import pytest

from afifa.communication.contrat import MessageHistorique, RequeteChat
from afifa.communication.lecture import texte_a_lire
from commun.config import charger_config

SYNTHESE = charger_config().moteurs.synthese
ZONES = ("Voici des zones : [[ZONE:931011:MENZEL CHEKIR]] et [[ZONE:931900:LASSOUDA]] et "
         "[[ZONE:931402:KAIROUAN II]].")


def _req(message, *historique):
    return RequeteChat(message=message, history=[MessageHistorique(role=r, content=c) for r, c in historique])


# ---------------------------------------------------------------- D-BF8 : texte à lire

@pytest.mark.parametrize("message, code, attendu", [
    ("Prix au m² : 38 DT/m², plus grand lot libre 2 909 m², à 12 km.", "fr",
     "Prix au mètre carré: 38 dinars le mètre carré, plus grand lot libre 2909 mètres carrés, à 12 kilomètres."),
    ("Price per m²: 38 TND/m², about 96 000 TND.", "en",
     "Price per square metre: 38 dinars per square metre, about 96000 dinars."),
    ("Preis: 38 TND/m², 2 909 m².", "de", "Preis: 38 Dinar pro Quadratmeter, 2909 Quadratmeter."),
])
def test_unites_en_toutes_lettres_et_nombres_recolles(message, code, attendu):
    assert texte_a_lire(message, code, "latine", SYNTHESE)["texte"] == attendu


def test_balises_tableau_boutons_et_contact_remplaces():
    contact = "Agence Foncière Industrielle : 9 et 13 rue Chott Mariem"
    v = texte_a_lire("- [[ZONE:931011:MENZEL CHEKIR]] : 38 DT/m²\n| Zone | Prix |\n|---|---|\n| X | 38 |\n"
                     f"[[CHOIX:Oui]] [[CHOIX:Non]]\n\n{contact}", "fr", "latine", SYNTHESE, contact)
    assert v["texte"] == ("MENZEL CHEKIR: 38 dinars le mètre carré. Le tableau est affiché à l'écran. "
                          "Les coordonnées de l'AFI sont affichées à l'écran.")
    assert "[[" not in v["texte"] and "|" not in v["texte"] and "Oui" not in v["texte"]


def test_une_longue_reponse_est_coupee_a_la_fin_d_une_phrase():
    v = texte_a_lire("Une phrase du message. " * 60, "fr", "latine", SYNTHESE)
    assert len(v["texte"]) < 700 and v["texte"].endswith("La suite est affichée à l'écran.")


@pytest.mark.parametrize("code, ecriture, langue, voix, repli", [
    ("fr", "latine", "fr", "fr_FR-siwis-medium", False), ("en", "latine", "en", "en_US-lessac-medium", False),
    ("ar", "arabe", "ar", "ar_JO-kareem-medium", False), ("de", "latine", "de", "de_DE-thorsten-medium", False),
    ("tr", "latine", "tr", "tr_TR-dfki-medium", False),
    ("tn", "arabe", "ar", "ar_JO-kareem-medium", True),          # Q8 : repli annoncé vers l'arabe
    ("tn", "arabizi", "fr", "fr_FR-siwis-medium", True),        # la voix arabe ne lit pas les lettres latines
])
def test_la_voix_de_la_langue_et_le_repli_annonce(code, ecriture, langue, voix, repli):
    v = texte_a_lire("Bonjour.", code, ecriture, SYNTHESE)
    assert (v["langue"], v["voix"], v["repli"]) == (langue, voix, repli)
    assert (v["note"] is not None) is (code == "tn")


def test_chaque_reponse_porte_le_texte_a_lire(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("Hallo, wie geht's?"))
    assert r.voix["langue"] == "de" and r.voix["texte"].startswith("Guten Tag!") and "[[" not in r.voix["texte"]
    r = afifa.repondre(_req("عسلامة، لاباس؟"))
    assert r.voix["langue"] == "ar" and r.voix["repli"] and r.voix["note"].startswith("ما فماش صوت تونسي")


def test_les_chiffres_lus_sont_ceux_du_message(fabriquer):
    """D-BNF1 : la voix ne dit aucun chiffre absent du message (les espaces des nombres sont seulement retirés)."""
    import re
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("Combien coûterait 3000 m² ?", ("assistant", ZONES)))
    message = re.sub(r"(?<=\d)[   ](?=\d{3}(?!\d))", "", r.message)
    assert set(re.findall(r"\d+", r.voix["texte"])) <= set(re.findall(r"\d+", message))


# ---------------------------------------------------------------- D-GR2 / D-GR6 : graphique du budget

def test_un_budget_joint_le_graphique_du_cout_avec_le_budget_en_reference(fabriquer):
    afifa, faux = fabriquer({})
    r = afifa.repondre(_req("J'ai un budget de 100 000 DT pour 3000 m², que me conseilles-tu ?", ("assistant", ZONES)))
    g = r.graphique
    assert faux.requetes == [] and r.verification.ok and g["type"] == "barres" and g["unite"] == "DT"
    assert g["reference"] == {"valeur": 100000.0, "libelle": "Votre budget"}
    assert g["labels"][:2] == ["KAIROUAN II", "LASSOUDA"] and g["valeurs"][:2] == [96000, 96000]
    assert all(v <= 100000 for v in g["valeurs"])                       # seules les zones qui entrent dans le budget
    faits = {f.id: f for f in r.faits}
    assert all(fid in faits and faits[fid].source_id and faits[fid].date for fid in g["faits"])
    assert "Mets-les dans un tableau" in r.suggestions


def test_un_prix_maximal_au_m2_donne_le_graphique_des_prix(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("Quelles zones à moins de 35 DT le m² ?", ("assistant", ZONES)))
    g = r.graphique
    assert g["unite"] == "DT/m²" and g["reference"]["valeur"] == 35.0 and max(g["valeurs"]) <= 35


def test_une_estimation_sans_budget_n_a_pas_de_ligne_de_reference(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(_req("Combien coûterait 3000 m² ?", ("assistant", ZONES)))
    assert r.graphique["reference"] is None and r.graphique["titre"].startswith("Coût indicatif pour 3")


# ---------------------------------------------------------------- grille : « demander une procédure »

@pytest.mark.parametrize("message", [
    "Quelle est la procédure pour un lot industriel ?", "Quelles pièces faut-il fournir pour une demande de lot ?",
    "What is the procedure for an industrial plot?", "ما هي إجراءات الحصول على مقسم صناعي؟"])
def test_une_procedure_pour_un_lot_mene_a_la_fiche_d_achat(fabriquer, message):
    """Essai du front (29/11) : « Quelle est la procédure pour un lot industriel ? » partait hors domaine (LLM)."""
    afifa, faux = fabriquer({})
    r = afifa.repondre(_req(message))
    assert faux.requetes == [] and r.intention == "service_afi" and "[[CHOIX:" in r.message


def test_une_recherche_de_terrain_reste_une_recherche(fabriquer):
    afifa, _ = fabriquer({})
    assert afifa.repondre(_req("Comment voir un terrain industriel sur la carte à Sfax ?")).intention == "recherche_terrain"


def test_apres_la_fiche_en_tableau_les_suggestions_ne_parlent_pas_de_prix(fabriquer):
    afifa, _ = fabriquer({})
    q = afifa.repondre(_req("Quelle est la procédure pour un lot industriel ?"))
    fiche = afifa.repondre(_req("Acheter un lot (demande d'acquisition)", ("user", "Quelle est la procédure pour un lot industriel ?"),
                                ("assistant", q.message)))
    r = afifa.repondre(_req("Résume les étapes en tableau", ("assistant", fiche.message)))
    assert r.tableau and r.tableau["colonnes"][0] and r.suggestions == ["Je cherche un terrain industriel à Sousse",
                                                                       "Quelles aides à l'investissement ?"]
