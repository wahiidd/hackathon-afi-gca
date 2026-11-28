"""D-BF24 : service non couvert → contact de l'AFI, sans inventer de démarche ; la question va dans l'analyse des
besoins.

Critère du cahier [01] : une demande hors liste obtient le contact de l'AFI, et la question est ajoutée à l'analyse
des besoins. Le journal est anonymisé (D-BNF16, règle 4) : ni nom, ni téléphone, ni CIN, ni identifiant de session.
"""
import json
import re

import pytest

from afifa.communication.contrat import MessageHistorique, RequeteChat
from commun.anonymiser import anonymiser
from commun.config import charger_config

CONTACT = charger_config(env={}).afifa.contact_afi
HORS_LISTE = {
    "fr": "Comment obtenir une attestation de non-faillite auprès de l'AFI ?",
    "en": "How can I get a certificate of origin for my exports?",
    "ar": "كيف أحصل على شهادة المنشأ لصادراتي؟",
    "de": "Wie bekomme ich eine Bescheinigung über die Steuerfreiheit?",
    "tr": "İhracat için menşe belgesi nasıl alabilirim?",
    "tn": "n7eb chahada mta3 tasdir, kifech ?",
}


@pytest.fixture
def afifa_et_journal(fabriquer, tmp_path):
    afifa, faux = fabriquer({})
    afifa.journal_besoins = tmp_path / "besoins.jsonl"
    return afifa, faux, afifa.journal_besoins


def _lignes(chemin):
    return [json.loads(l) for l in chemin.read_text(encoding="utf-8").splitlines()] if chemin.exists() else []


@pytest.mark.parametrize("langue", list(HORS_LISTE))
def test_une_demande_hors_liste_obtient_le_contact_et_va_dans_les_besoins(afifa_et_journal, langue):
    afifa, faux, journal = afifa_et_journal
    reponse = afifa.repondre(RequeteChat(message=HORS_LISTE[langue]))
    assert reponse.verification.ok, reponse.verification.rejets
    assert CONTACT.texte in reponse.message
    assert reponse.intention == "service_hors_liste"
    assert "[[CHOIX" not in reponse.message
    lignes = _lignes(journal)
    assert len(lignes) == 1
    assert lignes[0]["motif"] == "service_hors_liste" and lignes[0]["langue"] == reponse.langue.code
    assert set(lignes[0]) == {"date", "langue", "motif", "question"}      # pas de session, pas d'IP
    assert faux.requetes == []


def test_aucune_demarche_n_est_inventee(afifa_et_journal):
    afifa, _, _ = afifa_et_journal
    reponse = afifa.repondre(RequeteChat(message=HORS_LISTE["fr"]))
    assert not reponse.faits                                             # aucun chiffre, aucune fiche
    assert "Pièces à fournir" not in reponse.message


def test_le_journal_est_anonymise(afifa_et_journal):
    afifa, _, journal = afifa_et_journal
    afifa.repondre(RequeteChat(message="Je m'appelle Karim Ben Salah, tél 98 123 456, CIN 01234567 : comment "
                                       "obtenir une attestation de non-faillite ?", session_id="abc123"))
    texte = journal.read_text(encoding="utf-8")
    for donnee in ("Karim", "Salah", "98 123 456", "01234567", "abc123"):
        assert donnee not in texte
    assert "attestation de non-faillite" in texte


def test_le_bouton_autre_besoin_oriente_vers_l_afi(afifa_et_journal):
    afifa, _, journal = afifa_et_journal
    premiere = afifa.repondre(RequeteChat(message="La banque me demande un papier pour mon prêt"))
    assert "[[CHOIX:Autre besoin]]" in premiere.message
    historique = [MessageHistorique(role="user", content="La banque me demande un papier pour mon prêt"),
                  MessageHistorique(role="assistant", content=premiere.message)]
    reponse = afifa.repondre(RequeteChat(message="Autre besoin", history=historique))
    assert CONTACT.texte in reponse.message
    assert _lignes(journal)[0]["question"] == "La banque me demande un papier pour mon prêt"


def test_un_permis_de_batir_reste_aux_regles_des_zones():
    from afifa.services import orienter
    assert orienter("Comment obtenir un permis de bâtir ?", [], criteres_zone=False) is None


def test_l_anonymiseur_retire_les_donnees_personnelles():
    texte = anonymiser("Mon nom est Sami Trabelsi, +216 71 124 260, sami@exemple.tn, CIN 09876543, RNE 1234567A")
    assert not re.search(r"Sami|Trabelsi|71 124 260|exemple\.tn|09876543|1234567A", texte), texte
