"""Ce que le code écrit pour le suivi d'un appel d'offres (A-BF08, A-BF10, A-BF11) et ses alertes (A-BF16).

Chaque date et chaque nombre passe par une étiquette {Fn} : dates de la ligne de `tender_deadlines`
(préfixe « [i]. »), paramètres des règles de `deadline_rules` (« 45 » de l'alerte J120 − 45, « 15 » jours d'évaluation,
article 72), échéance de `deadline` pour l'art. 72 quand la date du dossier complet est donnée. Texte en français
(gabarits arabes avec B38).
"""
from __future__ import annotations

from afif.suivi.moteur import LIBELLES_STATUT, Alerte, Date, Etape
from commun.contrats import Fait

STATUTS_ETAPE = {"fait": "fait", "en_cours": "en cours", "a_venir": "à venir", "non_saisi": "non saisi",
                 "sans_objet": "sans objet (infructueux)"}
NIVEAUX = {"rappel": "RAPPEL", "alerte": "ALERTE", "depassement": "DÉPASSEMENT", "information": "INFORMATION"}
LIBELLES_DATES = {"j0": "J0", "echeance_calendaires": "échéance en jours calendaires (tableau AFI)",
                  "echeance_ouvrables": "échéance en jours ouvrables (note DG)", "limite_validite":
                  "avant la fin de validité des offres, J120", "j60": "J60", "j90": "J90", "j120": "J120",
                  "publication_tuneps": "publication TUNEPS", "publication_prevue": "date prévue au tableau de suivi",
                  "ouverture_plis": "ouverture des plis", "envoi_evaluation": "envoi à l'évaluation",
                  "rapport": "rapport d'évaluation", "commission": "réunion de la commission",
                  "conseil": "conseil d'administration", "signature": "signature",
                  "enregistrement": "enregistrement du contrat"}
ECHEANCES_EVAL = ("echeance_calendaires", "echeance_ouvrables")
REFERENCES = {"j0": "J0", "sent_eval_date": "envoi à l'évaluation"}


class Etiquettes:
    """Retrouve l'étiquette {Fn} d'un chemin de données (dans la ligne de l'appel d'offres ou dans les règles)."""

    def __init__(self, faits_ao: list[Fait], prefixe: str, faits_regles: list[Fait], regles: list[dict]):
        self.ao = {f.chemin: f"{{{f.id}}}" for f in faits_ao}
        self.prefixe = prefixe
        self.regles = {f.chemin: f"{{{f.id}}}" for f in faits_regles}
        self.indices = {r["rule_id"]: i for i, r in enumerate(regles)}

    def date(self, d: Date | None) -> str | None:
        return self.ao.get(f"{self.prefixe}{d.chemin}") if d else None

    def champ(self, cle: str) -> str | None:
        return self.ao.get(f"{self.prefixe}{cle}")

    def regle(self, rule_id: str, chemin: str) -> str | None:
        i = self.indices.get(rule_id)
        return self.regles.get(f"[{i}].{chemin}") if i is not None else None


def _avance(e: Etiquettes) -> str:
    return e.regle("tracker-bid-validity", "params.alert_before_j120") or "(paramètre non lu)"


def _date_nommee(cle: str, d: Date, e: Etiquettes) -> str:
    return f"{LIBELLES_DATES.get(cle, cle)} le {e.date(d)}"


