"""D-BNF1 : tout chiffre vient des données de l'AFI ; la reformulation ne les modifie pas (100 % sur le jeu de test).

Critère de B03 (plan.md) : une réponse avec un chiffre inventé est rejetée, qu'il soit écrit en chiffres latins,
en chiffres arabes orientaux ou en lettres. Règles 1 et 2 de CLAUDE.md : un chiffre n'est permis que s'il est
un Fait déclaré (tiré d'un outil) ou un nombre du message du visiteur ; les notes des outils sont transmises.
"""
import json

import pytest

from commun.contrats import MENTION_A_VERIFIER, Citation, EnveloppeOutil, ReponseAgent
from commun.verificateur import GabaritInvalide, TableFaits, remplir, verifier


def _enveloppe(racine, nom) -> EnveloppeOutil:
    brut = json.loads((racine / "tests" / "fixtures" / "plateforme" / f"{nom}.json").read_text(encoding="utf-8"))
    return EnveloppeOutil.model_validate(brut["reponse"]).model_copy(update={"appel_id": f"appel-{nom}"})


@pytest.fixture
def zones(racine):
    return _enveloppe(racine, "search_zones")


@pytest.fixture
def table(zones):
    """F1 = 100 DT/m², F2 = 19 lots libres, F3 = 12 530 m², F4 = 36,4 km, F5 = 2 zones (dérivé)."""
    t = TableFaits()
    t.ajouter(zones, "zones[0].price_m2", "prix du m² à Béni Khalled", unite="DT/m²")
    t.ajouter(zones, "zones[0].lots_available", "lots libres à Béni Khalled")
    t.ajouter(zones, "zones[0].largest_available_m2", "plus grand lot libre", unite="m²")
    t.ajouter(zones, "zones[0].distance_km", "distance depuis Carthage", unite="km")
    t.deriver(zones, 2, "nombre de zones proposées", chemin="len(zones)")
    return t


def _reponse(texte, table, zones, **autres):
    return ReponseAgent(texte=texte, faits=table.faits, notes=autres.pop("notes", zones.notes), source="llm",
                        citations=autres.pop("citations", []), **autres)


def _verifier(texte, table, zones, message="Je cherche un terrain près de Carthage", langue="fr", **options):
    return verifier(_reponse(texte, table, zones, **{k: options.pop(k) for k in ("notes", "citations")
                                                     if k in options}),
                    enveloppes=[zones], message_visiteur=message, langue=langue, **options)


# ---------------------------------------------------------------- la table des faits et les gabarits

def test_un_fait_garde_sa_source_sa_date_et_son_chemin(table, zones):
    f1 = table.faits[0]
    assert (f1.id, f1.valeur, f1.unite) == ("F1", 100, "DT/m²")
    assert f1.chemin == "zones[0].price_m2" and f1.appel_id == "appel-search_zones"
    assert f1.source_id == "afi_dump" and f1.date == zones.sources[0].data_as_of


def test_un_chemin_qui_n_existe_pas_est_refuse(zones):
    with pytest.raises(GabaritInvalide):
        TableFaits().ajouter(zones, "zones[9].price_m2", "prix")


def test_la_table_presente_les_faits_au_llm_par_etiquettes(table):
    texte = table.pour_llm()
    assert "{F1}" in texte and "prix du m² à Béni Khalled" in texte


@pytest.mark.parametrize("langue, attendu", [
    ("fr", "Prix : 100 DT/m², plus grand lot : 12 530 m², à 36,4 km."),
    ("en", "Prix : 100 DT/m², plus grand lot : 12,530 m², à 36.4 km."),
    ("de", "Prix : 100 DT/m², plus grand lot : 12.530 m², à 36,4 km."),
])
def test_les_etiquettes_sont_remplies_selon_la_langue(table, langue, attendu):
    gabarit = "Prix : {F1} DT/m², plus grand lot : {F3} m², à {F4} km."
    assert remplir(gabarit, table, langue) == attendu


def test_une_etiquette_inconnue_est_refusee(table):
    with pytest.raises(GabaritInvalide, match="F9"):
        remplir("Prix : {F9} DT/m²", table, "fr")


# ---------------------------------------------------------------- les chiffres acceptés

