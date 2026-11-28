"""Suivi d'un appel d'offres (A-BF08, A-BF10, A-BF11) et alertes calculées à la lecture (A-BF16, annexe 2 §2.5).

Entrées : une ligne de `tender_deadlines` (plateforme) et les règles de `deadline_rules`. Aucun chiffre n'est
calculé ici : on compare des dates de la plateforme à la date de consultation pour dire où en est chaque étape
(fait, en cours, à venir, non saisi) et quelle alerte est ouverte. Aucune alerte n'est envoyée (pas de push) :
elles sont recalculées à chaque lecture (décision Q39). Chaque étape et chaque alerte est un « projet à valider ».

Chaque date garde son `chemin` dans la ligne (« j120 ») : la rédaction le transforme en étiquette {Fn}.
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Literal

from pydantic import BaseModel

Statut = Literal["fait", "en_cours", "a_venir", "non_saisi", "sans_objet"]
Niveau = Literal["rappel", "alerte", "depassement", "information"]

# Ordre des étapes de l'appel d'offres, et statut de la plateforme qui les marque comme faites (vue tender_deadlines)
ORDRE_STATUTS = ["not_started", "published", "under_evaluation", "before_committee", "awarded_awaiting_contract",
                 "signed"]
LIBELLES_STATUT = {"not_started": "non lancé", "published": "publié, offres en attente ou ouvertes",
                   "under_evaluation": "en évaluation", "before_committee": "devant la commission de contrôle",
                   "awarded_awaiting_contract": "attribué, contrat en attente de signature", "signed": "signé",
                   "unsuccessful": "infructueux"}
CLOS = {"signed", "unsuccessful"}


class Date(BaseModel):
    """Une date de la plateforme et son chemin dans la ligne de l'appel d'offres (pour l'étiquette {Fn})."""
    valeur: date
    chemin: str


class Etape(BaseModel):
    code: str
    libelle: str
    statut: Statut
    dates: dict[str, Date] = {}             # ex. {"echeance": …, "reference": …}
    regle: str | None = None                # rule_id de la plateforme
    note: str | None = None
    projet_a_valider: bool = True


class Alerte(BaseModel):
    type: str                               # j120_moins_45, validite_depassee, evaluation_depassee, …
    niveau: Niveau
    libelle: str
    origine: str                            # « règle tracker-bid-validity (tableau de suivi AFI) », « plateforme »
    regle: str | None
    reference: Date | None                  # date de référence (déclencheur)
    echeance: Date | None
    projet_a_valider: bool = True


def _date(ao: dict, cle: str) -> Date | None:
    valeur = ao.get(cle)
    return Date(valeur=date.fromisoformat(valeur[:10]), chemin=cle) if valeur else None


def _dates(ao: dict, **cles: str) -> dict[str, Date]:
    """Les dates brutes saisies dans la ligne : {nom affiché: colonne rendue par la plateforme}."""
    return {nom: d for nom, cle in cles.items() if (d := _date(ao, cle))}


def _franchi(statut: str, etape: str) -> bool:
    """L'appel d'offres a-t-il dépassé cette étape (selon le statut de la plateforme) ?"""
    if statut not in ORDRE_STATUTS or etape not in ORDRE_STATUTS:
        return False
    return ORDRE_STATUTS.index(statut) > ORDRE_STATUTS.index(etape)


def etapes(ao: dict, a_la_date: date) -> list[Etape]:
    """La chronologie de l'appel d'offres, de la publication au contrat (A-BF08, A-BF10, A-BF11)."""
    statut = ao.get("status") or "not_started"
    infructueux = statut == "unsuccessful"
    j0, j120 = _date(ao, "j0"), _date(ao, "j120")
    liste: list[Etape] = []

    def suivant(etape: str) -> Statut:
        if infructueux:
            return "sans_objet"
        if _franchi(statut, etape):
            return "fait"
        return "en_cours" if statut == etape else "a_venir"

    note_publication = None
    if "tuneps_date" not in ao:             # plateforme pas encore redémarrée avec les dates brutes
        note_publication = "date de publication non rendue par la plateforme"
    elif statut != "not_started" and not ao["tuneps_date"]:
        note_publication = "date de publication non saisie dans le tableau de suivi"
    liste.append(Etape(code="publication", libelle="Publication sur TUNEPS et réception des offres",
                       statut="fait" if statut != "not_started" else "a_venir",
                       dates=_dates(ao, publication_tuneps="tuneps_date", publication_prevue="plan_date"),
                       note=note_publication))
    liste.append(Etape(code="ouverture", libelle="Ouverture des plis (J0 = lendemain de l'ouverture)",
                       statut=("fait" if j0 and j0.valeur <= a_la_date else "a_venir") if j0 else "non_saisi",
                       dates=({"j0": j0} if j0 else {}) | _dates(ao, ouverture_plis="opening_at"),
                       regle="tracker-bid-validity"))
    eval_cal, eval_ouv = _date(ao, "eval_due_calendar"), _date(ao, "eval_due_working")
    if infructueux:
        statut_eval: Statut = "sans_objet"
    elif _franchi(statut, "under_evaluation"):
        statut_eval = "fait"
    else:
        statut_eval = "en_cours" if statut == "under_evaluation" else "a_venir"
    liste.append(Etape(code="evaluation", libelle="Évaluation des offres et rapport", statut=statut_eval,
                       dates={k: v for k, v in (("echeance_calendaires", eval_cal), ("echeance_ouvrables", eval_ouv))
                              if v} | _dates(ao, envoi_evaluation="sent_eval_date", rapport="report_date"),
                       regle="spec-eval-15-working",
                       note="conflit ouvert des 15 jours (calendaires ou ouvrables) : les deux échéances sont "
                            "montrées" if eval_cal else None))
    liste.append(Etape(code="controle", libelle="Avis de la commission de contrôle (art. 72)",
                       statut=suivant("before_committee"), regle="deadline-art72-opinion",
                       dates=_dates(ao, commission="committee_date"),
                       note="déclencheur à saisir : date de réception du dossier complet par la commission "
                            "(complétude constatée par un agent habilité)"))
    liste.append(Etape(code="attribution", libelle="Proposition d'attribution et décision (par l'organe habilité)",
                       statut="sans_objet" if infructueux else (
                           "fait" if statut in ("awarded_awaiting_contract", "signed") else "a_venir"),
                       dates=_dates(ao, conseil="board_date")))
    signe = statut == "signed"
    dates_signature = _dates(ao, signature="signed_date", enregistrement="registered_date")
    if j120 and not signe:
        dates_signature["limite_validite"] = j120
    signature_absente = statut == "awarded_awaiting_contract" and "signed_date" in ao and not ao["signed_date"]
    for code, libelle in (("approbation", "Approbation du marché"), ("signature", "Signature du marché"),
                          ("notification", "Notification au titulaire"),
                          ("garanties", "Garantie définitive (constitution) et restitution du cautionnement "
                                        "provisoire")):
        liste.append(Etape(code=code, libelle=libelle,
                           statut="sans_objet" if infructueux else ("fait" if signe and code in (
                               "approbation", "signature") else ("a_venir" if code in ("approbation", "signature")
                                                                 else "non_saisi")),
                           dates=dates_signature if code == "signature" else {},
                           regle="tracker-bid-validity" if code == "signature" else None,
                           note="pièce justificative non saisie dans nos données (rapprochement à faire)"
                           if code in ("notification", "garanties") and not infructueux else (
                               "date de signature non saisie dans le tableau de suivi"
                               if code == "signature" and signature_absente else None)))
    jalons = {k: d for k in ("j60", "j90", "j120_alert", "j120") if (d := _date(ao, k))}
    liste.append(Etape(code="validite", libelle="Validité des offres (J60, J90, alerte J120 − 45, J120)",
                       statut="sans_objet" if infructueux or signe else (
                           "non_saisi" if not jalons else ("fait" if j120 and j120.valeur < a_la_date else
                                                           "en_cours")),
                       dates=jalons, regle="tracker-bid-validity"))
    return liste


def alertes(ao: dict, a_la_date: date, rappel_jours: int) -> list[Alerte]:
    """Les alertes ouvertes à cette date (rappel, alerte, dépassement), avec origine, date de référence et règle."""
    statut = ao.get("status") or "not_started"
    if statut in CLOS or statut == "not_started":
        return []
    sortie: list[Alerte] = []
    j0, alerte, j120 = _date(ao, "j0"), _date(ao, "j120_alert"), _date(ao, "j120")
    origine_validite = "règle tracker-bid-validity (tableau de suivi des AO de l'AFI)"
    if alerte and j120:
        if a_la_date >= j120.valeur:
            sortie.append(Alerte(
                type="validite_depassee", niveau="depassement", regle="tracker-bid-validity",
                libelle="Validité des offres dépassée (J120) sans contrat signé : prorogation des offres à vérifier",
                origine=origine_validite, reference=j0, echeance=j120))
        elif a_la_date >= alerte.valeur:
            sortie.append(Alerte(
                type="j120_moins_45", niveau="alerte", regle="tracker-bid-validity",
                libelle="Alerte J120 − 45 atteinte : la validité des offres finit à J120 ; contrat à signer ou "
                        "prorogation à demander", origine=origine_validite, reference=j0, echeance=j120))
        elif alerte.valeur - a_la_date <= timedelta(days=rappel_jours):
            sortie.append(Alerte(
                type="j120_moins_45_rappel", niveau="rappel", regle="tracker-bid-validity",
                libelle="Rappel : l'alerte J120 − 45 approche", origine=origine_validite, reference=j0,
                echeance=alerte))
    if statut == "under_evaluation":
        envoi, rapport = _date(ao, "sent_eval_date"), _date(ao, "report_date")
        if rapport and rapport.valeur > a_la_date:           # rapport pas encore rendu à la date de consultation
            rapport = None
        fin = rapport.valeur if rapport else a_la_date
        for cle, origine in (("eval_due_calendar", "tableau de suivi AFI, jours calendaires"),
                             ("eval_due_working", "cahier des charges de l'assistant et note DG, jours ouvrables")):
            echeance = _date(ao, cle)
            if echeance and fin > echeance.valeur:
                retard = "Évaluation : rapport rendu après l'échéance" if rapport else "Évaluation en retard"
                sortie.append(Alerte(
                    type="evaluation_depassee", niveau="depassement",
                    regle="tracker-eval-15-calendar" if cle == "eval_due_calendar" else "spec-eval-15-working",
                    libelle=f"{retard} selon le {origine.split(',')[0]} (conflit des 15 jours non tranché)",
                    origine=origine, reference=envoi, echeance=echeance))
        if ao.get("needs_dg_authorisation") and not (envoi and envoi.valeur > a_la_date):
            sortie.append(Alerte(
                type="autorisation_dg", niveau="alerte", regle="tracker-eval-15-calendar",
                libelle="Évaluation de plus de 15 jours : autorisation de la Direction générale requise selon le "
                        "tableau de suivi", origine="tableau de suivi AFI", reference=envoi, echeance=None))
    return sortie


def alertes_plateforme(ao: dict) -> list[Alerte]:
    """Les alertes ouvertes enregistrées par la plateforme (procurement.alerts), montrées avec leur origine."""
    sortie = []
    for i, a in enumerate(ao.get("alerts") or []):
        echeance = Date(valeur=date.fromisoformat(a["due_date"]), chemin=f"alerts[{i}].due_date") \
            if a.get("due_date") else None
        sortie.append(Alerte(type=f"plateforme:{a.get('kind')}", niveau="information", regle=a.get("rule_id"),
                             libelle=f"Alerte enregistrée par la plateforme ({a.get('kind')})",
                             origine="plateforme (procurement.alerts)", reference=None, echeance=echeance))
    return sortie
