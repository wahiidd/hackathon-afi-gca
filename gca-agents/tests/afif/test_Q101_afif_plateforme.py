"""Q101 : Afif lit aussi la plateforme de données (afi-data-platform, profil « afif », lecture seule) : textes
juridiques et règles des marchés, procédure selon le montant, délais, pénalités. Chaque texte lu est une source de la
réponse ; un texte non vérifié porte « à vérifier sur l'original » (A-BF02).

Cas de l'essai réel du 29/11 : à une demande de citation juridique, Afif répondait « Je n'ai pas accès à des données
juridiques » ; la plateforme a pourtant le décret 2014-1039 et les règles de l'AFI pour Afif.
La plateforme est rejouée (tests/fixtures/plateforme/, réponses réelles) ; le LLM est factice.
"""
from __future__ import annotations

import httpx

from afif.textes import APPEL_RETIRE, DONNEES
from commun.contrats import MENTION_A_VERIFIER
from commun.llm.factice import outils, panne, texte
from tests.afif.conftest import PRINCIPAL, SECOURS, creer_afif, requete
from tests.conftest import PlateformeEnregistree

TRAVAUX = {"category": "works", "amount_tnd": 500000, "tax": "TTC"}
DECRET = "Décret n° 2014-1039"


def _chemins(plateforme: PlateformeEnregistree) -> list[str]:
    return [r.url.path for r in plateforme.requetes]


def _outils_offerts(faux) -> list[str]:
    return [o["function"]["name"] for o in faux.requetes[0].get("tools", [])]


def test_la_procedure_selon_le_montant_est_calculee_par_la_plateforme_et_citee():
    pf = PlateformeEnregistree()
    from tests.afif.conftest import ERPFactice
    erp = ERPFactice()
    reponse = f"Pour des travaux de 500 000 DT TTC : procédure simplifiée ({DECRET}, art. 50, à vérifier sur l'original)."
    afif, _ = creer_afif(erp, {PRINCIPAL: [outils([("procedure_for_amount", TRAVAUX)]), texte(reponse)]}, pf)
    r = afif.repondre(requete("Quelle procédure pour un marché de travaux de 500 000 DT TTC ?"))
    assert r.moteur == "llm" and r.answer.startswith(reponse)
    assert "/tools/procedure_for_amount" in _chemins(pf) and erp.appels == []
    source = next(s for s in r.sources if "procedure_for_amount" in s.label)
    assert source.label.startswith(DECRET) and "art. 50" in source.label and MENTION_A_VERIFIER in source.label
    assert source.date == "2026-11-26"
    assert "article text is a summary from AFI's spec" in r.answer      # règle 2 : les notes sont transmises
    assert "legal_version null" not in r.answer                         # sauf celles écrites pour l'agent de code


def test_une_question_juridique_trouve_le_texte_puis_le_delai_par_l_outil_et_cite(erp):
    pf = PlateformeEnregistree()
    reponse = f"La commission de contrôle rend son avis sous 20 jours ({DECRET}, art. 72, à vérifier sur l'original)."
    afif, faux = creer_afif(erp, {PRINCIPAL: [outils([("search_texts", {"query": "délai avis commission de contrôle"})]),
                                              outils([("deadline_rules", {"scope": "procurement"})]),
                                              texte(reponse)]}, pf)
    r = afif.repondre(requete("Quel est le délai d'avis de la commission de contrôle ? Donne la citation juridique."))
    assert r.moteur == "llm" and r.answer.startswith(reponse)
    assert _chemins(pf).count("/search") == 1 and "/tools/deadline_rules" in _chemins(pf)
    lu = [m["content"] for q in faux.requetes for m in q["messages"] if m["role"] == "tool"][0]
    assert lu.startswith("Passages des textes de l'AFI") and "[1] " + DECRET in lu
    assert "Ne recopie aucun chiffre d'un passage" in lu
    citees = [s.label for s in r.sources if "deadline_rules" not in s.label]
    assert len(citees) == 3 and any(c.startswith(DECRET) and "— 72" in c for c in citees)
    assert all(MENTION_A_VERIFIER in c for c in citees)       # rien n'est vérifié sur le PDF dans ces passages
    assert "status to_confirm" in r.answer                    # règle 2 : la note de conflit est transmise


