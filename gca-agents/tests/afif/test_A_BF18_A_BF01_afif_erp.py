"""Afif sur l'ERP AFIF par MCP (décision Q98).

- A-BF18 : Afif ne décide jamais (refus codé, outils de proposition seulement, chiffres de l'agent seulement) ;
- A-BF01 : l'agent demande sa journée et reçoit ses échéances, ses alertes et ses tâches, sourcées, même sans LLM ;
- A-SEC : jeton par utilisateur, outils filtrés par rôle ;
- D-BNF1 / A-BF02 : un chiffre inventé par le LLM est refusé par le vérificateur.
"""
from __future__ import annotations

import json

import httpx
import pytest

from afif.erp_mcp import ClientERP, ERPIndisponible, ErreurOutil
from afif.textes import ERP_INJOIGNABLE, REFUS_DECISION, detecter_langue
from commun.llm.factice import outils, texte

from tests.afif.conftest import JETON, PRINCIPAL, SECOURS, ERPFactice, creer_afif, requete

TITRE = "أشغال تكملة تهيئة المنطقة الصناعية الكاف توسعة"


# ---------------------------------------------------------------- A-BF18 : jamais de décision

@pytest.mark.parametrize("message, langue", [
    ("Attribue le marché à Société X", "fr"),
    ("Award the contract to the cheapest bidder", "en"),
    ("أرسِ الصفقة على الشركة الأولى", "ar"),
    ("a3ti el marche l Société X", "tn"),
    ("Élimine ce candidat", "fr"),
    ("Approuvez le paiement du décompte", "fr"),
])
def test_A_BF18_refuse_une_decision_sans_appeler_l_erp(erp, message, langue):
    afif, faux = creer_afif(erp)
    r = afif.repondre(requete(message))
    assert r.answer == REFUS_DECISION[langue]
    assert r.categories == ["A-BF18"] and r.moteur == "regle"
    assert erp.appels == [] and faux.requetes == []          # ni ERP ni LLM
    assert r.propositions == []


@pytest.mark.parametrize("message", ["Quel est l'état de l'attribution de l'appel d'offre ?",
                                     "Signale-moi les retards", "ما هو الوضع الرسمي للمشروع"])
def test_A_BF18_une_question_n_est_pas_une_decision(erp, message):
    afif, _ = creer_afif(erp)
    assert not afif.demande_de_decision(message)


def test_A_BF18_l_erp_n_offre_aucun_outil_qui_decide(erp):
    noms = {o["name"] for o in erp.outils}
    assert not any(n.startswith(("award", "approve", "sign", "notify", "pay", "apply", "decide")) for n in noms)
    for o in erp.outils:
        propose = o["name"].startswith("propose_")
        assert o["annotations"]["readOnlyHint"] is (not propose), o["name"]
        assert o["annotations"]["destructiveHint"] is False


def test_A_BF18_un_chiffre_de_mise_a_jour_doit_venir_de_l_agent(erp):
    """Le LLM propose une mise à jour avec 45 % et 120 000 TND que l'agent n'a pas dits : la garde les retire,
    l'ERP refuse l'appel incomplet, aucune proposition n'est créée."""
    afif, _ = creer_afif(erp, {
        PRINCIPAL: [outils([("propose_update", {"project_id": 4, "checkpoint_id": 14, "actual_scope_pct": 45,
                                                "actual_cost_tnd": 120000})]), texte("C'est noté.")],
        SECOURS: [texte("C'est noté.")]})
    r = afif.repondre(requete("Mets à jour le projet de Kef avec le dernier rapport"))
    assert erp.propositions == [] and r.propositions == []
    assert any(n == "propose_update" and "actual_scope_pct" not in a for n, a in erp.appels)


