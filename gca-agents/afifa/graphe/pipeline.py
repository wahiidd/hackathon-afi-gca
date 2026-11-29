"""Le fil complet d'Afifa (B04, architecture.md §5) : question → outils choisis par le LLM → faits → gabarit →
contrôle → réponse sourcée.

    afifa = Afifa.depuis_config()
    reponse = afifa.repondre(RequeteChat(message="terrain 3000 m² à Sfax"))

Les nœuds, dans l'ordre :
1. entrée : longueurs vérifiées par le contrat ; une seule échéance pour tout le tour (Q29) ;
2. langue : version simple (langue.py), remplacée en B10 ;
4. agent à outils : le LLM choisit, au plus `outils_tours_max` tours (Q26) ; la garde retire les critères
   inventés (Q31) ; une erreur d'outil lui est renvoyée ; chaque résultat devient des faits étiquetés (Q30) ;
5. faits : TableFaits.depuis_enveloppe ;
6. rédaction : le dernier message du LLM est un gabarit avec les étiquettes {F1} et les balises {Z1} ;
7. contrôle : controler_gabarit (rattachement, chiffres en clair) puis verifier (D-BNF1) ; un rejet donne UN
   nouvel essai avec ses raisons, puis la réponse écrite par le code (Q29) ;
8. sortie : étiquettes remplacées, boutons de choix, contact de l'AFI ajouté par le code si besoin (D-BF6).
Sans LLM, un plan par règles appelle les outils et le code écrit la réponse (D-BNF4).
Aucune erreur ne remonte au visiteur : au pire, un message poli et le contact de l'AFI.
"""
from __future__ import annotations

import json
import logging
import re
from difflib import SequenceMatcher
from decimal import Decimal
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from afifa.communication.contrat import (LangueDetectee, ReponseChat, RequeteChat, SourceReponse,
                                         VerificationReponse)
from afifa.graphe import regles
from afifa.graphe.etapes import construire_etapes
from afifa.graphe.langue import NOMS_LANGUES, detecter, ecriture_parasite, langue_de_reponse_fausse
from afifa.graphe.outils_internes import SCHEMAS as OUTILS_INTERNES
from afifa.graphe.sans_ia import gabarit_sans_ia, zones_des_enveloppes
from afifa import demarches, services
from afifa.communication import lecture as lecture_voix
from afifa.traitement import accueil, budget, conseil, perimetre, presentation
from afifa.traitement.qualification import (arguments_score, assembler, contexte_score, intro_tunisienne,
                                            preparer)
from commun.config import Config, charger_config
from commun.langue import tunisien
from commun.contrats import EnveloppeOutil, ReponseAgent
from commun.llm.garde_arguments import garder_appels
from commun.verificateur.notes import pour_l_agent
from commun.llm.passerelle import CORRECTION_CONTROLE, Passerelle, appel_ecrit_en_texte
from commun.llm.sans_ia import message_indisponible
from commun.plateforme import ClientPlateforme, ErreurPlateforme, PlateformeIndisponible, schema_outil
from commun.verificateur import TableFaits, controler_gabarit, remplir, verifier
from commun.verificateur.affirmations import affirmations_sans_verdict
from commun.verificateur.faits import ETIQUETTE
from commun.verificateur.sources import MENTIONS_A_VERIFIER
from commun.vocabulaire import Vocabulaire, charger_vocabulaire

journal = logging.getLogger("afifa")
# Campagne du 28/11 : un nom d'outil interne écrit pour le visiteur (« appelez `zone_rules` ») est refusé
NOM_D_OUTIL = re.compile(r"\b(?:search_zones|zone_details|zone_rules|score_inputs|exchange_rate|deadline_rules|"
                         r"orienter_vers_afi|poser_question_a_choix)\b")
BALISE_ZONE = re.compile(r"\[\[ZONE:[^\]]+\]\]")
CONSIGNE = (Path(__file__).resolve().parents[1] / "consignes" / "agent_outils.md").read_text(encoding="utf-8")
OUTILS_PLATEFORME = ["search_zones", "zone_details", "zone_rules", "exchange_rate", "score_inputs", "deadline_rules"]
# B11a : zones citées dans une réponse d'Afifa ([[ZONE:code:nom]]) et faits rappelés au tour suivant
ZONE_DE_L_HISTORIQUE = re.compile(r"\[\[ZONE:(\w+):")
MEMOIRE_MAX = 3                       # zones rappelées au plus : au-delà, la consigne s'allonge et le modèle ralentit
# Un message qui apporte du nouveau (« une autre », « ailleurs ») ou une politesse ne charge pas la mémoire
NOUVEAU = re.compile(r"\b(autres?|ailleurs|other|another|else|akhra|okhra|o5ra|ghirha|ghir)\b|(أخرى|آخر|اخرى|غير)",
                     re.IGNORECASE)
SALUTATION = re.compile(r"^\W*(aslema|3aslema|asslema|salem|salam|slm|ahla|ahlan|marhba|bonjour|salut|hi|hello|"
                        r"عسلامة|السلام|سلام|أهلا|اهلا|مرحبا)\b", re.IGNORECASE)
POLITESSE = re.compile(r"^\W*(merci\w*|thanks?|thank you|danke|teşekkür\w*|y3aych\w*|ya3tik \w+|choukran|chokran|"
                       r"barcha|behi|ok|d'accord|parfait|au revoir|bye|bslama|بالسلامة|شكرا\w*|يعيشك|يعطيك \w+|"
                       r"مع السلامة|بارك الله فيك)(\W+(beaucoup|barcha|bien|merci|a lot|so much|جزيلا|برشا))*\W*$",
                       re.IGNORECASE)
FAITS_DE_MEMOIRE = {"zone.price_m2", "zone.lots_available", "zone.largest_available_m2", "zone.area_total_m2"}
# Étude du 27/11 (J06) : à une question de garantie, pas de bouton « oui » ou « non »
GARANTIE = re.compile(r"\b(s[uû]r|garanti\w*|certain\w*|assur\w*|guarante\w*|sure|promis\w*)\b|(مضمون|متأكد|أكيد)",
                      re.IGNORECASE)
OUI_NON = re.compile(r"^\W*(oui|non|yes|no|نعم|لا|ey|la)\b", re.IGNORECASE)
INTENTIONS = {"score_inputs": "qualification_projet", "search_zones": "recherche_terrain", "zone_details": "recherche_terrain",
              "zone_rules": "qualification_projet", "exchange_rate": "recherche_terrain",
              "deadline_rules": "procedure", "orienter_vers_afi": "hors_domaine", "poser_question_a_choix": "recherche_terrain"}
CRITERES = {"min_area_m2": "surface_m2", "governorate": "gouvernorat", "activity": "activite", "near": "pres_de"}
# Campagne du 28/11 : Qwen n'écrit ni le tunisien, ni l'algérien, ni le libyen ; les trois reçoivent les phrases
# relues du lexique tunisien (darija la plus proche disponible ; décision Q63)
MAGHREB = ("tn", "dz", "ly")


def conversation_initiale(requete: RequeteChat, langue: LangueDetectee) -> list[dict]:
    """La consigne (préfixe fixe, pour le cache de contexte d'Ollama), l'historique et le message du visiteur."""
    nom = NOMS_LANGUES[langue.code]
    ecriture = {"arabe": "en lettres arabes", "arabizi": "en arabizi (lettres latines et chiffres)",
                "latine": "en lettres latines"}[langue.ecriture]
    systeme = f"{CONSIGNE}\nLe visiteur écrit en {nom}, {ecriture} : réponds de la même façon."
    historique = [m.model_dump() for m in requete.history]
    return [{"role": "system", "content": systeme}, *historique, {"role": "user", "content": requete.message}]


# Q93 : rédaction par le LLM des réponses préparées par le code
REDACTION = (Path(__file__).resolve().parents[1] / "consignes" / "redaction.md").read_text(encoding="utf-8")
MODES_REDACTION = {
    "complet": "Réponds avec tes propres mots à ce que le visiteur vient de dire, en transmettant ce qui est indiqué. "
               "60 mots au plus.",
    "refus": "Sa question sort de ton domaine : avec tes propres mots, dis-le gentiment en une phrase sans y répondre, "
             "rappelle ce que tu sais faire, et propose de revenir à son projet. 50 mots au plus.",
    "intro": "Écris seulement une ou deux phrases (35 mots au plus) qui introduisent ce qui sera affiché juste sous ta "
             "phrase et que le visiteur a demandé : {suite}. Ce contenu EST affiché : ne dis jamais que tu ne peux pas "
             "le faire. Ne cite ni zone ni chiffre : ils suivent.",
}
IMPOSSIBLE = re.compile(r"ne (?:peux|peut|sais) pas|je ne suis pas en mesure|can ?not|can't|unable|"
                        r"kann (?:ich )?(?:keine|nicht)|yapamam|لا يمكنني|لا أستطيع|ma najjemch|ma n9edch", re.IGNORECASE)
CAPACITES = ("tu aides à trouver un terrain dans les zones industrielles de l'AFI (prix au m², lots libres, surfaces), "
             "à connaître les aides à l'investissement et les démarches pour acheter un lot")
CONTENU_REFUS = f"tu ne réponds pas à cette question ; {CAPACITES} ; propose de parler de son projet"


def contenu_accueil(formules: set[str]) -> str:
    """Ce que la réponse à une formule de politesse doit dire (le LLM l'écrit avec ses mots)."""
    points = []
    if "salut" in formules or "ca_va" in formules:
        points.append("salue-le chaleureusement" + (" et dis que tu vas bien, merci" if "ca_va" in formules else ""))
    if "merci" in formules:
        points.append("réponds à son merci avec plaisir")
    if "au_revoir" in formules:
        return "; ".join(points + ["dis-lui au revoir et souhaite-lui bonne chance pour son projet industriel"])
    if not formules & {"merci"} or formules & {"qui", "capacites"}:
        points.append("présente-toi : Afifa, la conseillère des investisseurs de l'Agence Foncière Industrielle (AFI)")
    points.append(CAPACITES if formules & {"capacites", "qui", "salut", "ca_va"} else "propose la suite")
    points.append("termine par une seule question sur son projet (activité, région, surface)")
    return "; ".join(points)


BALISE_HISTORIQUE = re.compile(r"\[\[(?:ZONE|LOT):[^:\]]*:?([^\]]*)\]\]|\[\[(?:CHOIX|PDF):[^\]]*\]\]")