def test_les_chiffres_d_une_regle_trouvee_sont_lus_par_l_outil_sans_tour_de_plus(erp):
    """Essai réel du 29/11 : le LLM trouvait l'article 72 puis recopiait « 20 jours » du passage (refusé, règle 1) et
    retombait sur le repli. Le code lit maintenant ces règles avec deadline_rules : le chiffre vient d'un outil."""
    pf = PlateformeEnregistree()
    reponse = f"L'avis est rendu sous 20 jours ({DECRET}, art. 72, à vérifier sur l'original)."
    afif, faux = creer_afif(erp, {PRINCIPAL: [outils([("search_texts", {"query": "délai avis commission de contrôle"})]),
                                              texte(reponse)]}, pf)
    r = afif.repondre(requete("Donne-moi la citation juridique sur le délai d'avis de la commission de contrôle."))
    assert r.moteur == "llm" and r.answer.startswith(reponse) and len(faux.requetes) == 2
    assert _chemins(pf).count("/tools/deadline_rules") == 1
    lu = [m["content"] for q in faux.requetes for m in q["messages"] if m["role"] == "tool"][0]
    assert "calculés par l'outil deadline_rules" in lu and "deadline-art72-opinion" in lu
    assert "to_confirm" not in r.answer                       # les règles lues sont « active » : pas de note de conflit


def test_un_chiffre_lu_seulement_dans_un_passage_n_est_pas_accepte(erp):
    """Règle 1 de CLAUDE.md : sans outil qui le donne, un chiffre d'un passage (/search) ne passe pas."""
    copie = texte(f"L'avis est rendu sous 20 jours ({DECRET}, art. 72).")
    afif, faux = creer_afif(erp, {PRINCIPAL: [outils([("search_texts", {"query": "délai avis commission de contrôle"})]),
                                              copie, copie]})
    afif.config.plateforme.outils_par_role["agent"] = ["search_texts"]       # aucun outil de délais
    r = afif.repondre(requete("Quel est le délai d'avis de la commission de contrôle ?"))
    assert r.moteur == "sans_ia" and "jours" not in r.answer          # le repli ne montre que la source du passage
    assert any("Réécris-la" in m["content"] and "20" in m["content"]
               for m in faux.requetes[-1]["messages"] if m["role"] == "user")
    assert DECRET in r.answer


def test_un_nombre_qui_n_est_pas_un_montant_n_est_pas_envoye_comme_montant(erp):
    """Essai réel du 29/11 : « 50 ordinateurs » devenait un achat de 50 DT. La garde commune laisse passer « 50 »
    (il est dans le message) ; Afif exige un montant écrit comme tel (DT, dinars, HT, TTC, mille, « montant »)."""
    pf = PlateformeEnregistree()
    afif, faux = creer_afif(erp, {PRINCIPAL: [
        outils([("procedure_for_amount", {"category": "it_studies_supplies", "amount_tnd": 50})]),
        texte("Quel est le montant estimé de cet achat, en dinars HT ou TTC ?")]}, pf)
    r = afif.repondre(requete("Quelle procédure pour acheter 50 ordinateurs ?"))
    assert "/tools/procedure_for_amount" not in _chemins(pf)
    assert any("n'est pas un montant écrit" in m["content"]
               for m in faux.requetes[-1]["messages"] if m["role"] == "tool")
    assert r.answer.startswith("Quel est le montant") and r.moteur == "llm"