def ligne_etape(etape: Etape, e: Etiquettes, art72: str | None, avis: str | None = None) -> str:
    morceaux = [f"- {etape.libelle} : {STATUTS_ETAPE[etape.statut]}"]
    if etape.code == "publication":
        morceaux += [_date_nommee(c, d, e) for c, d in etape.dates.items()]
        if jours := e.champ("publication_days"):
            morceaux.append(f"durée de publicité : {jours} jours")
        if etape.note:
            morceaux.append(etape.note)
    elif etape.code == "validite" and etape.dates:
        jalons = []
        for cle, d in etape.dates.items():
            nom = f"alerte J120 − {_avance(e)}" if cle == "j120_alert" else LIBELLES_DATES.get(cle, cle)
            jalons.append(f"{nom} le {e.date(d)}")
        morceaux.append(", ".join(jalons))
    elif etape.code == "evaluation" and etape.dates:
        quinze = e.regle("spec-eval-15-working", "n")
        if echeances := [_date_nommee(c, d, e) for c, d in etape.dates.items() if c in ECHEANCES_EVAL]:
            morceaux.append(" ou ".join(echeances))
        morceaux += [_date_nommee(c, d, e) for c, d in etape.dates.items() if c not in ECHEANCES_EVAL]
        if (duree := e.champ("eval_days")) and etape.statut == "en_cours":
            morceaux.append(f"durée d'évaluation à ce jour : {duree} jours")
        morceaux.append(f"conflit ouvert des {quinze} jours, non tranché")
    else:
        morceaux += [_date_nommee(c, d, e) for c, d in etape.dates.items()]
    if etape.code == "controle":
        # avis tel que saisi dans le tableau ; un texte avec des chiffres n'est pas recopié
        if avis and "commission" in etape.dates and not any(c.isdigit() for c in avis):
            morceaux.append(f"avis saisi : {avis}")
        duree = e.regle("deadline-art72-opinion", "n")
        article = e.regle("deadline-art72-opinion", "article")
        morceaux.append(f"délai de {duree} jours (article {article})" if duree and article else "délai de l'art. 72")
        morceaux.append(art72 or "déclencheur à saisir : date de réception du dossier complet par la commission "
                                 "(complétude constatée par un agent habilité)")
    elif etape.note and etape.code not in ("evaluation", "publication"):
        morceaux.append(etape.note)
    return " ; ".join(morceaux) + "."


def ligne_alerte(alerte: Alerte, e: Etiquettes) -> str:
    libelle = alerte.libelle.replace("J120 − 45", f"J120 − {_avance(e)}")
    if "15 jours" in libelle and (quinze := e.regle("spec-eval-15-working", "n")):
        libelle = libelle.replace("15 jours", f"{quinze} jours")
    morceaux = [f"- [{NIVEAUX[alerte.niveau]}] {libelle}", f"origine : {alerte.origine}"]
    if alerte.reference:
        nom = REFERENCES.get(alerte.reference.chemin, alerte.reference.chemin)
        morceaux.append(f"date de référence : {nom} le {e.date(alerte.reference)}")
    if alerte.echeance:
        morceaux.append(f"échéance : le {e.date(alerte.echeance)}")
    if alerte.regle:
        morceaux.append(f"règle : {alerte.regle}")
    return " ; ".join(morceaux) + "."


def gabarit_ao(ao: dict, etapes: list[Etape], alertes: list[Alerte], e: Etiquettes, art72: str | None) -> str:
    statut = LIBELLES_STATUT.get(ao.get("status"), ao.get("status"))
    lignes = [f"Appel d'offres {ao.get('ref') or '(sans référence)'} — {ao.get('subject') or ''} : {statut}.",
              "Chronologie (statut de la plateforme, dates saisies au tableau de suivi et échéances recalculées) :"]
    lignes += [ligne_etape(x, e, art72, ao.get("committee_note")) for x in etapes]
    if alertes:
        lignes.append("Alertes à la date de consultation (calculées à la lecture, rien n'est envoyé) :")
        lignes += [ligne_alerte(a, e) for a in alertes]
    else:
        lignes.append("Aucune alerte ouverte à la date de consultation.")
    return "\n".join(lignes)


def gabarit_alertes(lignes_ao: list[tuple[dict, list[Alerte], Etiquettes]]) -> str:
    """Toutes les alertes ouvertes, appel d'offres par appel d'offres (pour la question « quelles alertes ? »)."""
    avec = [(ao, al, e) for ao, al, e in lignes_ao if al]
    if not avec:
        return "Aucune alerte ouverte sur les appels d'offres suivis à la date de consultation."
    lignes = ["Alertes ouvertes sur les appels d'offres suivis (calculées à la lecture, rien n'est envoyé) :"]
    for ao, al, e in avec:
        lignes.append(f"Appel d'offres {ao.get('ref') or '(sans référence)'} :")
        lignes += ["  " + ligne_alerte(a, e) for a in al]
    return "\n".join(lignes)
