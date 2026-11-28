"""D-BF23 : pour chaque service, les conditions, les pièces, les frais, le lieu de dépôt et le lien vers la source.

Critère du cahier [01] : les 8 services de la section IV.6 sont couverts ; les frais annoncés sont ceux de la source,
jamais une estimation. Les frais attendus ci-dessous sont recopiés des fiches kb_qa 18 à 23 (lues le 28/11/2026) ;
le test de dérive (test_D_BF23_fiches_source.py) les relit dans la base.
"""
import re

import pytest

from afifa.communication.contrat import RequeteChat
from afifa.services import charger_catalogue

HUIT = ["plot_acquisition", "auction", "land_status_certificate", "mortgage_certificate", "release_certificate",
        "final_deed", "leasing_sale_authorisation", "certified_copy"]
# Section IV.6 : service → fiches kb_qa
FICHES = {"plot_acquisition": [12, 13, 14, 15, 16, 17], "auction": [24, 25], "land_status_certificate": [18],
          "mortgage_certificate": [19], "release_certificate": [23], "final_deed": [20],
          "leasing_sale_authorisation": [21], "certified_copy": [22]}
# Frais écrits dans la source (None : la source ne donne aucun montant)
FRAIS = {"land_status_certificate": 50, "mortgage_certificate": 50, "release_certificate": 50, "final_deed": 150,
         "certified_copy": 15, "leasing_sale_authorisation": None, "plot_acquisition": None, "auction": None}
TITRES = {"fr": ["Conditions", "Pièces à fournir", "Frais", "Où déposer", "Source"],
          "en": ["Conditions", "Documents to provide", "Fees", "Where to apply", "Source"],
          "ar": ["الشروط", "الوثائق المطلوبة", "المعاليم", "مكان الإيداع", "المصدر"]}
URL = "https://www.afi.nat.tn/fr/nos-services/"
CATALOGUE = charger_catalogue()


def test_les_8_services_de_la_section_iv6_sont_couverts():
    assert [s.code for s in CATALOGUE.services] == HUIT
    assert {s.code: s.fiches for s in CATALOGUE.services} == FICHES


@pytest.mark.parametrize("code", HUIT)
def test_chaque_fiche_a_les_5_rubriques_dans_les_3_langues_du_contenu(code):
    s = CATALOGUE.service(code)
    for langue in ("fr", "en", "ar"):
        assert s.nom[langue] and s.conditions[langue] and s.pieces[langue] and s.frais[langue] and s.depot[langue]
        assert len(s.conditions[langue]) == len(s.conditions["fr"]) and len(s.pieces[langue]) == len(s.pieces["fr"])
    for langue in ("fr", "en", "ar", "de", "tr", "arabizi"):
        assert s.choix[langue]


@pytest.mark.parametrize("code", HUIT)
def test_aucun_chiffre_n_est_ecrit_en_clair_dans_les_fiches(code):
    """Règle 1 : tout nombre est déclaré dans `chiffres` et écrit {nom} ; chaque {nom} est déclaré."""
    s = CATALOGUE.service(code)
    textes = [t for l in ("fr", "en", "ar") for t in [*s.conditions[l], *s.pieces[l], s.frais[l], s.depot[l]]]
    for texte in textes:
        sans = re.sub(r"\{[a-z_]+\}", "", texte)
        assert not re.search(r"[0-9٠-٩]", sans), texte
        for nom in re.findall(r"\{([a-z_]+)\}", texte):
            assert nom in s.chiffres, f"{code} : {{{nom}}} non déclaré"


@pytest.mark.parametrize("code", HUIT)
def test_les_frais_sont_ceux_de_la_source(code):
    s = CATALOGUE.service(code)
    attendu = FRAIS[code]
    if attendu is None:
        assert "frais" not in s.chiffres
        assert re.search(r"non indiqu|aucun", s.frais["fr"])        # un frais absent est dit absent
    else:
        assert s.chiffres["frais"].valeur == attendu and s.chiffres["frais"].unite == "DT"
        assert "{frais}" in s.frais["fr"]
    for c in s.chiffres.values():
        assert c.fiche in s.fiches


@pytest.mark.parametrize("code", HUIT)
@pytest.mark.parametrize("langue,message_langue", [("fr", "fr"), ("en", "en"), ("ar", "ar"), ("en", "de"),
                                                   ("en", "tr"), ("fr", "tn")])
def test_la_reponse_ecrite_par_le_code_passe_le_verificateur(fabriquer, code, langue, message_langue):
    afifa, faux = fabriquer({})
    s = CATALOGUE.service(code)
    cle = "arabizi" if message_langue == "tn" else ("ar" if langue == "ar" else message_langue)
    reponse = afifa.repondre(RequeteChat(message=s.choix[cle], lang=message_langue))
    assert reponse.verification.ok, reponse.verification.rejets
    assert reponse.source == "base_connaissances"
    for titre in TITRES[langue]:
        assert titre in reponse.message, (titre, reponse.message)
    assert URL in reponse.message
    assert "23/09/2026" in reponse.message                          # date de la source
    assert all(str(n) in reponse.message for n in s.fiches)         # numéros des fiches
    if FRAIS[code] is not None:
        assert re.search(rf"\b{FRAIS[code]}\b", reponse.message)
        fait = next(f for f in reponse.faits if f.chemin == "chiffres.frais.valeur")
        assert fait.valeur == FRAIS[code] and fait.date is not None and "kb_qa" in fait.source_id
    assert any(URL == s_.url for s_ in reponse.sources)
    assert faux.requetes == []