def test_les_montants_ecrits_par_l_utilisateur():
    from afif.pipeline import Afif
    lus = lambda m: Afif.montants_ecrits(requete(m))  # noqa: E731
    assert lus("Quelle procédure pour acheter 50 ordinateurs ?") == set()
    assert lus("travaux de 800 000 DT TTC") == {"800000"} and "500000" in lus("500 mille dinars")
    assert "150000" in lus("montant estimé : 150000") and "300000" in lus("ميزانية 300 ألف دينار")
    assert "1200000" in lus("budget de 1,2 million DT")


def test_un_montant_invente_n_est_pas_envoye_et_afif_le_demande(erp):
    pf = PlateformeEnregistree()
    afif, faux = creer_afif(erp, {PRINCIPAL: [outils([("procedure_for_amount", TRAVAUX)]),
                                              texte("Quel est le montant estimé du marché, HT ou TTC ?")]}, pf)
    r = afif.repondre(requete("Quelle procédure pour un marché de travaux ?"))
    assert "/tools/procedure_for_amount" not in _chemins(pf)
    assert r.moteur == "llm" and r.answer.startswith("Quel est le montant")
    systeme = [m["content"] for m in faux.requetes[-1]["messages"] if m["role"] == "system"]
    assert APPEL_RETIRE["fr"] in systeme
    assert not any("500000" in m["content"] or "500 000" in m["content"]
                   for m in faux.requetes[-1]["messages"] if m["role"] == "user")


def test_le_super_admin_sans_outil_de_l_erp_a_les_textes_de_la_plateforme(erp):
    afif, faux = creer_afif(erp, {PRINCIPAL: [texte("Bonjour, je peux chercher dans les textes des marchés.")]})
    r = afif.repondre(requete("Bonjour", role="superadmin"))
    offerts = _outils_offerts(faux)
    assert r.moteur == "llm" and "search_texts" in offerts and "procedure_for_amount" in offerts
    assert set(offerts) <= set(afif.config.plateforme.outils_par_role["superadmin"])   # aucun outil de l'ERP
    assert "search_texts" in faux.requetes[0]["messages"][0]["content"]                 # la consigne en parle


def test_plateforme_arretee_afif_repond_avec_l_erp_seul(erp):
    def eteinte(requete: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=requete)
    afif, faux = creer_afif(erp, {PRINCIPAL: [texte("Bonjour !")]}, httpx.MockTransport(eteinte))
    r = afif.repondre(requete("Bonjour"))
    assert r.moteur == "llm" and r.answer == "Bonjour !"
    offerts = _outils_offerts(faux)
    assert offerts and not set(offerts) & set(afif.config.plateforme.outils_par_role["agent"])
    assert "search_texts" not in faux.requetes[0]["messages"][0]["content"]


def test_modele_en_panne_apres_la_plateforme_le_code_montre_la_regle_et_sa_source(erp):
    afif, _ = creer_afif(erp, {PRINCIPAL: [outils([("procedure_for_amount", TRAVAUX)]), panne()], SECOURS: [panne()]})
    r = afif.repondre(requete("Quelle procédure pour un marché de travaux de 500 000 DT TTC ?"))
    assert r.moteur == "sans_ia" and r.answer.startswith(DONNEES["fr"])
    assert "procédure : simplified" in r.answer and "article : 50" in r.answer
    assert any(s.label.startswith(DECRET) for s in r.sources)


def test_un_texte_non_verifie_est_signale_meme_si_le_llm_l_oublie(erp):
    from afif.textes import A_VERIFIER
    oubli = f"L'avis est rendu sous 20 jours ({DECRET}, art. 72)."
    afif, _ = creer_afif(erp, {PRINCIPAL: [outils([("search_texts", {"query": "délai avis commission de contrôle"})]),
                                           texte(oubli)]})
    r = afif.repondre(requete("Donne-moi la citation juridique sur le délai d'avis de la commission de contrôle."))
    assert r.answer.startswith(oubli) and A_VERIFIER["fr"] in r.answer