def test_une_reponse_faite_de_faits_passe(table, zones):
    texte = remplir("{F5} zones : Béni Khalled à {F1} DT/m², {F2} lots libres, jusqu'à {F3} m², à {F4} km.",
                    table, "fr")
    v = _verifier(texte, table, zones)
    assert v.ok, v.motifs
    assert v.chiffres_controles == 5


def test_le_nombre_du_visiteur_peut_etre_repris(table, zones):
    v = _verifier("Pour vos 3 000 m², Béni Khalled a un lot de 12 530 m².", table, zones,
                  message="Je cherche 3000 m2 près de Carthage")
    assert v.ok, v.motifs


def test_un_nombre_colle_a_son_unite_est_controle(table, zones):
    assert not _verifier("Un lot de 5000m2 est libre.", table, zones).ok
    assert _verifier("Un lot de 12530m² est libre.", table, zones).ok


def test_un_nombre_colle_a_un_mot_quelconque_est_controle(table, zones):
    """Seul un chiffre isolé de l'arabizi (« 3andi ») est un mot ; « 3000dinars » reste un nombre."""
    assert not _verifier("Un budget de 3000dinars suffit.", table, zones).ok


def test_les_ordinaux_ne_sont_pas_des_chiffres_de_donnees(table, zones):
    assert _verifier("Le 1er lot et la 2ème zone : 100 DT/m².", table, zones).ok


def test_les_chiffres_arabes_orientaux_sont_lus(table, zones):
    assert _verifier("السعر ١٠٠ دينار للمتر المربع", table, zones, langue="ar").ok


@pytest.mark.parametrize("texte", ["Il y a deux zones.", "Il y a 2 zones."])
def test_un_nombre_en_lettres_qui_est_un_fait_passe(table, zones, texte):
    assert _verifier(texte, table, zones).ok


def test_l_arabizi_n_est_pas_pris_pour_des_chiffres(table, zones):
    texte = "Famma 2 zones, 9rib mel port. 3awed jarreb ba3d chwaya, n7eb n3awnek."
    assert _verifier(texte, table, zones, langue="tn").ok


def test_les_balises_ne_comptent_pas_comme_des_chiffres(table, zones):
    assert _verifier("Voyez [[ZONE:931208:Béni Khalled]] à 100 DT/m².", table, zones).ok


# ---------------------------------------------------------------- les chiffres inventés, refusés

@pytest.mark.parametrize("texte", [
    "Béni Khalled est à 90 DT/m².",                    # chiffres latins
    "السعر ٩٠ دينار للمتر المربع",                      # chiffres arabes orientaux
    "Le lot fait trois mille mètres carrés.",          # en lettres
    "Il y a vingt lots libres.",                       # en lettres, une seule unité
    "Le prix a baissé de 15 %.",                       # pourcentage
    "La zone ouvre le 12/03/2027.",                    # date
])
def test_un_chiffre_invente_est_rejete(table, zones, texte):
    v = _verifier(texte, table, zones, langue="ar" if "السعر" in texte else "fr")
    assert not v.ok
    assert v.chiffres_rejetes


def test_un_chiffre_des_donnees_non_declare_comme_fait_est_rejete(table, zones):
    """120 DT/m² est bien dans les données (2e zone), mais pas dans la table : il pourrait être mal attribué."""
    assert not _verifier("Béni Khalled est à 120 DT/m².", table, zones).ok


# ---------------------------------------------------------------- balises, notes, mentions, promesses

@pytest.mark.parametrize("texte", [
    "Voyez [[ZONE:999999:Zone inventée]].",            # identifiant absent des résultats
    "Voyez [[LOT:42:Lot 42]].",
    "Voyez [[TRUC:931208]].",                          # type de balise inconnu
    "Voyez [[ZONE:931208:Béni Khalled.",               # balise non fermée
])
def test_une_balise_invalide_est_rejetee(table, zones, texte):
    v = _verifier(texte, table, zones)
    assert not v.ok and v.balises_rejetees


def test_les_balises_de_choix_sont_libres(table, zones):
    assert _verifier("Voulez-vous la liste des pièces ? [[CHOIX:Oui]] [[CHOIX:Non merci]]", table, zones).ok


