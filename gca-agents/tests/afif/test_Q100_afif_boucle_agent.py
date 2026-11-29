"""Q100 : Afif est une boucle d'agent. Le LLM converse ; s'il lui faut une donnée, il appelle un outil MCP de l'ERP,
puis répond. Sa réponse est celle qu'on affiche.

Cas tirés de l'essai réel du 29/11 (qwen3:14b par le chat de l'ERP) :
- « Quels sont mes projets en cours ? » : le modèle voulait répondre dans l'appel de choix d'outils, coupé à 350
  jetons, puis plus de temps pour la rédaction ; le repli affichait « Rien d'urgent dans l'ERP aujourd'hui » ;
- « Which lots are available? » : le modèle a inventé le code de zone « AFI ».
"""
from __future__ import annotations

from afif.pipeline import Afif, lectures
from afif.textes import DONNEES, INDISPONIBLE
from commun.llm.factice import lent, outils, panne, texte

from tests.afif.conftest import PRINCIPAL, SECOURS, creer_afif, requete

TITRE = "أشغال تكملة تهيئة المنطقة الصناعية الكاف توسعة"
PROJETS = outils([("my_projects", {})])


def _outils_recus(faux) -> list[str]:
    return [m["content"] for r in faux.requetes for m in r["messages"] if m["role"] == "tool"]


# ---------------------------------------------------------------- converser, et un outil seulement si besoin

def test_une_salutation_recoit_une_reponse_sans_aucun_outil(erp):
    afif, faux = creer_afif(erp, {PRINCIPAL: [texte("Bonjour ! Je peux lire vos tâches, vos projets et vos échéances.")]})
    r = afif.repondre(requete("Bonjour Afif"))
    assert r.moteur == "llm" and r.answer.startswith("Bonjour !")
    assert erp.appels == [] and len(faux.requetes) == 1                 # un seul appel au LLM, aucun à l'ERP


def test_une_question_sur_les_projets_appelle_l_outil_puis_repond(erp):
    """Le cas qui retombait sur « Rien d'urgent » : la réponse du LLM, avec les chiffres de l'outil, est affichée."""
    reponse = f"Vous suivez 1 projet : {TITRE}, avec Entreprise Oasis BTP. Avancement 25 %, qualité 99,1/100."
    afif, faux = creer_afif(erp, {PRINCIPAL: [PROJETS, texte(reponse)]})
    r = afif.repondre(requete("Quels sont mes projets en cours ?"))
    assert r.moteur == "llm" and r.answer.startswith(reponse)
    assert erp.noms_appeles() == ["my_projects"]
    assert "Rien d'urgent" not in r.answer
    assert [s.label for s in r.sources] == ["ERP AFIF (outil my_projects)"]
    assert TITRE in _outils_recus(faux)[0]                               # le LLM a lu le résultat de l'outil


def test_la_journee_est_lue_par_le_llm_avec_ses_outils_et_une_proposition(erp):
    afif, _ = creer_afif(erp, {PRINCIPAL: [
        outils([("due_checkpoints", {"days": 7}), ("alerts_to_confirm", {}), ("my_tasks", {})]),
        outils([("propose_alert_decision", {"alert_id": 5, "action": "send"})]),
        texte(f"Priorité : {TITRE}, Checkpoint 2, 18 jours de retard. J'ai préparé l'envoi de l'alerte : "
              "vérifiez-la puis cliquez sur « Appliquer » ou « Ignorer ».")]})
    r = afif.repondre(requete("Qu'est-ce que je dois faire aujourd'hui ?"))
    assert r.moteur == "llm" and TITRE in r.answer
    assert erp.noms_appeles() == ["due_checkpoints", "alerts_to_confirm", "my_tasks", "propose_alert_decision"]
    assert [p.kind for p in r.propositions] == ["alert_decision"] and r.needsValidation


# ---------------------------------------------------------------- aucun argument inventé

def test_un_code_de_zone_invente_n_est_pas_envoye_et_le_llm_doit_le_demander(erp):
    afif, faux = creer_afif(erp, {PRINCIPAL: [outils([("available_lots", {"code_zone": "AFI"})]),
                                              texte("De quelle zone parlez-vous ? Donnez-moi son code.")]})
    r = afif.repondre(requete("Which lots are available?", lang="en"))
    assert "available_lots" not in erp.noms_appeles()
    assert any("Appel non fait" in c and "code_zone" in c for c in _outils_recus(faux))
    assert r.answer.startswith("De quelle zone")


def test_un_code_de_zone_ecrit_par_l_agent_est_envoye(erp):
    afif, _ = creer_afif(erp, {PRINCIPAL: [outils([("available_lots", {"code_zone": "931804"})]),
                                           texte("Aucun lot libre n'est listé pour la zone 931804.")]})
    r = afif.repondre(requete("Quels lots sont libres dans la zone 931804 ?"))
    assert erp.appels == [("available_lots", {"code_zone": "931804"})] and r.moteur == "llm"


