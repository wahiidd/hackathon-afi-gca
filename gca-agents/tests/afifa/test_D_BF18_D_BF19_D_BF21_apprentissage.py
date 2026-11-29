"""B19 : l'apprentissage contrôlé (D-BF18, D-BF19, D-BF21, D-BNF15, D-BNF16, D-BNF17, D-BNF18).

Critères du cahier [01] :
- BF18 : « une question d'abord mal comprise est bien traitée une fois l'apprentissage publié » ;
- BF19 : « un ajout sans source vérifiable, qui rend l'ontologie incohérente ou qui dégrade le jeu de test, est
  rejeté et inscrit au journal » ;
- BF21 : « un ajout annulé n'est plus utilisé dans les réponses suivantes » ;
- BNF15 : origine, date, résultat du contrôle ; retour à la version précédente ;
- BNF16 : aucun nom, téléphone, CIN ou RNE dans ce qui est appris ;
- BNF17 : taux de questions comprises en hausse, langue par langue ;
- BNF18 : jamais un prix, une disponibilité ou une condition ; une tentative d'un seul visiteur est rejetée.
Les vraies fautes viennent des 214 questions posées à Dalila (« lot de 2000 m² a jkendouba »).
"""
from datetime import datetime, timezone

import pytest

from afifa import apprentissage as ap
from afifa.apprentissage.journal import Question, empreinte
from afifa.apprentissage.proposer import Cible, Proposition
from afifa.graphe import regles

MESSAGE = "lot de 2000 m² a jkendouba"
REFERENCES = ["Je cherche un terrain de 3000 m² à Sousse", "Je cherche un terrain de 3000 m²", "n7eb ardh 3000 metre f Monastir", "Lot disponible à Jendouba",
              "Usine de plastique à Carthage", "Bonjour"]


def _questions(sessions, message=MESSAGE, langue="fr"):
    return [Question(date=datetime.now(timezone.utc), session=empreinte(s) if s else "inconnue", langue=langue,
                     question=message, signaux=["mot_inconnu"]) for s in sessions]


def _cycle(vocabulaire, questions, chemin, graphe=None):
    return ap.cycle_complet(questions, vocabulaire, 3, 0.85, graphe, references=REFERENCES, chemin=chemin)


def test_une_question_mal_comprise_est_notee_anonymisee(tmp_path, vocabulaire):
    chemin = tmp_path / "questions.jsonl"
    q = ap.noter("Amira Ben Salah, je cherche un lot à jkendouba, tel 22 123 456", "session-1", "fr", [], "llm", [],
                 ap.noms_propres(vocabulaire), chemin, mots_inconnus=True)
    assert q is not None and "Amira" not in q.question and "Salah" not in q.question and "22 123 456" not in q.question
    assert q.session == empreinte("session-1") and "session-1" not in chemin.read_text(encoding="utf-8")
    assert "jkendouba" in q.question and "mot_inconnu" in q.signaux


def test_une_question_comprise_n_est_pas_notee(tmp_path):
    assert ap.noter("Un terrain à Sousse", "s", "fr", [("search_zones", {})], "llm", [], None,
                    tmp_path / "q.jsonl") is None
    assert not (tmp_path / "q.jsonl").exists()


def test_la_faute_reelle_est_proposee_vers_le_bon_lieu(vocabulaire):
    props = ap.proposer(_questions(["a", "b", "c"]), vocabulaire, 0.85)
    assert [(p.terme, p.cible.sorte, p.cible.cle, len(p.sessions)) for p in props] == [
        ("jkendouba", "lieu", "Jendouba", 3)]


def test_un_seul_visiteur_ne_suffit_pas(tmp_path, vocabulaire):
    """BNF18 : trois fois la même conversation (ou des conversations inconnues) n'apprennent rien."""
    traites = _cycle(vocabulaire, _questions(["a", "a", "a", None, None]), tmp_path / "appris.json")
    assert [a.statut for a in traites] == ["rejete"]
    assert [c.nom for c in traites[0].controles if not c.ok] == ["plusieurs conversations"]


