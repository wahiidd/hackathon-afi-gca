"""Cas graves de l'étude du 27/11, côté Afifa : interdiction sans verdict, boutons qui promettent, appel recopié."""
from commun.config import charger_config
from commun.llm.factice import outils, texte

CONFIG = charger_config(env={})
PRINCIPAL = CONFIG.moteurs.llm.principal.modele
CONTACT = CONFIG.afifa.contact_afi.texte


def _requete(message):
    from afifa.communication.contrat import RequeteChat
    return RequeteChat(message=message)


def test_une_interdiction_inventee_est_refusee_puis_corrigee(fabriquer, table_attendue):
    t = table_attendue("search_zones_sfax")
    z = "{" + t.balise_de("zone:931011") + "}"
    afifa, faux = fabriquer({PRINCIPAL: [outils([("search_zones", {"governorate": "Sfax", "limit": 5})]),
                                         texte(f"La tannerie est interdite dans {z}."),
                                         texte(f"{z} n'a pas de cahier de zone : on ne sait pas si la tannerie y est possible.")]})
    reponse, tour = afifa.repondre_et_tracer(_requete("Puis-je installer une tannerie à Sfax ?"))
    assert tour.rejets and any("interdi" in m for m in tour.rejets[0])
    assert "interdite" not in reponse.message and reponse.verification.ok


def test_avec_une_activite_le_resultat_dit_quand_l_interdiction_est_inconnue(fabriquer):
    afifa, faux = fabriquer({PRINCIPAL: [outils([("search_zones", {"activity": "usine plastique", "near": "Carthage",
                                                                   "limit": 2})]), texte("Voici.")]})
    afifa.repondre(_requete("Une usine plastique près de Carthage ?"))
    resultat = [m for m in faux.requetes[1]["messages"] if m["role"] == "tool"][-1]["content"]
    assert "pas de cahier de zone pour sidi achour" in resultat.lower()


def test_sans_activite_demandee_le_resultat_ne_parle_pas_d_interdiction(fabriquer):
    """Mesure du 27/11 : la note, ajoutée à chaque recherche, poussait le modèle à parler d'interdictions."""
    afifa, faux = fabriquer({PRINCIPAL: [outils([("search_zones", {"governorate": "Sfax", "limit": 5})]),
                                         texte("Voici.")]})
    afifa.repondre(_requete("Un terrain à Sfax"))
    resultat = [m for m in faux.requetes[1]["messages"] if m["role"] == "tool"][-1]["content"]
    assert "cahier de zone" not in resultat.lower()


def test_a_une_question_de_garantie_les_boutons_oui_sont_retires(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [
        outils([("poser_question_a_choix", {"question": "Êtes-vous sûr ?",
                                            "choix": ["Oui, si le lot est libre.", "Non", "Cela dépend de la zone"]})]),
        texte("Aucune attribution n'est garantie à l'avance.")]})
    reponse, tour = afifa.repondre_et_tracer(_requete("Est-ce que je suis sûr d'obtenir un lot si je dépose demain ?"))
    assert not any(c.lower().startswith(("oui", "non")) for c in tour.choix)
    assert "[[CHOIX:Oui" not in reponse.message


def test_un_appel_recopie_en_texte_donne_le_contact(fabriquer):
    afifa, _ = fabriquer({PRINCIPAL: [texte('_orienter_vers_afi_{"motif": "propriétaire d\'un lot"}'),
                                      texte("Je ne peux pas donner cette information.")]})
    reponse = afifa.repondre(_requete("Qui est le propriétaire du lot 14 ?"))
    assert "orienter" not in reponse.message.lower() and CONTACT in reponse.message


def test_un_gouvernorat_ecrit_par_le_visiteur_et_oublie_par_le_modele_est_ajoute(fabriquer, plateforme_enregistree):
    """Étude du 27/11, C01 (3e passage) : « أبحث عن أرض صناعية في بنزرت » → search_zones sans gouvernorat, puis
    des zones de Gabès présentées « في بنزرت ». Le code complète la recherche avec le lieu écrit par le visiteur."""
    afifa, _ = fabriquer({PRINCIPAL: [outils([("search_zones", {"limit": 5})]), texte("Voici.")]})
    _, tour = afifa.repondre_et_tracer(_requete("Un terrain à Sfax"))
    recherches = [dict(r.url.params) for r in plateforme_enregistree.requetes if r.url.path == "/tools/search_zones"]
    assert recherches == [{"governorate": "Sfax", "limit": "5"}]
    assert any("ajouté par le code" in n for n in tour.notes_garde)