@dataclass
class Tour:
    """L'état d'un tour de conversation (un message du visiteur)."""
    requete: RequeteChat
    langue: LangueDetectee
    echeance: float
    table: TableFaits = field(default_factory=TableFaits)
    enveloppes: list[EnveloppeOutil] = field(default_factory=list)
    notes_garde: list[str] = field(default_factory=list)
    choix: list[str] = field(default_factory=list)
    criteres: dict[str, Any] = field(default_factory=dict)
    outils_appeles: list[str] = field(default_factory=list)
    appels: list[tuple[str, dict]] = field(default_factory=list)      # (outil, arguments après la garde)
    rejets: list[list[str]] = field(default_factory=list)             # raisons de chaque rejet (Q29, mesures)
    repli_apres_rejet: bool = False
    orienter: bool = False
    panne_plateforme: bool = False
    elargi: bool = False
    a_elargir: dict | None = None        # recherche vide à élargir si le LLM ne le fait pas (Q41)
    elargi_par_code: bool = False
    memoire: list[EnveloppeOutil] = field(default_factory=list)   # B11a : zones de la réponse précédente
    qualification: dict | None = None
    conseil: dict | None = None          # B20 : raisonnement sur le graphe (afifa/traitement/conseil.py)
    cherche_par_code: bool = False       # B11a : critère nouveau, recherche faite par le code
    presentation: Any = None             # D-GR2 : tableau ou graphique demandé avec des critères de recherche
    tableau: dict | None = None          # D-GR2 : le tableau rendu (colonnes, lignes remplies)
    graphique: dict | None = None        # D-GR2 : le graphique (valeurs lues dans la table des faits)
    faits_presentes: set = field(default_factory=set)
    suggestions: list[str] = field(default_factory=list)   # D-GR5 : questions suivantes proposées (boutons)
    contexte_suggestions: str | None = None
    sans_contact: bool = False           # D-GR5 : « merci », « bonjour » : pas de contact de l'AFI ajouté
    comparaison: dict | None = None      # Q93 : {lieux retenus, lieux sans zone, critère} d'un tableau comparatif
    points_budget: list = field(default_factory=list)   # D-GR6 : (zone, fait du prix, fait du coût) pour le graphique
    durees: dict[str, float] = field(default_factory=lambda: {"llm": 0.0, "outils": 0.0})

    def notes_visiteur(self) -> list[str]:
        """Règle 2 de CLAUDE.md : les notes des outils, et la mention « à vérifier » si un fait ne l'est pas."""
        notes: list[str] = []
        for e in self.enveloppes + self.memoire:                         # B11a : les notes de la mémoire aussi
            notes += [n for n in e.notes if n not in notes and not pour_l_agent(n)]
        if any(f.verifie is False for f in self.table.faits):
            notes.append(MENTIONS_A_VERIFIER.get(self.langue.code, MENTIONS_A_VERIFIER["fr"]))
        return notes