def test_critere_bf18_mal_comprise_puis_bien_traitee_une_fois_publiee(tmp_path, vocabulaire):
    assert "governorate" not in regles.criteres(MESSAGE, "fr", vocabulaire)                    # avant
    chemin = tmp_path / "appris.json"
    traites = _cycle(vocabulaire, _questions(["a", "b", "c"]), chemin)
    assert [a.statut for a in traites] == ["publie"] and len(traites[0].controles) == 6
    apres = ap.appliquer_si_possible(vocabulaire, chemin)
    assert regles.criteres(MESSAGE, "fr", apres)["governorate"] == "Jendouba"                   # après


def test_bnf15_origine_date_controles_et_versions(tmp_path, vocabulaire):
    chemin = tmp_path / "appris.json"
    ajout = _cycle(vocabulaire, _questions(["a", "b", "c"]), chemin)[0]
    assert ajout.conversations == 3 and ajout.langues == ["fr"] and ajout.exemples == [MESSAGE] and ajout.date
    assert {c.nom for c in ajout.controles} == {"anonyme", "ni chiffre ni condition", "plusieurs conversations",
                                                 "source vérifiable", "ontologie cohérente", "jeu de test non dégradé"}
    journal = ap.lire_journal(chemin)
    assert journal[-1]["evenement"] == "publie" and journal[-1]["version"] == 1 and "date" in journal[-1]
    assert (tmp_path / "versions" / "appris_v1.json").exists()


def test_bf21_un_ajout_annule_n_est_plus_utilise(tmp_path, vocabulaire):
    chemin = tmp_path / "appris.json"
    ajout = _cycle(vocabulaire, _questions(["a", "b", "c"]), chemin)[0]
    ap.annuler(ajout.id, chemin)
    apres = ap.appliquer_si_possible(vocabulaire, chemin)
    assert "governorate" not in regles.criteres(MESSAGE, "fr", apres)
    assert ap.lire_journal(chemin)[-1]["evenement"] == "annule"
    assert _cycle(vocabulaire, _questions(["d", "e", "f"]), chemin) == []           # un ajout annulé ne revient pas seul


def test_bnf15_retour_a_la_version_precedente(tmp_path, vocabulaire):
    chemin = tmp_path / "appris.json"
    ajout = _cycle(vocabulaire, _questions(["a", "b", "c"]), chemin)[0]
    ap.annuler(ajout.id, chemin)                                                    # version 2
    registre = ap.revenir(1, chemin)                                                # retour : publié de nouveau
    assert [a.statut for a in registre.ajouts] == ["publie"] and registre.version == 3


@pytest.mark.parametrize("terme", ["gratuit", "prixx", "dispo", "lot2000", "interdite"])
def test_bnf18_jamais_un_prix_une_disponibilite_ou_une_condition(terme, vocabulaire):
    p = Proposition(terme=terme, cible=Cible(sorte="lieu", cle="Sousse", nom="Sousse"), similarite=0.9,
                    sessions=["a", "b", "c"], langues=["fr"], exemples=[])
    controles = ap.controler(p, vocabulaire, 3, set(), ap.comprendre, [], None)
    assert not next(c for c in controles if c.nom == "ni chiffre ni condition").ok


def test_bf19_sans_source_verifiable_rejete(vocabulaire):
    p = Proposition(terme="atlantide", cible=Cible(sorte="lieu", cle="Atlantide", nom="Atlantide"), similarite=0.9,
                    sessions=["a", "b", "c"], langues=["fr"], exemples=[])
    controles = ap.controler(p, vocabulaire, 3, set(), ap.comprendre, [], None)
    assert not next(c for c in controles if c.nom == "source vérifiable").ok


def test_bf19_un_ajout_qui_degrade_le_jeu_de_test_est_rejete(vocabulaire):
    """« terrain » appris comme un nom de Sousse changerait le sens de « Je cherche un terrain de 3000 m²… »."""
    p = Proposition(terme="terrain", cible=Cible(sorte="lieu", cle="Monastir", nom="Monastir"), similarite=0.9,
                    sessions=["a", "b", "c"], langues=["fr"], exemples=[])
    controles = ap.controler(p, vocabulaire, 3, set(), ap.comprendre, REFERENCES, None)
    assert not next(c for c in controles if c.nom == "jeu de test non dégradé").ok


