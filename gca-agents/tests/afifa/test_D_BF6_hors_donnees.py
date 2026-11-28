"""D-BF6 : dire clairement quand l'information manque, et orienter vers l'AFI (contact sourcé, décision Q14).

Critère du cahier [01] : question hors données → aucune invention, contact de l'AFI donné. Le contact vient de
config/afifa.yaml, avec sa source (kb_qa n° 26, site officiel de l'AFI) ; il est ajouté par le code, jamais
écrit par le LLM.
"""
from commun.config import charger_config
from commun.llm.factice import outils, texte
from commun.plateforme import ClientPlateforme

CONFIG = charger_config(env={})
PRINCIPAL = CONFIG.moteurs.llm.principal.modele
CONTACT = CONFIG.afifa.contact_afi


def _requete(message):
    from afifa.communication.contrat import RequeteChat
    return RequeteChat(message=message)


def test_le_contact_de_l_afi_est_configure_avec_sa_source():
    assert CONTACT is not None
    assert "+216 71 124 260" in CONTACT.texte and "kb_qa" in CONTACT.source


def test_une_question_hors_donnees_donne_le_contact_de_l_afi(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [
        outils([("orienter_vers_afi", {"motif": "météo : hors du domaine d'Afifa"})]),
        texte("Je ne sais pas répondre à cette question : elle sort de ce que je connais.")]})
    reponse = afifa.repondre(_requete("Quel temps fera-t-il demain à Tunis ?"))
    assert reponse.verification.ok
    assert CONTACT.texte in reponse.message
    assert any(CONTACT.source in (s.citation or "") for s in reponse.sources)
    assert "[[ZONE" not in reponse.message


def test_sans_aucun_resultat_le_contact_est_donne(fabriquer):
    # Une recherche à un seul critère, vide : rien à élargir (depuis B09, une recherche vide à plusieurs critères
    # est élargie par le code et trouve des zones ; voir test_D_BF10_D_BNF4_b09.py).
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", {"min_area_m2": 1000000, "limit": 5})]),
                                      texte("Je n'ai trouvé aucune zone qui convient.")]})
    reponse = afifa.repondre(_requete("Je cherche un terrain de 1000000 m²"))
    assert reponse.verification.ok and CONTACT.texte in reponse.message


def test_le_llm_ne_peut_pas_ecrire_un_telephone_de_lui_meme(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [outils([("orienter_vers_afi", {"motif": "hors domaine"})]),
                                      texte("Appelez le 71 000 000."), texte("Appelez le 71 000 000.")]})
    reponse = afifa.repondre(_requete("Comment vous joindre ?"))
    assert "71 000 000" not in reponse.message and CONTACT.texte in reponse.message


def test_plateforme_injoignable_aucun_chiffre_et_le_contact(fabriquer, vocabulaire):
    import httpx

    from afifa.graphe.pipeline import Afifa
    from commun.llm.factice import OllamaFactice
    from commun.llm.passerelle import Passerelle

    def coupee(requete):
        raise httpx.ConnectError("connexion refusée")
    faux = OllamaFactice({PRINCIPAL: [outils([("search_zones", {"governorate": "Sfax", "limit": 5})]),
                                      texte("Je ne peux pas vérifier les zones maintenant.")]})
    afifa = Afifa(config=CONFIG, passerelle=Passerelle(CONFIG.moteurs, transport=faux.transport()),
                  plateforme=ClientPlateforme("afifa", url="http://127.0.0.1:8800", delai_s=1,
                                              transport=httpx.MockTransport(coupee)),
                  vocabulaire=vocabulaire)
    reponse = afifa.repondre(_requete("Un terrain à Sfax"))
    assert reponse.verification.ok and CONTACT.texte in reponse.message
    assert "[[ZONE" not in reponse.message
