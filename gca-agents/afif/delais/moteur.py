"""Moteur de règles des délais (A-ANX2) : calcule une échéance à partir du SEUL référentiel YAML. Déterministe, sans LLM.

    env = enveloppe_calcul(charger_referentiel(), "note-dg-levee-reserves", date(2026, 11, 3), None,
                           a_la_date=date(2026, 11, 28), aujourd_hui=date(2026, 11, 28))
    env.data["due_date"]   # « 2026-11-13 »

Pourquoi : l'annexe 2 du cahier [06] veut un référentiel des délais « paramétrable sans développement ». Une règle que
la plateforme connaît (legal.rules) reste calculée par la plateforme (outil `deadline`) : c'est la source des dates.
Une règle que seule l'AFI a ajoutée au fichier donnees/afif/referentiel_delais.yaml (bloc `calcul`) est calculée ici,
avec la même méthode (jours calendaires ou ouvrables, samedis, dimanches et jours fériés listés) et rendue sous la
même forme que `deadline` : la rédaction, les citations et le vérificateur de chiffres la traitent comme un résultat
d'outil, avec sa source (« référentiel des délais d'Afif ») et sa date (`mis_a_jour`).

Reconstitution à une date (Q5) : la version de la règle valable à la date demandée (`valide_du` / `valide_au`) ; sans
dates dans le référentiel, Afif dit que l'historique n'est pas connu et ne devine jamais.
"""
from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone

from afif.delais.referentiel import FicheDelai, Referentiel, VersionCalcul
from commun.contrats import EnveloppeOutil, Fait, SourceOutil

SOURCE_REFERENTIEL = "referentiel_delais_afif"
ETAT_REFERENTIEL = "referentiel"
CITATION_SOURCE = "Référentiel des délais d'Afif (donnees/afif/referentiel_delais.yaml)"
NOTE_CALCUL = "computed date for a person to check; the agent never notifies or decides"
NOTE_SOURCE = ("règle définie dans le référentiel des délais d'Afif (donnees/afif/referentiel_delais.yaml), "
               "pas dans la plateforme de données : à vérifier sur le texte qui la fonde")
NOTE_FERIES = ("jours fériés : la liste du référentiel n'est pas complète pour cette période ; seuls les samedis, "
               "dimanches et jours fériés listés sont exclus : échéance à vérifier")
NOTE_HISTORIQUE = ("historique de la règle inconnu : calcul fait avec la règle telle qu'écrite aujourd'hui dans le "
                   "référentiel ; sa version à la date demandée n'est pas connue : à vérifier")
JOURS_SEMAINE = {5: "saturday", 6: "sunday"}
KIND = {"after": 1, "before": -1}


def version_a_la_date(fiche: FicheDelai, a_la_date: date) -> VersionCalcul | None:
    """La version valable à la date ; sans aucune borne dans le référentiel, la seule (ou la dernière) version."""
    if not fiche.calcul:
        return None
    if not fiche.historique_connu:
        return fiche.calcul[-1]
    return next((v for v in fiche.calcul if v.valable_le(a_la_date)), None)


def _nature(jour: date, feries: dict[date, str]) -> str | None:
    if jour in feries:
        return "holiday: " + feries[jour]
    return JOURS_SEMAINE.get(jour.weekday())


def calculer(debut: date, n: int, unite: str, sens: str, inclus: bool,
             feries: dict[date, str]) -> tuple[date, dict]:
    """→ (échéance, détail). Le jour du déclencheur n'est pas compté, sauf `inclus` (alors il compte pour un jour)."""
    pas = timedelta(days=KIND[sens])
    if unite == "calendar":
        echeance = debut + pas * (n - 1 if inclus else n)
        return echeance, {"unit": "calendar", "days_counted": n, "skipped": [],
                          "rule": "trigger date ± n calendar days, the trigger day " +
                                  ("counted" if inclus else "not counted"),
                          "due_day_kind": _nature(echeance, feries)}
    exclus: list[dict] = []
    compte, jour = 0, debut
    if inclus:
        if (raison := _nature(debut, feries)) is None:
            compte = 1
        else:
            exclus.append({"day": debut.isoformat(), "reason": raison})
    while compte < n:
        jour += pas
        if (raison := _nature(jour, feries)) is not None:
            exclus.append({"day": jour.isoformat(), "reason": raison})
        else:
            compte += 1
    return jour, {"unit": "working", "days_counted": n, "skipped": exclus,
                  "rule": "Monday to Friday, minus public holidays (referentiel_delais.yaml); the trigger day " +
                          ("counted" if inclus else "not counted"),
                  "due_day_kind": None}


def source(referentiel: Referentiel) -> SourceOutil:
    quand = (datetime.combine(referentiel.mis_a_jour, time(), tzinfo=timezone.utc)
             if referentiel.mis_a_jour else None)
    return SourceOutil(source_id=SOURCE_REFERENTIEL, data_as_of=quand, last_success=quand, state=ETAT_REFERENTIEL)


def _regle(rule_id: str, fiche: FicheDelai, v: VersionCalcul) -> dict:
    """La règle sous la forme de la plateforme (champ `rule` de `deadline`)."""
    return {"summary": v.resume, "article": v.source.article, "document": v.source.document,
            "document_kind": "referentiel_afif", "document_date": v.source.date.isoformat() if v.source.date else None,
            "scope": "afif", "params": {"days": v.duree, "unit": v.unite, "direction": v.sens, "count": v.decompte}}