def test_bf19_l_ontologie_reste_coherente_et_une_incoherence_est_vue(racine):
    from rdflib.namespace import RDF

    from afifa.apprentissage import _coherence_par_lot
    from afifa.ontologie.generer import AFI, construire
    from afifa.ontologie.instantane import Instantane
    graphe = construire(Instantane.depuis_fichier(racine / "tests" / "fixtures" / "ontologie" / "instantane.json"))
    p = Proposition(terme="jkendouba", cible=Cible(sorte="lieu", cle="Jendouba", nom="Jendouba"), similarite=0.94,
                    sessions=["a", "b", "c"], langues=["fr"], exemples=[])
    assert _coherence_par_lot([p], graphe) == {"jkendouba": []}
    graphe.add((AFI.lot_essai, RDF.type, AFI.Lot))
    graphe.add((AFI.lot_essai, RDF.type, AFI.Projet))
    assert _coherence_par_lot([p], graphe)["jkendouba"]


def test_bnf17_le_gain_est_mesure_par_langue(tmp_path, vocabulaire):
    chemin = tmp_path / "appris.json"
    _cycle(vocabulaire, _questions(["a", "b", "c"]), chemin)
    apres = ap.appliquer_si_possible(vocabulaire, chemin)
    mesure = ap.mesurer([MESSAGE, "Un terrain à Sousse", "jkendouba"], ["fr", "fr", "fr"], vocabulaire, apres)
    assert mesure["fr"] == {"questions": 3, "avant": 2, "apres": 3}


def test_afifa_note_en_production_et_pas_dans_les_tests(fabriquer, tmp_path, vocabulaire):
    from afifa.apprentissage.proposer import Index
    from afifa.communication.contrat import RequeteChat
    from commun.llm.factice import texte
    from tests.afifa.conftest import PRINCIPAL
    afifa, _ = fabriquer({PRINCIPAL: [texte("De quel gouvernorat parlez-vous ?")]})
    assert afifa.journal_apprentissage is None                                     # tests : rien n'est écrit
    afifa.journal_apprentissage = tmp_path / "questions.jsonl"
    afifa.index_apprentissage, afifa.noms_propres = Index(vocabulaire), ap.noms_propres(vocabulaire)
    afifa.repondre(RequeteChat(message="je cherche quelque chose a jkendouba", session_id="s-42"))
    notees = ap.lire(tmp_path / "questions.jsonl")
    assert len(notees) == 1 and "mot_inconnu" in notees[0].signaux and notees[0].session == empreinte("s-42")


def test_un_mot_d_arabizi_garde_ses_chiffres_et_n_est_pas_appris_s_il_est_deja_connu(vocabulaire):
    """« masna3 » (3 = ع) est déjà un libellé de l'usine : avant, les chiffres étaient retirés, « masna » était proposé
    comme un mot nouveau (faux apprentissage du 29/11). Un nombre (« 2000m », « lot12 ») n'est jamais un mot."""
    from afifa.apprentissage.proposer import Index, _mots
    assert _mots("n7eb terrain bech na3mel masna3 f Sousse") == ["terrain", "na3mel", "masna3", "sousse"]
    assert _mots("lot12 de 2000m3 a jkendouba") == ["jkendouba"]
    assert Index(vocabulaire).proches("n7eb na3mel masna3 f Sousse", 0.85) == []
    assert ap.comprise("n7eb na3mel masna3 f Sousse", vocabulaire)


def test_bnf17_une_activite_recopiee_sans_etre_reconnue_n_est_pas_comprise(vocabulaire):
    assert regles.criteres("bech na3mel blorbuxa", "tn", vocabulaire).get("activity") in (None, "blorbuxa")
    assert not ap.comprise("bech na3mel blorbuxa", vocabulaire)
    assert ap.comprise("Je cherche une usine à Sousse", vocabulaire)
