"""D-BF23, décision Q58 : les fiches des services (donnees/afifa/services_afi.yaml) ne vieillissent pas en silence.

Relit les fiches kb_qa de la plateforme avec le rôle en lecture seule afifa_ro et vérifie, pour chaque service :
- la fiche existe et est active ; sa date de mise à jour est celle écrite dans le YAML (sinon : relire la fiche) ;
- chaque chiffre déclaré (frais, délai, pourcentage) se lit dans le texte de sa fiche, avec son unité.
"""
import re

import pytest

from afifa.services import charger_catalogue
from commun.config import charger_config

pytestmark = pytest.mark.plateforme
MOTS_UNITE = {"DT": r"DT", "jours": r"jours", "ans": r"ans", "%": r"%"}


@pytest.fixture(scope="module")
def fiches():
    psycopg = pytest.importorskip("psycopg")
    config = charger_config()
    base, secret = config.services.base, config.secrets.afifa_ro_password
    if secret is None:
        pytest.skip("mot de passe afifa_ro absent (.env)")
    try:
        connexion = psycopg.connect(host=base.hote, port=base.port, dbname=base.nom, user="afifa_ro",
                                    password=secret.get_secret_value(), connect_timeout=5)
    except psycopg.OperationalError as e:
        pytest.skip(f"base de la plateforme injoignable : {e}")
    with connexion:
        lignes = connexion.execute("SELECT id, answer, active, updated_at FROM knowledge.kb_qa "
                                   "WHERE id BETWEEN 12 AND 25").fetchall()
    return {i: (texte, actif, maj) for i, texte, actif, maj in lignes}


def test_les_fiches_existent_et_sont_a_jour(fiches):
    catalogue = charger_catalogue()
    for s in catalogue.services:
        for n in s.fiches:
            texte, actif, maj = fiches[n]
            assert actif, f"fiche {n} désactivée"
            assert maj.date() == catalogue.source.mise_a_jour, f"fiche {n} modifiée le {maj:%d/%m/%Y} : à relire"


def test_chaque_chiffre_se_lit_dans_sa_fiche(fiches):
    for s in charger_catalogue().services:
        for nom, c in s.chiffres.items():
            texte = fiches[c.fiche][0]
            valeur = f"{c.valeur:g}"
            assert re.search(rf"(?<!\d){valeur}\s*{MOTS_UNITE[c.unite]}", texte), \
                f"{s.code}.{nom} = {valeur} {c.unite} absent de la fiche {c.fiche}"
