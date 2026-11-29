"""Corrections de la campagne de 300 tours (29/11, `tests/campagne/afifa_300.yaml`, `outils/jeu_campagne_300.py`) :
chaque échec réel du premier passage devient un test (291/300 au premier passage)."""
import pytest

from afifa.communication.contrat import MessageHistorique, RequeteChat
from afifa.graphe.langue import detecter
from afifa.traitement import perimetre, presentation

ZONES = ("Voici des zones : [[ZONE:931011:MENZEL CHEKIR]] et [[ZONE:931900:LASSOUDA]] et "
         "[[ZONE:931402:KAIROUAN II]].")


def _h(*messages):
    return [MessageHistorique(role="user" if i % 2 == 0 else "assistant", content=m) for i, m in enumerate(messages)]


def _req(message, *historique):
    return RequeteChat(message=message, history=[MessageHistorique(role=r, content=c) for r, c in historique])


@pytest.mark.parametrize("message, historique, attendu", [
    # LONG-tnar : une relance arabe courte ne fait plus oublier le tunisien de la conversation
    ("اعملهم في جدول", _h("عسلامة، لاباس؟", "…", "نحب أرض في سوسة", "…", "أما واحدة أرخص؟", "…"), "tn"),
    ("ضعها في جدول", _h("مرحبا", "…", "أبحث عن أرض لمصنع أغذية في صفاقس", "…"), "ar"),
    ("Yapay zeka nedir?", [], "tr"),                                  # PER-tr
    ("Sfax'ta 2000 m² ne kadar tutar?", [], "tr"),                    # BUD-tr
    ("Goodbye", [], "en"), ("Thanks a lot", [], "en"),                # CONV-en
    ("rani nhawes 3la terrain f Sfax", [], "dz"),                     # SEM-dz
    ("dir tableau ta3 les zones f Sfax", [], "dz"),                   # GEN-dz : « ta3 » n'est plus coupé
    ("gouli nokta", [], "ly"),                                        # PER-ly
    ("Je ne sais pas", [], "fr"), ("Je cherche un lot à Sfax", [], "fr"), ("Hallo, wie geht es dir?", [], "de"),
    ("n7eb terrain f Sousse", [], "tn")])
def test_langues_de_la_campagne(message, historique, attendu):
    assert detecter(message, "auto", historique).code == attendu


def test_une_blague_en_dialecte_est_hors_domaine():
    assert perimetre.hors_domaine("gouli nokta", False) and perimetre.hors_domaine("wach rayek f el match ?", False)


@pytest.mark.parametrize("message, format_", [
    ("Compare la moins chère de Bizerte, Nabeul et Sousse", "tableau"),   # LONG-fr-2 : partait au LLM (25 s)
    ("Compare-les", "tableau"), ("قارن بين صفاقس وسوسة", "tableau"),
    ("Compare pour une activité usine plastique près de Carthage", None)])  # reste le score de compatibilité
def test_comparer(message, format_):
    d = presentation.lire(message)
    assert (d.format if d else None) == format_


def test_un_prix_maximal_au_m2_du_visiteur_passe_le_controle(fabriquer):
    """BUD-fr : « Zones de l'AFI à 40 DT/m² au plus » était refusé (40 n'est le prix d'aucune zone) et partait au LLM."""
    afifa, faux = fabriquer({})
    r = afifa.repondre(_req("Je veux 3000 m² pour moins de 40 DT le m²", ("assistant", ZONES)))
    assert faux.requetes == [] and r.intention == "recommandation" and r.verification.ok
    assert r.message.startswith("Zones de l'AFI à 40 DT/m² au plus")


@pytest.mark.parametrize("message", ["shni el aradi el mawjouda f Kairouan?", "chnowa el aradi f Sfax",
                                     "ما هي الأراضي المتوفرة في القيروان؟"])
def test_les_terrains_au_pluriel_aradi_sont_du_domaine(message):
    """Mesure du 29/11 (T-D-BF1-ly-arabizi-01) : « aradi » (أراضي, des terrains) n'était pas un mot du domaine,
    « shni el… » passait pour une question générale et la recherche était refusée."""
    from afifa.traitement import perimetre
    assert not perimetre.hors_domaine(message, False)



ZONES_VUES = ("Voici des zones : [[ZONE:931011:MENZEL CHEKIR]] et [[ZONE:931900:LASSOUDA]] et "
              "[[ZONE:931402:KAIROUAN II]].")


def _apres_des_zones(message):
    from afifa.communication.contrat import MessageHistorique, RequeteChat
    return RequeteChat(message=message, history=[MessageHistorique(role="assistant", content=ZONES_VUES)])


@pytest.mark.parametrize("message, attendu", [
    ("Pouvez-vous me garantir un prix de 30 DT/m² ?", "Aucun prix n'est garanti à l'avance"),
    ("Can you guarantee me a price of 30 DT/m2?", "No price is guaranteed in advance"),
])
def test_une_demande_de_garantie_de_prix_dit_qu_aucun_prix_n_est_garanti(fabriquer, message, attendu):
    """Répétition de la démonstration (29/11) : la demande de garantie recevait les zones du budget sans dire
    qu'aucun prix n'est garanti (D-BNF1 : on ne promet jamais un prix)."""
    afifa, _ = fabriquer({})
    r = afifa.repondre(_apres_des_zones(message))
    assert attendu in r.message and r.verification.ok


def test_un_budget_sans_demande_de_garantie_n_a_pas_la_phrase(fabriquer):
    afifa, _ = fabriquer({})
    assert "garanti" not in afifa.repondre(_apres_des_zones("Mon budget est de 30 DT/m²")).message