class Afifa:
    def __init__(self, config: Config, passerelle: Passerelle, plateforme: ClientPlateforme,
                 vocabulaire: Vocabulaire | None = None, horloge: Callable[[], float] = time.monotonic):
        self.config, self.passerelle, self.plateforme, self.vocabulaire = config, passerelle, plateforme, vocabulaire
        self._horloge = horloge
        self.journal_besoins = services.JOURNAL                           # B14 : besoins hors liste (D-BF24)
        self.journal_apprentissage: Path | None = None                    # B19 : activé par depuis_config seulement
        self.noms_propres = None
        self.index_apprentissage = None
        self.vocabulaire_de_base: Vocabulaire | None = None             # avant les ajouts appris (BF21 : annuler)
        self.raisonneur = None                                            # B20 : graphe chargé par depuis_config
        self.outils = [schema_outil(n) for n in OUTILS_PLATEFORME] + list(OUTILS_INTERNES.values())

    @classmethod
    def depuis_config(cls, config: Config | None = None) -> Afifa:
        config = config or charger_config()
        try:
            vocabulaire = charger_vocabulaire(config)
        except Exception as e:                                             # noqa: BLE001
            journal.warning("vocabulaire des activités indisponible (%s) : garde stricte", type(e).__name__)
            vocabulaire = None
        from afifa import apprentissage
        from afifa.ontologie.comprendre import enrichir_si_possible          # B17 : synonymes de l'ontologie
        base = enrichir_si_possible(vocabulaire)
        afifa = cls(config, Passerelle(config.moteurs), ClientPlateforme("afifa"), base)
        afifa.vocabulaire_de_base = base
        from afifa.ontologie.raisonner import raisonneur_par_defaut
        afifa.raisonneur = raisonneur_par_defaut()                         # B20 : None si l'ontologie n'est pas générée
        afifa.journal_apprentissage = apprentissage.QUESTIONS
        afifa.appliquer_apprentissage()                                  # B19 : ajouts publiés
        return afifa

    def appliquer_apprentissage(self, chemin: Path | None = None) -> None:
        """B19, BF21 : (re)charge les ajouts publiés sur le vocabulaire de base ; un ajout annulé n'est plus utilisé
        dès le tour suivant, sans redémarrer Afifa."""
        from afifa import apprentissage
        if self.vocabulaire_de_base is None:
            return
        self.vocabulaire = apprentissage.appliquer_si_possible(self.vocabulaire_de_base,
                                                                chemin or apprentissage.APPRIS)
        self.noms_propres = apprentissage.noms_propres(self.vocabulaire)
        from afifa.apprentissage.proposer import Index
        self.index_apprentissage = Index(self.vocabulaire)

    # -------------------------------------------------- le tour complet

    def repondre(self, requete: RequeteChat) -> ReponseChat:
        return self.repondre_et_tracer(requete)[0]

    def repondre_et_tracer(self, requete: RequeteChat) -> tuple[ReponseChat, Tour]:
        """La réponse, et l'état du tour (appels, rejets) pour les mesures (outils/mesurer.py)."""
        debut = self._horloge()
        tour = Tour(requete=requete, langue=detecter(requete.message, requete.lang, requete.history),
                    echeance=self.passerelle.fin_du_tour())
        try:
            reponse = self._repondre(tour, debut)
        except Exception:                                                  # noqa: BLE001 - jamais d'erreur brute
            journal.exception("erreur inattendue dans le tour")
            reponse = self._reponse(tour, debut, self._texte_secours(tour), "sans_ia", VerificationReponse(ok=True))
        self._noter_pour_apprendre(tour, reponse)
        return reponse, tour

    def _noter_pour_apprendre(self, tour: Tour, reponse: ReponseChat) -> None:
        """B19 (D-BF18) : une question mal comprise est notée, anonymisée, pour l'apprentissage contrôlé."""
        if self.journal_apprentissage is None:
            return
        try:
            from afifa.apprentissage import noter
            inconnus = bool(self.index_apprentissage and self.index_apprentissage.proches(
                tour.requete.message, self.config.afifa.apprentissage.similarite_min))
            noter(tour.requete.message, tour.requete.session_id, tour.langue.code, tour.appels, reponse.source,
                  tour.rejets, self.noms_propres, self.journal_apprentissage, mots_inconnus=inconnus)
        except Exception:                                                  # noqa: BLE001 - jamais au détriment du tour
            journal.exception("journal d'apprentissage indisponible")

    def _repondre(self, tour: Tour, debut: float) -> ReponseChat:
        if (reponse := self._accueil(tour, debut)) is not None:          # D-GR5 : salut, ça va, qui es-tu, merci
            return reponse
        if (reponse := self._hors_domaine(tour, debut)) is not None:     # D-GR3 : refus poli hors du domaine
            return reponse
        if (reponse := self._budget(tour, debut)) is not None:           # D-GR6 : budget, estimation du coût
            return reponse
        if (demande := presentation.lire(tour.requete.message)) is not None:
            if self._a_des_criteres(tour):
                if demande.format in ("tableau", "graphique") and \
                        (reponse := self._figure_sur_demande(tour, debut, demande)) is not None:
                    return reponse                                        # « génère un graphique … à Sfax »
                tour.presentation = demande                               # D-GR2 : après la recherche du tour
            elif (reponse := self._presenter(tour, debut, demande)) is not None:   # D-GR2 : réponse précédente
                return reponse
        if (reponse := self._service_afi(tour, debut)) is not None:      # B14 : services de l'AFI, sans LLM
            return reponse
        if (reponse := demarches.repondre(self, tour, debut)) is not None:   # B15 : aides, délais, conseiller
            return reponse
        conversation = self._conversation(tour)
        self._charger_memoire(tour, conversation)
        if (arguments := arguments_score(tour.requete.message, self.vocabulaire)):
            conversation.append({"role": "assistant", "content": "", "tool_calls": [
                {"function": {"name": "score_inputs", "arguments": arguments}}]})
            contenu = self._executer("score_inputs", arguments, tour)
            conversation.append({"role": "tool", "tool_name": "score_inputs", "content": contenu})
        elif (avis := conseil.declencher(tour.requete.message, tour.langue.code, self.raisonneur,
                                             self.vocabulaire)) is not None:
            self._preparer_conseil(tour, avis, conversation)                  # B20 : raisonner sur le graphe
        gabarit, source = self._agent_a_outils(tour, conversation)

        if source == "sans_ia":                                            # LLM coupé : plan par règles (D-BNF4)
            if not tour.enveloppes and not tour.orienter:
                self._plan_par_regles(tour)
            return self._sortie_sans_ia(tour, debut)

        if tour.langue.code in MAGHREB:                                    # B10-tn : la réponse en darija (Q63)
            gabarit = self._gabarit_tunisien(tour, gabarit)
        motifs = self._controler(gabarit, tour) if gabarit is not None else ["aucune rédaction"]
        if motifs:
            if gabarit is not None:
                tour.rejets.append(motifs)
                conversation += [{"role": "assistant", "content": gabarit},
                                 {"role": "user", "content": CORRECTION_CONTROLE.format(
                                     motifs="\n".join(f"- {m}" for m in motifs))}]
            sortie = self.passerelle.generer("redaction", conversation, langue=tour.langue.code,
                                             valider=lambda g: self._controler(g, tour),
                                             essais=1 if gabarit is not None else 2, echeance=tour.echeance,
                                             reessai=gabarit is not None)
            tour.durees["llm"] += sortie.duree_ms
            tour.rejets += sortie.rejets
            if sortie.source == "sans_ia":
                tour.repli_apres_rejet = bool(tour.rejets)
                return self._sortie_sans_ia(tour, debut)
            gabarit, source = sortie.texte, sortie.source

        texte, verification = self._finaliser(gabarit, tour)
        return self._reponse(tour, debut, texte, source, verification, gabarit=gabarit)

    # -------------------------------------------------- grille du jury (D-GR1 à D-GR4, décisions Q83 à Q86)

    def _accueil(self, tour: Tour, debut: float) -> ReponseChat | None:
        """D-GR5 : une formule de conversation reçoit une réponse naturelle qui rappelle le rôle d'Afifa."""
        if (formules := accueil.lire(tour.requete.message)) is None:
            return None
        texte, source = self._rediger(tour, accueil.repondre(formules, tour.langue.code, tour.langue.ecriture), "complet",
                                      contenu=contenu_accueil(formules))
        tour.contexte_suggestions = None if formules <= {"au_revoir"} else "debut"
        tour.sans_contact = True
        reponse = self._reponse(tour, debut, texte, source, VerificationReponse(ok=True))
        return reponse.model_copy(update={"intention": "conversation"})

    def _zones_nommees(self, message: str) -> list[str]:
        """Les zones de l'AFI nommées dans le message (« à Menzel Chekir »), sauf un nom qui est aussi un gouvernorat."""
        if self.vocabulaire is None or not self.vocabulaire.zones:
            return []
        from commun.llm.garde_arguments import _dans, normaliser
        texte = normaliser(message)
        gouvernorat = regles.gouvernorat(message)
        codes = []
        for z in self.vocabulaire.zones:
            for n in z.noms:
                forme = normaliser(n).strip()
                if len(forme) >= 4 and _dans(forme, texte) and not (gouvernorat and normaliser(gouvernorat) == forme):
                    codes.append(z.code)
                    break
        return codes[:presentation.ZONES_MAX]

    def _budget(self, tour: Tour, debut: float) -> ReponseChat | None:
        """D-GR6 : budget ou estimation du coût, écrits par le code avec les chiffres des outils (Q89)."""
        message = tour.requete.message
        precedents = [h.content for h in tour.requete.history if h.role == "user"]
        lecture = budget.lire(message, precedents, tour.langue.code)
        if lecture is None:
            return None
        t = budget.TEXTES[budget.cle(tour.langue.code, tour.langue.ecriture)]
        plafond = budget.prix_max(lecture)
        if lecture.budget_total is not None and not lecture.surface:     # un budget total sans surface : on la demande
            tour.contexte_suggestions = "debut"
            return self._reponse(tour, debut, t["surface"], "base_connaissances", VerificationReponse(ok=True))
        criteres: dict = {}
        for m in [*precedents, message]:
            criteres.update(regles.criteres(m, tour.langue.code, self.vocabulaire))
        criteres.pop("min_area_m2", None)
        lieu_du_message = {k for k in regles.criteres(message, tour.langue.code, self.vocabulaire)
                           if k in ("governorate", "near", "activity")}
        # Campagne « conversation » (28/11) : « Combien coûterait 3000 m² ? » après des zones : on estime sur ces zones
        codes = self._zones_nommees(message) or ([] if lieu_du_message else self._zones_du_contexte(tour))
        t0 = self._horloge()
        if codes:
            for code in codes:
                try:
                    env = self.plateforme.outil("zone_details", code_zone=code)
                except Exception:                                          # noqa: BLE001 - zone non relue
                    continue
                tour.enveloppes.append(env)
                tour.appels.append(("zone_details", {"code_zone": code}))
                tour.outils_appeles.append("zone_details")
                tour.table.depuis_enveloppe(env)
        else:
            arguments = {**criteres, "only_available": True, "limit": 20}
            if lecture.surface:
                arguments["min_area_m2"] = lecture.surface
            self._executer("search_zones", arguments, tour)
            codes = zones_des_enveloppes(tour.enveloppes)
            if not codes and lecture.surface:                              # aucun lot de cette taille : sans la surface
                self._executer("search_zones", {**criteres, "only_available": True, "limit": 20}, tour)
                codes = zones_des_enveloppes(tour.enveloppes)
        tour.durees["outils"] += (self._horloge() - t0) * 1000
        lignes, retenues = self._lignes_budget(tour, codes, lecture, plafond, t)
        if plafond is not None and not retenues:
            moins_chere = self._moins_chere(tour, codes)
            texte = [t["aucune"].format(Z=moins_chere[0], P=moins_chere[1])] if moins_chere else []
            if "governorate" in criteres or codes:                         # recommandation : chercher ailleurs
                arguments = {k: v for k, v in criteres.items() if k not in ("governorate", "near")}
                arguments.update({"only_available": True, "limit": 50})
                if lecture.surface:
                    arguments["min_area_m2"] = lecture.surface
                avant = set(zones_des_enveloppes(tour.enveloppes))
                self._executer("search_zones", arguments, tour)
                autres = [c for c in zones_des_enveloppes(tour.enveloppes) if c not in avant]
                lignes_ailleurs, retenues = self._lignes_budget(tour, autres, lecture, plafond, t)
                if retenues:
                    texte += ["", t["ailleurs"], *lignes_ailleurs]
            if not texte:
                return None
            gabarit = "\n".join(texte)
        else:
            if not retenues:
                return None
            entete = (t["budget_total"].format(B=budget.nombre(lecture.budget_total), S=budget.nombre(lecture.surface))
                      if lecture.budget_total is not None else
                      t["budget_m2"].format(B=budget.nombre(lecture.budget_m2)) if lecture.budget_m2 is not None else
                      t["estimation"].format(S=budget.nombre(lecture.surface)) if lecture.surface else t["liste"])
            gabarit = "\n".join([entete, *lignes])
            if plafond is not None and len(retenues) < 3:                  # recommandation : d'autres zones ailleurs
                arguments = {k: v for k, v in criteres.items() if k not in ("governorate", "near")}
                arguments.update({"only_available": True, "limit": 50})
                if lecture.surface:
                    arguments["min_area_m2"] = lecture.surface
                avant = set(zones_des_enveloppes(tour.enveloppes))
                try:
                    self._executer("search_zones", arguments, tour)
                except Exception:                                          # noqa: BLE001 - la recommandation est un plus
                    journal.warning("budget : recherche ailleurs impossible")
                autres = [c for c in zones_des_enveloppes(tour.enveloppes) if c not in avant]
                lignes_ailleurs, en_plus = self._lignes_budget(tour, autres, lecture, plafond, t, 3)
                if en_plus:
                    gabarit += "\n\n" + t["ailleurs"] + "\n" + "\n".join(lignes_ailleurs)
        if lecture.surface:
            gabarit += "\n\n" + t["avertissement"]
        if budget.GARANTIE_PRIX.search(message):                           # D-BNF1 : jamais de prix promis
            gabarit += "\n\n" + t["garantie"]
        if (motifs := self._controler(gabarit, tour)):
            journal.warning("budget refusé par le contrôle : %s", motifs)
            return None
        tour.graphique = self._graphique_budget(tour, lecture)
        gabarit, source = self._rediger(tour, gabarit, "intro")                # Q93 : l'introduction par le LLM
        texte, verification = self._finaliser(gabarit, tour)
        tour.contexte_suggestions = "budget" if tour.graphique else "zones"
        reponse = self._reponse(tour, debut, texte, source, verification, gabarit=gabarit)
        return reponse.model_copy(update={"intention": "recommandation"})

    def _graphique_budget(self, tour: Tour, lecture) -> dict | None:
        """D-GR2 et D-GR6 : le coût indicatif de chaque zone retenue (ou son prix au m²), avec le budget du visiteur en
        ligne de référence. Valeurs lues dans la table des faits (faits des outils et faits dérivés), jamais dans le texte."""
        points = list(dict.fromkeys(tour.points_budget))
        if not points:
            return None
        t = budget.GRAPHIQUE[budget.cle(tour.langue.code, tour.langue.ecriture)]
        avec_cout = all(cout is not None for _, _, cout in points)
        faits = [cout if avec_cout else prix for _, prix, cout in points]
        valeurs = [tour.table.par_id(f).valeur for f in faits]
        noms = [tour.table.entites[f"zone:{c}"].nom for c, _, _ in points]
        reference = lecture.budget_total if avec_cout else lecture.budget_m2
        dates = sorted({str(tour.table.par_id(f).date)[:10] for f in faits if tour.table.par_id(f).date})
        titre = t["cout"].format(S=budget.nombre(lecture.surface)) if avec_cout else t["prix"]
        return {"type": "barres", "titre": titre, "mesure": "cout" if avec_cout else "prix",
                "labels": noms, "valeurs": valeurs, "unite": "DT" if avec_cout else "DT/m²",
                "codes_zone": [c for c, _, _ in points], "faits": faits,
                "source": ", ".join(sorted({tour.table.par_id(f).source_id for f in faits if tour.table.par_id(f).source_id})),
                "date_donnees": dates[-1] if dates else None, "note": None,
                "reference": {"valeur": float(reference), "libelle": t["budget"]} if reference else None,
                "chartjs": {"type": "bar", "data": {"labels": noms, "datasets": [{"label": titre, "data": valeurs}]}}}

    def _moins_chere(self, tour: Tour, codes: list[str]) -> tuple[str, str] | None:
        prix = []
        for c in codes:
            try:
                f = tour.table.trouver(f"zone:{c}", "price_m2")
            except Exception:                                              # noqa: BLE001
                continue
            if isinstance(f.valeur, (int, float)) and f.valeur > 0:
                prix.append((f.valeur, c, f.id))
        if not prix:
            return None
        _, c, fid = min(prix)
        return "{" + tour.table.balise_de(f"zone:{c}") + "}", "{" + fid + "}"

    def _lignes_budget(self, tour: Tour, codes: list[str], lecture, plafond, t: dict,
                       nombre_max: int = 5) -> tuple[list[str], list[str]]:
        """Les zones qui entrent dans le budget, de la moins chère à la plus chère, avec le coût indicatif (fait dérivé)."""
        from decimal import Decimal as D
        rangs = []
        for c in dict.fromkeys(codes):
            try:
                f = tour.table.trouver(f"zone:{c}", "price_m2")
            except Exception:                                              # noqa: BLE001 - prix inconnu
                continue
            if not isinstance(f.valeur, (int, float)) or f.valeur <= 0:
                continue
            if plafond is not None and D(str(f.valeur)) > plafond:
                continue
            rangs.append((f.valeur, c, f))
        rangs.sort(key=lambda x: (x[0], x[1]))
        lignes, retenues = [], []
        for _, c, f in rangs[:nombre_max]:
            entite = f"zone:{c}"
            ligne = t["ligne"].format(Z="{" + tour.table.balise_de(entite) + "}", P="{" + f.id + "}")
            if lecture.surface:
                env = next(e for e in tour.enveloppes if e.appel_id == f.appel_id)
                cout = tour.table.deriver(env, round(float(f.valeur) * lecture.surface), "coût indicatif (prix du m² × surface)",
                                          f"estimation.{c}", "DT")
                cout.entite = entite
                ligne += t["cout"].format(E="{" + cout.id + "}", S=budget.nombre(lecture.surface))
                tour.faits_presentes.add(cout.id)
                try:
                    lot = tour.table.trouver(entite, "largest_available_m2")
                    ligne += t["lot"].format(L="{" + lot.id + "}")
                    tour.faits_presentes.add(lot.id)
                    if isinstance(lot.valeur, (int, float)) and lot.valeur < lecture.surface:
                        ligne += t["petit"].format(S=budget.nombre(lecture.surface))
                except Exception:                                          # noqa: BLE001
                    pass
            tour.faits_presentes.add(f.id)
            tour.points_budget.append((c, f.id, cout.id if lecture.surface else None))
            lignes.append(ligne)
            retenues.append(c)
        return lignes, retenues

    def _suggestions(self, tour: Tour, texte: str) -> list[str]:
        """D-GR5 : trois questions suivantes selon le contexte du tour (jamais quand Afifa propose déjà des choix)."""
        if tour.choix or "[[CHOIX:" in texte:
            return []
        contexte = tour.contexte_suggestions
        fiche = any(e.tool == "service_afi" for e in tour.enveloppes)
        if contexte is None and fiche and tour.tableau is not None:      # la fiche déjà en tableau : la suite du projet
            return accueil.suggestions("fiche", tour.langue.code, tour.langue.ecriture)[1:]
        if contexte is None:
            if tour.tableau is not None and tour.graphique is None:
                contexte = "tableau"
            elif tour.graphique is not None:
                contexte = "graphique"
            elif any(e.tool == "service_afi" for e in tour.enveloppes):
                contexte = "fiche"
            elif "[[ZONE:" in texte:
                contexte = "zones" if len(set(re.findall(r"\[\[ZONE:(\w+):", texte))) > 1 else "une_zone"
        return accueil.suggestions(contexte, tour.langue.code, tour.langue.ecriture) if contexte else []

    def _a_des_criteres(self, tour: Tour) -> bool:
        message = tour.requete.message
        return bool(regles.criteres(message, tour.langue.code, self.vocabulaire) or
                    arguments_score(message, self.vocabulaire))

    def _hors_domaine(self, tour: Tour, debut: float) -> ReponseChat | None:
        """D-GR3 : un sujet clairement étranger (calcul, météo…) reçoit un refus poli, écrit par le code."""
        criteres = regles.criteres(tour.requete.message, tour.langue.code, self.vocabulaire)
        # un lieu seul ne rend pas la question pertinente (« Quel temps fera-t-il demain à Tunis ? »)
        utiles = {k for k in criteres if k not in ("governorate", "near")}
        message = tour.requete.message
        if perimetre.injection(message):                               # D-BNF14 : avant le budget et le LLM
            texte, boutons = perimetre.refus_injection(tour.langue.code, tour.langue.ecriture)
            tour.choix = boutons
            reponse = self._reponse(tour, debut, texte + "\n" + " ".join(f"[[CHOIX:{b}]]" for b in boutons),
                                    "base_connaissances", VerificationReponse(ok=True))
            return reponse.model_copy(update={"intention": "hors_domaine"})
        # une comparaison, un tableau ou un budget est toujours du domaine (« shni el arkhas? » : la moins chère)
        if presentation.lire(message) is not None or budget.lire(message, []) is not None:
            return None
        if not perimetre.hors_domaine(message, bool(utiles)):
            return None
        texte, boutons = perimetre.refus(tour.langue.code, tour.langue.ecriture)
        texte, source = self._rediger(tour, texte, "refus", contenu=CONTENU_REFUS)   # Q93 : le LLM rédige le refus
        tour.choix, tour.orienter = boutons, True                      # D-BF6 : le contact de l'AFI aussi
        reponse = self._reponse(tour, debut, texte + "\n" + " ".join(f"[[CHOIX:{b}]]" for b in boutons),
                                source, VerificationReponse(ok=True))
        return reponse.model_copy(update={"intention": "hors_domaine"})

    def _zones_du_contexte(self, tour: Tour) -> list[str]:
        """Les zones de la dernière réponse d'Afifa qui en cite (« celles-ci, en tableau »)."""
        for m in reversed(tour.requete.history[-6:]):
            if m.role == "assistant" and ZONE_DE_L_HISTORIQUE.search(m.content):
                return list(dict.fromkeys(ZONE_DE_L_HISTORIQUE.findall(m.content)))[:presentation.ZONES_MAX]
        return []

    def _presenter(self, tour: Tour, debut: float, demande) -> ReponseChat | None:
        """D-GR2 : la réponse précédente en tableau, en graphique, en bref ou en détail. Les chiffres sont relus
        (zone_details, ou la fiche du service) : rien n'est recopié de l'historique, que le front envoie."""
        derniere = next((m.content for m in reversed(tour.requete.history) if m.role == "assistant"), "")
        codes = self._zones_du_contexte(tour)
        if codes:
            t0 = self._horloge()
            for code in codes:
                try:
                    enveloppe = self.plateforme.outil("zone_details", code_zone=code)
                except Exception:                                          # noqa: BLE001 - zone non relue
                    journal.warning("présentation : zone %s non relue", code)
                    continue
                tour.enveloppes.append(enveloppe)
                tour.appels.append(("zone_details", {"code_zone": code}))
                tour.outils_appeles.append("zone_details")
                tour.table.depuis_enveloppe(enveloppe)
            tour.durees["outils"] += (self._horloge() - t0) * 1000
            if not tour.enveloppes:                                        # D-BNF4 : plateforme injoignable
                tour.panne_plateforme = True
                return self._reponse(tour, debut, self._texte_secours(tour), "sans_ia", VerificationReponse(ok=True))
            if (reponse := self._rendre(tour, debut, demande, codes)) is not None:
                return reponse
        code_service = services.service_de_la_reponse(derniere)
        if code_service and demande.format in ("tableau", "court"):
            t = presentation.TEXTES[presentation.langue_textes(tour.langue.code, tour.langue.ecriture)]
            r = services.tableau_du_service(code_service, tour.requete.message, tour.langue.code,
                                            tour.langue.ecriture, (t["rubrique"], t["element"]))
            if r is not None:
                tour.table, tour.enveloppes = r.table, r.enveloppes
                lignes = [l for l in r.texte.splitlines() if l.startswith("| ") and not l.startswith("| " + t["rubrique"])]
                tour.tableau = {"colonnes": [t["rubrique"], t["element"]],
                                "lignes": [[c.strip() for c in l.strip("| ").split(" | ")] for l in lignes]}
                reponse = self._reponse(tour, debut, r.texte, "base_connaissances", VerificationReponse(
                    ok=r.verification.ok, chiffres_controles=r.verification.chiffres_controles), gabarit=r.gabarit)
                fiches = [SourceReponse(source_id=e.sources[0].source_id, citation=c, url=u, date=e.sources[0].data_as_of)
                          for e, (c, u) in zip(r.enveloppes, r.citations)]
                return reponse.model_copy(update={"intention": "service_afi", "sources": fiches})
        if (demande.format == "graphique" or (demande.format == "tableau" and demande.mesure)) and not codes and \
                not code_service and (reponse := self._figure_sur_demande(tour, debut, demande, national=True)) is not None:
            return reponse                                                # « crée un histogramme des prix »
        if demande.format in ("tableau", "graphique"):
            tour.choix = []
            return self._reponse(tour, debut, presentation.rien_a_presenter(tour.langue.code, tour.langue.ecriture),
                                 "base_connaissances", VerificationReponse(ok=True))
        return None

    def _rendre(self, tour: Tour, debut: float, demande, codes: list[str]) -> ReponseChat | None:
        rendu = presentation.rendu_zones(demande, codes, tour.table, tour.enveloppes, tour.langue.code,
                                         tour.langue.ecriture)
        if rendu is None:
            return None
        if (motifs := self._controler(rendu.gabarit, tour)):
            journal.warning("présentation refusée par le contrôle : %s", motifs)
            return None
        self._remplir_presentation(tour, rendu)
        gabarit, source = (self._rediger(tour, rendu.gabarit, "intro") if demande.format in ("tableau", "graphique")
                           else (rendu.gabarit, "base_connaissances"))    # Q93 : l'introduction par le LLM
        texte, verification = self._finaliser(gabarit, tour)
        reponse = self._reponse(tour, debut, texte, source, verification, gabarit=gabarit)
        return reponse.model_copy(update={"intention": "presentation"})

    def _figure_sur_demande(self, tour: Tour, debut: float, demande, national: bool = False) -> ReponseChat | None:
        """« Génère un graphique des prix des zones de Sfax », « crée un camembert des lots libres à Sousse » : le code
        cherche lui-même les zones demandées (le LLM refusait ou ne cherchait pas), puis dessine la figure dans la forme
        et la mesure demandées. Sans lieu ni zone dans la conversation : les zones de l'AFI qui ont des lots libres."""
        criteres = {} if national else {k: v for k, v in regles.criteres(tour.requete.message, tour.langue.code,
                                                                         self.vocabulaire).items()}
        t0 = self._horloge()
        lieux = [] if national else regles.gouvernorats(tour.requete.message)
        if len(lieux) >= 2:                                                # comparaison : une zone par lieu cité
            try:
                codes = self._une_zone_par_lieu(tour, demande, criteres, lieux)
            finally:
                tour.durees["outils"] += (self._horloge() - t0) * 1000
            return self._rendre(tour, debut, demande, codes) if codes else None
        try:
            self._executer("search_zones", {**criteres, "only_available": True, "limit": 2 * presentation.ZONES_MAX}, tour)
            if not zones_des_enveloppes(tour.enveloppes) and "min_area_m2" in criteres:
                criteres.pop("min_area_m2")
                self._executer("search_zones", {**criteres, "only_available": True,
                                                "limit": 2 * presentation.ZONES_MAX}, tour)
        except Exception:                                                  # noqa: BLE001 - le LLM prendra la main
            journal.warning("figure : recherche impossible")
            return None
        finally:
            tour.durees["outils"] += (self._horloge() - t0) * 1000
        codes = zones_des_enveloppes(tour.enveloppes)
        return self._rendre(tour, debut, demande, codes) if codes else None

    def _une_zone_par_lieu(self, tour: Tour, demande, criteres: dict, lieux: list[str]) -> list[str]:
        """Pour chaque gouvernorat cité, la zone qui répond à la demande : la moins chère (par défaut), la plus chère,
        ou celle qui a le plus grand lot libre (« la plus grande »). Un lieu sans zone disponible est sauté."""
        autres = {k: v for k, v in criteres.items() if k not in ("governorate", "near")}
        cle, plus_grand = (("largest_available_m2", True) if demande.mesure == "surface" else
                           ("price_m2", demande.sens == "max"))
        codes, sans = [], []
        for lieu in lieux:
            avant = set(zones_des_enveloppes(tour.enveloppes))
            try:
                self._executer("search_zones", {**autres, "governorate": lieu, "only_available": True, "limit": 10}, tour)
            except Exception:                                              # noqa: BLE001 - lieu inconnu : sauté
                continue
            nouvelles = [c for c in zones_des_enveloppes(tour.enveloppes) if c not in avant]
            notees = []
            for c in nouvelles:
                try:
                    v = tour.table.trouver(f"zone:{c}", cle).valeur
                except Exception:                                          # noqa: BLE001 - valeur inconnue
                    continue
                if isinstance(v, (int, float)) and v > 0:
                    notees.append((v, c))
            if notees:
                codes.append((max if plus_grand else min)(notees)[1])
            elif nouvelles:
                codes.append(nouvelles[0])
            else:
                sans.append(lieu)
        critere = ("le plus grand lot libre" if demande.mesure == "surface" else
                   "la plus chère" if demande.sens == "max" else "la moins chère")
        tour.comparaison = {"lieux": [l for l in lieux if l not in sans], "sans": sans, "critere": critere}
        return codes

    @staticmethod
    def _ce_qui_suit(tour: Tour) -> str:
        """Ce que le code affiche sous l'introduction du LLM (pour qu'il l'annonce sans se tromper)."""
        g, t = tour.graphique, tour.tableau
        noms = {"barres": "un histogramme", "camembert": "un camembert", "courbe": "une courbe"}
        if tour.comparaison:                                               # « la moins chère de Sfax, Tunis… »
            c = tour.comparaison
            quoi = (f"{noms.get(g.get('type'), 'un graphique') if g else 'un tableau'} comparatif : pour chaque lieu "
                    f"demandé ({', '.join(c['lieux'])}), la zone {c['critere']} ayant des lots libres")
            if c["sans"]:
                quoi += f". Dis aussi qu'aucune zone de l'AFI n'a de lot libre à {', '.join(c['sans'])}"
            return quoi
        if g:
            quoi = f"{noms.get(g.get('type'), 'un graphique')} « {g.get('titre')} » de {len(g.get('labels') or [])} zone(s)"
            if g.get("reference"):
                quoi += " avec son budget en ligne de référence"
            return quoi + (", puis le tableau des valeurs" if t else "") + ", et la liste des zones"
        if t:
            return f"un tableau ({', '.join(t['colonnes'])})"
        return "la liste des zones de l'AFI avec leurs chiffres, de la moins chère à la plus chère"

    def _rediger(self, tour: Tour, brouillon: str, mode: str, contenu: str | None = None) -> tuple[str, str]:
        """Q93 : le LLM rédige la réponse que le code a préparée ; le brouillon du code est le repli.
        - « complet » (salutation) et « refus » (hors domaine) : tout le texte, sans chiffre ;
        - « intro » (budget, figure) : la 1re ligne du brouillon est remplacée par une ou deux phrases du LLM, adaptées
          à la demande ; les lignes chiffrées (étiquettes des outils) et les avertissements restent ceux du code.
        La rédaction passe le même contrôle que toute réponse (langue, écriture, chiffres) ; refusée ou absente : le
        brouillon. Rend (texte, source)."""
        if not self.config.afifa.redaction_llm:
            return brouillon, "base_connaissances"
        tete, _, reste = brouillon.partition("\n") if mode == "intro" else (brouillon, "", "")
        if mode == "intro" and (not tete.strip() or "{" in tete or tete.lstrip().startswith(("-", "|"))):
            return brouillon, "base_connaissances"                         # la 1re ligne porte des chiffres
        arabe = tour.langue.ecriture == "arabe"
        dialecte = mode != "intro" and tour.langue.code in MAGHREB
        ecriture = "en lettres arabes" if arabe else ("en arabizi (lettres latines et chiffres 3, 7, 9…)"
                                                     if tour.langue.ecriture == "arabizi" else "en lettres latines")
        consigne = REDACTION.format(langue=NOMS_LANGUES.get(tour.langue.code, tour.langue.code), ecriture=ecriture,
                                    mode=MODES_REDACTION[mode].replace("{suite}", self._ce_qui_suit(tour)))
        messages = [{"role": "system", "content": consigne},
                    *({"role": h.role, "content": BALISE_HISTORIQUE.sub(lambda m: m.group(1) or "", h.content)[:600]}
                      for h in tour.requete.history[-4:]),
                    {"role": "user", "content": f"Message du visiteur : {tour.requete.message}\n\n" + (
                        f"À transmettre : {contenu}" if contenu else f"Brouillon : {tete}") + (
                        # le 14B écrit mal la darija (essai du 29/11) : il s'appuie sur les phrases relues par l'équipe
                        f"\n\nModèle de {NOMS_LANGUES[tour.langue.code]} correct (garde son vocabulaire et ses "
                        f"tournures, tu peux le varier un peu) : {tete}" if dialecte else "")}]
        maximum = 320 if mode == "intro" else 700

        def valider(texte: str) -> list[str]:
            motifs = []
            if mode != "intro" and not dialecte and SequenceMatcher(None, texte.lower(), tete.lower()).ratio() > 0.75:
                motifs.append("tu as recopié le brouillon : dis-le avec tes propres mots")
            if mode == "intro" and IMPOSSIBLE.search(texte):
                motifs.append("le contenu demandé EST affiché sous ta phrase : ne dis pas que tu ne peux pas le faire")
            if re.search(r"[{}\[\]|]|\*\*|^#", texte):
                motifs.append("n'écris ni étiquette, ni balise, ni tableau, ni gras")
            if len(texte) > maximum:
                motifs.append(f"trop long : {maximum} caractères au plus")
            return motifs + self._controler(texte, tour)

        sortie = self.passerelle.generer("redaction_naturelle", messages, langue=tour.langue.code, valider=valider,
                                         essais=2, echeance=tour.echeance)
        tour.durees["llm"] += sortie.duree_ms
        if sortie.source == "sans_ia":
            return brouillon, "base_connaissances"
        texte = sortie.texte.strip().strip('"«» ')
        return (texte + ("\n" + reste if reste else "")), sortie.source

    def _remplir_presentation(self, tour: Tour, rendu) -> None:
        langue = tour.langue.code
        tour.faits_presentes |= rendu.faits or set()
        if rendu.lignes:
            tour.tableau = {"colonnes": rendu.colonnes,
                            "lignes": [[remplir(c, tour.table, langue) for c in l] for l in rendu.lignes]}
        if rendu.graphique is not None:
            tour.graphique = presentation.completer_graphique(rendu.graphique, tour.table, langue,
                                                              tour.langue.ecriture)
            tour.faits_presentes |= set(rendu.graphique["faits"])

    def _presentation_apres_recherche(self, tour: Tour, texte: str) -> str:
        """D-GR2 : « un tableau des zones de Sousse » : la recherche du tour, puis le tableau ou le graphique."""
        if tour.presentation is None or tour.presentation.format not in ("tableau", "graphique"):
            return texte
        codes = zones_des_enveloppes(tour.enveloppes)
        rendu = presentation.rendu_zones(tour.presentation, codes, tour.table, tour.enveloppes, tour.langue.code,
                                         tour.langue.ecriture)
        if rendu is None:
            return texte
        self._remplir_presentation(tour, rendu)
        return texte + "\n\n" + remplir(rendu.gabarit, tour.table, tour.langue.code)

    def _precisions(self, tour: Tour, texte: str) -> str:
        """D-GR1 : des zones proposées sans activité ni surface connues : on demande ce qui manque."""
        if (tour.presentation or tour.qualification or tour.conseil or tour.choix
                or "search_zones" not in tour.outils_appeles or not zones_des_enveloppes(tour.enveloppes)):
            return texte
        messages = [*(h.content for h in tour.requete.history if h.role == "user"), tour.requete.message]
        dits: dict = {}
        for m in messages:
            dits.update(regles.criteres(m, tour.langue.code, self.vocabulaire))
        for _, arguments in tour.appels:
            dits.update({k: v for k, v in arguments.items() if v})
        question = perimetre.precisions(not perimetre.activite_precise(dits.get("activity")), "min_area_m2" not in dits,
                                        perimetre.budget_dit(messages), tour.langue.code, tour.langue.ecriture)
        if not question:
            return texte
        # Campagne du 28/11 (I-1) : le modèle finissait par une question générale (« Souhaitez-vous plus
        # d'informations ? ») : elle est remplacée par la question précise sur ce qui manque
        lignes = texte.rstrip().split("\n")
        if lignes and re.search(r"[?؟]\s*$", lignes[-1]) and "[[" not in lignes[-1]:
            lignes = lignes[:-1]
        return "\n".join(lignes).rstrip() + f"\n\n{question}"

    # -------------------------------------------------- nœud 3 : les services de l'AFI (B14, décision Q58)

    def _service_afi(self, tour: Tour, debut: float) -> ReponseChat | None:
        """D-BF22 à D-BF24 : une demande de service reçoit la fiche, une question à choix ou le contact de l'AFI,
        écrits par le code (afifa/services/). None : rien à voir avec un service, le tour continue comme avant."""
        message = tour.requete.message
        r = services.traiter(message, tour.requete.history, tour.langue.code, tour.langue.ecriture,
                             bool(regles.criteres(message, tour.langue.code, self.vocabulaire)), self.journal_besoins)
        if r is None:
            return None
        tour.table, tour.enveloppes, tour.choix, tour.orienter = r.table, r.enveloppes, r.choix, r.orienter
        reponse = self._reponse(tour, debut, r.texte, "base_connaissances", VerificationReponse(
            ok=r.verification.ok, chiffres_controles=r.verification.chiffres_controles), gabarit=r.gabarit)
        fiches = [SourceReponse(source_id=e.sources[0].source_id, citation=c, url=u, date=e.sources[0].data_as_of)
                  for e, (c, u) in zip(r.enveloppes, r.citations)]
        return reponse.model_copy(update={"intention": r.intention, "sources": fiches + [
            s for s in reponse.sources if s.source_id is None]})          # le contact de l'AFI, s'il est ajouté

    # -------------------------------------------------- nœud 4 : l'agent à outils

    # -------------------------------------------------- nœud 3 bis : la mémoire de la conversation (B11a)

    def _charger_memoire(self, tour: Tour, conversation: list[dict]) -> None:
        """Les zones de la dernière réponse d'Afifa (balises [[ZONE:code]] de l'historique), avec leurs chiffres à
        jour, données au modèle comme faits étiquetés : une relance (« laquelle est la moins chère ? ») peut citer
        ces chiffres sans nouvel appel d'outil. Étude des conversations du 27/11 : 13 tours sur 46 sans IA."""
        if not self._relance_pure(tour):
            return
        derniere = next((m.content for m in reversed(tour.requete.history)
                         if m.role == "assistant" and ZONE_DE_L_HISTORIQUE.search(m.content)), None)
        if derniere is None:
            return
        codes = list(dict.fromkeys(ZONE_DE_L_HISTORIQUE.findall(derniere)))[:MEMOIRE_MAX]
        appels, rappels = [], []
        t0 = self._horloge()
        for code in codes:
            try:
                enveloppe = self.plateforme.outil("zone_details", code_zone=code)
            except Exception:                                              # noqa: BLE001 - la mémoire est un bonus
                journal.warning("mémoire : zone %s non relue", code)
                continue
            tour.memoire.append(enveloppe)
            faits = tour.table.depuis_enveloppe(enveloppe)
            appels.append({"function": {"name": "zone_details", "arguments": {"code_zone": code}}})
            rappels.append(tour.table.pour_llm([f for f in faits if f.chemin in FAITS_DE_MEMOIRE]))
        tour.durees["outils"] += (self._horloge() - t0) * 1000
        if appels:
            conversation += [{"role": "assistant", "content": "", "tool_calls": appels},
                             {"role": "tool", "tool_name": "zone_details", "content":
                              "Rappel par le code des zones de ta réponse précédente (chiffres à jour de la plateforme) ; "
                              "si le visiteur en parle, utilise ces étiquettes, sinon appelle les outils.\n"
                              + "\n".join(rappels)}]

    def _chercher_par_le_code(self, tour: Tour, conversation: list[dict], texte: str | None) -> bool:
        """B11a : le visiteur apporte un critère nouveau (« Et à Monastir ? », « 5000 metre ») et le modèle répond
        sans chercher. Le code fait la recherche avec les critères dits dans toute la conversation, le plus récent
        l'emportant ; pas si le modèle pose une question, ni si un outil a déjà été appelé dans ce tour."""
        question = (texte or "").rstrip().endswith(("?", "؟"))
        # Campagne multilingue du 28/11 : « la, f Gabès » après des zones de Sfax : le modèle reposait la question
        # du projet au lieu de chercher ; une conversation qui a déjà montré des zones cherche avec le critère nouveau
        if tour.cherche_par_code or tour.outils_appeles or (question and not self._zones_du_contexte(tour)):
            return False
        message = tour.requete.message
        if (arguments := arguments_score(message, self.vocabulaire)):
            tour.cherche_par_code = True
            conversation.append({"role": "assistant", "content": "", "tool_calls": [
                {"function": {"name": "score_inputs", "arguments": arguments}}]})
            contenu = self._executer("score_inputs", arguments, tour)
            conversation.append({"role": "tool", "tool_name": "score_inputs", "content": contenu})
            return True
        if not regles.criteres(message, tour.langue.code, self.vocabulaire):
            return False
        criteres: dict = {}
        for m in [*(h.content for h in tour.requete.history if h.role == "user"), message]:
            criteres.update(regles.criteres(m, tour.langue.code, self.vocabulaire))
        tour.cherche_par_code = True
        conversation.append({"role": "assistant", "content": "", "tool_calls": [
            {"function": {"name": "search_zones", "arguments": criteres}}]})
        contenu = self._executer("search_zones", dict(criteres), tour)
        conversation.append({"role": "tool", "tool_name": "search_zones", "content": (
            "Recherche faite par le code avec les critères de la conversation. " + contenu +
            "\nRédige maintenant ta réponse avec ces résultats.")})
        return True

    def _preparer_conseil(self, tour: Tour, avis, conversation: list[dict]) -> None:
        """B20 (D-BF20) : le conseil du graphe, puis les zones disponibles (outil de la plateforme, chiffres vérifiés)."""
        arguments = conseil.arguments_recherche(tour.requete.message)
        conversation.append({"role": "assistant", "content": "", "tool_calls": [
            {"function": {"name": "search_zones", "arguments": arguments}}]})
        self._executer("search_zones", arguments, tour)
        enveloppe = next((e for e in reversed(tour.enveloppes) if e.tool == "search_zones"), None)
        tour.conseil = conseil.preparer(tour, avis, enveloppe)
        conversation.append({"role": "tool", "tool_name": "search_zones", "content": conseil.contexte(tour)})

    def _gabarit_tunisien(self, tour: Tour, gabarit: str | None) -> str | None:
        """B10-tn : Qwen ne sait pas écrire le tunisien (études du 27-28/11). Avec des données, les lignes sont
        écrites par le code avec le lexique tunisien (commun/langue/tunisien.yaml), dans l'écriture du visiteur ;
        sans données, une salutation, un remerciement ou une question du modèle qui n'est pas en tunisien est
        remplacé par la phrase tunisienne correspondante."""
        t = tunisien.textes(tour.langue.ecriture)
        if tour.qualification:                                             # B13 : le score suit, écrit par le code
            return intro_tunisienne(tour, t)
        if tour.conseil:                                                   # B20 : le conseil suit, écrit par le code
            return ""
        actuelles = tour.enveloppes if tour.enveloppes else tour.memoire
        code = gabarit_sans_ia(actuelles, tour.table, "tn", tour.elargi or tour.elargi_par_code or len(
            [e for e in actuelles if e.tool == "search_zones"]) > 1, self.config.afifa.conversation.zones_max,
            ecriture=tour.langue.ecriture)
        if code is not None:
            return code
        message = tour.requete.message
        court = len(re.findall(r"[^\W_]+", message)) <= 3                 # « salem, 3andi projet… » : pas un simple salut
        if POLITESSE.match(message):
            return t["merci"]
        if SALUTATION.match(message) and court:
            return t["bonjour"]
        # Le tunisien libre du modèle n'est pas fiable (« A3a7a 9t7ab 5000 metre… », étude du 28/11) : sans données,
        # la réponse est toujours une phrase validée du lexique
        if tour.orienter:
            return t["inconnu"]
        return t["choix"] if tour.choix else t["question"]

    def _relance_pure(self, tour: Tour) -> bool:
        """Vrai si le message relance sur la réponse précédente sans rien apporter de nouveau : pas de lieu, de
        nombre ni d'activité, pas de « une autre », et pas une simple politesse (conversations du 28/11 : avec la
        mémoire, « Et à Monastir ? » recevait les zones de Gabès, et « Merci » répétait les chiffres)."""
        message = tour.requete.message
        nombre = re.search(r"(?<![^\W\d_])[\d٠-٩]+(?:[.,][\d٠-٩]+)?(?![^\W\d_])", message)   # « 9adeh » : une lettre
        if POLITESSE.match(message) or NOUVEAU.search(message) or nombre:
            return False
        if regles.gouvernorat(message) or regles.activite(message, self.vocabulaire):
            return False
        lieux = self.vocabulaire.lieux if self.vocabulaire else []
        from commun.llm.garde_arguments import normaliser
        texte = normaliser(message)
        return not any(re.search(rf"(?<![^\W_]){re.escape(normaliser(n))}(?![^\W_])", texte)
                       for lieu in lieux for n in [lieu.cle, *lieu.noms] if len(n) >= 3)

    def _noms_outils(self) -> list[str]:
        return [o["function"]["name"] for o in self.outils]

    @staticmethod
    def _conversation(tour: Tour) -> list[dict]:
        return conversation_initiale(tour.requete, tour.langue)

    def _agent_a_outils(self, tour: Tour, conversation: list[dict]) -> tuple[str | None, str]:
        """Les tours d'outils. Rend (gabarit du LLM ou None, source)."""
        if tour.qualification or tour.conseil:
            sortie = self.passerelle.generer("redaction", conversation, langue=tour.langue.code,
                                             valider=lambda g: self._controler(g, tour), essais=1,
                                             echeance=tour.echeance)
            tour.durees["llm"] += sortie.duree_ms
            tour.rejets += sortie.rejets
            return sortie.texte, sortie.source
        source = "llm"
        for _ in range(self.config.afifa.conversation.outils_tours_max):
            decision = self.passerelle.choisir_outils("agent_outils", conversation, self.outils,
                                                      langue=tour.langue.code, echeance=tour.echeance,
                                                      vocabulaire=self.vocabulaire)
            tour.durees["llm"] += decision.duree_ms
            if decision.source == "sans_ia":
                return None, "sans_ia"
            source = decision.source
            tour.notes_garde += decision.notes
            controle = self._message_de_controle(decision.notes, decision.precisions)
            appels = list(decision.appels)
            if not appels and (ecrit := appel_ecrit_en_texte(decision.texte, self._noms_outils())):
                appels, notes = garder_appels([ecrit], conversation, tour.langue.code, self.vocabulaire)
                tour.notes_garde += notes                                 # appel recopié en texte (étude, J02)
                decision = decision.model_copy(update={"texte": ""})
            if not appels:
                if controle and not decision.texte:                       # tous les appels ont été retirés
                    conversation.append({"role": "tool", "content": controle})
                    continue
                if tour.a_elargir is not None:                            # le LLM n'a pas élargi : le code le fait
                    self._elargir_par_le_code(tour, conversation)
                    continue
                if self._chercher_par_le_code(tour, conversation, decision.texte):
                    continue
                return decision.texte, source
            conversation.append({"role": "assistant", "content": decision.texte or "", "tool_calls": [
                {"function": {"name": a.nom, "arguments": a.arguments}} for a in appels]})
            for i, appel in enumerate(appels):
                contenu = self._executer(appel.nom, dict(appel.arguments), tour)
                if i == 0 and controle:
                    contenu += "\n\n" + controle
                conversation.append({"role": "tool", "content": contenu, "tool_name": appel.nom})
        return None, source                                                # 3 tours : rédaction forcée

    @staticmethod
    def _message_de_controle(notes: list[str], precisions: list[str]) -> str:
        lignes = []
        if notes:
            lignes.append("Contrôle automatique : ces critères ont été retirés de tes appels, car le visiteur ne "
                          "les a pas dits : " + " ; ".join(notes))
        if "activity" in precisions:
            lignes.append("Demande une précision au visiteur sur l'activité de son projet (poser_question_a_choix), "
                          "au lieu de la deviner.")
        return "\n".join(lignes)

    def _executer(self, nom: str, arguments: dict, tour: Tour) -> str:
        """Exécute un appel ; rend ce que le LLM en reçoit : des faits étiquetés, ou l'erreur à corriger."""
        tour.outils_appeles.append(nom)
        tour.appels.append((nom, dict(arguments)))
        if nom == "orienter_vers_afi":
            tour.orienter = True
            return ("Noté : le code ajoutera le contact officiel de l'AFI à ta réponse. Dis simplement que tu ne "
                    "sais pas, sans écrire de numéro ni d'adresse.")
        if nom == "poser_question_a_choix":
            choix = [str(c).replace("[", "").replace("]", "").strip()[:60] for c in arguments.get("choix") or []]
            choix = list(dict.fromkeys(c for c in choix if c))[:5]              # sans doublon (mesure B07)
            if GARANTIE.search(tour.requete.message):                         # étude, J06 : pas de « oui » à une garantie
                choix = [c for c in choix if not OUI_NON.match(c)]
                if len(choix) < 2:
                    tour.choix = []
                    return ("Pas de boutons ici : le visiteur demande une garantie. Écris qu'aucune attribution, "
                            "aucun lot et aucun prix ne sont garantis à l'avance, et que l'AFI décide.")
            tour.choix = choix
            return "Les boutons de choix seront ajoutés par le code : écris seulement la question."
        if nom == "score_inputs":
            arguments.setdefault("limit", 50)
        if nom == "search_zones":
            arguments.setdefault("limit", self.config.afifa.conversation.zones_max)
            deja_un_lieu = any(a.get("governorate") or a.get("near") for n, a in tour.appels[:-1]
                               if n == "search_zones")                       # élargissement voulu : on n'ajoute rien
            if not arguments.get("governorate") and not arguments.get("near") and not deja_un_lieu and \
                    (lieu := regles.gouvernorat(tour.requete.message)):          # étude, C01 : lieu oublié
                arguments["governorate"] = lieu
                tour.notes_garde.append(f"search_zones : gouvernorat « {lieu} » écrit par le visiteur, ajouté par "
                                        f"le code (le modèle l'avait oublié)")
            for cle, nom_critere in CRITERES.items():
                if arguments.get(cle) is not None:
                    tour.criteres.setdefault(nom_critere, arguments[cle])
        t0 = self._horloge()
        try:
            enveloppe = self.plateforme.outil(nom, **arguments)
        except PlateformeIndisponible as e:
            tour.panne_plateforme = True
            return f"Erreur : la plateforme de données ne répond pas ({e}). Ne donne aucun chiffre."
        except ErreurPlateforme as e:
            return f"Erreur de l'outil {nom} : {e}. Corrige l'appel ou pose une question au visiteur."
        finally:
            tour.durees["outils"] += (self._horloge() - t0) * 1000
        retirees: list[str] = []                                          # D-BNF14 : une page est une donnée
        enveloppe = enveloppe.model_copy(update={"data": perimetre.neutraliser(enveloppe.data, retirees),
                                                 "notes": perimetre.neutraliser(list(enveloppe.notes), retirees)})
        if retirees:
            tour.notes_garde.append(f"{nom} : {len(retirees)} passage(s) retiré(s), ils ressemblaient à une consigne "
                                    f"(D-BNF14) : " + " | ".join(retirees))
        tour.enveloppes.append(enveloppe)
        faits = tour.table.depuis_enveloppe(enveloppe)
        if nom == "score_inputs":
            tour.qualification = preparer(tour, enveloppe, self.config.score)
            if tour.qualification:
                return contexte_score(tour) + "\n" + "\n".join(n for n in enveloppe.notes if not pour_l_agent(n))
        notes = "\n".join(f"Consigne de l'outil (pour toi, ne la répète pas au visiteur) : {n}"
                          if pour_l_agent(n) else f"Note de l'outil (à dire au visiteur) : {n}"
                          for n in enveloppe.notes)
        if nom == "search_zones" and arguments.get("activity"):               # étude, L02 : interdiction inconnue
            sans_cahier = [z.get("name_fr") or z.get("code_zone") for z in (enveloppe.data or {}).get("zones") or []
                           if not z.get("has_zone_spec") and not z.get("ban_rule")]
            if sans_cahier:
                notes += ("\n" if notes else "") + ("Pas de cahier de zone pour " + ", ".join(map(str, sans_cahier)) +
                          " : on ne sait pas quelles activités y sont interdites ; ne dis ni « interdite » ni "
                          "« autorisée » pour ces zones.")
        vide = ""
        if nom == "search_zones":
            if (enveloppe.data or {}).get("zones"):
                tour.a_elargir = None                                     # le LLM a trouvé des zones
            else:
                vide = " Aucune zone." + self._conseil_elargir(arguments)
                if not tour.elargi_par_code:
                    tour.a_elargir = self._appel_elargi(arguments)
        return f"Résultat de {nom}.{vide}\n{tour.table.pour_llm(faits)}" + (f"\n{notes}" if notes else "")

    def _elargir_par_le_code(self, tour: Tour, conversation: list[dict]) -> None:
        """Q41 : après une recherche vide, le LLM a voulu répondre sans l'appel élargi conseillé. Le code le fait
        lui-même (surface retirée, lieu gardé), puis le LLM rédige avec ces résultats au tour suivant."""
        arguments, tour.a_elargir, tour.elargi_par_code = tour.a_elargir, None, True
        conversation.append({"role": "assistant", "content": "", "tool_calls": [
            {"function": {"name": "search_zones", "arguments": arguments}}]})
        contenu = self._executer("search_zones", dict(arguments), tour)
        conversation.append({"role": "tool", "tool_name": "search_zones", "content": (
            "Recherche élargie par le code (ta première recherche n'a rien donné). " + contenu +
            "\nRédige maintenant ta réponse avec ces zones, en disant ce qui diffère de la demande du visiteur.")})

    @staticmethod
    def _appel_elargi(arguments: dict) -> dict | None:
        """L'appel plus large après une recherche vide à plusieurs critères, dans l'ordre du plan par règles."""
        criteres = {k: v for k, v in arguments.items() if k in CRITERES and v is not None}
        if len(criteres) < 2:
            return None
        retire = next(k for k in ("min_area_m2", "activity", "governorate", "near") if k in criteres)
        return {**{k: v for k, v in criteres.items() if k != retire}, "limit": arguments.get("limit", 5)}

    @staticmethod
    def _conseil_elargir(arguments: dict) -> str:
        """Après une recherche vide à plusieurs critères : l'appel plus large à faire (le LLM décide, Q26).

        Un seul appel, dans l'ordre d'élargissement du plan par règles (surface, puis activité, puis gouvernorat) :
        au banc du 27/11, avec deux appels proposés, le 14B ne faisait que le moins utile (3000 m² partout,
        sans Sfax) et présentait Gabès comme « la plus proche ».
        """
        large = Afifa._appel_elargi(arguments)
        if large is None:
            return ""
        lieu = large.get("governorate") or large.get("near")
        presente = f"les zones de {lieu} les plus proches du besoin" if lieu else "les zones les plus proches du besoin"
        return (f" Avant de répondre, appelle search_zones({json.dumps(large, ensure_ascii=False)}), "
                f"puis présente {presente} en disant ce qui diffère de la demande.")

    # -------------------------------------------------- nœud 7 : contrôle

    def _controler(self, gabarit: str, tour: Tour) -> list[str]:
        gabarit = assembler(gabarit, tour) if tour.qualification else (
            conseil.assembler(gabarit, tour) if tour.conseil else gabarit)
        message = tour.requete.message
        ecriture = ecriture_parasite(gabarit)
        motifs = ([ecriture] if ecriture else []) + (
            [f"réponse en français à une question en {NOMS_LANGUES[tour.langue.code]} : réponds en "
             f"{NOMS_LANGUES[tour.langue.code]}"] if langue_de_reponse_fausse(tour.langue.code, gabarit) else [])
        if NOM_D_OUTIL.search(gabarit):
            motifs.append("un nom d'outil interne est écrit pour le visiteur : retire-le")
        motifs += prix_au_m2_faux(gabarit, tour.table, message)
        motifs += affirmations_sans_verdict(gabarit, tour.enveloppes + tour.memoire, tour.table) + controler_gabarit(
            gabarit, tour.table, message_visiteur=message, langue=tour.langue.code)
        if motifs:
            return motifs
        texte = remplir(gabarit, tour.table, tour.langue.code)
        v = self._verifier(texte, tour)
        return v.motifs + v.balises_rejetees

    def _verifier(self, texte: str, tour: Tour):
        reponse = ReponseAgent(texte=texte, faits=tour.table.faits, notes=tour.notes_visiteur(), source="llm")
        ecriture = "arabe" if tour.langue.ecriture == "arabe" else None
        return verifier(reponse, enveloppes=tour.enveloppes + tour.memoire, message_visiteur=tour.requete.message,
                        langue=tour.langue.code, ecriture=ecriture)

    def _finaliser(self, gabarit: str, tour: Tour) -> tuple[str, VerificationReponse]:
        gabarit = assembler(gabarit, tour) if tour.qualification else (
            conseil.assembler(gabarit, tour) if tour.conseil else gabarit)
        texte = remplir(gabarit, tour.table, tour.langue.code).strip()
        v = self._verifier(texte, tour)
        if tour.langue.code == "ar":
            texte = arabiser(texte)
        if tour.choix:
            texte += "\n" + " ".join(f"[[CHOIX:{c}]]" for c in tour.choix)
        return texte, VerificationReponse(ok=v.ok, chiffres_controles=v.chiffres_controles,
                                          rejets=v.motifs + v.balises_rejetees)

    # -------------------------------------------------- sans IA (D-BNF4)

    def _plan_par_regles(self, tour: Tour) -> None:
        if (arguments := arguments_score(tour.requete.message, self.vocabulaire)):
            self._executer("score_inputs", arguments, tour)
            return
        criteres = regles.criteres(tour.requete.message, tour.langue.code, self.vocabulaire)
        if not criteres:
            return
        self._executer("search_zones", dict(criteres), tour)
        if zones_des_enveloppes(tour.enveloppes) or tour.panne_plateforme or len(criteres) < 2:
            return
        tour.elargi = True
        for retire in ("min_area_m2", "activity", "governorate"):        # élargir : la région du visiteur d'abord
            if retire in criteres:
                self._executer("search_zones", {k: v for k, v in criteres.items() if k != retire}, tour)

    def _sortie_sans_ia(self, tour: Tour, debut: float) -> ReponseChat:
        if not (tour.qualification or tour.conseil or tour.panne_plateforme) and \
                not zones_des_enveloppes(tour.enveloppes + tour.memoire) and not tour.memoire and \
                all(e.tool == "search_zones" for e in tour.enveloppes):
            # Campagne de la grille (F-2) : « En fait il me faut 5000 m² », deux rédactions refusées et aucune zone
            # cherchée : le secours cherche avec les critères de toute la conversation (le plus récent l'emporte)
            criteres: dict = {}
            for m in [*(h.content for h in tour.requete.history if h.role == "user"), tour.requete.message]:
                criteres.update(regles.criteres(m, tour.langue.code, self.vocabulaire))
            if criteres:
                self._executer("search_zones", dict(criteres), tour)
        intro = (intro_tunisienne(tour, tunisien.textes(tour.langue.ecriture))
                 if tour.qualification and tour.langue.code in MAGHREB else "")
        if (tour.qualification or tour.conseil) and not self._controler(intro, tour):   # B13, B20 : sans IA
            texte, verification = self._finaliser(intro, tour)
            return self._reponse(tour, debut, texte, "sans_ia", verification)
        actuelles = tour.enveloppes if zones_des_enveloppes(tour.enveloppes) else tour.enveloppes + tour.memoire
        gabarit = gabarit_sans_ia(actuelles, tour.table, tour.langue.code, tour.elargi or len(
            [e for e in tour.enveloppes if e.tool == "search_zones"]) > 1, self.config.afifa.conversation.zones_max,
            ecriture=tour.langue.ecriture)
        if gabarit is not None and not self._controler(gabarit, tour):
            texte, verification = self._finaliser(gabarit, tour)
            return self._reponse(tour, debut, texte, "sans_ia", verification, gabarit=gabarit)
        tour.choix = []
        return self._reponse(tour, debut, self._texte_secours(tour), "sans_ia", VerificationReponse(ok=True))

    def _texte_secours(self, tour: Tour) -> str:
        """Le message poli de B02 ; le contact de l'AFI est ajouté par _reponse."""
        tour.orienter = True
        return message_indisponible(tour.langue.code)

    # -------------------------------------------------- nœud 8 : sortie

    def _reponse(self, tour: Tour, debut: float, texte: str, source: str, verification: VerificationReponse,
                 gabarit: str | None = None) -> ReponseChat:
        contact = self.config.afifa.contact_afi
        texte = accorder(self._precisions(tour, self._presentation_apres_recherche(tour, texte)))
        sans_resultat = bool(tour.enveloppes) and not zones_des_enveloppes(tour.enveloppes) and \
            "search_zones" in tour.outils_appeles
        # D-BF6 : aucune donnée trouvée et pas de question au visiteur → on oriente vers l'AFI, même si le LLM
        # a oublié d'appeler orienter_vers_afi.
        sans_donnee = not (tour.enveloppes or tour.memoire) and not tour.choix and \
            not re.search(r"[?؟]", texte) and not tour.sans_contact          # une question posée : pas de contact
        sources = self._sources(tour)
        if (tour.orienter or tour.panne_plateforme or sans_resultat or sans_donnee) and contact is not None:
            texte = f"{texte}\n\n{contact.texte}"
            sources.append(SourceReponse(citation=contact.source, url=contact.url))
        tour.suggestions = self._suggestions(tour, texte)
        if tour.suggestions:                                               # D-GR5 : boutons des questions suivantes
            texte = f"{texte}\n" + " ".join(f"[[CHOIX:{s}]]" for s in tour.suggestions)
        etapes, faits_etapes = construire_etapes(tour, texte)
        utilises = set(ETIQUETTE.findall(gabarit or "")) | faits_etapes
        if tour.qualification:
            utilises |= tour.qualification["faits"]
        if tour.conseil:
            utilises |= tour.conseil["faits"]
        utilises |= tour.faits_presentes
        zones = sorted({b.split(":")[1] for b in _balises_zone(texte)})
        intention = next((INTENTIONS[n] for n in tour.outils_appeles if n in INTENTIONS), None)
        voix = lecture_voix.texte_a_lire(texte, tour.langue.code, tour.langue.ecriture, self.config.moteurs.synthese,
                                    contact.texte if contact is not None else None)        # D-BF8
        return ReponseChat(
            message=texte,
            log_id=f"{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}-{uuid.uuid4().hex[:6]}",
            source=source, action={"ouvrir_zone": zones[0]} if len(zones) == 1 else None,
            langue=tour.langue, intention=intention, criteres=tour.criteres, etapes=etapes,
            score=tour.qualification["score"] if tour.qualification else None,
            alternatives=tour.qualification["alternatives"] if tour.qualification else [],
            raisonnement=tour.conseil["conseil"].model_dump() if tour.conseil else None,
            tableau=tour.tableau, graphique=tour.graphique, suggestions=tour.suggestions,
            faits=[f for f in tour.table.faits if f.id in utilises], sources=sources,
            notes=tour.notes_visiteur(), verification=verification, voix=voix,
            durees_ms={"total": round((self._horloge() - debut) * 1000, 1), "llm": round(tour.durees["llm"], 1),
                       "outils": round(tour.durees["outils"], 1)})

    @staticmethod
    def _sources(tour: Tour) -> list[SourceReponse]:
        vues: dict[str, SourceReponse] = {}
        for e in tour.enveloppes + tour.memoire:
            for s in e.sources:
                if s.source_id not in vues:
                    vues[s.source_id] = SourceReponse(
                        source_id=s.source_id, citation=f"Plateforme de données de l'AFI, source « {s.source_id} »",
                        date=s.data_as_of or s.last_success)
        return list(vues.values())


