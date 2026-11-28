"""A-ANX2 : les outils `deadline` et `deadline_rules` de la plateforme (PR-P5) passent par le client commun, avec des
paramètres validés AVANT l'appel (une date mal écrite ou une règle inventée n'atteint jamais la plateforme)."""
import pytest

from commun.plateforme import ClientPlateforme, ParametresInvalides


def _client(plateforme_enregistree):
    return ClientPlateforme("afif", url="http://127.0.0.1:8800", delai_s=5,
                            transport=plateforme_enregistree.transport())


def test_deadline_rend_l_echeance_et_le_calcul(plateforme_enregistree):
    e = _client(plateforme_enregistree).outil("deadline", rule_id="deadline-art104-file", trigger_date="2026-11-02")
    assert e.data["due_date"] == "2027-01-31" and e.data["duration"] == 90
    assert e.data["calculation"]["unit"] == "calendar" and e.data["rule"]["article"] == "104"
    assert e.sources[0].source_id == "legal_seed"


def test_deadline_rules_rend_les_regles_des_marches(plateforme_enregistree):
    e = _client(plateforme_enregistree).outil("deadline_rules", scope="procurement")
    ids = {r["rule_id"] for r in e.data}
    assert {"deadline-art104-file", "deadline-art104-exam", "deadline-art72-opinion", "spec-eval-15-working",
            "tracker-eval-15-calendar", "tracker-bid-validity"} <= ids


@pytest.mark.parametrize("nom, params", [
    ("deadline", {"rule_id": "deadline-art104-file", "trigger_date": "02/11/2026"}),
    ("deadline", {"rule_id": "deadline-art104-file"}),
    ("deadline", {"rule_id": "x; drop", "trigger_date": "2026-11-02"}),
    ("deadline", {"rule_id": "deadline-art104-file", "trigger_date": "2026-11-02", "unit_override": "mois"}),
    ("deadline_rules", {"scope": "tout"}),
])
def test_parametres_faux_refuses_avant_l_appel(plateforme_enregistree, nom, params):
    with pytest.raises(ParametresInvalides):
        _client(plateforme_enregistree).outil(nom, **params)
    assert not [r for r in plateforme_enregistree.requetes if r.url.path.startswith("/tools/deadline")]