def test_un_identifiant_lu_dans_l_erp_peut_servir_au_tour_suivant(erp):
    afif, _ = creer_afif(erp, {PRINCIPAL: [PROJETS, outils([("project_detail", {"project_id": 4})]),
                                           texte(f"Détail du projet {TITRE} lu dans l'ERP.")]})
    afif.repondre(requete("Donne-moi le détail de mon projet"))
    assert erp.noms_appeles() == ["my_projects", "project_detail"]


# ---------------------------------------------------------------- chiffres vérifiés (D-BNF1, A-BF02)

def test_un_chiffre_invente_est_reecrit_puis_le_code_montre_les_donnees_lues(erp):
    faux_budget = texte("Le budget du projet est de 2 000 000 TND.")
    afif, faux = creer_afif(erp, {PRINCIPAL: [PROJETS, faux_budget, faux_budget]})
    r = afif.repondre(requete("Quel est le budget de mon projet ?"))
    assert "2 000 000" not in r.answer and r.moteur == "sans_ia"
    assert r.answer.startswith(DONNEES["fr"]) and TITRE in r.answer and "1177050" in r.answer
    assert any("Réécris-la" in m["content"] for m in faux.requetes[-1]["messages"] if m["role"] == "user")


def test_les_ecritures_d_un_meme_nombre_sont_reconnues(erp):
    afif, _ = creer_afif(erp)
    assert lectures("1 177 050") == {"1177050"} and "99.1" in lectures("99,1") and "3000" in lectures("٣٠٠٠")
    from tests.afif.conftest import ERPFactice
    from commun.contrats import EnveloppeOutil
    env = EnveloppeOutil.model_validate(ERPFactice().resultats["my_projects"])
    ok = "1. Budget : 1 177 050 TND ; qualité 99,1 (soit 99) ; fin prévue le 26/01/2027 ; 1 projet."
    assert afif.chiffres_non_sources(ok, [env], requete("Mes projets ?")) == []
    assert afif.chiffres_non_sources("Il reste 42 jours.", [env], requete("Mes projets ?")) == ["42"]


# ---------------------------------------------------------------- temps et pannes

def test_sans_temps_pour_les_outils_le_llm_repond_avec_ce_qu_il_a_lu(erp):
    """Un tour d'outils qui dépasse son délai (pas une panne) : un dernier appel, sans outils, pour répondre."""
    afif, faux = creer_afif(erp, {PRINCIPAL: [PROJETS, lent(), texte(f"Votre projet : {TITRE}.")],
                                  SECOURS: [lent()]})
    r = afif.repondre(requete("Quels sont mes projets en cours ?"))
    assert r.moteur == "llm" and TITRE in r.answer
    assert "tools" not in faux.requetes[-1]                              # la réponse finale, sans outils


def test_modele_en_panne_apres_un_outil_le_code_montre_les_donnees_lues(erp):
    afif, _ = creer_afif(erp, {PRINCIPAL: [PROJETS, panne()], SECOURS: [panne()]})
    r = afif.repondre(requete("Quels sont mes projets en cours ?"))
    assert r.moteur == "sans_ia" and r.answer.startswith(DONNEES["fr"])
    assert TITRE in r.answer and "Rien d'urgent" not in r.answer


def test_modele_en_panne_d_emblee_une_question_libre_le_dit_clairement(erp):
    afif, _ = creer_afif(erp)
    r = afif.repondre(requete("Où en est le projet de Kef ?"))
    assert r.moteur == "sans_ia" and r.answer == INDISPONIBLE["fr"]
    assert erp.appels == []


def test_la_boucle_ne_tourne_jamais_sans_fin(erp):
    """Un LLM qui appelle des outils à chaque tour, même quand on ne lui en propose plus : au plus `tours_outils`
    appels à l'ERP, puis le code montre ce qui a été lu."""
    afif, faux = creer_afif(erp, {PRINCIPAL: [PROJETS]})                 # répète l'appel d'outil sans fin
    r = afif.repondre(requete("Quels sont mes projets en cours ?"))
    assert erp.noms_appeles() == ["my_projects"] * afif.config.tours_outils
    assert len(faux.requetes) <= afif.config.tours_outils + 3
    assert r.moteur == "sans_ia" and r.answer.startswith(DONNEES["fr"]) and TITRE in r.answer


def test_la_consigne_dit_de_converser_et_de_ne_rien_inventer(erp):
    afif, _ = creer_afif(erp)
    consigne = afif._consigne(requete("Bonjour"), "fr")
    assert "Réponds directement quand aucune donnée" in consigne
    assert "N'invente jamais un identifiant" in consigne and "Tu ne décides jamais" in consigne
    assert isinstance(afif, Afif)