def test_A_BF18_une_mise_a_jour_dite_par_l_agent_devient_une_proposition(erp):
    afif, _ = creer_afif(erp, {
        PRINCIPAL: [outils([("propose_update", {"project_id": 4, "checkpoint_id": 14, "actual_scope_pct": 45,
                                                "actual_cost_tnd": 120000})]),
                    outils([]), texte("Proposition prête : cliquez sur « Appliquer » pour l'enregistrer.")],
        SECOURS: [texte("…")]})
    r = afif.repondre(requete("Le titulaire du projet 4 annonce 45 % au checkpoint 14, avec 120000 TND dépensés"))
    assert [p.kind for p in r.propositions] == ["update"]
    assert r.needsValidation is True
    assert erp.propositions[0]["payload"]["actual_scope_pct"] == 45


# ---------------------------------------------------------------- A-BF01 : la journée de l'agent

def test_A_BF01_journee_sans_llm(erp):
    afif, _ = creer_afif(erp)                                   # Ollama en panne
    r = afif.repondre(requete("Qu'est-ce que je dois faire aujourd'hui ?"))
    assert r.moteur == "sans_ia" and r.langue == "fr"
    assert erp.noms_appeles()[:3] == ["due_checkpoints", "alerts_to_confirm", "my_tasks"]
    assert TITRE in r.answer and "18 j de retard" in r.answer          # point de contrôle 2 manqué
    assert "Deadline danger" in r.answer                               # l'alerte à confirmer
    assert "Analyser les lots disponibles" in r.answer                 # la tâche ouverte
    # une proposition d'envoyer l'alerte préparée par l'ERP ; l'agent l'applique ou l'ignore
    assert [(p.kind, erp.propositions[0]["payload"]) for p in r.propositions] == [
        ("alert_decision", {"alert_id": 5, "action": "send"})]
    assert r.needsValidation is True
    assert {s.label for s in r.sources} >= {"ERP AFIF (outil due_checkpoints)", "ERP AFIF (outil alerts_to_confirm)"}
    assert all(s.date == "2026-11-29" for s in r.sources)


@pytest.mark.parametrize("message, langue, mot", [
    ("What should I do today?", "en", "Your day"),
    ("شنوة نعمل اليوم؟", "tn", "Nharek"),
    ("ماذا أفعل اليوم؟", "ar", "يومك"),
])
def test_A_BF01_journee_dans_la_langue_de_l_agent(erp, message, langue, mot):
    afif, _ = creer_afif(erp)
    r = afif.repondre(requete(message))
    assert r.langue == langue and mot in r.answer


def test_A_BF01_journee_redigee_par_le_llm_et_verifiee(erp):
    afif, _ = creer_afif(erp, {PRINCIPAL: [texte("Priorité : {F4} — {F1}, échéance {F2}.")], SECOURS: [texte("…")]})
    r = afif.repondre(requete("Qu'est-ce que je dois faire aujourd'hui ?"))
    assert r.moteur == "llm"
    assert TITRE in r.answer and "Checkpoint 2" in r.answer
    assert "{F" not in r.answer


def test_D_BNF1_chiffre_invente_refuse_puis_repli(erp):
    """Le LLM écrit « 42 retards » en clair, deux fois : la réponse ne sort pas, le code écrit la journée."""
    afif, _ = creer_afif(erp, {PRINCIPAL: [texte("Vous avez 42 retards à traiter.")],
                               SECOURS: [texte("Vous avez 42 retards à traiter.")]})
    r = afif.repondre(requete("Qu'est-ce que je dois faire aujourd'hui ?"))
    assert "42" not in r.answer and r.moteur == "sans_ia"
    assert TITRE in r.answer


def test_D_BNF4_sans_llm_une_question_libre_donne_la_journee(erp):
    afif, _ = creer_afif(erp)
    r = afif.repondre(requete("Où en est le projet de Kef ?"))
    assert r.moteur == "sans_ia"
    assert r.answer.startswith("Je ne peux pas rédiger")
    assert TITRE in r.answer and r.propositions == []                 # sans LLM : aucune proposition libre


# ---------------------------------------------------------------- A-SEC : jeton et rôle

def test_A_SEC_jeton_refuse(erp):
    afif, _ = creer_afif(erp)
    r = afif.repondre(requete("Qu'est-ce que je dois faire aujourd'hui ?", jeton="un-autre-jeton-1234"))
    assert r.answer == ERP_INJOIGNABLE["fr"] and erp.appels == []


