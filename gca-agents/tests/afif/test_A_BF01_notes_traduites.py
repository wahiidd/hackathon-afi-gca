"""A-BF01 (répondre dans la langue de l'utilisateur) et A-UI : les notes anglaises des outils sont traduites.

Règle 2 de CLAUDE.md : aucune note n'est perdue, aucun chiffre ni date n'y change ; une note inconnue reste en
anglais, avec la mention « (note de la plateforme, non traduite) ».
"""
import json
import re
from datetime import date
from pathlib import Path

import pytest

from afif.communication.contrat import RequeteAfif
from commun.langue.notes_outils import NON_TRADUITE, traduire, traduction

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "plateforme"
ARABE = re.compile(r"[؀-ۿ]")
CHIFFRES = re.compile(r"\d+(?:[.,:/\-]\d+)*")
NOTE_CALCUL = "computed date for a person to check; the agent never notifies or decides"
NOTE_HT_TTC = "open question: Coûts du plan 2026 : HT ou TTC ?"


def _notes_des_fixtures() -> list[str]:
    notes: set[str] = set()
    for chemin in sorted(FIXTURES.glob("*.json")):
        reponse = json.loads(chemin.read_text(encoding="utf-8")).get("reponse")
        if isinstance(reponse, dict):
            notes.update(reponse.get("notes") or [])
    return sorted(notes)


def test_note_connue_traduite_en_francais_et_en_arabe():
    assert traduire(NOTE_CALCUL, "fr") == ("date calculée, à vérifier par une personne ; l'agent ne notifie et ne "
                                           "décide jamais")
    arabe = traduire(NOTE_CALCUL, "ar")
    assert ARABE.search(arabe) and "computed" not in arabe


def test_note_a_motif_chiffres_et_dates_intacts():
    note = "no new publication detected on the ONMP/HAICOP portal since 2026-11-27"
    for langue in ("fr", "ar"):
        rendu = traduire(note, langue)
        assert rendu != note and "2026-11-27" in rendu
    rendu = traduire("special case: 45 days instead of 30", "fr")
    assert "45 jours au lieu de 30" in rendu


def test_jour_non_ouvrable_et_conflit_ouvert():
    jour = "the due date falls on a non-working day (sunday); no rule here says to move it"
    assert "dimanche" in traduire(jour, "fr") and "الأحد" in traduire(jour, "ar")
    conflit = ("open conflict, not decided: Délai d'évaluation des offres : 15 jours calendaires ou ouvrables ? — "
               "show both due dates")
    rendu = traduire(conflit, "fr")
    assert "non tranché" in rendu and "15 jours calendaires ou ouvrables" in rendu and "show" not in rendu


@pytest.mark.parametrize("langue", ["fr", "ar"])
@pytest.mark.parametrize("note", _notes_des_fixtures())
def test_toutes_les_notes_des_fixtures_sont_traduites(note, langue):
    rendu = traduction(note, langue)
    assert rendu is not None, f"note sans traduction : {note}"
    assert rendu != note
    assert sorted(CHIFFRES.findall(rendu)) == sorted(CHIFFRES.findall(note))
    if langue == "ar":
        assert ARABE.search(rendu)


def test_note_inconnue_gardee_avec_la_mention():
    note = "a brand new note with 12 plots on 2026-01-02"
    for langue in ("fr", "ar"):
        assert traduire(note, langue) == f"{note} {NON_TRADUITE}"
    assert NON_TRADUITE == "(note de la plateforme, non traduite)"


# ---------------------------------------------------------------- dans les réponses d'Afif

@pytest.mark.parametrize("langue", ["fr", "ar"])
def test_reponse_d_afif_notes_dans_la_langue(fabriquer, langue):
    afif, _ = fabriquer()
    r = afif.repondre(RequeteAfif(message="travaux de 450 000 DT TTC", lang=langue))
    assert r.verification.ok
    assert traduire(NOTE_HT_TTC, langue) in r.notes and NOTE_HT_TTC not in r.notes
    assert not any(NON_TRADUITE in n for n in r.notes)


def test_notes_ecrites_par_le_code_sans_mention(fabriquer):
    """Une note déjà en français (écrite par Afif) n'est pas marquée « non traduite »."""
    from afif.execution.moteur import NOTE_FICTIVE
    afif, _ = fabriquer()
    r = afif.execution(a_la_date=date(2026, 11, 28))
    assert NOTE_FICTIVE in r.notes
    assert not any(NON_TRADUITE in n for n in r.notes)
    assert NOTE_CALCUL not in r.notes


def test_note_inconnue_d_un_outil_arrive_a_l_utilisateur(fabriquer):
    afif, _ = fabriquer()
    origine = afif.plateforme.outil

    def outil(nom, **params):
        env = origine(nom, **params)
        return env.model_copy(update={"notes": [*env.notes, "brand new note 7"]})

    afif.plateforme.outil = outil
    r = afif.repondre(RequeteAfif(message="travaux de 450 000 DT TTC", lang="fr"))
    assert f"brand new note 7 {NON_TRADUITE}" in r.notes
