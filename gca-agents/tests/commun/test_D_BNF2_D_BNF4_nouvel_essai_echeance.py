"""D-BNF2, D-BNF4 (décision Q29) : nouvel essai après un rejet, échéance unique pour le tour, préchargement.

- Une rédaction rejetée par le contrôle a droit à UN nouvel essai, qui reçoit les raisons du rejet ; au second
  rejet, réponse sans IA. On ne recommence pas sur le modèle de secours : il ferait la même erreur, plus lentement.
- Toutes les étapes d'un tour partagent une seule échéance, fixée à la réception du message.
- Le modèle principal est préchargé au démarrage (le chargement à froid coûte environ 3 s).
"""
from commun.config import charger_config
from commun.llm.factice import OllamaFactice, panne, texte
from commun.llm.passerelle import Passerelle

MOTEURS = charger_config(env={}).moteurs
PRINCIPAL, SECOURS = MOTEURS.llm.principal.modele, MOTEURS.llm.secours.modele
MESSAGES = [{"role": "user", "content": "Un terrain à Sfax"}]


class Horloge:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def _passerelle(scenario, horloge=None):
    faux = OllamaFactice(scenario)
    return Passerelle(MOTEURS, transport=faux.transport(), **({"horloge": horloge} if horloge else {})), faux


def _refuse_les_chiffres(texte_):
    return ["chiffre 90 absent des faits"] if "90" in texte_ else []


def test_une_redaction_rejetee_a_un_nouvel_essai_avec_la_raison():
    passerelle, faux = _passerelle({PRINCIPAL: [texte("Le m² coûte 90 DT."), texte("Le m² coûte {F1} DT.")]})
    sortie = passerelle.generer("redaction", MESSAGES, valider=_refuse_les_chiffres)
    assert sortie.source == "llm" and sortie.texte == "Le m² coûte {F1} DT."
    assert len(faux.requetes) == 2
    assert "chiffre 90 absent des faits" in faux.requetes[1]["messages"][-1]["content"]
    assert sortie.rejets == [["chiffre 90 absent des faits"]]


def test_deux_rejets_donnent_la_reponse_sans_ia_sans_passer_par_le_secours():
    passerelle, faux = _passerelle({PRINCIPAL: [texte("90 DT.")], SECOURS: [texte("{F1} DT.")]})
    sortie = passerelle.generer("redaction", MESSAGES, valider=_refuse_les_chiffres, repli=lambda: "Réponse du code.")
    assert sortie.source == "sans_ia" and sortie.texte == "Réponse du code."
    assert faux.modeles_appeles() == [PRINCIPAL, PRINCIPAL]
    assert len(sortie.rejets) == 2


def test_un_seul_essai_si_le_premier_a_deja_ete_fait_ailleurs():
    """L'agent a déjà eu un premier gabarit (à la fin du tour d'outils) : il ne reste qu'un essai."""
    passerelle, faux = _passerelle({PRINCIPAL: [texte("90 DT.")]})
    sortie = passerelle.generer("redaction", MESSAGES, valider=_refuse_les_chiffres, essais=1)
    assert sortie.source == "sans_ia" and len(faux.requetes) == 1


def test_le_secours_redige_si_le_principal_est_en_panne():
    passerelle, _ = _passerelle({PRINCIPAL: [panne()], SECOURS: [texte("{F1} DT.")]})
    sortie = passerelle.generer("redaction", MESSAGES, valider=_refuse_les_chiffres)
    assert sortie.source == "llm_secours"


def test_l_echeance_du_tour_limite_chaque_appel():
    horloge = Horloge()
    passerelle, faux = _passerelle({PRINCIPAL: [texte("{F1}")]}, horloge)
    echeance = horloge.t + 0.5                     # il reste 0,5 s : moins que le délai minimal d'un essai
    sortie = passerelle.generer("redaction", MESSAGES, echeance=echeance, repli=lambda: "Réponse du code.")
    assert sortie.source == "sans_ia" and faux.requetes == []
    decision = passerelle.choisir_outils("agent_outils", MESSAGES, [], echeance=echeance)
    assert decision.source == "sans_ia"


def test_l_echeance_ne_depasse_jamais_le_budget():
    horloge = Horloge()
    passerelle, _ = _passerelle({PRINCIPAL: [texte("{F1}")]}, horloge)
    assert passerelle.fin_du_tour(echeance=horloge.t + 999) == horloge.t + MOTEURS.llm.budget_s
    assert passerelle.fin_du_tour(echeance=horloge.t + 3) == horloge.t + 3


def test_le_modele_principal_est_precharge():
    passerelle, faux = _passerelle({PRINCIPAL: [texte("")]})
    assert passerelle.prechauffer() is True
    assert faux.requetes[0]["model"] == PRINCIPAL and faux.chemins == ["/api/generate"]
    # même contexte que les vraies requêtes : sinon Ollama recharge le modèle à la première question
    assert faux.requetes[0]["options"]["num_ctx"] == MOTEURS.llm.principal.contexte


def test_le_prechargement_ne_leve_jamais_d_erreur():
    passerelle, _ = _passerelle({PRINCIPAL: [panne()]})
    assert passerelle.prechauffer() is False
