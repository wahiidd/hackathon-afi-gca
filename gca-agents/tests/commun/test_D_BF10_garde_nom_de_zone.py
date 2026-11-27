"""B09, D-BF10 (décision Q41) : un nom de zone donné comme gouvernorat ou comme lieu de référence.

Mesure du 27/11 : « Le prix du m² à Menzel Chekir, en euros ? » donnait search_zones(governorate="Menzel Chekir"),
refusé par la plateforme (« unknown governorate »), puis une question au visiteur au lieu de la réponse. La
règle ne vaut que pour governorate : near accepte les villes, et certaines portent le nom d'une zone (Radès).
Si le visiteur a écrit le nom d'une zone de l'AFI (vue territory.public_zones, rôle afifa_ro) et que le LLM l'a
mis en gouvernorat, la garde remplace l'appel par zone_details de cette zone.
"""
from commun.llm.garde_arguments import garder_appel
from commun.llm.modeles import AppelOutil
from commun.vocabulaire import Vocabulaire, Zone

VOCABULAIRE = Vocabulaire(zones=[Zone(code="931011", noms=["MENZEL CHEKIR", "منزل شاكر"]),
                                 Zone(code="931208", noms=["Beni khalled Borj Ettoumi", "بني خلاد برج الطومي"])])


def _garder(message, arguments):
    return garder_appel(AppelOutil(nom="search_zones", arguments=arguments), visiteur=message, contexte=message,
                        langue="fr", vocabulaire=VOCABULAIRE)


def test_un_nom_de_zone_donne_comme_gouvernorat_devient_le_detail_de_la_zone():
    appel, notes = _garder("Le prix du m² à Menzel Chekir, en euros ?", {"governorate": "Menzel Chekir"})
    assert (appel.nom, appel.arguments) == ("zone_details", {"code_zone": "931011"})
    assert any("zone_details" in n and "Menzel Chekir" in n for n in notes)


def test_un_nom_de_zone_en_arabe_comme_gouvernorat():
    appel, _ = _garder("كم سعر المتر في منزل شاكر؟", {"governorate": "منزل شاكر", "limit": 5})
    assert (appel.nom, appel.arguments) == ("zone_details", {"code_zone": "931011"})


def test_une_ville_qui_porte_le_nom_d_une_zone_reste_le_lieu_de_reference():
    """Mesure du 27/11 : « zones proches de Radès » ; Radès est une ville (near la connaît) et une zone."""
    vocabulaire = Vocabulaire(zones=[Zone(code="930599", noms=["Radès"])])
    appel, _ = garder_appel(AppelOutil(nom="search_zones", arguments={"near": "Radès", "limit": 5}),
                            visiteur="Quelles zones industrielles sont proches de Radès ?",
                            contexte="Quelles zones industrielles sont proches de Radès ?", langue="fr",
                            vocabulaire=vocabulaire)
    assert (appel.nom, appel.arguments) == ("search_zones", {"near": "Radès", "limit": 5})


def test_un_vrai_gouvernorat_reste_un_gouvernorat():
    appel, _ = _garder("Un terrain à Sfax", {"governorate": "Sfax"})
    assert (appel.nom, appel.arguments) == ("search_zones", {"governorate": "Sfax"})


def test_un_nom_de_zone_que_le_visiteur_n_a_pas_ecrit_reste_retire():
    appel, notes = _garder("Un terrain pas cher", {"governorate": "Menzel Chekir", "limit": 5})
    assert (appel.nom, appel.arguments) == ("search_zones", {"limit": 5})
    assert any("retiré" in n for n in notes)


def test_sans_les_zones_dans_le_vocabulaire_rien_ne_change():
    appel, _ = garder_appel(AppelOutil(nom="search_zones", arguments={"governorate": "Menzel Chekir"}),
                            visiteur="Menzel Chekir", contexte="Menzel Chekir", langue="fr", vocabulaire=None)
    assert appel.nom == "search_zones"
