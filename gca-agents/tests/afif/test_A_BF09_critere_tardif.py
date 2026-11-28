"""A-BF09 (B35) : aucun critère créé après publication ; l'évaluation suit la méthodologie annoncée.

Critère du cahier [06] (BF09) : « aucune création de critère après publication ». §VIII : ne créer aucun critère,
sous-critère, pondération ou seuil après la date limite de réception des offres ; signaler, sans prononcer seul
l'élimination. Données fictives (Q17).
"""
from datetime import date

from afif.commissions import suivi


def _dossier(criteres):
    return suivi.Dossier(ref="FICTIF-X", commission="evaluation", fictif=True, date_limite_offres=date(2026, 10, 10),
                         criteres=[suivi.Critere(**c) for c in criteres])


def test_critere_cree_apres_la_date_limite_est_une_anomalie(fabriquer):
    afif, _ = fabriquer()
    s = suivi.suivre(_dossier([{"nom": "prix", "publie": True, "date": date(2026, 9, 1)},
                               {"nom": "références", "publie": True, "date": date(2026, 10, 15)}]), afif.plateforme)
    assert len(s.anomalies) == 1 and "« références »" in s.anomalies[0]
    assert "15/10/2026" in s.anomalies[0] and "10/10/2026" in s.anomalies[0]
    assert s.verifie and "PROJET À VALIDER" in s.texte


def test_critere_hors_methodologie_publiee_est_une_anomalie(fabriquer):
    afif, _ = fabriquer()
    s = suivi.suivre(_dossier([{"nom": "notoriété", "publie": False, "date": date(2026, 9, 1)}]), afif.plateforme)
    assert len(s.anomalies) == 1 and "méthodologie publiée" in s.anomalies[0]


def test_criteres_conformes_aucune_anomalie(fabriquer):
    afif, _ = fabriquer()
    s = suivi.suivre(_dossier([{"nom": "prix", "publie": True, "date": date(2026, 10, 10)}]), afif.plateforme)
    assert s.anomalies == []


def test_afif_signale_sans_eliminer_ni_creer(fabriquer):
    afif, _ = fabriquer()
    d = next(x for x in suivi.dossiers_demo() if x.ref == "FICTIF-CS-04/2026")
    s = suivi.suivre(d, afif.plateforme)
    assert len(s.anomalies) == 2 and all("à examiner par la commission" in a for a in s.anomalies)
    bas = s.texte.lower()
    assert not any(mot in bas for mot in ("éliminé", "élimine", "rejeté", "attribué", "écarté"))
    assert s.projet_a_valider