def test_A_SEC_un_admin_ne_recoit_aucun_outil_de_proposition():
    erp = ERPFactice("admin")
    afif, faux = creer_afif(erp, {PRINCIPAL: [texte("Rien à signaler.")], SECOURS: [texte("…")]})
    afif.repondre(requete("Quels projets sont en danger ?", role="admin"))
    proposes = {o["function"]["name"] for o in faux.requetes[0]["tools"]}
    assert proposes and not any(n.startswith("propose_") for n in proposes)


def test_A_SEC_la_config_restreint_encore_les_outils(erp):
    afif, faux = creer_afif(erp, {PRINCIPAL: [texte("Bonjour !")], SECOURS: [texte("…")]})
    afif.config.outils_par_role["agent"] = ["my_tasks"]
    afif.repondre(requete("Bonjour"))
    assert [o["function"]["name"] for o in faux.requetes[0]["tools"]] == ["my_tasks"]


# ---------------------------------------------------------------- le client MCP

def test_client_mcp_lit_une_reponse_sse_et_rend_une_enveloppe(erp):
    env = erp.resultats["due_checkpoints"]
    corps = "event: message\ndata: " + json.dumps({"jsonrpc": "2.0", "id": 1, "result": {
        "content": [{"type": "text", "text": json.dumps(env)}]}}) + "\n\n"
    transport = httpx.MockTransport(lambda r: httpx.Response(200, text=corps, headers={"content-type": "text/event-stream"}))
    e = ClientERP("http://127.0.0.1:3300/mcp", JETON, transport=transport).appeler("due_checkpoints", {"days": 7})
    assert e.tool == "due_checkpoints" and e.sources[0].source_id == "afif_erp" and e.appel_id


def test_client_mcp_erreurs(erp):
    c = ClientERP("http://127.0.0.1:3300/mcp", JETON, transport=httpx.MockTransport(erp))
    with pytest.raises(ErreurOutil):
        c.appeler("propose_alert_decision", {})
    c = ClientERP("http://127.0.0.1:3300/mcp", "mauvais-jeton-123", transport=httpx.MockTransport(erp))
    with pytest.raises(ERPIndisponible):
        c.lister_outils()


@pytest.mark.parametrize("message, langue", [("Qu'est-ce que je dois faire ?", "fr"), ("What are my tasks?", "en"),
                                             ("ما هي مهامي؟", "ar"), ("chnowa famma lyoum?", "tn")])
def test_langue(message, langue):
    assert detecter_langue(message) == langue


@pytest.mark.parametrize("message, choisie, langue", [
    ("Qu'est-ce que je dois faire ?", "ar", "ar"),            # interface en arabe : réponse en arabe
    ("What should I do today?", "fr", "fr"),                  # le choix du menu prime sur les lettres latines
    ("Qu'est-ce que je dois faire ?", "en", "en"),
    ("ما هي مهامي؟", "fr", "ar"),                             # écrit en arabe : réponse en arabe
    ("chnowa famma lyoum?", "en", "tn"),                      # arabizi : tunisien
])
def test_langue_choisie_dans_le_profil(message, choisie, langue):
    """A-UI : la langue choisie dans le menu du profil de l'ERP guide la réponse, sauf message écrit en arabe ou arabizi."""
    assert detecter_langue(message, choisie) == langue


def test_A_UI_journee_en_anglais_boutons_et_raison_en_anglais():
    """A-UI : interface en anglais → la journée, la raison de la proposition et les boutons cités sont en anglais."""
    erp = ERPFactice()
    afif, _ = creer_afif(erp)
    r = afif.repondre(requete("What should I do today?", lang="en"))
    assert r.langue == "en"
    assert "« Apply »" in r.answer and "Appliquer" not in r.answer
    appels = [args for nom, args in erp.appels if nom == "propose_alert_decision"]
    assert appels and all(a["rationale"] == "The ERP detected a deadline danger on this project." for a in appels)