def enveloppe_calcul(referentiel: Referentiel, rule_id: str, declencheur: date, unite: str | None,
                     a_la_date: date, aujourd_hui: date) -> EnveloppeOutil | str | None:
    """Le calcul d'une règle du référentiel, sous la forme du résultat de `deadline`.

    Rend None si le référentiel ne définit pas cette règle (pas de bloc `calcul`), ou un texte sans chiffre si aucune
    version de la règle n'est connue à la date demandée."""
    fiche = referentiel.regles.get(rule_id)
    if fiche is None or not fiche.calcul:
        return None
    v = version_a_la_date(fiche, a_la_date)
    if v is None:
        return ("Reconstitution à la date demandée : aucune version de cette règle n'est connue à cette date dans "
                "le référentiel des délais. Afif ne calcule pas d'échéance plutôt que de deviner ; voir le service "
                "des marchés.")
    unite_calcul = unite or v.unite
    echeance, detail = calculer(declencheur, v.duree, unite_calcul, v.sens, v.decompte == "jour_declencheur_inclus",
                                referentiel.jours_feries)
    notes = [NOTE_SOURCE]
    annees = set(range(min(declencheur, echeance).year, max(declencheur, echeance).year + 1))
    if unite_calcul == "working" and not annees <= set(referentiel.jours_feries_complets_pour):
        notes.append(NOTE_FERIES)
    if detail["due_day_kind"]:
        notes.append(f"the due date falls on a non-working day ({detail['due_day_kind']}); no rule here says to "
                     "move it")
    if a_la_date != aujourd_hui and not fiche.historique_connu:
        notes.append(NOTE_HISTORIQUE)
    if not v.source.verifie:
        notes.append("règle du référentiel non vérifiée sur le document original : à vérifier sur l'original")
    notes.append(NOTE_CALCUL)
    data = {
        "rule_id": rule_id, "trigger_date": declencheur.isoformat(), "trigger_event": None, "direction": v.sens,
        "duration": v.duree, "unit": unite_calcul, "rule_unit": v.unite, "due_date": echeance.isoformat(),
        "special_case_due_date": None, "milestones": None, "calculation": detail, "status": v.statut,
        "verified": v.source.verifie, "conflicts": [], "rule": _regle(rule_id, fiche, v),
        "rule_version": {"valide_du": v.valide_du.isoformat() if v.valide_du else None,
                         "valide_au": v.valide_au.isoformat() if v.valide_au else None},
    }
    params = {"rule_id": rule_id, "trigger_date": declencheur.isoformat(), "a_la_date": a_la_date.isoformat(),
              **({"unit_override": unite} if unite else {})}
    return EnveloppeOutil(tool="deadline_referentiel", data=data, params=params, sources=[source(referentiel)],
                          notes=notes, appel_id=f"referentiel-{rule_id}-{declencheur.isoformat()}")


def regles_du_referentiel(referentiel: Referentiel, a_la_date: date, exclure: set[str] = frozenset()) -> list[dict]:
    """Les règles définies par le seul référentiel, sous la forme d'une ligne de `deadline_rules`."""
    lignes = []
    for rule_id, fiche in referentiel.regles.items():
        if rule_id in exclure or (v := version_a_la_date(fiche, a_la_date)) is None:
            continue
        lignes.append({"rule_id": rule_id, "summary": v.resume, "n": v.duree, "unit": v.unite, "direction": v.sens,
                       "event": fiche.declencheur, "article": v.source.article, "document": v.source.document,
                       "status": v.statut, "verified": v.source.verifie})
    return lignes


def enveloppe_regles(referentiel: Referentiel, rule_ids: list[str], a_la_date: date) -> EnveloppeOutil | None:
    """Les règles demandées que seul le référentiel définit, sous la forme du résultat de `deadline_rules`."""
    lignes = [r for r in regles_du_referentiel(referentiel, a_la_date) if r["rule_id"] in rule_ids]
    if not lignes:
        return None
    return EnveloppeOutil(tool="deadline_rules_referentiel", data=lignes, params={"rule_ids": ",".join(rule_ids)},
                          sources=[source(referentiel)], notes=[NOTE_SOURCE],
                          appel_id="referentiel-regles-" + "-".join(rule_ids))


def _id(faits: list[Fait], chemin: str) -> str | None:
    return next((f"{{{f.id}}}" for f in faits if f.chemin == chemin), None)


def ligne_reconstitution(fiche: FicheDelai, data: dict, faits: list[Fait], a_la_date: date) -> str:
    """La ligne « Reconstitution à la date demandée » : quelle version de la règle, ou historique inconnu.

    Aucune date en clair : les bornes de la version passent par les étiquettes {Fn} de la table des faits."""
    version = data.get("rule_version") or {}
    du, au = _id(faits, "rule_version.valide_du"), _id(faits, "rule_version.valide_au")
    if du or au:
        periode = (f"du {du} " if du else "") + (f"au {au}" if au else "sans date de fin")
        return (f"Reconstitution à la date demandée : situation calculée à cette date, avec la version de la règle "
                f"valable {periode.strip()} (référentiel des délais).")
    if fiche.valide_du or fiche.valide_au or any(version.values()):
        dedans = ((fiche.valide_du is None or fiche.valide_du <= a_la_date) and
                  (fiche.valide_au is None or a_la_date <= fiche.valide_au))
        return ("Reconstitution à la date demandée : situation calculée à cette date ; selon le référentiel des "
                "délais, la règle " + ("était en vigueur à cette date." if dedans else
                                       "n'était PAS en vigueur à cette date : calcul à vérifier."))
    return ("Reconstitution à la date demandée : situation calculée à cette date. L'historique de cette règle n'est "
            "pas connu dans nos données : le calcul utilise la règle actuelle ; sa version à cette date est à vérifier.")
