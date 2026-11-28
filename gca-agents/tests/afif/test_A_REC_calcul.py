"""A-REC (critère de recette « test de calcul ») : jours ouvrables, jours calendaires, jours fériés, suspensions et
prorogations, sur des scénarios.

ATTENTION : l'AFI n'a validé AUCUN scénario. Chaque scénario ci-dessous est « scénario de l'équipe, à valider par
l'AFI ». Il ne prouve pas que le calcul est juste pour l'AFI ; il prouve que le moteur calcule comme l'équipe l'a
décrit. Les dates attendues sont calculées À LA MAIN dans les commentaires, pas recopiées de la sortie du code.

Méthode de calcul à la main : on compte les jours depuis le lendemain du déclencheur (le déclencheur n'est pas compté).
Un jour ouvrable est du lundi au vendredi et n'est pas un jour férié listé.
Repères de calendrier vérifiés : 1er janvier 2027 = vendredi ; 20 décembre 2026 = dimanche ; 24 décembre 2026 = jeudi ;
27 novembre 2026 = vendredi ; 2 novembre 2026 = lundi.
"""
from datetime import date

import pytest
from fastapi.testclient import TestClient

from afif.api import creer_app
from afif.communication.contrat import RequeteAfif
from afif.delais.moteur import calculer

AUJOURD_HUI = date(2026, 11, 28)
SCENARIO = "scénario de l'équipe, à valider par l'AFI"


# ---------------------------------------------------------------- jours ouvrables et calendaires (moteur pur)

@pytest.mark.parametrize(
    "scenario, debut, n, unite, sens, feries, attendu",
    [
        pytest.param(
            # Déclencheur jeudi 24/12/2026. Férié le vendredi 25/12/2026 (Noël, « scénario de l'équipe »).
            # Compte : ven 25 férié (exclu), sam 26 et dim 27 (exclus) ; lun 28 = 1, mar 29 = 2, mer 30 = 3.
            # Attendu à la main : 30/12/2026.
            "jours ouvrables à cheval sur un férié", date(2026, 12, 24), 3, "working", "after",
            {date(2026, 12, 25): "Noël (" + SCENARIO + ")"}, date(2026, 12, 30),
            id="ouvrables-ferie-noel"),
        pytest.param(
            # Déclencheur dimanche 20/12/2026. Seul le 1er janvier est férié (liste de la plateforme, à valider).
            # lun 21 = 1, mar 22 = 2, mer 23 = 3, jeu 24 = 4, ven 25 = 5, lun 28 = 6, mar 29 = 7, mer 30 = 8,
            # jeu 31 = 9 ; ven 1er/01 férié ; sam 2 et dim 3 exclus ; lun 4 = 10, mar 5 = 11, mer 6 = 12,
            # jeu 7 = 13, ven 8 = 14, lun 11 = 15. Attendu à la main : 11/01/2027.
            "15 jours ouvrables depuis un dimanche, Jour de l'an férié", date(2026, 12, 20), 15, "working", "after",
            {date(2027, 1, 1): "Jour de l'an (" + SCENARIO + ")"}, date(2027, 1, 11),
            id="ouvrables-15-jour-de-l-an"),
        pytest.param(
            # Déclencheur vendredi 27/11/2026. sam 28 et dim 29 exclus ; lun 30 = 1, mar 01/12 = 2.
            # Attendu à la main : 01/12/2026.
            "jours ouvrables franchissant un week-end", date(2026, 11, 27), 2, "working", "after", {},
            date(2026, 12, 1), id="ouvrables-week-end"),
        pytest.param(
            # Déclencheur lundi 02/11/2026, 90 jours calendaires, sans férié.
            # nov : 2 + 28 = 30/11 (28 jours) ; déc : 31 jours, soit 59 jours au 31/12 ; janv : 31 jours, soit 90 au 31/01.
            # Le 31/01/2027 est un dimanche : le calcul ne le reporte pas (la règle ne le dit pas).
            # Attendu à la main : 31/01/2027.
            "jours calendaires finissant un dimanche (non reporté)", date(2026, 11, 2), 90, "calendar", "after", {},
            date(2027, 1, 31), id="calendaires-dimanche"),
    ],
)
def test_calcul_des_jours_scenario_de_l_equipe(scenario, debut, n, unite, sens, feries, attendu):
    echeance, detail = calculer(debut, n, unite, sens, False, feries)
    assert echeance == attendu, f"{scenario} : attendu {attendu:%d/%m/%Y}, obtenu {echeance:%d/%m/%Y}"


def test_jour_ferie_est_reporte_dans_le_detail_du_calcul():
    """Le férié sauté est nommé : l'utilisateur voit pourquoi la date n'est pas celle qu'il attendait."""
    _, detail = calculer(date(2026, 12, 24), 3, "working", "after", False, {date(2026, 12, 25): "Noël"})
    assert {"day": "2026-12-25", "reason": "holiday: Noël"} in detail["skipped"]


# ---------------------------------------------------------------- suspension citée : signalée, date inchangée

def test_suspension_citee_non_prise_en_compte_date_inchangee(fabriquer):
    """Scénario de l'équipe, à valider par l'AFI : délai de 15 jours ouvrables depuis le dimanche 20/12/2026.

    Sans suspension, l'échéance est le 11/01/2027 (voir le scénario ci-dessus). Une suspension de 10 jours est
    CITÉE : Afif ne la calcule pas (l'AFI n'a pas fourni ses règles), la dit « non prise en compte », et garde
    l'échéance du 11/01/2027. Il ne décale rien.
    """
    afif, _ = fabriquer()
    afif.aujourd_hui = lambda: AUJOURD_HUI
    m = afif.repondre(RequeteAfif(
        message="Délai d'évaluation des offres envoyées le 20/12/2026, avec une suspension de 10 jours : quelle échéance ?")).message
    assert "échéance le 11/01/2027" in m                        # la date n'est pas décalée de 10 jours
    assert "non prise en compte" in m.lower()                   # la suspension est signalée, pas ignorée en silence
