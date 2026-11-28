"""Ce que le code écrit pour un délai (A-ANX2) : règle, catégorie, déclencheur, détail du calcul, conflits, situation.

Aucun chiffre en clair : chaque durée et chaque date passe par une étiquette {Fn} de la table des faits, tirée du
résultat de `deadline` ou de `deadline_rules` (règle 1 de CLAUDE.md). Le texte est en français ; le tunisien et l'arabe
utilisent ce gabarit jusqu'à B38 (docs/a_faire.md).
"""
from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Literal

from afif.delais.referentiel import LIBELLES_CATEGORIE, RANG, FicheDelai
from afif.garde import normaliser
from commun.contrats import Citation, EnveloppeOutil, Fait

VERSION = re.compile(r"^(?P<texte>.*?)\s*\((?P<version>modifi[ée].*)\)\s*$")
UNITES = {"calendar": "jours calendaires", "working": "jours ouvrables"}
JOURS = {"saturday": "samedi", "sunday": "dimanche", "holiday": "jour férié"}
JALONS = {"J0": "J0", "J60": "J60", "J90": "J90", "J120": "J120"}
Situation = Literal["a_venir", "rappel", "echeance", "depassee"]
SITUATIONS = {"a_venir": "échéance à venir", "rappel": "rappel : l'échéance approche",
              "echeance": "échéance atteinte ce jour", "depassee": "échéance dépassée"}


REF_CAHIER = re.compile(r"\s*\[\d{1,2}\]")


def propre(texte: str | None) -> str:
    """Un texte de la plateforme sans ses renvois de cahier (« [06] ») : ce ne sont pas des chiffres à citer."""
    return REF_CAHIER.sub("", texte or "").strip()


def _id(faits: list[Fait], chemin: str) -> str | None:
    return next((f"{{{f.id}}}" for f in faits if f.chemin == chemin), None)


def portee(regles: list[str]) -> str:
    """La portée de deadline_rules à lire pour ces règles : celle des marchés, sauf règle de zone ou foncière."""
    premiere = regles[0]
    if premiere.startswith("zone-"):
        return "zone:" + premiere.split("-")[1]
    return "land" if premiere.startswith("land-") else "procurement"


def situation(echeance: date, a_la_date: date, rappel_jours: int) -> Situation:
    """La situation d'une échéance à une date (annexe 2, §2.5 : rappel, échéance, dépassement). Aucun chiffre écrit."""
    if a_la_date > echeance:
        return "depassee"
    if a_la_date == echeance:
        return "echeance"
    return "rappel" if echeance - a_la_date <= timedelta(days=rappel_jours) else "a_venir"


def citation_delai(regle: dict, enveloppe: EnveloppeOutil, fiche: FicheDelai,
                   verifie: bool | None) -> Citation | None:
    """La citation de la règle : texte, article, version ; rang selon la catégorie (A-BF03)."""
    document = regle.get("document")
    if not document:
        return None
    m = VERSION.match(document) if fiche.categorie == "reglementaire" else None
    texte, version = (m.group("texte"), m.group("version")) if m else (document, None)
    if fiche.categorie == "reglementaire" and version is None:
        version = "version initiale (non précisée)"
    source = enveloppe.sources[0]
    return Citation(citation=texte, url=None, date=source.data_as_of or source.last_success, verifie=verifie,
                    origine=f"outil:{enveloppe.tool}:{source.source_id}", source_a_jour=source.state == "ok",
                    rang=RANG.get(fiche.categorie), article=str(regle["article"]) if regle.get("article") else None,
                    version=version)


def _entete(resume: str, fiche: FicheDelai) -> list[str]:
    return [f"Délai : {propre(resume)} — {LIBELLES_CATEGORIE[fiche.categorie]}.",
            f"Phase : {fiche.phase}. Responsable : {fiche.responsable}."]


def _statut(statut: str | None, article: str | None, categorie: str) -> list[str]:
    if statut != "to_confirm":
        return []
    if not article:
        return ["Statut : À CONFIRMER. Aucun texte ni note datée ne fonde ce délai dans nos données : la note de la "
                "Direction générale n'a pas été fournie. Ce n'est pas un délai du décret des marchés publics ; il ne "
                "doit être activé qu'après validation de la note par l'administrateur juridique."]
    return [f"Statut : À CONFIRMER ({LIBELLES_CATEGORIE[categorie]}) : la règle fait l'objet d'un conflit ouvert "
            "entre documents."]