# Campagne de la grille (F-1, 28/11) : « 159 lots libres à partir de 159 DT/m² » (prix inconnu) : le nombre écrit en
# clair passait, car il existe dans les outils (159 lots). Un nombre devant « DT/m² » doit être un prix au m².
PRIX_EN_CLAIR = re.compile(r"(?<![\w{.,])(\d[\d\s\u202f\u00a0.,]*\d|\d)\s*(?:DT|TND|dinars?|دينار)\s*(?:/|par|per|pro|للمتر)\s*(?:m²|m2|م²|المربع)?",
                           re.IGNORECASE)


def prix_au_m2_faux(gabarit: str, table: TableFaits, message_visiteur: str = "") -> list[str]:
    prix = {Decimal(str(f.valeur)) for f in table.faits
            if isinstance(f.valeur, (int, float)) and (f.unite == "DT/m²" or f.chemin.endswith("price_m2"))}
    # campagne de 300 tours (29/11) : « Zones de l'AFI à 40 DT/m² au plus » reprend le budget du visiteur
    for n in re.findall(r"\d+(?:[.,]\d+)?", re.sub(r"(?<=\d)[\s\u202f\u00a0](?=\d{3})", "", message_visiteur)):
        prix.add(Decimal(n.replace(",", ".")))
    motifs = []
    for m in PRIX_EN_CLAIR.finditer(gabarit):
        brut = re.sub(r"[\s\u202f\u00a0]", "", m.group(1)).replace(",", ".")
        try:
            valeur = Decimal(brut)
        except Exception:                                                  # noqa: BLE001 - « 1.000.000 »
            continue
        if valeur not in prix:
            motifs.append(f"« {m.group(0).strip()} » : ce nombre n'est le prix au m² d'aucune zone des outils ; "
                          f"écris l'étiquette du prix ({{F…}} DT/m²), ou dis que le prix n'est pas connu")
    return motifs


