"""D-PRD7 (B15, décision Q62) : relais vers un conseiller de l'AFI.

Critère d'acceptation (exigences.md) : un bouton « parler à un conseiller », avec le contact sourcé. Le bouton
apparaît sous chaque réponse d'aides et de délais ; quand le visiteur le clique (le front renvoie son libellé) ou
demande un conseiller, le code répond avec le contact officiel de l'AFI et sa source (config/afifa.yaml, Q14),
sans LLM, et le donne aussi au front dans `action.conseiller`.
"""
import pytest

from afifa.communication.contrat import RequeteChat
from commun.config import charger_config

CONTACT = charger_config(env={}).afifa.contact_afi


@pytest.mark.parametrize("message,lang", [
    ("Parler à un conseiller", "fr"), ("Talk to an advisor", "en"), ("التحدث مع مستشار", "ar"),
    ("Mit einem Berater sprechen", "de"), ("Bir danışmanla görüşün", "tr"), ("N7ki m3a conseiller", "tn"),
    ("Je voudrais parler à un conseiller de l'AFI", "fr"), ("Can I speak to an advisor?", "en"),
    ("أريد التحدث مع مستشار", "ar"),
])
def test_le_bouton_ou_la_demande_donne_le_contact_source(fabriquer, message, lang):
    afifa, faux = fabriquer({})
    r = afifa.repondre(RequeteChat(message=message, lang=lang))
    assert r.intention == "relais_conseiller" and r.verification.ok
    assert CONTACT.texte in r.message
    assert any(s.citation == CONTACT.source for s in r.sources)
    assert r.action == {"conseiller": {"texte": CONTACT.texte, "source": CONTACT.source, "url": CONTACT.url}}
    assert faux.requetes == []


def test_le_bouton_suit_la_langue_du_visiteur(fabriquer):
    afifa, _ = fabriquer({})
    r = afifa.repondre(RequeteChat(message="What incentives for an olive oil mill near Sfax?", lang="en"))
    assert r.message.rstrip().endswith("[[CHOIX:Talk to an advisor]]")


@pytest.mark.parametrize("message", ["Pouvez-vous me conseiller une zone ?", "conseillez-moi un terrain à Sousse",
                                     "Can you advise me on a plot in Sousse?"])
def test_conseiller_un_terrain_n_est_pas_un_relais(message):
    from afifa.demarches.lecture import lire
    assert lire(message, []) is None
