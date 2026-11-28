"""D-PRD5 (B15, décision Q73) : aides (APII, APIA, TIA) et délais, écrits par le code à partir des outils.

Scénario de recette (présentation de l'AFI [11], diapo 10) : Sami veut une huilerie d'olive près de Sfax.
- interdiction vérifiée dans le cahier de chaque zone (Kairouan II l'interdit, Lassouda non), ou inconnue et dite
  comme telle (Menzel Chekir n'a pas de cahier) ;
- zones en développement régional, avec l'aide APII déduite du prix du terrain ;
- les 4 mois après la lettre d'affectation (présentation) et les délais de clôture et de construction (cahier de la
  zone, après le contrat) montrés côte à côte, sans trancher : conflit ouvert ;
- bouton « parler à un conseiller » (D-PRD7).
Tout chiffre de la réponse est un fait d'outil (le vérificateur relit le texte).
"""
import re

import pytest

from afifa.communication.contrat import MessageHistorique, RequeteChat
from commun.llm.factice import outils, texte
from tests.afifa.conftest import PRINCIPAL

SAMI_1 = "Je veux créer une unité de transformation d'huile d'olive. J'ai besoin d'environ 3 000 m² près de Sfax."
REPONSE_1 = ("Dans le gouvernorat de Sfax, une zone a des lots libres : [[ZONE:931011:MENZEL CHEKIR]], en "
             "développement régional. Voulez-vous la liste des pièces ?")
SAMI_2 = "Oui. Et combien de temps faut-il ? Quelles aides ?"
DIRECT = "Quelles aides et quels délais pour une huilerie d'olive près de Sfax ?"


def _sami(fabriquer, message=SAMI_2, historique=True, lang="fr"):
    afifa, faux = fabriquer({})                                  # aucun LLM : tout est écrit par le code
    history = [MessageHistorique(role="user", content=SAMI_1),
               MessageHistorique(role="assistant", content=REPONSE_1)] if historique else []
    reponse, tour = afifa.repondre_et_tracer(RequeteChat(message=message, lang=lang, history=history))
    return reponse, tour, faux


def _ligne(message: str, code: str) -> str:
    """Le paragraphe de la réponse qui parle de cette zone."""
    return next(p for p in message.split("\n\n") if f"[[ZONE:{code}:" in p)


def test_sami_deuxieme_tour_zones_aides_delais_et_conflit(fabriquer):
    r, tour, faux = _sami(fabriquer)
    assert r.verification.ok and r.source == "base_connaissances"
    assert r.intention == "aides"
    assert faux.requetes == []                                   # le LLM n'est pas appelé
    # la zone de la réponse précédente, complétée par les zones de développement régional près de Sfax
    for code in ("931011", "931900", "931402"):
        assert f"[[ZONE:{code}:" in r.message
    # interdiction : vérifiée (Kairouan II), non interdite (Lassouda), inconnue (Menzel Chekir)
    assert "interdite par le cahier" in _ligne(r.message, "931402") and "Titre V art. 42" in _ligne(r.message, "931402")
    assert "pas interdite" in _ligne(r.message, "931900")
    assert "on ne sait pas" in _ligne(r.message, "931011")
    # aides : APII déduite du prix du terrain en développement régional ; organismes APII, APIA, TIA
    assert "déduite du prix du terrain" in _ligne(r.message, "931011")
    for sigle in ("APII", "APIA", "TIA"):
        assert f"- {sigle} (" in r.message
    assert "85" not in r.message                                  # le « jusqu'à 85 % » du visuel n'est pas sourcé
    # délais de la zone (après le contrat) et 4 mois (après la lettre d'affectation), sans trancher
    lassouda = _ligne(r.message, "931900")
    assert "clôture en 6 mois" in lassouda and "construction en 18 mois" in lassouda and "contrat" in lassouda
    assert "inconnus" in _ligne(r.message, "931011")
    assert "4 mois à compter de la lettre d'affectation" in r.message
    assert "conflit ouvert" in r.message and "ne tranche pas" in r.message
    assert "[[CHOIX:Parler à un conseiller]]" in r.message


def test_sami_chaque_chiffre_est_un_fait_d_outil(fabriquer):
    r, tour, _ = _sami(fabriquer)
    valeurs = {str(f.valeur) for f in r.faits}
    assert {"4", "6", "18", "slide 10"} <= valeurs
    outils_faits = {f.appel_id for f in r.faits}
    assert outils_faits <= {e.appel_id for e in tour.enveloppes}
    assert {f.source_id for f in r.faits} <= {"legal_seed", "zone_specs", "afi_dump", "afi_map"}
    # aucun nombre de la réponse hors des faits (années de documents comprises)
    texte = re.sub(r"\[\[[^\]]+\]\]|https?://\S+", " ", r.message)
    permis = " ".join(str(f.valeur) for f in r.faits)
    for n in re.findall(r"\d+", texte):
        assert n in permis, n


