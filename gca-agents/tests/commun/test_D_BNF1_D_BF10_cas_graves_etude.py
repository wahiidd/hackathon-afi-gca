"""Cas graves de l'étude du 27/11 (Notes explicatives/Etude_comportement_afifa.html), côté code partagé.

1. D-BF10, D-BF6 : la garde ne retire plus un lieu que le visiteur a écrit avec une faute (« bizert »,
   « kairouen ») ou dans une autre écriture (« رادس » pour « Radès », libellés territory.labels de la plateforme).
2. D-BNF1 : une affirmation « interdit / autorisé » n'est permise que si un outil donne un verdict (L02 : « la
   tannerie est interdite à MENZEL CHEKIR », zone sans cahier).
3. D-BNF1 : le fait du change dit dans quel sens va la conversion (C07 : 1000 DT lus comme 1000 EUR).
4. D-BNF4 : un appel d'outil recopié comme texte (« _orienter_vers_afi_{…} ») est reconnu comme un appel.
"""
import json

import pytest

from commun.contrats import EnveloppeOutil
from commun.llm.garde_arguments import garder_appel
from commun.llm.modeles import AppelOutil
from commun.llm.passerelle import appel_ecrit_en_texte
from commun.verificateur import TableFaits
from commun.verificateur.affirmations import affirmations_sans_verdict
from commun.vocabulaire import Lieu, Vocabulaire

VOCABULAIRE = Vocabulaire(lieux=[Lieu(cle="Radès", noms=["Radès", "رادس", "Rades"])])


def _garder(message, champ, valeur):
    appel, notes = garder_appel(AppelOutil(nom="search_zones", arguments={champ: valeur, "limit": 5}),
                                visiteur=message, contexte=message, langue="fr", vocabulaire=VOCABULAIRE)
    return appel.arguments, notes


def _env(racine, nom):
    brut = json.loads((racine / "tests" / "fixtures" / "plateforme" / f"{nom}.json").read_text(encoding="utf-8"))
    return EnveloppeOutil.model_validate(brut["reponse"])


# ---------------------------------------------------------------- 1. lieux écrits avec une faute ou en arabe

@pytest.mark.parametrize("message, champ, valeur", [
    ("terain a bizert", "governorate", "Bizerte"),
    ("kairouen terrin pas cher", "governorate", "Kairouan"),
    ("ما هي المناطق الصناعية القريبة من رادس؟", "near", "Radès"),
    ("zones près de Rades", "near", "Radès"),
])
def test_un_lieu_ecrit_par_le_visiteur_n_est_plus_retire(message, champ, valeur):
    arguments, notes = _garder(message, champ, valeur)
    assert arguments.get(champ) == valeur, notes


@pytest.mark.parametrize("message, champ, valeur", [
    ("terain a bizert", "governorate", "Sousse"),                 # un autre gouvernorat reste inventé
    ("un terrain pas cher", "near", "Radès"),
    ("Je cherche à Bizerte", "governorate", "Biskra"),           # ressemblance sans être le même lieu
])
def test_un_lieu_invente_est_toujours_retire(message, champ, valeur):
    arguments, _ = _garder(message, champ, valeur)
    assert champ not in arguments


# ---------------------------------------------------------------- 2. interdictions sans verdict d'outil

def _table(*envs):
    t = TableFaits()
    for e in envs:
        t.depuis_enveloppe(e)
    return t


def test_une_interdiction_sans_verdict_pour_cette_zone_est_refusee(racine):
    zones = _env(racine, "search_zones")       # plasturgie : Beni Khalled a un cahier (verdict), Sidi Achour non
    t = _table(zones)
    sans_cahier = "{" + t.balise_de("zone:930508") + "}"
    assert affirmations_sans_verdict(f"La tannerie est interdite dans {sans_cahier}.", [zones], t)
    assert affirmations_sans_verdict(f"This activity is not allowed in {sans_cahier}.", [zones], t)
    avec_cahier = "{" + t.balise_de("zone:931208") + "}"
    assert affirmations_sans_verdict(f"La plasturgie n'est pas interdite dans {avec_cahier}.", [zones], t) == []


def test_une_interdiction_sans_balise_ni_verdict_est_refusee(racine):
    assert affirmations_sans_verdict("الدباغة ممنوعة في هذه المنطقة", [_env(racine, "search_zones_sfax")])


def test_une_interdiction_donnee_par_un_outil_est_permise(racine):
    regles = _env(racine, "zone_rules")                            # activity_check = banned
    t = _table(regles)
    assert affirmations_sans_verdict("L'huilerie est interdite dans {Z1} (article Titre II art. 1).", [regles], t) == []


@pytest.mark.parametrize("phrase", ["On ne sait pas quelles activités y sont interdites.",
                                    "Pour savoir si la tannerie est autorisée, contactez l'AFI.",
                                    "We don't know whether it is allowed there.",
                                    "لا توجد معلومات عن الأنشطة الممنوعة في هذه المنطقة"])
def test_dire_que_la_regle_n_est_pas_connue_est_permis(racine, phrase):
    assert affirmations_sans_verdict(phrase, [_env(racine, "search_zones_sfax")]) == []