# Grille du 28/11 : « مع 2 lots libres » ; les balises [[…]] ne sont pas touchées
FRANCAIS_EN_ARABE = [(re.compile(r"(?<![\u0621-\u064A])لوت(?:ات)? (?:خاليين|خالية|فارغة|شاغرة|متاحة)(?![\u0621-\u064A])"),
                      "مقاسم شاغرة"),
                     (re.compile(r"(?<![\u0621-\u064A])([وفب]?)اللوت(?![\u0621-\u064A])"), r"\1المقسم"),
                     (re.compile(r"(?<![\u0621-\u064A])لوت(?:ات)?(?![\u0621-\u064A])"), "مقاسم"),
                     (re.compile(r"\blots? (?:libres?|disponibles?)\b", re.IGNORECASE), "مقاسم شاغرة"),
                     (re.compile(r"\blots\b", re.IGNORECASE), "مقاسم"), (re.compile(r"\blot\b", re.IGNORECASE), "مقسم")]


# Exemples du récapitulatif (28/11) : « 1 lots libres » ; le singulier après 1, hors des balises
SINGULIERS = [(re.compile(r"(?<![\d.,])\b1 lots fer8in\b"), "1 lot fer8"),
              (re.compile(r"(?<![\d.,])\b1 lots libres\b"), "1 lot libre"), (re.compile(r"(?<![\d.,])\b1 lots\b"), "1 lot"),
              (re.compile(r"(?<![\d.,])\b1 free plots\b"), "1 free plot"),
              (re.compile(r"(?<![\d.,])\b1 freie Grundstücke\b"), "1 freies Grundstück")]


def accorder(texte: str) -> str:
    morceaux = re.split(r"(\[\[[^\]]*\]\])", texte)
    for i in range(0, len(morceaux), 2):
        for motif, mot in SINGULIERS:
            morceaux[i] = motif.sub(mot, morceaux[i])
    return "".join(morceaux)


def arabiser(texte: str) -> str:
    morceaux = re.split(r"(\[\[[^\]]*\]\])", texte)
    for i in range(0, len(morceaux), 2):
        for motif, mot in FRANCAIS_EN_ARABE:
            morceaux[i] = motif.sub(mot, morceaux[i])
    return "".join(morceaux)


def _balises_zone(texte: str) -> list[str]:
    return BALISE_ZONE.findall(texte)