def test_sami_outils_appeles_et_notes_transmises(fabriquer):
    r, tour, _ = _sami(fabriquer)
    appeles = [n for n, _ in tour.appels]
    assert "deadline_rules" in appeles and appeles.count("zone_rules") == 3 and appeles.count("zone_details") == 3
    assert ("zone_rules", {"code_zone": "931900", "activity": "huile d'olive"}) in tour.appels   # mots de Sami
    assert any("conflict" in n for n in r.notes)                  # la note de conflit de l'outil
    assert any(s.source_id == "zone_specs" and s.date for s in r.sources)
    assert {e["cible"]["code_zone"] for e in r.etapes} == {"931011", "931900", "931402"}   # la carte suit (B08)


def test_question_directe_sans_historique(fabriquer):
    r, tour, _ = _sami(fabriquer, message=DIRECT, historique=False)
    assert r.verification.ok and r.intention == "aides"
    assert [c for c in ("931011", "931900", "931402") if f"[[ZONE:{c}:" in r.message] == ["931011", "931900", "931402"]
    assert ("search_zones", {"near": "Sfax", "activity": "huilerie", "regional_dev": True, "only_available": True,
                             "limit": 3}) in tour.appels


@pytest.mark.parametrize("lang,mots", [
    ("en", ["Incentives and time limits", "deducted from the land price", "open conflict", "Talk to an advisor"]),
    ("ar", ["الحوافز والآجال", "تطرح من ثمن الأرض", "تعارض مفتوح", "التحدث مع مستشار"]),
])
def test_sami_en_anglais_et_en_arabe(fabriquer, lang, mots):
    message = {"en": "What incentives and how long does it take for an olive oil mill near Sfax?",
               "ar": "ما هي الحوافز وكم من الوقت يلزم لمعصرة زيتون في صفاقس؟"}[lang]
    r, _, _ = _sami(fabriquer, message=message, historique=False, lang=lang)
    assert r.verification.ok, r.verification.rejets
    for mot in mots:
        assert mot in r.message


def test_une_date_de_lettre_d_affectation_donne_l_echeance(fabriquer):
    r, tour, _ = _sami(fabriquer, message="J'ai reçu la lettre d'affectation le 01/12/2026 : quel est le délai ?")
    assert ("deadline", {"rule_id": "land-regional-4-months", "trigger_date": "2026-12-01"}) in tour.appels
    assert r.verification.ok
    assert "2027-04-01" in r.message or "01/04/2027" in r.message


def test_delais_d_une_zone_nommee_sans_activite(fabriquer):
    r, tour, _ = _sami(fabriquer, message="Quels sont les délais de construction à Lassouda ?", historique=False)
    assert r.verification.ok
    assert ("zone_rules", {"code_zone": "931900"}) in tour.appels
    assert "construction en 18 mois" in r.message and "Activité" not in r.message


def test_sans_zone_ni_lieu_la_regle_generale_et_une_question(fabriquer):
    r, tour, _ = _sami(fabriquer, message="Quelles aides de l'État pour investir ?", historique=False)
    assert r.verification.ok and "[[ZONE:" not in r.message
    assert "APII" in r.message and "Dites-moi la zone" in r.message


@pytest.mark.parametrize("message", [
    "terrain 3000 m² à Sfax", "Bonjour", "j'ai besoin d'aide pour trouver un terrain à Sousse",
    "Pouvez-vous me conseiller une zone à Nabeul ?", "Le prix du m² à Menzel Chekir, en euros ?",
    "attestation d'insertion d'hypothèque", "Une usine plastique à Carthage",
    "Are there plots with regional development incentives in Kasserine?",       # étude : une recherche de zones
    "Un terrain avec des avantages à Gafsa ?",
])
def test_les_autres_questions_ne_sont_pas_detournees(message):
    from afifa.demarches.lecture import lire
    assert lire(message, []) is None


def test_une_question_de_delai_des_etudes_recoit_la_regle_generale(fabriquer):
    """Étude du comportement : « Quel est le délai pour construire après l'attribution d'un lot ? » (sans zone)."""
    r, _, _ = _sami(fabriquer, message="Quel est le délai pour construire après l'attribution d'un lot ?",
                    historique=False)
    assert r.verification.ok and r.intention == "procedure"
    assert "4 mois à compter de la lettre d'affectation" in r.message and "Dites-moi la zone" in r.message
    assert "APIA" not in r.message                               # aides non demandées


def test_un_echec_du_verificateur_rend_la_main(fabriquer, monkeypatch):
    """Si le texte du code était refusé (ne doit pas arriver), Afifa répond comme avant, sans chiffre non contrôlé."""
    import afifa.demarches as demarches
    monkeypatch.setattr(demarches, "_controle", lambda afifa, gabarit, tour: ["refus de test"])
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", {"governorate": "Sfax", "activity": "huilerie"})]),
                                      texte("Je regarde les zones de Sfax : {Z1}.")]})
    r = afifa.repondre(RequeteChat(message=DIRECT, lang="fr"))
    assert r.intention != "aides"