def test_les_notes_des_outils_doivent_etre_transmises(table, zones):
    v = _verifier("Béni Khalled est à 100 DT/m².", table, zones, notes=zones.notes[:1])
    assert not v.ok and any("note" in m for m in v.motifs)


def test_une_source_non_verifiee_exige_la_mention(table, zones):
    citation = Citation(citation="Cahier des charges de la zone Béni Khalled (2017), art. 2, p. 34",
                        verifie=False, origine="passage:491")
    assert not _verifier("Béni Khalled est à 100 DT/m².", table, zones, citations=[citation]).ok
    assert _verifier(f"Béni Khalled est à 100 DT/m² ({MENTION_A_VERIFIER}).", table, zones,
                     citations=[citation]).ok


@pytest.mark.parametrize("texte", ["Je vous garantis ce prix de 100 DT/m².", "Ce lot est réservé pour vous.",
                                   "This price is guaranteed."])
def test_une_promesse_est_rejetee(table, zones, texte):
    """Règle 3 de CLAUDE.md : on ne promet jamais un prix ni une attribution."""
    assert not _verifier(texte, table, zones, langue="en" if "This" in texte else "fr").ok


# ---------------------------------------------------------------- autres outils : dates, fractions, pourcentages

def test_dates_fractions_et_pourcentages_d_afif(racine):
    penalite = _enveloppe(racine, "late_penalty")
    delais = _enveloppe(racine, "tender_deadlines")
    t = TableFaits()
    t.ajouter(penalite, "penalty_tnd", "pénalité plafonnée", unite="DT")
    t.ajouter(penalite, "rule.params.cap_pct", "plafond", unite="%")
    t.ajouter(penalite, "inputs.days_late", "jours de retard")
    t.ajouter(penalite, "inputs.daily_rate", "taux journalier")
    t.ajouter(delais, "[0].j120", "fin de validité des offres (J120)")
    texte = remplir("Pénalité : {F1} DT pour {F3} jours, taux {F4}, plafond {F2} %. Offres valables jusqu'au {F5}.",
                    t, "fr")
    assert texte == "Pénalité : 5 000 DT pour 80 jours, taux 0,001, plafond 5 %. Offres valables jusqu'au 17/09/2026."
    reponse = ReponseAgent(texte=texte + " Taux : 1/1000.", faits=t.faits, notes=penalite.notes + delais.notes,
                           source="llm")
    v = verifier(reponse, enveloppes=[penalite, delais], message_visiteur="", langue="fr")
    assert v.ok, v.motifs
    faux = reponse.model_copy(update={"texte": "Offres valables jusqu'au 18/09/2026, plafond 6 %."})
    assert not verifier(faux, enveloppes=[penalite, delais], message_visiteur="", langue="fr").ok


# ---------------------------------------------------------------- arabizi : chiffres collés aux lettres (D-BF3)

@pytest.mark.parametrize("langue", ["tn", "dz", "ly"])
@pytest.mark.parametrize("texte, attendu", [("arb3a hectares", 4), ("3achra", 10), ("tes3a", 9), ("sab3a", 7)])
def test_un_nombre_arabizi_avec_un_chiffre_est_lu(langue, texte, attendu):
    from commun.llm.garde_arguments import nombres_dits
    from commun.verificateur.chiffres import lire_chiffres

    assert {v for n in lire_chiffres(texte, langue) for v in n.valeurs} == {attendu}
    assert attendu in nombres_dits(texte, langue)


@pytest.mark.parametrize("langue", ["tn", "dz", "ly"])
@pytest.mark.parametrize("texte", ["3andi", "9rib", "ba3d", "n7eb"])
def test_un_mot_arabizi_n_est_pas_un_nombre(langue, texte):
    from commun.verificateur.chiffres import lire_chiffres

    assert lire_chiffres(texte, langue) == []


@pytest.mark.parametrize("langue", ["tn", "fr"])
def test_un_nombre_colle_a_une_unite_reste_un_nombre(langue):
    from commun.verificateur.chiffres import lire_chiffres

    assert [n.valeurs for n in lire_chiffres("3000m2", langue)] == [{3000}]
    assert [n.valeurs for n in lire_chiffres("12 530", langue)][0] >= {12530}