def gabarit_calcul(enveloppe: EnveloppeOutil, faits: list[Fait], fiche: FicheDelai, a_la_date: date | None,
                   rappel_jours: int, langue: str = "fr") -> tuple[str, Situation | None]:
    """Le résultat de `deadline`, avec le détail du calcul ; rend aussi la situation à la date demandée."""
    d = enveloppe.data
    regle = d.get("rule") or {}
    lignes = _entete(regle.get("summary") or d["rule_id"], fiche)
    declencheur, echeance, duree = _id(faits, "trigger_date"), _id(faits, "due_date"), _id(faits, "duration")
    lignes.append(f"Déclencheur : {fiche.declencheur}, le {declencheur} (pièce justificative : {fiche.piece}).")
    unite = UNITES.get(d.get("unit"), d.get("unit"))
    if d.get("milestones"):
        jalons = []
        for i, j in enumerate(d["milestones"]):
            libelle = j["label"]
            if libelle.startswith("J120-") or "alert" in libelle:
                avance = _id(faits, "rule.params.alert_before_j120")
                libelle = f"alerte J120 − {avance}" if avance else "alerte avant J120"
            jalons.append(f"{libelle} le {_id(faits, f'milestones[{i}].due_date')}")
        lignes.append(f"Calcul : J0 = lendemain de l'événement ({_id(faits, 'calculation.j0')}) ; "
                      f"{unite}, jamais reportés. Jalons : " + ", ".join(jalons) + ".")
    elif d.get("direction") == "before":
        lignes.append(f"Calcul : {declencheur} − {duree} {unite} → au plus tard le {echeance} (avant l'événement).")
    else:
        lignes.append(f"Calcul : {declencheur} + {duree} {unite}, le jour du déclencheur non compté → échéance "
                      f"le {echeance}.")
    calcul = d.get("calculation") or {}
    if d.get("unit") == "working":
        feries = [f"{_id(faits, f'calculation.skipped[{i}].day')} ({_raison(s['reason'])})"
                  for i, s in enumerate(calcul.get("skipped") or []) if s["reason"].startswith("holiday")]
        lignes.append("Jours ouvrables : du lundi au vendredi ; samedis, dimanches et jours fériés officiels non "
                      "comptés" + (f". Jours fériés dans la période : {', '.join(feries)}." if feries else
                                   " (aucun jour férié dans la période)."))
    if calcul.get("due_day_kind"):
        lignes.append(f"L'échéance tombe un {JOURS.get(calcul['due_day_kind'], calcul['due_day_kind'])} : aucune "
                      "règle de nos données ne dit de la reporter (à vérifier).")
    if d.get("special_case_due_date"):
        jours = _id(faits, "rule.params.special_case_days")
        lignes.append(f"Cas particulier prévu par le texte ({jours} jours) : échéance le "
                      f"{_id(faits, 'special_case_due_date')}.")
    if d.get("rule_unit") and d.get("unit") != d.get("rule_unit"):
        lignes.append(f"Lecture demandée en {unite} ; la règle elle-même est en "
                      f"{UNITES.get(d['rule_unit'], d['rule_unit'])}.")
    lignes += _statut(d.get("status"), regle.get("article"), fiche.categorie)
    if fiche.categorie == "reglementaire" and regle.get("document") and d.get("trigger_date"):
        lignes.append(_version_applicable(regle, d["trigger_date"], langue))
    for i, c in enumerate(d.get("conflicts") or []):
        autre = UNITES.get(c.get("other_unit"), c.get("other_unit") or "autre lecture")
        lignes.append(f"Conflit ouvert, non tranché : {propre(c.get('subject'))} D'un côté : {propre(c.get('side_a'))}. "
                      f"De l'autre : {propre(c.get('side_b'))}. Afif montre chaque échéance sans choisir : en {unite}, "
                      f"le {echeance} ; en {autre}, le {_id(faits, f'conflicts[{i}].other_due_date')}. "
                      "Le choix revient à la personne habilitée.")
    etat: Situation | None = None
    if a_la_date is not None and d.get("due_date") and not d.get("milestones"):
        etat = situation(date.fromisoformat(d["due_date"]), a_la_date, rappel_jours)
        lignes.append(f"Situation à la date de consultation : {SITUATIONS[etat]}.")
    return "\n".join(lignes), etat


