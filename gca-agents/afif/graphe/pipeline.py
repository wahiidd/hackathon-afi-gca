"""Le fil simple d'Afif (B05, architecture.md §9.1) : garde → règles ou LLM → faits → gabarit → vérification.

    afif = Afif.depuis_config()
    reponse = afif.repondre(RequeteAfif(message="travaux de 450 000 DT TTC"))

Les nœuds, dans l'ordre :
1. langue : ar, fr ou tn (afif/langue.py, B38, A-BF01, Q81) ; les réponses écrites par le code sont rendues en
   arabe pour l'arabe et le tunisien en lettres arabes, en français (avec accueil tunisien) pour l'arabizi ;
2. garde A-BF18 (afif/garde.py) : une action réservée est refusée tout de suite, sans LLM ni outil ;
3. règles : si la catégorie ET le montant sont lus (graphe/regles.py), `procedure_for_amount` est appelé
   directement et le code écrit la réponse : exacte, en moins d'une seconde (A-BF04) ;
   une question sur une règle ou un article passe par l'aiguillage (graphe/aiguillage.py, Q70) : calcul d'échéance
   par `deadline` (A-ANX2, B30), réponse juridique citée (A-BF02, B34), les deux, ou une question de précision ;
   si un suivi d'appel d'offres est demandé (suivi/lecture.py), `tender_deadlines` (A-BF08, B32) ;
   si un marché en exécution est demandé (execution/lecture.py) : données FICTIVES + `deadline` (A-BF12, B39) ;
4. sinon, agent à outils : le LLM choisit parmi les SEULS outils d'Afif, `outils_tours_max` tours au plus (Q26) ;
   il écrit un gabarit avec les étiquettes {Fn} ;
5. contrôle : controler_gabarit puis verifier (D-BNF1, A-BF02) ; un rejet donne UN nouvel essai avec ses
   raisons, puis la réponse écrite par le code (Q29) ;
6. sortie : citation, « résumé non vérifié », source et date, « PROJET À VALIDER », ajoutés par le code ;
7. journal d'audit (afif/audit.py, B38, A-SEC, Q82) : chaque réponse est consignée, en ajout seul.
Aucune erreur brute ne remonte : au pire, un message poli sans chiffre.
"""
from __future__ import annotations

import logging
import re
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path

from afif.delais import moteur as moteur_delais
from afif.delais import redaction as redaction_delais
from afif.delais.lecture import DemandeDelai
from afif.delais.referentiel import LIBELLES_CATEGORIE, charger_referentiel
from afif.execution import moteur as execution_moteur
from afif.execution import redaction as redaction_execution
from afif.execution.lecture import DemandeExecution, lire_execution
from afif.commissions import chemin as commissions
from afif.suivi import moteur as suivi_moteur
from afif.suivi import redaction as redaction_suivi
from afif.suivi.lecture import DemandeSuivi, lire_suivi
from afif.communication.contrat import ReponseAfif, RequeteAfif, SourceReponse, VerificationReponse
from afif import langue as langues
from afif.audit import JournalAudit, profil_courant
from afif.garde import action_reservee, motifs_decision, refus
from afif.graphe import aiguillage, redaction
from afif.graphe.regles import lire_seuil
from afif.plan import chemin as plan_2026
from afif.plan.lecture import PlanLu, lire_plan_sql
from afif.penalites.chemin import chemin_penalite
from afif.pieces import chemin as pieces
from afif.penalites.regles import DemandePenalite, lire_penalite
from afif.veille import releve as veille_releve
from afif.veille import routes as veille_routes
from commun.config import Config, charger_config
from commun.contrats import Citation, EnveloppeOutil, ReponseAgent
from commun.langue.notes_outils import traduction, traduire
from commun.llm.passerelle import CORRECTION_CONTROLE, Passerelle
from commun.llm.sans_ia import message_indisponible
from commun.plateforme import ClientPlateforme, ErreurPlateforme, PlateformeIndisponible, schema_outil
from commun.verificateur import TableFaits, controler_gabarit, remplir, verifier
from commun.verificateur.faits import ETIQUETTE
from commun.verificateur.sources import MENTIONS_A_VERIFIER

journal = logging.getLogger("afif")
CONSIGNE = (Path(__file__).resolve().parents[1] / "consignes" / "agent_outils.md").read_text(encoding="utf-8")
OUTILS_AFIF = ["procedure_for_amount", "tender_deadlines", "late_penalty", "tuneps_notices", "jort_watch"]
# Outils appelés par le code seulement (chemins par règles), jamais proposés au LLM : décision Q54
OUTILS_CODE = ["deadline", "deadline_rules"]
# Enveloppes fabriquées par Afif : leurs notes sont déjà écrites par le code (jamais marquées « non traduite »)
ENVELOPPES_DU_CODE = {"plan_2026", "execution_fictive", "deadline_referentiel", "deadline_rules_referentiel", "freshness"}
TYPES = {"procedure_for_amount": "seuil_art50", "tender_deadlines": "delai", "late_penalty": "penalite",
         "tuneps_notices": "suivi_ao", "jort_watch": "veille"}
ARABIZI = re.compile(r"\b[a-z]*[2356789][a-z]+\b|\b[a-z]+[2356789][a-z]*\b", re.IGNORECASE)
NOMS_LANGUES = {"fr": "français", "ar": "arabe standard", "tn": "tunisien (en lettres latines)"}