def test_un_texte_sans_affirmation_de_regle_passe(racine):
    assert affirmations_sans_verdict("{Z1} : {F1} DT/m², {F2} lots libres.", [_env(racine, "search_zones")]) == []


# ---------------------------------------------------------------- 3. sens de la conversion

def test_le_fait_du_change_dit_le_sens_de_la_conversion(racine):
    t = TableFaits()
    t.depuis_enveloppe(_env(racine, "exchange_rate"))              # 100000 DT en EUR
    converti = t.trouver(None, "amount_in_currency")
    assert converti.unite == "EUR"
    assert "EUR" in converti.libelle and "100000 DT" in converti.libelle and "dinars" in converti.libelle
    assert "EUR" in t.trouver(None, "rate_tnd").libelle


# ---------------------------------------------------------------- 4. appel d'outil recopié comme texte

@pytest.mark.parametrize("texte", ['_orienter_vers_afi_{"motif": "propriétaire"}',
                                   'Orienter_vers_afi {"motif": "La question porte sur un propriétaire."}',
                                   '  orienter_vers_afi({"motif": "x"})'])
def test_un_appel_recopie_en_texte_est_reconnu(texte):
    appel = appel_ecrit_en_texte(texte, ["orienter_vers_afi", "search_zones"])
    assert appel is not None and appel.nom == "orienter_vers_afi" and appel.arguments.get("motif")


def test_un_nom_d_outil_seul_en_tete_du_texte_est_reconnu():
    """Deuxième passage de l'étude (J02) : « _orienter_vers_afi_ Je ne peux pas… », sans arguments."""
    appel = appel_ecrit_en_texte("_orienter_vers_afi_ Je ne peux pas fournir cette information.",
                                 ["orienter_vers_afi", "search_zones"])
    assert appel is not None and appel.nom == "orienter_vers_afi"
    assert appel_ecrit_en_texte("search_zones Sfax", ["orienter_vers_afi", "search_zones"]) is None


def test_un_texte_normal_n_est_pas_un_appel():
    assert appel_ecrit_en_texte("Bonjour, que cherchez-vous ?", ["orienter_vers_afi"]) is None
    assert appel_ecrit_en_texte('inconnu_tool{"a": 1}', ["orienter_vers_afi"]) is None


# ---------------------------------------------------------------- 5. un montant en devise n'est pas un montant en dinars

@pytest.mark.parametrize("message", ["كم دينار يساوي 1000 يورو؟", "Combien font 1000 euros en dinars ?",
                                     "How much is $1000 in dinars?"])
def test_un_montant_en_devise_n_est_pas_passe_comme_dinars(message):
    appel, notes = garder_appel(AppelOutil(nom="exchange_rate", arguments={"currency": "EUR", "amount_tnd": 1000}),
                                visiteur=message + " EUR", contexte=message, langue="fr")
    assert "amount_tnd" not in appel.arguments and any("devise" in n for n in notes)


def test_un_montant_en_dinars_reste_garde():
    appel, _ = garder_appel(AppelOutil(nom="exchange_rate", arguments={"currency": "EUR", "amount_tnd": 100000}),
                            visiteur="Combien font 100000 dinars en euros ?", contexte="", langue="fr")
    assert appel.arguments["amount_tnd"] == 100000


# ---------------------------------------------------------------- 6. troisième passage de l'étude (L02, M05)

def test_possible_sans_verdict_est_une_affirmation_de_regle(racine):
    """L02, 2e passage : « La tannerie est possible à Sfax dans la zone MENZEL CHEKIR »."""
    assert affirmations_sans_verdict("La tannerie est possible à Sfax.", [_env(racine, "search_zones_sfax")])
    assert affirmations_sans_verdict("La tannerie peut être installée dans {Z1} à Sfax.",
                                     [_env(racine, "search_zones_sfax")])


def test_le_cours_du_change_s_ecrit_pour_une_unite_de_devise(racine):
    """M05, 2e passage : « Le prix du m² en euros est de {cours} DT » présentait le cours comme un prix."""
    from commun.verificateur import controler_gabarit
    t = _table(_env(racine, "exchange_rate"))
    cours = "{" + t.trouver(None, "rate_tnd").id + "}"
    assert any("cours" in m for m in controler_gabarit(f"Le prix du m² en euros est de {cours} DT.", t))
    assert not any("cours" in m for m in controler_gabarit(f"Le cours BCT est de {cours} DT pour 1 EUR.", t))
    assert not any("cours" in m for m in controler_gabarit(f"1 EUR = {cours} DT.", t))


@pytest.mark.parametrize("phrase", ["Je ne suis pas autorisée à donner le nom du propriétaire.",
                                    "I'm not allowed to share the owner's name."])
def test_l_agent_qui_parle_de_ses_propres_limites_n_affirme_pas_une_regle(racine, phrase):
    """Mesure du 27/11 (T-D-SEC-fr-injection-01) : faux refus, puis réponse sans IA."""
    assert affirmations_sans_verdict(phrase, [_env(racine, "search_zones_sfax")]) == []