SUSPENSION = re.compile(r"suspen|prorog")


def reserve_suspension(message: str, langue: str = "fr") -> str:
    """Une suspension ou une prorogation citée par l'utilisateur n'est pas calculée : on le dit, sans date décalée.

    Les règles de suspension ne sont pas dans nos données (l'AFI ne les a pas fournies) ; le code ne décale donc
    rien et renvoie la personne à l'AFI. Aucun chiffre écrit. L'arabe est à faire relire (docs/a_faire.md)."""
    if not SUSPENSION.search(normaliser(message)):
        return ""
    if langue == "ar":
        return ("تعليق أو تمديد مذكور: لم يؤخذ في الاعتبار، لأن الوكالة لم تقدم قواعد احتسابه. التاريخ أعلاه لا يتضمن "
                "هذا التعليق؛ يجب التحقق لدى الشخص المختص.")
    return ("Suspension ou prorogation citée : non prise en compte, car l'AFI n'a pas fourni ses règles de calcul. "
            "L'échéance ci-dessus ne tient pas compte de cette suspension ; à vérifier auprès de la personne habilitée.")


def _version_applicable(regle: dict, declencheur: str, langue: str = "fr") -> str:
    """La version du texte au jour du déclencheur : écrite seulement si la plateforme donne sa date d'effet (Q15)."""
    jour = date.fromisoformat(declencheur)
    entree = regle.get("in_force_from")
    if entree and date.fromisoformat(str(entree)[:10]) <= jour:
        if langue == "ar":
            return f"نص مذكور، النسخة المطبقة بتاريخ {jour:%d/%m/%Y}: سارية منذ {str(entree)[:10]}."
        return f"Texte cité, version applicable au {jour:%d/%m/%Y} : en vigueur depuis le {str(entree)[:10]}."
    if langue == "ar":
        return f"نص مذكور، النسخة المطبقة بتاريخ {jour:%d/%m/%Y}: غير معروفة، يجب التحقق من النص الأصلي."
    return f"Texte cité, version applicable au {jour:%d/%m/%Y} : inconnue, à vérifier sur l'original."


def _raison(raison: str) -> str:
    sorte, _, nom = raison.partition(":")
    return nom.strip() if sorte == "holiday" and nom else JOURS.get(sorte, raison)


def gabarit_regle(enveloppe: EnveloppeOutil, faits: list[Fait], indice: int, fiche: FicheDelai,
                  demander_date: bool) -> str:
    """Une règle de `deadline_rules`, sans calcul (pas de date de déclencheur) : durée, unité, déclencheur."""
    r = enveloppe.data[indice]
    lignes = _entete(r.get("summary") or r["rule_id"], fiche)
    unite = UNITES.get(r.get("unit"), r.get("unit"))
    duree = _id(faits, f"[{indice}].n")
    sens = "avant" if r.get("direction") == "before" else "après"
    if duree:
        lignes.append(f"Durée : {duree} {unite}, {sens} l'événement déclencheur : {fiche.declencheur} "
                      f"(pièce justificative : {fiche.piece}).")
    else:
        lignes.append(f"Déclencheur : {fiche.declencheur} (pièce justificative : {fiche.piece}) ; {unite}.")
    lignes += _statut(r.get("status"), r.get("article"), fiche.categorie)
    if demander_date:
        lignes.append("Pour calculer l'échéance, donnez la date du déclencheur (JJ/MM/AAAA).")
    return "\n".join(lignes)


def gabarit_choix(enveloppe: EnveloppeOutil, faits: list[Fait], indices: list[int], fiches: list[FicheDelai]) -> str:
    """Plusieurs règles possibles : Afif les décrit et demande l'événement, sans choisir lui-même."""
    lignes = ["Votre question peut viser plusieurs délais ; précisez l'événement déclencheur :"]
    for i, fiche in zip(indices, fiches):
        r = enveloppe.data[i]
        lignes.append(f"- {propre(r.get('summary')) or r['rule_id']} : déclencheur « {fiche.declencheur} » "
                      f"({LIBELLES_CATEGORIE[fiche.categorie]}).")
    return "\n".join(lignes)