def detecter_langue(message: str, choisie: str = "auto") -> str:
    """ar, tn ou fr (A-BF01 : Afif n'active que ces trois langues). Détail et écriture : afif/langue.py (B38)."""
    return langues.detecter(message, choisie).code


@dataclass
class Tour:
    """L'état d'un tour (un message de l'utilisateur)."""
    requete: RequeteAfif
    langue: str
    echeance: float
    table: TableFaits = field(default_factory=TableFaits)
    enveloppes: list[EnveloppeOutil] = field(default_factory=list)
    citations: list[Citation] = field(default_factory=list)
    notes_code: list[str] = field(default_factory=list)
    outils_appeles: list[str] = field(default_factory=list)
    rejets: list[list[str]] = field(default_factory=list)
    panne_plateforme: bool = False
    saisies: str = ""                     # données saisies par une personne (B35) : permises comme son message
    a_la_date: date | None = None         # date de situation des échéances calculées, pour le journal (A-ANX2)
    route: str = "route_typee"            # chemin suivi, pour le journal d'audit (B38) : garde, plan, llm…
    parle: langues.Langue | None = None   # langue et écriture détectées (B38) ; None : déduite de `langue`
    durees: dict[str, float] = field(default_factory=lambda: {"llm": 0.0, "outils": 0.0})

    def notes(self) -> list[str]:
        """Règle 2 : les notes des outils, celles du code, et « à vérifier » si un fait ne l'est pas."""
        notes: list[str] = []
        for n in [*(n for e in self.enveloppes for n in e.notes), *self.notes_code]:
            if n not in notes:
                notes.append(n)
        if any(f.verifie is False for f in self.table.faits) or any(c.verifie is False for c in self.citations):
            mention = MENTIONS_A_VERIFIER.get(self.langue, MENTIONS_A_VERIFIER["fr"])
            if mention not in notes:
                notes.append(mention)
        return notes

    def notes_affichees(self) -> list[str]:
        """Les mêmes notes, dans la langue de l'utilisateur (A-BF01) : chacune traduite par la table fixe, ou
        gardée telle quelle. Le vérificateur et le journal d'audit lisent les originaux."""
        langue = self.parle.rendu if self.parle else self.langue
        outils = {n for e in self.enveloppes if e.tool not in ENVELOPPES_DU_CODE for n in e.notes}
        rendues = (traduire(n, langue) if n in outils else traduction(n, langue) or n for n in self.notes())
        return list(dict.fromkeys(rendues))


