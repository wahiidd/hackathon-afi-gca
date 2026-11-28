"""B10-tn : Afifa répond en tunisien, dans l'écriture du visiteur (D-BF3 : « question en arabizi : réponse en arabizi »).

Le modèle ne sait pas écrire le tunisien (études du 27-28/11). Les lignes de données sont donc écrites par le code
avec le lexique tunisien ; une salutation, un remerciement ou une question au visiteur que le modèle écrit dans une
autre langue est remplacé par la phrase tunisienne correspondante. Les chiffres viennent toujours des outils.
"""
from commun.config import charger_config
from commun.langue.tunisien import textes
from commun.llm.factice import outils, texte

CONFIG = charger_config(env={})
PRINCIPAL = CONFIG.moteurs.llm.principal.modele
NBSP = " "


def _requete(message, historique=()):
    from afifa.communication.contrat import RequeteChat
    return RequeteChat(message=message, history=list(historique))


def test_en_arabizi_les_zones_sont_ecrites_en_arabizi_par_le_code(fabriquer, table_attendue):
    t = table_attendue("search_zones_sfax")
    z = "{" + t.balise_de("zone:931011") + "}"
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", {"governorate": "Sfax", "limit": 5})]),
                                      texte(f"Dans la zone {z}, le prix est de {{{t.trouver('zone:931011', 'price_m2').id}}} DT/m².")]})
    reponse = afifa.repondre(_requete("n7eb terrain f Sfax"))
    assert reponse.verification.ok, reponse.verification.rejets
    assert "soum el metre 38 DT/m²" in reponse.message and "[[ZONE:931011:MENZEL CHEKIR]]" in reponse.message
    assert "Dans la zone" not in reponse.message


def test_en_lettres_arabes_les_zones_sont_ecrites_en_tunisien_arabe(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", {"governorate": "Sfax", "limit": 5})]),
                                      texte("في صفاقس، وجدنا منطقة.")]})
    reponse = afifa.repondre(_requete("نحب أرض في صفاقس"))
    assert reponse.verification.ok, reponse.verification.rejets
    assert "سوم المتر 38 دينار" in reponse.message and "لقيتهم" in reponse.message


def test_une_salutation_tunisienne_recoit_une_salutation_tunisienne(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [texte("Bonjour ! Comment puis-je vous aider ?")]})
    r = afifa.repondre(_requete("aslema"))                               # D-GR5 : accueil écrit par le code
    assert r.message.startswith("Aslema !") and "Ena Afifa" in r.message and r.langue.code == "tn"
    afifa, _ = fabriquer({PRINCIPAL: [texte("مع السلامة! كيف يمكنني مساعدتك؟")]})
    assert afifa.repondre(_requete("عسلامة")).message.startswith("عسلامة !")


def test_un_remerciement_tunisien_recoit_un_remerciement_tunisien(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [texte("N7eb 3ala 7adidat ?")]})
    assert afifa.repondre(_requete("y3aychek")).message.startswith("Bla jmil !")
    afifa, _ = fabriquer({PRINCIPAL: [texte("أهلاً وسهلاً! كيف يمكنني مساعدتك اليوم؟")]})
    assert afifa.repondre(_requete("يعيشك")).message.startswith("بلا جميل !")


def test_une_question_du_modele_en_francais_devient_la_question_tunisienne(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [texte("Quelle surface et quelle région souhaitez-vous ?")]})
    assert afifa.repondre(_requete("n7eb nebni ma3mel")).message.startswith(textes("arabizi")["question"])


def test_le_tunisien_libre_du_modele_n_est_jamais_garde(fabriquer):
    """Étude du 28/11 : même avec des mots du lexique, le tunisien du modèle est souvent faux
    (« A3a7a 9t7ab 5000 metre f Sfax »). Sans données, la réponse est une phrase validée du lexique."""
    afifa, _ = fabriquer({PRINCIPAL: [texte("A3a7a 9t7ab 5000 metre f Sfax, 9rib mel port. Fama barcha ?")]})
    assert afifa.repondre(_requete("n7eb nebni ma3mel")).message.startswith(textes("arabizi")["question"])


def test_un_faux_tunisien_du_modele_est_remplace(fabriquer):
    """Étude du 28/11 : « Port n7eb 5000 metre f Sfax. T7eb port a7na? » (un seul mot du lexique)."""
    afifa, _ = fabriquer({PRINCIPAL: [texte("Port n7eb 5000 metre f Sfax. T7eb port a7na?")]})
    assert afifa.repondre(_requete("n7eb nebni ma3mel")).message.startswith(textes("arabizi")["question"])


def test_un_salut_suivi_d_un_projet_n_est_pas_une_simple_salutation(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [texte("Bonjour ! Quel est votre projet ?")]})
    message = afifa.repondre(_requete("salem, 3andi projet de conserverie de poisson")).message
    assert not message.startswith(textes("arabizi")["bonjour"])


def test_une_relance_courte_en_arabizi_garde_le_tunisien():
    from afifa.graphe.langue import detecter
    historique = [{"role": "user", "content": "n7eb nebni ma3mel"}, {"role": "assistant", "content": "…"}]
    assert (detecter("f Sfax", historique=historique).code, detecter("5000 metre", historique=historique).code) == ("tn", "tn")
    plus_long = historique + [{"role": "user", "content": "f Sfax"}, {"role": "assistant", "content": "…"}]
    assert detecter("5000 metre", historique=plus_long).code == "tn"          # au-delà d'une relance sans marqueur
    assert detecter("Je voudrais plutôt un terrain à Sousse, merci", historique=historique).code == "fr"


def test_sans_ia_la_reponse_du_code_est_aussi_en_tunisien(fabriquer):
    from commun.llm.factice import panne
    afifa, _ = fabriquer({PRINCIPAL: [panne()], CONFIG.moteurs.llm.secours.modele: [panne()]})
    reponse = afifa.repondre(_requete("n7eb terrain 3000 metre f Sfax"))
    assert reponse.source == "sans_ia" and "soum el metre" in reponse.message