class Afif:
    def __init__(self, config: Config, passerelle: Passerelle, plateforme: ClientPlateforme,
                 horloge: Callable[[], float] = time.monotonic, lire_plan: Callable[[], PlanLu] | None = None,
                 aujourd_hui: Callable[[], date] = date.today):
        self.config, self.passerelle, self.plateforme = config, passerelle, plateforme
        self._horloge = horloge
        self.lire_plan = lire_plan or (lambda: lire_plan_sql(config))     # B31 : plan 2026 (rôle afif_ro)
        self.aujourd_hui = aujourd_hui                      # date du jour : « aujourd'hui », situation d'une échéance
        self.outils = [schema_outil(n) for n in OUTILS_AFIF]
        self.journal_audit: JournalAudit | None = None      # B38 : posé par depuis_config (tests : un fichier temporaire)

    @classmethod
    def depuis_config(cls, config: Config | None = None) -> Afif:
        config = config or charger_config()
        afif = cls(config, Passerelle(config.moteurs), ClientPlateforme("afif"))
        afif.journal_audit = JournalAudit()                 # var/afif/audit.db, hors de Git
        return afif

    # -------------------------------------------------- le tour complet

    def repondre(self, requete: RequeteAfif) -> ReponseAfif:
        debut = self._horloge()
        parle = langues.detecter(requete.message, requete.lang)
        langue = parle.code

        # 2. garde A-BF18 : avant tout le reste, sans LLM ni outil
        trouvee = action_reservee(requete.message)
        if trouvee is not None:
            journal.info("action réservée bloquée : %s (%s)", trouvee.action, trouvee.motif)
            if requete.lang != "auto":                                    # B38 : la langue choisie l'emporte
                trouvee = trouvee.model_copy(update={"langue": requete.lang})
            tour = Tour(requete=requete, langue=trouvee.langue, echeance=0, route="garde")
            return self._reponse(tour, debut, refus(trouvee), "sans_ia", "action_reservee",
                                 projet=False, action=trouvee.action)

        tour = Tour(requete=requete, langue=langue, echeance=self.passerelle.fin_du_tour(), parle=parle,
                    route="chemin_type")
        try:
            if plan_2026.demande_plan(requete.message):                    # B31 : contrôle du plan, sans LLM
                tour.route = "chemin_type:plan"
                return plan_2026.chemin_plan(self, tour, debut)
            if pieces.demande_pieces(requete.message):                    # A-BF06 : pièces d'un dossier, sans LLM
                tour.route = "chemin_type:pieces"
                return pieces.chemin_pieces(self, tour, debut)
            if (penalite := lire_penalite(requete.message)) is not None:   # B33 : pénalité, sans LLM
                tour.route = "chemin_type:penalite"
                return chemin_penalite(self, tour, debut, penalite)
            demande = lire_seuil(requete.message)
            if demande.complete:                                          # 3. règles, sans LLM
                tour.route = "chemin_type:seuil"
                return self._chemin_seuil(tour, debut, demande)
            # 3 bis. délai (B30) ou réponse juridique (B34) ? règles fixes, puis LLM aiguilleur, sinon question (Q70)
            if (evident := aiguillage.cas_evident(self, tour)) is not None:
                tour.route = "aiguillage:regles"
                return aiguillage.repondre(self, tour, debut, evident)
            suivi = lire_suivi(requete.message, self.aujourd_hui())
            if suivi.reconnue:                                            # B32 : AO précis (n°/année), avant B35
                tour.route = "chemin_type:suivi_ao"
                return self._chemin_suivi(tour, debut, suivi, self.aujourd_hui())
            execution = lire_execution(requete.message)
            if execution.reconnue:                                        # B39 : exécution, DONNÉES FICTIVES
                tour.route = "chemin_type:execution"
                return self._chemin_execution(tour, debut, execution, self.aujourd_hui())
            if veille_routes.est_demande_de_veille(requete.message):                   # B37 : A-ANX1
                tour.route = "chemin_type:veille"
                return veille_releve.releve(self, tour, debut)
            if commissions.est_question_suivi(requete.message):                        # B35 : A-BF10, A-BF09
                tour.route = "chemin_type:commissions"
                return commissions.repondre_suivi(self, tour, debut)
            if commissions.est_question_referentiel(requete.message):                  # B35 : A-BF05
                tour.route = "chemin_type:commissions"
                return commissions.repondre_referentiel(self, tour, debut)
            tour.route = "aiguillage:llm"
            choix = aiguillage.choisir(self, tour)
            if (reponse := aiguillage.repondre(self, tour, debut, choix)) is not None:
                return reponse
            tour.route = "llm"
            return self._chemin_llm(tour, debut)                          # 4. LLM
        except Exception:                                                  # noqa: BLE001 - jamais d'erreur brute
            journal.exception("erreur inattendue dans le tour")
            tour.route += ":erreur"
            return self._reponse(tour, debut, message_indisponible(tour.langue), "sans_ia", "question_juridique",
                                 projet=False)

    # -------------------------------------------------- route typée du plan 2026 (B31 : A-BF04, A-CBF1)

    def controler_plan(self, langue: str = "fr", as_of: date | None = None) -> ReponseAfif:
        """Les lignes du plan 2026 contrôlées une à une (GET /afif/plan-2026/controle), sans LLM."""
        debut = self._horloge()
        requete = RequeteAfif(message="contrôle du plan 2026", lang=langue)
        tour = Tour(requete=requete, langue=langue, echeance=self.passerelle.fin_du_tour())
        try:
            return plan_2026.chemin_plan(self, tour, debut, as_of)
        except Exception:                                                  # noqa: BLE001 - jamais d'erreur brute
            journal.exception("erreur inattendue dans le contrôle du plan")
            return self._reponse(tour, debut, message_indisponible(langue), "sans_ia", "controle_plan",
                                 projet=False)
    # -------------------------------------------------- route typée des pénalités (B33 : A-BF14)

    def calculer_penalite(self, *, montant_ht: float, montant_definitif_ht: float, taux: str | float, jours: int,
                          langue: str = "fr") -> ReponseAfif:
        """Un projet de pénalité de retard (POST /afif/penalites), sans LLM. Montants HT."""
        debut = self._horloge()
        demande = DemandePenalite(montant_ht=montant_ht, montant_definitif_ht=montant_definitif_ht, taux=taux,
                                  jours=jours, taxe="HT")
        # les entrées tapées sont le « message » de l'utilisateur : leur écriture (« 1/1000 ») est permise
        requete = RequeteAfif(message=f"pénalité de retard : {montant_ht} DT HT, montant définitif "
                                      f"{montant_definitif_ht} DT HT, taux {taux}, {jours} jours", lang=langue)
        tour = Tour(requete=requete, langue=langue, echeance=self.passerelle.fin_du_tour())
        try:
            return chemin_penalite(self, tour, debut, demande)
        except Exception:                                                  # noqa: BLE001 - jamais d'erreur brute
            journal.exception("erreur inattendue dans le calcul de pénalité")
            return self._reponse(tour, debut, message_indisponible(langue), "sans_ia", "penalite", projet=False)

    # -------------------------------------------------- 3. chemin par règles (A-BF04)

    def _chemin_seuil(self, tour: Tour, debut: float, demande) -> ReponseAfif:
        params = {"category": demande.categorie, "amount_tnd": demande.montant, "tax": demande.taxe or "TTC"}
        self._executer("procedure_for_amount", params, tour)
        details = {"categorie": demande.categorie, "montant_lu": demande.montant, "taxe_lue": demande.taxe}
        if not tour.enveloppes:
            return self._reponse(tour, debut, message_indisponible(tour.langue), "sans_ia", "seuil_art50",
                                 projet=False, details=details)
        if demande.taxe is None:
            tour.notes_code.append(redaction.note_taxe_inconnue(tour.langue))
        enveloppe = tour.enveloppes[0]
        details["procedure"] = (enveloppe.data or {}).get("procedure")
        texte = self._texte_par_le_code(tour)
        if demande.taxe is None:
            texte = texte.replace("\n", "\n" + redaction.note_taxe_inconnue(tour.langue) + "\n", 1)
        return self._reponse(tour, debut, texte, "sans_ia", "seuil_art50", projet=True, details=details)

    # -------------------------------------------------- 3 bis. chemin des délais (A-ANX2, B30)

    def delai(self, regle: str, declencheur: date | None, unite: str | None = None,
              a_la_date: date | None = None) -> ReponseAfif:
        """Le délai d'une règle depuis la date de son déclencheur, sans LLM (route typée GET /afif/delais/calcul)."""
        debut = self._horloge()
        message = f"Délai {regle}" + (f" depuis le {declencheur.isoformat()}" if declencheur else "") + (
            f" ; situation au {a_la_date.isoformat()}" if a_la_date else "")
        tour = Tour(requete=RequeteAfif(message=message, lang="fr"), langue="fr", echeance=0)
        demande = DemandeDelai(regles=[regle], declencheur=declencheur, unite=unite)
        return self._chemin_delai(tour, debut, demande, a_la_date or self.aujourd_hui())

    def _chemin_delai(self, tour: Tour, debut: float, demande: DemandeDelai, a_la_date: date,
                      avant: str = "") -> ReponseAfif:
        """`avant` : une phrase écrite par le code (l'année supposée, Q70), placée en tête et vérifiée avec le reste."""
        tour.a_la_date = a_la_date
        referentiel = charger_referentiel()
        details: dict = {"regles": demande.regles, "declencheur": demande.declencheur,
                         "unite_demandee": demande.unite}
        if len(demande.regles) == 1 and demande.declencheur is not None:
            params = {"rule_id": demande.regles[0], "trigger_date": demande.declencheur.isoformat()}
            if demande.unite:
                params["unit_override"] = demande.unite
            retour = self._executer("deadline", params, tour, par_le_code=True)
            if not tour.enveloppes and "unknown deadline rule" in retour:      # A-ANX2 : règle du seul référentiel
                local = moteur_delais.enveloppe_calcul(referentiel, demande.regles[0], demande.declencheur,
                                                       demande.unite, a_la_date, self.aujourd_hui())
                if isinstance(local, str):
                    details["erreur"] = "version_inconnue"
                    return self._reponse(tour, debut, local, "sans_ia", "delai", projet=False, details=details)
                if local is not None:
                    tour.enveloppes.append(local)
                    tour.table.depuis_enveloppe(local)
            if not tour.enveloppes:
                details["erreur"] = "regle_inconnue" if "unknown deadline rule" in retour else "plateforme"
                return self._reponse(tour, debut, message_indisponible(tour.langue), "sans_ia", "delai",
                                     projet=False, details=details)
            enveloppe = tour.enveloppes[-1]
            d = enveloppe.data
            fiche = referentiel.fiche(d["rule_id"], (d.get("rule") or {}).get("document_kind"))
            faits = [f for f in tour.table.faits if f.appel_id == enveloppe.appel_id]
            if (c := redaction_delais.citation_delai(d.get("rule") or {}, enveloppe, fiche, d.get("verified"))):
                tour.citations.append(c)
            gabarit, etat = redaction_delais.gabarit_calcul(enveloppe, faits, fiche, a_la_date,
                                                            self.config.afif.alertes.rappel_jours_avant, tour.langue)
            if a_la_date != self.aujourd_hui():                                # A-ANX2 : reconstitution (Q5)
                gabarit += "\n" + moteur_delais.ligne_reconstitution(fiche, d, faits, a_la_date)
            details.update({"calcul": {
                "regle": d["rule_id"], "categorie": fiche.categorie, "libelle_categorie":
                    LIBELLES_CATEGORIE[fiche.categorie], "phase": fiche.phase, "declencheur": fiche.declencheur,
                "piece": fiche.piece, "responsable": fiche.responsable, "echeance": d.get("due_date"),
                "unite": d.get("unit"), "unite_de_la_regle": d.get("rule_unit"), "statut": d.get("status"),
                "detail": d.get("calculation"), "jalons": d.get("milestones"), "conflits": d.get("conflicts") or [],
                "situation": etat, "a_la_date": a_la_date}})
        else:
            self._executer("deadline_rules", {"scope": redaction_delais.portee(demande.regles)}, tour,
                          par_le_code=True)
            if not tour.enveloppes:
                details["erreur"] = "plateforme"
                return self._reponse(tour, debut, message_indisponible(tour.langue), "sans_ia", "delai",
                                     projet=False, details=details)
            enveloppe = tour.enveloppes[-1]
            indices = [i for i, r in enumerate(enveloppe.data) if r.get("rule_id") in demande.regles]
            if not indices and (local := moteur_delais.enveloppe_regles(referentiel, demande.regles, a_la_date)):
                tour.enveloppes.append(local)                                  # A-ANX2 : règles du seul référentiel
                tour.table.depuis_enveloppe(local)
                enveloppe = local
                indices = [i for i, r in enumerate(enveloppe.data) if r.get("rule_id") in demande.regles]
            if not indices:
                details["erreur"] = "regle_inconnue"
                return self._reponse(tour, debut, message_indisponible(tour.langue), "sans_ia", "delai",
                                     projet=False, details=details)
            fiches = [referentiel.fiche(enveloppe.data[i]["rule_id"]) for i in indices]
            faits = [f for f in tour.table.faits if f.appel_id == enveloppe.appel_id]
            if len(indices) == 1:
                r = enveloppe.data[indices[0]]
                if (c := redaction_delais.citation_delai(r, enveloppe, fiches[0], r.get("verified"))):
                    tour.citations.append(c)
                gabarit = redaction_delais.gabarit_regle(enveloppe, faits, indices[0], fiches[0],
                                                         demander_date=demande.declencheur is None)
            else:
                gabarit = redaction_delais.gabarit_choix(enveloppe, faits, indices, fiches)
        if (reserve := redaction_delais.reserve_suspension(tour.requete.message, tour.langue)):
            gabarit += "\n" + reserve
        texte = (avant + "\n" if avant else "") + remplir(gabarit, tour.table, tour.langue) + "\n" + redaction.bloc_sources(
            tour.citations, tour.enveloppes, tour.langue)
        return self._reponse(tour, debut, texte, "sans_ia", "delai", projet=True, details=details)

    # -------------------------------------------------- 3 ter. suivi des appels d'offres (A-BF08, A-BF10, A-BF11, B32)

    def suivi_ao(self, row_no: int | None = None, a_la_date: date | None = None,
                 dossier_complet_le: date | None = None) -> ReponseAfif:
        """Chronologie et alertes d'un appel d'offres (row_no), ou toutes les alertes (row_no None). Sans LLM."""
        debut = self._horloge()
        a_la_date = a_la_date or self.aujourd_hui()
        message = (f"Suivi de l'appel d'offres (ligne {row_no})" if row_no else "Alertes des appels d'offres") + \
            f" au {a_la_date.isoformat()}" + (f" ; dossier complet reçu le {dossier_complet_le.isoformat()}"
                                              if dossier_complet_le else "")
        tour = Tour(requete=RequeteAfif(message=message, lang="fr"), langue="fr", echeance=0)
        demande = DemandeSuivi(alertes=row_no is None, dossier_complet_le=dossier_complet_le)
        return self._chemin_suivi(tour, debut, demande, a_la_date, lignes=[row_no] if row_no else None)

    def _chemin_suivi(self, tour: Tour, debut: float, demande: DemandeSuivi, a_la_date: date,
                      lignes: list[int] | None = None) -> ReponseAfif:
        details: dict = {"ref": demande.ref, "a_la_date": a_la_date, "appels_d_offres": []}
        tour.a_la_date = a_la_date
        rappel = self.config.afif.alertes.rappel_jours_avant

        def indisponible(erreur: str) -> ReponseAfif:
            details["erreur"] = erreur
            return self._reponse(tour, debut, message_indisponible(tour.langue), "sans_ia", "suivi_ao",
                                 projet=False, details=details)

        if lignes is None and demande.ref is not None:                    # référence lue dans la question
            try:
                liste = self.plateforme.outil("tender_deadlines")
            except ErreurPlateforme:
                return indisponible("plateforme")
            lignes = [r["row_no"] for r in liste.data if r.get("ref") and (
                r["ref"] == demande.ref or demande.ref in r["ref"])][:3]
            if not lignes:
                details["erreur"] = "ao_inconnu"
                texte = (f"Aucun appel d'offres suivi ne porte la référence {demande.ref} dans le tableau de suivi "
                         "de la plateforme. Vérifiez la référence.")
                return self._reponse(tour, debut, texte, "sans_ia", "suivi_ao", projet=False, details=details)

        self._executer("deadline_rules", {"scope": "procurement"}, tour, par_le_code=True)
        regles = next((e for e in tour.enveloppes if e.tool == "deadline_rules"), None)
        if regles is None:
            return indisponible("plateforme")
        faits_regles = [f for f in tour.table.faits if f.appel_id == regles.appel_id]
        referentiel = charger_referentiel()
        for rule_id in ("tracker-bid-validity", "deadline-art72-opinion"):
            r = next((x for x in regles.data if x["rule_id"] == rule_id), None)
            if r and (c := redaction_delais.citation_delai(r, regles, referentiel.fiche(rule_id), r.get("verified"))):
                tour.citations.append(c)

        if lignes is None:                                                # toutes les alertes ouvertes
            self._executer("tender_deadlines", {}, tour)
            env = tour.enveloppes[-1]
            if env.tool != "tender_deadlines":
                return indisponible("plateforme")
            faits = [f for f in tour.table.faits if f.appel_id == env.appel_id]
            par_ao = []
            for i, ao in enumerate(env.data):
                al = suivi_moteur.alertes(ao, a_la_date, rappel)
                par_ao.append((ao, al, redaction_suivi.Etiquettes(faits, f"[{i}].", faits_regles, regles.data)))
                if al:
                    details["appels_d_offres"].append({"row_no": ao["row_no"], "ref": ao.get("ref"),
                                                       "statut": ao.get("status"),
                                                       "alertes": [a.model_dump() for a in al]})
            gabarit = redaction_suivi.gabarit_alertes(par_ao)
        else:
            morceaux = []
            art72 = None
            if demande.dossier_complet_le is not None:
                self._executer("deadline", {"rule_id": "deadline-art72-opinion", "trigger_date":
                                            demande.dossier_complet_le.isoformat()}, tour, par_le_code=True)
                d72 = tour.enveloppes[-1]
                if d72.tool == "deadline":
                    f72 = [f for f in tour.table.faits if f.appel_id == d72.appel_id]
                    etat = redaction_delais.situation(date.fromisoformat(d72.data["due_date"]), a_la_date,
                                                      rappel)
                    art72 = (f"dossier complet reçu le {redaction_delais._id(f72, 'trigger_date')} → avis attendu "
                             f"au plus tard le {redaction_delais._id(f72, 'due_date')} "
                             f"({redaction_delais.SITUATIONS[etat]})")
                    details["art72"] = {"dossier_complet_le": d72.data.get("trigger_date"),
                                        "echeance": d72.data.get("due_date"), "situation": etat,
                                        "regle": "deadline-art72-opinion"}
            for row_no in lignes:
                self._executer("tender_deadlines", {"row_no": row_no}, tour)
                env = tour.enveloppes[-1]
                if env.tool != "tender_deadlines":
                    return indisponible("plateforme")
                if not env.data:
                    continue
                ao = env.data[0]
                faits = [f for f in tour.table.faits if f.appel_id == env.appel_id]
                et = suivi_moteur.etapes(ao, a_la_date)
                al = suivi_moteur.alertes(ao, a_la_date, rappel)
                e = redaction_suivi.Etiquettes(faits, "[0].", faits_regles, regles.data)
                morceaux.append(redaction_suivi.gabarit_ao(ao, et, al, e,
                                                           None if ao.get("status") == "unsuccessful" else art72))
                details["appels_d_offres"].append({
                    "row_no": ao["row_no"], "ref": ao.get("ref"), "statut": ao.get("status"),
                    "etapes": [x.model_dump() for x in et], "alertes": [a.model_dump() for a in al],
                    "alertes_plateforme": [a.model_dump() for a in suivi_moteur.alertes_plateforme(ao)]})
            if not morceaux:
                details["erreur"] = "ao_inconnu"
                return self._reponse(tour, debut, message_indisponible(tour.langue), "sans_ia", "suivi_ao",
                                     projet=False, details=details)
            gabarit = "\n\n".join(morceaux)
        texte = remplir(gabarit, tour.table, tour.langue) + "\n" + redaction.bloc_sources(
            tour.citations, tour.enveloppes, tour.langue)
        return self._reponse(tour, debut, texte, "sans_ia", "suivi_ao", projet=True, details=details)

    # -------------------------------------------------- 3 quater. exécution sur données FICTIVES (A-BF12, A-BF13, A-BF15)

    def execution(self, ref: str | None = None, a_la_date: date | None = None) -> ReponseAfif:
        """Suivi d'exécution d'un marché fictif (ref), ou la liste des marchés fictifs (ref None). Sans LLM."""
        debut = self._horloge()
        a_la_date = a_la_date or self.aujourd_hui()
        message = (f"Suivi d'exécution du marché {ref}" if ref else "Marchés en exécution") + \
            f" au {a_la_date.isoformat()}"
        tour = Tour(requete=RequeteAfif(message=message, lang="fr"), langue="fr", echeance=0)
        return self._chemin_execution(tour, debut, DemandeExecution(ref=ref, liste=ref is None), a_la_date)

    def _deadline(self, tour: Tour, regle: str, declencheur: date) -> EnveloppeOutil | None:
        """`deadline` par le code ; un même calcul déjà fait dans le tour est réutilisé (mêmes faits, mêmes {Fn})."""
        params = {"rule_id": regle, "trigger_date": declencheur.isoformat()}
        deja = next((e for e in tour.enveloppes if e.tool == "deadline" and e.params == params), None)
        if deja is not None:
            return deja
        self._executer("deadline", params, tour, par_le_code=True)
        env = tour.enveloppes[-1] if tour.enveloppes else None
        return env if env is not None and env.tool == "deadline" and env.params == params else None

    def _chemin_execution(self, tour: Tour, debut: float, demande: DemandeExecution,
                          a_la_date: date) -> ReponseAfif:
        rappel = self.config.afif.alertes.rappel_jours_avant
        details: dict = {"donnees_fictives": True, "a_la_date": a_la_date, "marches": []}
        tour.a_la_date = a_la_date
        referentiel = charger_referentiel()
        refs = [demande.ref] if demande.ref else execution_moteur.references()
        analyses = []
        for ref in refs:
            env = execution_moteur.enveloppe(ref)
            if env is None:
                details["erreur"] = "marche_inconnu"
                texte = (f"{redaction_execution.AVERTISSEMENT}\nAucun marché fictif ne porte la référence {ref}. "
                         f"Marchés de démonstration : {', '.join(execution_moteur.references())}.")
                return self._reponse(tour, debut, texte, "sans_ia", "execution", projet=False, details=details)
            tour.enveloppes.append(env)
            tour.table.depuis_enveloppe(env)
            marche = env.data
            controles = execution_moteur.evaluer(marche, a_la_date, rappel,
                                                 lambda regle, jour: self._deadline(tour, regle, jour))
            avenants = execution_moteur.avenants(marche, a_la_date)
            analyses.append((env, marche, controles, avenants))
            details["marches"].append({"ref": marche["ref"], "fictif": True,
                                       "controles": [c.model_dump() for c in controles],
                                       "avenants": [a.model_dump() for a in avenants]})
        vus: set[str] = set()
        for e in tour.enveloppes:
            regle = (e.data or {}).get("rule") if e.tool == "deadline" else None
            if regle and regle.get("article") not in vus:
                vus.add(regle.get("article"))
                fiche = referentiel.fiche(e.data["rule_id"], regle.get("document_kind"))
                if (c := redaction_delais.citation_delai(regle, e, fiche, e.data.get("verified"))):
                    tour.citations.append(c)
        etiquettes = redaction_execution.Etiquettes(tour.table.faits)
        if demande.ref:
            env, marche, controles, avenants = analyses[0]
            gabarit = redaction_execution.gabarit_marche(marche, controles, avenants, etiquettes, env.appel_id)
        else:
            gabarit = redaction_execution.gabarit_liste([(m, c, a) for _, m, c, a in analyses])
        texte = remplir(gabarit, tour.table, tour.langue) + "\n" + redaction.bloc_sources(
            tour.citations, tour.enveloppes, tour.langue)
        return self._reponse(tour, debut, texte, "sans_ia", "execution", projet=True, details=details)

    def _texte_par_le_code(self, tour: Tour) -> str:
        """La réponse écrite par le code à partir des résultats de procedure_for_amount (règles ou repli)."""
        phrases = []
        for e in tour.enveloppes:
            if e.tool == "procedure_for_amount":
                faits = [f for f in tour.table.faits if f.appel_id == e.appel_id]
                phrases.append(remplir(redaction.gabarit_seuil(e, faits, tour.langue), tour.table, tour.langue))
        if not phrases:
            return message_indisponible(tour.langue)
        return "\n".join(phrases) + "\n" + redaction.bloc_sources(tour.citations, tour.enveloppes, tour.langue)

    # -------------------------------------------------- 4. chemin LLM (outils d'Afif seulement)

    def _conversation(self, tour: Tour) -> list[dict]:
        systeme = f"{CONSIGNE}\nL'utilisateur écrit en {NOMS_LANGUES[tour.langue]} : réponds de la même façon."
        historique = [m.model_dump() for m in tour.requete.history]
        return [{"role": "system", "content": systeme}, *historique,
                {"role": "user", "content": tour.requete.message}]

    def _chemin_llm(self, tour: Tour, debut: float) -> ReponseAfif:
        conversation = self._conversation(tour)
        gabarit, source = self._agent_a_outils(tour, conversation)
        if source != "sans_ia":
            motifs = self._controler(gabarit, tour) if gabarit is not None else ["aucune rédaction"]
            if motifs:
                if gabarit is not None:
                    tour.rejets.append(motifs)
                    conversation += [{"role": "assistant", "content": gabarit},
                                     {"role": "user", "content": CORRECTION_CONTROLE.format(
                                         motifs="\n".join(f"- {m}" for m in motifs))}]
                sortie = self.passerelle.generer("redaction", conversation, langue=tour.langue,
                                                 valider=lambda g: self._controler(g, tour),
                                                 essais=1 if gabarit is not None else 2, echeance=tour.echeance)
                tour.durees["llm"] += sortie.duree_ms
                tour.rejets += sortie.rejets
                gabarit, source = (sortie.texte, sortie.source) if sortie.source != "sans_ia" else (None, "sans_ia")
        type_demande = next((TYPES[n] for n in tour.outils_appeles if n in TYPES), "question_juridique")
        if source == "sans_ia" or gabarit is None:                         # repli écrit par le code (D-BNF4)
            texte = self._texte_par_le_code(tour)
            return self._reponse(tour, debut, texte, "sans_ia", type_demande,
                                 projet=bool(tour.enveloppes) and texte != message_indisponible(tour.langue))
        texte = self._finaliser(gabarit, tour)
        return self._reponse(tour, debut, texte, source, type_demande, projet=True, gabarit=gabarit)

    def _agent_a_outils(self, tour: Tour, conversation: list[dict]) -> tuple[str | None, str]:
        source = "llm"
        for _ in range(self.config.afif.outils_tours_max):
            decision = self.passerelle.choisir_outils("agent_outils_afif", conversation, self.outils,
                                                      langue=tour.langue, echeance=tour.echeance)
            tour.durees["llm"] += decision.duree_ms
            if decision.source == "sans_ia":
                return None, "sans_ia"
            source = decision.source
            if not decision.appels:
                return decision.texte, source
            conversation.append({"role": "assistant", "content": decision.texte or "", "tool_calls": [
                {"function": {"name": a.nom, "arguments": a.arguments}} for a in decision.appels]})
            for appel in decision.appels:
                contenu = self._executer(appel.nom, dict(appel.arguments), tour)
                conversation.append({"role": "tool", "content": contenu, "tool_name": appel.nom})
        return None, source

    def _executer(self, nom: str, arguments: dict, tour: Tour, par_le_code: bool = False) -> str:
        """Appelle un outil d'Afif ; rend ce que le LLM en reçoit : faits étiquetés, ou l'erreur à corriger.
        `par_le_code` : appel d'un chemin par règles, qui peut aussi utiliser OUTILS_CODE (jamais le LLM)."""
        tour.outils_appeles.append(nom)
        if nom not in OUTILS_AFIF and not (par_le_code and nom in OUTILS_CODE):
            return f"Erreur : « {nom} » n'est pas un outil d'Afif. Outils permis : {', '.join(OUTILS_AFIF)}."
        t0 = self._horloge()
        try:
            enveloppe = self.plateforme.outil(nom, **arguments)
        except PlateformeIndisponible as e:
            tour.panne_plateforme = True
            return f"Erreur : la plateforme de données ne répond pas ({e}). Ne donne aucun chiffre."
        except ErreurPlateforme as e:
            return f"Erreur de l'outil {nom} : {e}. Corrige l'appel ou pose une question à l'utilisateur."
        finally:
            tour.durees["outils"] += (self._horloge() - t0) * 1000
        tour.enveloppes.append(enveloppe)
        faits = tour.table.depuis_enveloppe(enveloppe)
        if nom == "procedure_for_amount" and (c := redaction.citation_regle(enveloppe)) is not None:
            tour.citations.append(c)
        notes = "\n".join(f"Note de l'outil (sera montrée à l'utilisateur) : {n}" for n in enveloppe.notes)
        procedure = (enveloppe.data or {}).get("procedure") if nom == "procedure_for_amount" else None
        lignes = [f"Résultat de {nom}." + (f" Procédure : {procedure}." if procedure else ""),
                  tour.table.pour_llm(faits)]
        return "\n".join(lignes) + (f"\n{notes}" if notes else "")

    # -------------------------------------------------- 5. contrôle et 6. sortie

    def _controler(self, gabarit: str, tour: Tour) -> list[str]:
        motifs = controler_gabarit(gabarit, tour.table, message_visiteur=tour.requete.message, langue=tour.langue)
        motifs += motifs_decision(gabarit)                      # A-SEC : un document ne fait rien « approuver »
        if motifs:
            return motifs
        v = self._verifier(self._completer(remplir(gabarit, tour.table, tour.langue), tour), tour, gabarit)
        return v.motifs + v.balises_rejetees

    def _completer(self, texte: str, tour: Tour) -> str:
        """Le texte du LLM, suivi des sources, citations et mentions écrites par le code."""
        return texte.rstrip() + "\n" + redaction.bloc_sources(tour.citations, tour.enveloppes, tour.langue)

    def _finaliser(self, gabarit: str, tour: Tour) -> str:
        return self._completer(remplir(gabarit, tour.table, tour.langue), tour)

    def _faits_cites(self, tour: Tour, gabarit: str | None, texte: str):
        if gabarit is not None:
            utilises = set(ETIQUETTE.findall(gabarit))
            return [f for f in tour.table.faits if f.id in utilises]
        return list(tour.table.faits) if texte else []

    def _verifier(self, texte: str, tour: Tour, gabarit: str | None):
        reponse = ReponseAgent(texte=texte, faits=self._faits_cites(tour, gabarit, texte), citations=tour.citations,
                               notes=tour.notes(), source="llm")
        return verifier(reponse, enveloppes=tour.enveloppes,
                        message_visiteur=f"{tour.requete.message} {tour.saisies}".strip(), langue=tour.langue)

    def _reponse(self, tour: Tour, debut: float, texte: str, source: str, type_demande: str, *, projet: bool,
                 action: str | None = None, gabarit: str | None = None, details: dict | None = None) -> ReponseAfif:
        # B38 (A-BF01) : une réponse écrite par le code est rendue dans la langue de l'utilisateur, avant vérification
        if source == "sans_ia" and type_demande != "action_reservee" and texte != message_indisponible(tour.langue):
            parle = tour.parle or langues.detecter("", tour.langue)
            texte = langues.rendre(texte, parle, ecrit_par_le_code=True)
        v = self._verifier(texte, tour, gabarit)
        if not v.ok:                                                       # jamais une réponse non vérifiée
            journal.error("réponse refusée par le vérificateur : %s", v.motifs + v.balises_rejetees)
            texte, projet = message_indisponible(tour.langue), False
            tour.citations, faits = [], []
            v2 = verifier(ReponseAgent(texte=texte, notes=tour.notes()), enveloppes=tour.enveloppes,
                          langue=tour.langue)
            verification = VerificationReponse(ok=v2.ok, chiffres_controles=v2.chiffres_controles,
                                               rejets=v.motifs + v.balises_rejetees)
        else:
            faits = self._faits_cites(tour, gabarit, texte)
            verification = VerificationReponse(ok=True, chiffres_controles=v.chiffres_controles)
        reponse = ReponseAfif(
            message=texte,
            log_id=f"{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}-{uuid.uuid4().hex[:6]}",
            source=source, type_demande=type_demande, langue=tour.langue, projet_a_valider=projet,
            action_reservee=action, faits=faits, citations=tour.citations, sources=self._sources(tour),
            notes=tour.notes_affichees(), verification=verification, details=details or {},
            durees_ms={"total": round((self._horloge() - debut) * 1000, 1), "llm": round(tour.durees["llm"], 1),
                       "outils": round(tour.durees["outils"], 1)})
        self._journaliser(tour, reponse)
        return reponse

    def _journaliser(self, tour: Tour, reponse: ReponseAfif) -> None:
        """B38 (A-SEC) : chaque réponse va au journal d'audit ; une panne du journal ne bloque pas la réponse."""
        if self.journal_audit is None:
            return
        try:
            self.journal_audit.ecrire_reponse(tour, reponse, tour.requete.profil or profil_courant.get())
        except Exception:                                                  # noqa: BLE001 - la réponse passe
            journal.exception("journal d'audit : écriture impossible (%s)", reponse.log_id)

    @staticmethod
    def _sources(tour: Tour) -> list[SourceReponse]:
        vues: dict[str, SourceReponse] = {}
        for e in tour.enveloppes:
            for s in e.sources:
                if s.source_id not in vues:
                    citation = {
                        execution_moteur.SOURCE_FICTIVE: "DONNÉES FICTIVES de démonstration (gca-agents), pas la "
                                                         "base de l'AFI",
                        moteur_delais.SOURCE_REFERENTIEL: moteur_delais.CITATION_SOURCE,
                    }.get(s.source_id, f"Plateforme de données de l'AFI, source « {s.source_id} »")
                    vues[s.source_id] = SourceReponse(source_id=s.source_id, citation=citation,
                                                      date=s.data_as_of or s.last_success)
        return list(vues.values())
